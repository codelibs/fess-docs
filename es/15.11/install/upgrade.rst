================================
Procedimientos de Actualización
================================

Esta página describe los procedimientos para actualizar |Fess| de versiones anteriores a la versión más reciente.

.. warning::

   **Notas Importantes Antes de la Actualización**

   - Asegúrese de hacer un respaldo antes de la actualización
   - Se recomienda encarecidamente validar la actualización en un entorno de prueba con anticipación
   - El servicio se detendrá durante la actualización, por lo que configure un tiempo de mantenimiento apropiado
   - Dependiendo de la versión, el formato del archivo de configuración puede haber cambiado

Versiones Compatibles
=====================

Estos procedimientos de actualización son compatibles con actualizaciones entre las siguientes versiones:

- |Fess| 14.x → |Fess| 15.11
- |Fess| 15.x → |Fess| 15.11

.. important::

   |Fess| 14.x es compatible con la serie OpenSearch 2.x, mientras que |Fess| 15.11 es compatible
   con OpenSearch 3.10.1. Los plugins de OpenSearch para |Fess| deben coincidir exactamente con la
   versión de OpenSearch, por lo que si actualiza desde la versión 14.x también es obligatorio
   actualizar la versión principal de OpenSearch. Consulte :ref:`upgrade-opensearch`.

.. note::

   Si actualiza desde versiones más antiguas (13.x o anteriores), puede ser necesaria una actualización gradual.
   Para más detalles, verifique las notas de lanzamiento.

Preparación Antes de la Actualización
======================================

Verificación de Compatibilidad de Versiones
--------------------------------------------

Verifique la compatibilidad entre la versión de destino de actualización y la versión actual.

- `Notas de Lanzamiento <https://github.com/codelibs/fess/releases>`__
- :doc:`prerequisites` - Entorno de ejecución de |Fess| 15.11 (versiones de Java y OpenSearch)

Planificación del Tiempo de Inactividad
----------------------------------------

La actualización requiere la detención del sistema. Planifique el tiempo de inactividad considerando lo siguiente:

- Tiempo de respaldo: 10 minutos ~ varias horas (según la cantidad de datos)
- Tiempo de actualización: 10 ~ 30 minutos
- Tiempo de verificación de funcionamiento: 30 minutos ~ 1 hora
- Tiempo de reserva: 30 minutos

**Tiempo de mantenimiento recomendado**: Total 2 ~ 4 horas

Paso 1: Respaldo de Datos
==========================

Antes de la actualización, haga un respaldo de todos los datos.

Respaldo de Datos de Configuración
------------------------------------

1. **Respaldo desde la pantalla de administración**

   Inicie sesión en la pantalla de administración y haga clic en "Información del sistema" → "Copia de seguridad".

   En la página de Copia de seguridad se listan los siguientes datos de configuración como elementos individuales.
   Haga clic en cada fila para descargarlos (son archivos individuales por elemento, no un único archivo ZIP.
   No existe una función de descarga masiva, por lo que debe descargar los elementos necesarios uno por uno).

   - ``fess_basic_config.bulk`` - Índices de configuración (19 índices que abarcan ajustes de rastreo,
     programador, etiquetas, coincidencias de clave, roles, autenticación web/de archivos, etc.)
   - ``fess_config.bulk`` - Además de los 19 índices anteriores, incluye datos de ejecución, como
     información de rastreo, URL de fallo, registros de trabajos y la cola de miniaturas
     (25 índices en total hasta 15.8; 15.9 añade el índice ``tag_type``, que contiene las etiquetas de
     usuario, con lo que son 26; 15.10 añade el índice ``session``, con lo que son 27 en el alias
     ``fess_config``; 15.11 lo crea fuera del alias, con lo que son 26; el archivo no contiene ningún registro de sesión, consulte :ref:`El índice fess_config.session para las sesiones <upgrade-1510-session-index>`)
   - ``fess_user.bulk`` - Usuarios, roles y grupos
   - ``system.properties`` - Configuración del sistema, incluidos los ajustes generales
   - ``fess.json`` - Configuración del índice (número de shards, ``index.knn``, etc.)
   - ``doc.json`` - Mapeo de documentos (definiciones de campos)

   .. note::

      ``fess_config.bulk`` incluye el contenido de ``fess_basic_config.bulk``. Como respaldo de
      configuración antes de la actualización, basta con ``fess_basic_config.bulk``, ``fess_user.bulk``
      y ``system.properties``. Sin embargo, si el origen es 15.9 o posterior y utiliza etiquetas de usuario, descargue también ``fess_config.bulk``: el índice ``tag_type``, que contiene las etiquetas de usuario, no está incluido en ``fess_basic_config.bulk`` (consulte :doc:`../admin/tagtype-guide`).

   .. note::

      Los datos de registro como los registros de búsqueda y clics (``search_log.ndjson``, ``click_log.ndjson``,
      ``favorite_log.ndjson``, ``user_info.ndjson``; 15.9 ofrece también ``chat_log.ndjson``) también
      pueden descargarse desde la misma página.
      No son necesarios si solo desea hacer un respaldo de la configuración. Tenga en cuenta que estos
      archivos ``*.ndjson`` no se pueden restaurar cargándolos desde la página de copia de seguridad
      (consulte "Procedimientos de Reversión").

2. **Respaldo de archivos de configuración**

   Versión ZIP::

       $ cp /path/to/fess/app/WEB-INF/conf/system.properties /backup/
       $ cp /path/to/fess/app/WEB-INF/classes/fess_config.properties /backup/
       $ cp /path/to/fess/bin/fess.in.sh /backup/

   Con el paquete ZIP para Windows, copie ``app\WEB-INF\conf\system.properties``, ``app\WEB-INF\classes\fess_config.properties`` y ``bin\fess.in.bat`` (y ``bin\service.bat`` si lo ha editado).

   Versión RPM::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/sysconfig/fess /backup/

   Versión DEB::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/default/fess /backup/

   .. note::

      ``/etc/sysconfig/fess`` (versión RPM) y ``/etc/default/fess`` (versión DEB) son archivos de
      variables de entorno que especifican ``FESS_PORT``, ``FESS_HEAP_SIZE``, ``SEARCH_ENGINE_HTTP_URL``,
      ``FESS_DICTIONARY_PATH`` y otros valores. En la versión ZIP, la configuración
      equivalente se encuentra en ``bin/fess.in.sh`` (``bin\fess.in.bat`` en Windows).

3. **Archivos de configuración personalizados**

   Si tiene archivos de configuración personalizados, también haga un respaldo de ellos::

       $ cp /path/to/fess/app/WEB-INF/classes/log4j2.xml /backup/
       $ cp /path/to/fess/lib/classes/tomcat_config.properties /backup/

   .. note::

      ``app/WEB-INF/classes/log4j2.xml`` es la configuración de registro del proceso principal
      (Web) de |Fess|. Los procesos hijos, como el rastreador, usan archivos independientes
      (``app/WEB-INF/env/crawler/resources/log4j2.xml``, entre otros: ``crawler``, ``suggest``,
      ``thumbnail`` y ``chunk``, 4 en total). Si los ha modificado, incluya también estos
      archivos en el respaldo.

   Versión RPM/DEB::

       $ sudo cp /etc/fess/tomcat_config.properties /etc/fess/logging.properties /backup/
       $ sudo cp /usr/share/fess/app/WEB-INF/classes/log4j2.xml /backup/log4j2.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/crawler/resources/log4j2.xml /backup/log4j2-crawler.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/suggest/resources/log4j2.xml /backup/log4j2-suggest.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/thumbnail/resources/log4j2.xml /backup/log4j2-thumbnail.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/chunk/resources/log4j2.xml /backup/log4j2-chunk.xml

   La actualización del paquete reemplaza estos archivos ``log4j2.xml`` sin conservar una copia.

Respaldo de Datos de Índice
-----------------------------

Haga un respaldo de los datos de índice de OpenSearch.

Método 1: Usar Función de Instantánea (Recomendado)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use la función de instantánea de OpenSearch para hacer un respaldo del índice.

.. note::

   Para registrar un repositorio del sistema de archivos (``fs``), es necesario especificar previamente el
   directorio de destino del respaldo en ``path.repo`` del archivo ``opensearch.yml`` de OpenSearch
   y reiniciar OpenSearch.

1. Configuración del repositorio::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup" -H 'Content-Type: application/json' -d'
       {
         "type": "fs",
         "settings": {
           "location": "/backup/opensearch/snapshots"
         }
       }'

2. Creación de instantánea::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup/snapshot_1?wait_for_completion=true"

3. Verificación de instantánea::

       $ curl -X GET "http://localhost:9200/_snapshot/fess_backup/snapshot_1"

En la versión RPM/DEB, guarde también el directorio de diccionarios (``configsync.config_path``), que la restauración necesita: ``sudo cp -a /etc/opensearch/dictionary /backup/``. Si ``configsync.config_path`` indica otro directorio, copie ese.

Método 2: Respaldo de Todo el Directorio
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Después de detener OpenSearch, haga un respaldo del directorio de datos.

Versión RPM/DEB::

    $ sudo systemctl stop opensearch
    $ sudo tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz /var/lib/opensearch /etc/opensearch/dictionary
    $ sudo gzip -t /backup/opensearch-data-$(date +%Y%m%d).tar.gz && sudo tar tzf /backup/opensearch-data-$(date +%Y%m%d).tar.gz | grep -m 1 var/lib/opensearch/nodes/
    $ sudo systemctl start opensearch

El tercer comando comprueba el archivo: si no muestra ninguna ruta que empiece por ``var/lib/opensearch/nodes/``, vuelva a crear el archivo.

Los paquetes guardan los datos directamente en ``/var/lib/opensearch``, por lo que un archivo creado con el comando que esta guía indicaba antes (``/var/lib/opensearch/data``) no contiene datos de índice. Use sus propias rutas si ``path.data`` o ``configsync.config_path`` son distintos. Si ``/etc/opensearch/dictionary`` no existe (por ejemplo, en una instalación hecha según la guía de la 15.7 o anterior), quítelo del comando.

En la versión ZIP, haga un respaldo de ``data``, dentro del directorio de OpenSearch (en ``opensearch/`` de |Fess| si lo instaló con ``bin/fess-setup``), y del directorio de diccionarios (``configsync.config_path``; ``config/dictionary`` si lo instaló con ``bin/fess-setup``).

Versión ZIP (Linux / macOS)::

    $ kill <opensearch_pid>
    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz -C /path/to/opensearch data config/dictionary
    $ /path/to/opensearch/bin/opensearch -d

Con el paquete ZIP para Windows, detenga OpenSearch y cópielos de la siguiente manera::

    C:\> robocopy C:\path\to\opensearch\data C:\backup\opensearch-data-<YYYYMMDD> /E
    C:\> robocopy C:\path\to\opensearch\config\dictionary C:\backup\opensearch-dictionary-<YYYYMMDD> /E

Respaldo de Versión Docker
---------------------------

Los datos de OpenSearch se almacenan en volúmenes Docker. En ``compose-opensearch3.yaml`` se definen
dos volúmenes: ``search01_data`` para los datos del índice y ``search01_dictionary`` para los archivos
de diccionario.

.. note::

   El nombre real del volumen lleva como prefijo el nombre del proyecto Compose (por defecto, el nombre
   del directorio donde se encuentra el archivo Compose). Para obtener el nombre exacto, ejecute::

       $ docker volume ls

Detenga los contenedores y luego haga un respaldo de los volúmenes. En el ``-v`` de ``docker run``,
especifique el nombre real del volumen, incluido el prefijo::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml stop
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-data-backup.tar.gz /data
    $ docker run --rm -v ${PROJECT}_search01_dictionary:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-dictionary-backup.tar.gz /data
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml start

.. warning::

   Si especifica ``search01_data`` sin el prefijo en ``-v``, Docker no hará referencia al volumen
   existente, sino que creará uno nuevo y vacío con el mismo nombre. El comando no producirá ningún
   error, pero generará un archivo comprimido vacío, por lo que puede parecer que el respaldo se
   realizó correctamente cuando en realidad no contiene datos.

.. note::

   El contenedor principal de |Fess| (``fess01``) no tiene un volumen dedicado, por lo que los
   únicos elementos que deben respaldarse son los dos anteriores. Sin embargo, los ajustes
   generales modificados desde la pantalla de administración y los plugins instalados desde ella
   se almacenan únicamente dentro del contenedor y se perderán si este se recrea. Persístalos
   especificándolos mediante ``FESS_JAVA_OPTS`` o ``FESS_PLUGINS`` en el archivo Compose.

Paso 2: Detención de la Versión Actual
========================================

.. _upgrade-dictionary-paths:

**Antes de detener OpenSearch: archivos de diccionario fuera de su directorio de configuración**

Omita esta parte salvo que use la versión TAR.GZ/ZIP o RPM/DEB y ``configsync.config_path`` apunte fuera del directorio de configuración de OpenSearch, como describían las instrucciones de instalación hasta la 15.7 (``/var/lib/opensearch/data/config/``, o ``data/config/`` de OpenSearch). La versión Docker guarda los archivos de diccionario en el directorio de configuración.

La configuración de un índice existente contiene la ruta de cada archivo de diccionario. OpenSearch 3.8.0 y posteriores no pueden abrir un índice cuyas rutas estén fuera del directorio de configuración: el índice permanece en rojo con ``Resource path must be inside config directory``. Cambie las rutas en el OpenSearch antiguo mientras aún está en ejecución, porque el nuevo se niega a cambiarlas.

1. Detenga |Fess| con los comandos de más abajo y deje OpenSearch en ejecución.

2. Copie los archivos de diccionario a ``dictionary/`` dentro del directorio de configuración de OpenSearch. Para la versión RPM/DEB::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   Para la versión ZIP::

       $ mkdir -p /path/to/opensearch/config/dictionary
       $ cp -a /path/to/opensearch/data/config/. /path/to/opensearch/config/dictionary/

3. Liste los índices que usan el directorio antiguo. Asigne a ``OLD`` el directorio antiguo: el valor que tenía ``FESS_DICTIONARY_PATH`` cuando se crearon los índices, con la barra final. En Windows, ese valor está en la línea ``-Dfess.dictionary.path`` de ``bin\fess.in.bat``. ``NEW`` es relativo al directorio de configuración de OpenSearch. Los comandos requieren un shell bash o zsh, ``curl`` y ``jq``::

       $ OLD=/var/lib/opensearch/data/config/
       $ NEW=dictionary/
       $ curl -s "http://localhost:9200/_all/_settings?flat_settings=true&expand_wildcards=all" \
           | jq -r --arg old "$OLD" 'to_entries[] | select(any(.value.settings[]; type == "string" and startswith($old))) | .key' > indices.txt
       $ cat indices.txt

4. Cambie las rutas. Cada índice se cierra, se actualiza y se vuelve a abrir, y cada solicitud responde ``"acknowledged":true``::

       $ while read -r index; do
           curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
             | jq -c --arg old "$OLD" --arg new "$NEW" \
               '.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old))' > paths.json
           curl -X POST "http://localhost:9200/$index/_close"
           curl -X PUT "http://localhost:9200/$index/_settings" -H "Content-Type: application/json" -d @paths.json
           curl -X POST "http://localhost:9200/$index/_open"
         done < indices.txt

   Ejecute de nuevo los comandos del punto 3: no deben mostrar nada. Si se rechaza una solicitud de configuración, el índice se vuelve a abrir con sus rutas antiguas: corrija la causa y repita el punto 4. Si ``GET /_cat/indices`` muestra un índice como ``close``, envíe ``POST /<index>/_open``.

5. Detenga OpenSearch y continúe con la actualización. No modifique los diccionarios hasta que el nuevo |Fess| esté en ejecución, porque con la configuración antigua se siguen escribiendo en el directorio antiguo, que estos índices ya no leen. Con la versión ZIP, después de instalar el nuevo OpenSearch, copie ``config/dictionary/`` del antiguo al mismo lugar en el nuevo. Si vuelve al OpenSearch antiguo sin restaurar los datos, establezca ``configsync.config_path`` y ``FESS_DICTIONARY_PATH`` en el directorio nuevo, porque los índices ahora leen los archivos allí.

**Si OpenSearch 3.8.0 o posterior ya está en ejecución y estos índices están en rojo**

Allí no se pueden cambiar sus rutas. Restáurelos con rutas nuevas desde el snapshot que creó en el Paso 1 (Método 1). Mantenga |Fess| detenido y mueva primero el directorio de diccionarios (punto 3 del Paso 4): los archivos deben estar en ``dictionary/`` dentro del directorio de configuración, ``configsync.config_path`` debe apuntar a él y OpenSearch debe haberse reiniciado tras ese cambio. El repositorio de snapshots ``fess_backup`` debe estar registrado. Ejecute los comandos del punto 3 anterior con ``OLD`` todavía asignado al directorio antiguo, no al nuevo, y después::

    $ while read -r index; do
        curl -s "http://localhost:9200/_snapshot/fess_backup/snapshot_1" \
          | jq -e --arg index "$index" '.snapshots[0] | .state == "SUCCESS" and ((.indices | index($index)) != null)' > /dev/null \
          || { echo "$index: not in the snapshot"; continue; }
        curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
          | jq -c --arg old "$OLD" --arg new "$NEW" --arg index "$index" \
            'select($old != "" and $new != "") | {indices: $index, include_global_state: false, index_settings: (.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old)))} | select(.index_settings != {})' > restore.tmp
        [ -s restore.tmp ] || { echo "$index: skipped"; continue; }
        mv restore.tmp "restore-$index.json"
        curl -X DELETE "http://localhost:9200/$index"
        curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-$index.json"
      done < indices.txt

Para cada índice, los comandos guardan la solicitud en ``restore-<index>.json``, eliminan el índice y lo restauran desde el snapshot. Un índice que el snapshot no contenga no se elimina. Los documentos indexados después del snapshot no se restauran, así que vuelva a rastrearlos. Sin un snapshot así, vuelva a la versión antigua con el procedimiento de reversión de esta guía y siga los pasos anteriores.

Cada restauración debe responder ``"failed":0``, y después ``GET /_cluster/health`` no debe estar en ``red``. En caso contrario, corrija la causa, por ejemplo un archivo de diccionario que falte en ``dictionary/``, y restaure de nuevo ese índice con la solicitud guardada::

    $ curl -X DELETE "http://localhost:9200/<index>"
    $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-<index>.json"

**Detener la versión actual**

Detenga |Fess| y OpenSearch.

La versión ZIP no incluye un script para detener el servicio en Linux / macOS. Si inició ``bin/fess`` con
la opción ``-p``, deténgalo usando el archivo PID::

    $ kill $(cat /path/to/fess/fess.pid)
    $ kill <opensearch_pid>

Si lo inició sin especificar ``-p``, verifique el ID del proceso y ejecute ``kill`` manualmente
(con ``-d`` solo no se crea ningún archivo PID).

Con el paquete ZIP para Windows, presione ``Ctrl+C`` en la consola donde se ejecuta ``fess.bat``. Si |Fess| está registrado como servicio de Windows, ejecute ``bin\service.bat stop``. Detenga también OpenSearch.

Versión RPM/DEB (systemd)::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Versión Docker::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   Asegúrese de que |Fess| se haya detenido antes de empezar el Paso 3, y no sustituya el paquete ni
   los archivos de un |Fess| que siga en ejecución. Después de sustituir el paquete DEB de un |Fess|
   15.8 en ejecución por el de 15.9, la pantalla de búsqueda respondió ``404`` hasta que se reinició
   |Fess|. En las versiones por paquete, puede comprobarlo con ``systemctl status fess.service``.

Paso 3: Instalación de la Nueva Versión
=========================================

Los procedimientos varían según el método de instalación.

Versión ZIP
-------------------

1. Descargue y extraiga la nueva versión::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip

   .. note::

      La distribución en archivo de |Fess| se ofrece únicamente en formato ZIP
      (no se ofrece ``fess-15.11.0.tar.gz``).

2. Copie la configuración de la versión antigua::

       $ cp /path/to/old-fess/app/WEB-INF/conf/system.properties /path/to/fess-15.11.0/app/WEB-INF/conf/
       $ cp /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/
       $ cp /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/

   .. warning::

      Si se copian enteros, ``fess_config.properties`` y ``fess.in.sh`` conservan sus valores
      antiguos, incluidos aquellos cuyo valor predeterminado cambió en 15.9: por ejemplo, los
      trabajos creados después usan Groovy de forma predeterminada. Antes de ejecutar los dos
      últimos comandos, compare cada archivo con el de ``fess-15.11.0`` y traslade solo los valores
      que haya cambiado usted. Consulte :ref:`upgrade-159-carried-over-config` (desde 15.8), :ref:`upgrade-1510-carried-over-config` (desde 15.9) y
      :ref:`upgrade-1511-carried-over-config` (desde 15.10) para saber qué
      revisar.

   Con el paquete ZIP para Windows, use ``copy`` en lugar de ``cp``. Además, compare ``bin\fess.in.bat`` (no ``bin/fess.in.sh``) con el archivo nuevo y traslade solo los valores que haya cambiado usted (lo mismo se aplica si editó ``service.bat``). Para los directorios del punto 3, use ``robocopy <origen> <destino> /E``.

3. Si tiene personalizaciones, copie también lo siguiente::

       # Configuración de Tomcat (aquí se conserva el ajuste SAML tomcat.sameSiteCookies=none)
       $ cp /path/to/old-fess/lib/classes/tomcat_config.properties /path/to/fess-15.11.0/lib/classes/
       # Plugins instalados
       $ cp -r /path/to/old-fess/app/WEB-INF/plugin/. /path/to/fess-15.11.0/app/WEB-INF/plugin/
       # Temas que haya subido usted (un directorio por tema; excepto bootstrap)
       $ cp -r /path/to/old-fess/app/themes/<your-theme> /path/to/fess-15.11.0/app/themes/

   .. warning::

      Sin el ``tomcat_config.properties`` de la instalación antigua, ``tomcat.sameSiteCookies``
      vuelve en silencio al valor predeterminado ``lax`` y el inicio de sesión SAML deja de
      funcionar (consulte :ref:`upgrade-159-saml`). El archivo incluido en 15.11 solo se
      diferencia del de 15.8.0 y 15.9.0 en líneas de comentario, entre ellas las líneas comentadas
      ``tomcat.sessionTimeout``, ``tomcat.sessionCookieName``, ``tomcat.sessionCookieSecure``,
      ``tomcat.sessionTrackingModes``, ``tomcat.compression`` y ``tomcat.compression.mime``, por lo
      que el archivo antiguo se puede seguir copiando tal cual.

   .. warning::

      No copie ``log4j2.xml`` sobre el archivo de 15.11. El archivo de 15.11 mantiene el logger
      ``RequestLoggingFilter`` en ``warn``, y un archivo copiado de 15.8 elimina ese ajuste: con el
      nivel de registro en DEBUG, los encabezados de la solicitud (incluida ``Authorization``) y los
      parámetros de la solicitud (incluida la contraseña escrita en el formulario de inicio de sesión)
      se escriben entonces en el registro. Compare los dos archivos con ``diff`` y vuelva a aplicar
      sobre el archivo de 15.11 solo los cambios que haya hecho usted.

   .. warning::

      No copie el directorio ``app/themes/`` completo. También contiene ``bootstrap``, el tema
      incluido con el |Fess| antiguo; el que se incluye con 15.11 es ``standard``. Copie solo los
      directorios de los temas que haya creado usted, y cambie antes el nombre de uno que se llame
      ``standard``, para que no sobrescriba el tema incluido (consulte
      :ref:`upgrade-1511-bundled-theme-name`).
      Para un tema publicado por el proyecto |Fess|, instale en su lugar la versión para 15.11 con
      ``bin/fess-setup install theme <name>`` (consulte :doc:`fess-setup`).

   .. warning::

      No copie los JSP editados desde "Diseño" en la pantalla de administración
      (``app/WEB-INF/view/``). La pantalla de búsqueda de 15.11 es un tema y ya no utiliza
      esos JSP; consulte :ref:`upgrade-159-static-theme` para saber dónde van ahora esos cambios.

   .. note::

      Los plugins copiados de ``app/WEB-INF/plugin/`` se compilaron para la versión antigua.
      Después de copiarlos, ejecute ``bin/fess-setup upgrade plugins`` en ``fess-15.11.0`` para
      sustituir cada uno por la versión compilada para 15.11; consulte
      :ref:`upgrade-plugin-versions`.

4. Verifique las diferencias de configuración y ajuste según sea necesario

5. Si registró un servicio de Windows, vuelva a registrarlo con la nueva versión. El servicio guarda el directorio desde el que se registró, por lo que sin este paso sigue iniciándose la versión antigua.
   Ejecute ``bin\service.bat remove`` en el directorio antiguo. Registre la nueva versión en el Paso 5, una vez configurados el directorio de diccionarios y los demás ajustes (el servicio conserva la configuración con la que se registró).

6. El OpenSearch instalado con ``bin/fess-setup install opensearch`` está en ``opensearch/``, dentro del directorio antiguo, junto con los datos del índice. No borre el directorio antiguo.
   Al actualizar desde 15.10, para seguir usando ese OpenSearch 3.10.1, defina la variable de entorno ``FESS_DICTIONARY_PATH=dictionary/`` (los scripts de inicio del nuevo |Fess| solo buscan ``opensearch/`` en su propio directorio). En Windows, en su lugar, quite ``REM`` de la línea ``-Dfess.dictionary.path`` del nuevo ``bin\fess.in.bat`` y establezca su valor en ``dictionary/``. Al actualizar desde 15.9 o anterior, actualice OpenSearch como se describe en el Paso 4.

Versión RPM/DEB
---------------

Instale el paquete de la nueva versión::

    # RPM
    $ sudo rpm -Uvh fess-15.11.0.rpm

    # DEB
    $ sudo dpkg -i fess-15.11.0.deb

.. note::

   En la versión RPM, los archivos de configuración de ``/etc/fess/*`` están registrados como
   ``%config(noreplace)``, por lo que se conservan durante la actualización (los nuevos archivos
   predeterminados se colocan junto a ellos con la extensión ``.rpmnew``). Si se han agregado
   nuevas opciones de configuración, es necesario ajustarlas manualmente. Un
   ``/etc/fess/fess_config.properties`` que haya modificado conserva sus valores antiguos en 15.11,
   igual que un archivo copiado en el procedimiento ZIP; consulte
   :ref:`upgrade-159-carried-over-config`, :ref:`upgrade-1510-carried-over-config` y :ref:`upgrade-1511-carried-over-config`.

.. warning::

   En la versión DEB, los archivos de ``/etc/fess`` (como ``fess_config.properties`` y
   ``tomcat_config.properties``) están registrados como conffile, igual que ``/etc/default/fess``,
   ``/etc/init.d/fess`` y ``/usr/lib/systemd/system/fess.service``. En la primera actualización desde
   15.8, ``dpkg`` los trata de la siguiente manera:

   - Un archivo que nunca editó se sustituye por el de 15.11 sin preguntar.
   - Si editó un archivo, ``dpkg`` pregunta. Si conserva su archivo (la respuesta predeterminada, o
     ``--force-confold``), el archivo de 15.11 se coloca junto a él como ``<nombre del archivo>.dpkg-dist``.
     Si instala el archivo nuevo (``Y`` o ``--force-confnew``), su archivo se guarda como
     ``<nombre del archivo>.dpkg-old``.
   - ``dpkg -i`` y ``apt-get install -y`` se detienen en la primera pregunta cuando nadie puede
     responderla. Para una actualización desatendida, indique ``--force-confold`` (``--force-confdef``
     también evita las preguntas), por ejemplo ``sudo dpkg --force-confold -i fess-15.11.0.deb`` o
     ``sudo apt-get install -y -o Dpkg::Options::=--force-confold ./fess-15.11.0.deb``.

   Respalde ``/etc/fess`` antes (Paso 1) en cualquier caso. Un archivo que conserve sigue teniendo sus
   valores de 15.8, así que compárelo con el archivo ``.dpkg-dist`` en lugar de usarlo tal cual
   (consulte :ref:`upgrade-159-carried-over-config`). Tenga en cuenta que
   ``/etc/fess/system.properties`` es un archivo generado en tiempo de ejecución que no forma parte
   del paquete, por lo que no se sobrescribe.

Versión Docker
--------------

1. Obtenga el archivo Compose de la nueva versión::

       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose.yaml
       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-opensearch3.yaml

2. Obtenga la nueva imagen::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml pull

.. _upgrade-opensearch:

Paso 4: Actualización de OpenSearch
====================================

|Fess| 15.11 es compatible con OpenSearch 3.10.1. Si el OpenSearch al que se conecta es una versión
anterior, actualícelo siguiendo estos procedimientos.

.. note::

   Este procedimiento corresponde a los casos en que OpenSearch se gestiona manualmente en las versiones
   ZIP y RPM/DEB. En la versión Docker, al obtener las nuevas imágenes en el Paso 3, OpenSearch
   y los plugins se actualizan conjuntamente, por lo que este paso no es necesario, siempre que los
   archivos de Compose procedan de la etiqueta 15.11 (``v15.11.0``, como en el Paso 3). Con archivos de
   Compose que siguen en una etiqueta 15.9, las imágenes se quedan en |Fess| 15.9.0 y OpenSearch 3.9.0;
   cambie las dos etiquetas de imagen a la vez (o use los archivos 15.11), porque |Fess| y OpenSearch de
   versiones distintas no forman una pareja compatible. Los nombres de los volúmenes no cambian, por lo
   que los volúmenes de OpenSearch 3.9.0 arrancan con 3.10.1 sin ningún paso de migración. El cambio es
   de un solo sentido: para volver atrás, consulte "Procedimientos de Reversión".

.. important::

   |Fess| 15.11 incluye siempre ``index.knn`` en la configuración del índice de búsqueda y
   ``content_chunk_vector`` (de tipo ``knn_vector``) en el mapeo, independientemente de si se
   utiliza la búsqueda por vector de chunks (búsqueda semántica). Por lo tanto, el OpenSearch al
   que se conecta **debe tener instalado el plugin k-NN**.

   - Viene incluido en la distribución estándar de OpenSearch y en la imagen de la versión Docker.
   - **No está incluido en la distribución minimal, por lo que la creación del índice fallará y**
     |Fess| **no podrá iniciarse.**
   - La configuración del índice también envía siempre ``knn.derived_source.enabled``. En un
     OpenSearch antiguo que no reconozca esta opción, la creación del índice fallará
     independientemente de si el plugin k-NN está instalado.

   Para más detalles, consulte los "Requisitos previos" de :doc:`../config/search-semantic`.

.. warning::

   Realice con cuidado las actualizaciones de versión principal de OpenSearch.
   Pueden surgir problemas de compatibilidad del índice.
   |Fess| 14.x utiliza la serie OpenSearch 2.x, por lo que una actualización desde 14.x siempre
   corresponde a este caso.

   Una instantánea tomada con OpenSearch 3.10.1 no se puede restaurar en OpenSearch 3.9.x o anterior, y
   OpenSearch 3.9.x no arranca con un directorio de datos que un nodo 3.10.1 haya abierto.
   Conserve la instantánea tomada antes de la actualización por si necesita revertirla (consulte
   "Procedimientos de Reversión").

   |Fess| 15.11 no comprueba en qué versión 3.x de OpenSearch se ejecuta: se observó que 15.10 arranca y
   busca con un OpenSearch 3.9.0 sin actualizar, y ``bin/fess-setup check`` solo avisa cuando los nodos
   de un clúster ejecutan versiones distintas. Esta combinación no es compatible. Los plugins de |Fess|
   para OpenSearch deben compilarse para la versión de OpenSearch en la que se ejecutan (3.10.1 para
   |Fess| 15.11).

1. Instale la nueva versión de OpenSearch

   En la versión ZIP, el directorio principal de OpenSearch debe quedar en la misma ruta absoluta que el
   antiguo; consulte :ref:`Versión ZIP: mantenga el directorio principal de OpenSearch en su ruta anterior <upgrade-opensearch-zip-path>` más abajo antes de mover ningún dato. Los
   paquetes RPM/DEB mantienen el directorio de diccionarios en ``/etc/opensearch/dictionary``, que es la
   misma ruta antes y después de la actualización, por lo que no se necesita nada especial. La
   actualización del paquete RPM/DEB de OpenSearch no necesita ``OPENSEARCH_INITIAL_ADMIN_PASSWORD``; la
   variable solo se necesita para una instalación nueva del paquete.

2. Reinstale los plugins. Elimine primero los cuatro plugins de la versión antigua si el directorio de
   OpenSearch ya los contiene (``bin/fess-setup install opensearch`` también instala los cuatro
   plugins)::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-fess
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-extension
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove minhash
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove configsync

   A continuación, instale los plugins de la nueva versión::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   .. note::

      La versión de estos plugins debe coincidir con la versión de OpenSearch que se utiliza.
      |Fess| 15.11 es compatible con OpenSearch 3.10.1. Si las versiones no coinciden,
      la instalación de los plugins fallará.

      Los cuatro plugins de |Fess| se publican en maven.codelibs.org, por lo que se instalan
      mediante su URL. La forma ``groupId:artifactId:version`` de ``opensearch-plugin install`` solo
      busca en Maven Central.

   .. warning::

      Si el directorio de un plugin ya existe, ``opensearch-plugin install`` falla con ``plugin directory [...] already exists`` y deja el plugin antiguo en su sitio. Entonces OpenSearch 3.10.1 se niega a arrancar con ``Plugin [...] was built for OpenSearch version 3.9.0 but version 3.10.1 is running``. ``bin/fess-setup install opensearch-plugins`` conserva un plugin que ya está instalado en la versión solicitada; para un plugin de otra versión, muestra el nombre del plugin, la versión instalada y la solicitada y el comando ``opensearch-plugin remove`` que hay que ejecutar, y termina con el código ``1``. Elimine los plugins antiguos como se muestra arriba antes de instalar los nuevos.

      ``opensearch-plugin install`` pide confirmación (``Continue with installation?``) para un plugin
      que solicita permisos adicionales. Donde nadie puede responder, ese plugin no se instala: con la
      entrada desde ``/dev/null`` (o ``sudo`` sin terminal), el comando termina con el código ``1`` al
      cabo de unos segundos con ``IllegalStateException: unable to read from standard input``, y con
      una entrada que sigue abierta pero nunca responde, espera y no termina. Responda ``y`` o pase
      ``--batch`` (``-b``) para omitir la pregunta.

3. Mueva el directorio de diccionarios dentro del directorio de configuración de OpenSearch

   OpenSearch 3.8.0 y versiones posteriores rechazan la creación de índices cuando los archivos de diccionario están fuera del directorio de configuración de OpenSearch.
   Si, siguiendo las instrucciones anteriores, ``configsync.config_path`` apunta fuera del directorio de configuración, como ``/var/lib/opensearch/data/config/`` (``/path/to/opensearch/data/config/`` en la versión ZIP),
   |Fess| no puede crear sus índices y no se inicia.
   En la versión RPM/DEB, copie los archivos de diccionario a ``/etc/opensearch/dictionary/`` de la siguiente manera::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   A continuación, cambie tanto ``configsync.config_path`` en ``/etc/opensearch/opensearch.yml`` como ``FESS_DICTIONARY_PATH`` de |Fess| (``/etc/sysconfig/fess`` en la versión RPM, ``/etc/default/fess`` en la versión DEB) a ``/etc/opensearch/dictionary/``.
   En la versión ZIP, utilice ``config/dictionary/`` de OpenSearch. Para más detalles, consulte :doc:`install-linux`.

   Los índices que ya existen conservan las rutas antiguas. Cámbielas antes del Paso 2: consulte :ref:`las rutas de diccionario de los índices existentes <upgrade-dictionary-paths>`.

4. Inicie OpenSearch::

       $ sudo systemctl start opensearch.service

.. _upgrade-opensearch-zip-path:

**Versión ZIP: mantenga el directorio principal de OpenSearch en su ruta anterior**

.. warning::

   Los ajustes del analizador de un índice existente (los ajustes ``*_path``) contienen la ruta absoluta
   de los archivos de diccionario, por ejemplo ``/path/to/fess-15.9.0/opensearch/opensearch-3.9.0/config/dictionary/ja/mapping.txt``.
   OpenSearch abre un índice así solo cuando esa ruta está dentro de su propio directorio de configuración.
   Si instala OpenSearch 3.10.1 en otro directorio, como hace ``bin/fess-setup install opensearch``
   (crea ``opensearch-3.10.1`` junto a ``opensearch-3.9.0``), y luego mueve a mano ``data/`` y los
   archivos de diccionario allí, el índice de documentos y ``fess_suggest_analyzer``, que también
   conserva los ajustes ``*_path`` absolutos de 15.9.0, quedan sin asignar (``Resource path must
   be inside config directory`` en la explicación de la asignación) y el clúster está en rojo. Lo mismo
   ocurre cuando copia ``data/`` en un directorio principal que ya se ha iniciado una vez, y cuando una
   instantánea tomada en 15.9.0 se restaura en una nueva instalación de 15.11 cuyo directorio principal
   de OpenSearch está en otra ruta: el índice de documentos restaurado queda en rojo con
   ``Resource path must be inside config directory``. Restaure una instantánea así en un motor situado en
   la ruta antigua. El
   procedimiento siguiente coloca el nuevo motor en la ruta con la que se crearon los índices:

   1. Con OpenSearch detenido (Paso 2), instale OpenSearch 3.10.1 y sus plugins en otro directorio (por
      ejemplo, con ``bin/fess-setup install opensearch`` en ``fess-15.11.0``) y no lo inicie. Copie en él
      ``data/`` y ``config/dictionary/`` del directorio principal antiguo::

          $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
          $ NEW=/path/to/fess-15.11.0/opensearch/opensearch-3.10.1
          $ mkdir -p $NEW/data $NEW/config/dictionary
          $ cp -a $OLD/data/. $NEW/data/
          $ cp -a $OLD/config/dictionary/. $NEW/config/dictionary/

   2. Aparte el directorio principal antiguo, fuera del directorio ``opensearch/`` (consérvelo hasta que
      termine la actualización; dos directorios de OpenSearch bajo ``opensearch/`` dejan
      ``FESS_DICTIONARY_PATH`` sin definir en ``bin/fess.in.sh``), y ponga el nuevo directorio principal
      en la ruta antigua. El nombre del directorio conserva el número de versión antiguo::

          $ mv $OLD /path/to/opensearch-3.9.0-orig
          $ mv $NEW $OLD

   3. En ``config/opensearch.yml`` del directorio principal movido, vuelva a poner ``configsync.config_path``
      en la ruta absoluta antigua (la ruta completa de ``$OLD/config/dictionary``, no la variable).
      Para |Fess|, defina ``FESS_DICTIONARY_PATH=dictionary/`` (con la barra final), relativo al
      directorio de configuración de OpenSearch, en lugar de la ruta absoluta antigua. Con el valor
      absoluto antiguo, cada índice que crea la "Reindexación" del Paso 7 vuelve a guardar ajustes
      ``*_path`` absolutos; con ``dictionary/``, los nuevos índices guardan rutas relativas y están en
      verde y se pueden buscar junto a los índices antiguos. Una instalación nueva con
      ``bin/fess-setup install opensearch`` de 15.11 también define ``dictionary/``. Defínalo de forma explícita (variable
      de entorno o ``bin/fess.in.sh``), porque ``bin/fess.in.sh`` lo define por sí mismo solo para un
      OpenSearch situado bajo ``opensearch/`` en el directorio de |Fess|: con el ``bin/fess.in.sh`` de
      15.9.0 copiado en el Paso 3 (Versión ZIP, paso 2) y sin definir nada, ``FESS_DICTIONARY_PATH`` no
      está definido en esta disposición, y la "Reindexación" del Paso 7 registra ``Failed to create index``
      y no crea nada.

      En Windows, quite ``REM`` de la línea ``-Dfess.dictionary.path`` de ``bin\fess.in.bat`` del nuevo |Fess| y establezca su valor en ``dictionary/``. Se aplica tanto a ``fess.bat`` como a un servicio de Windows registrado después.

      La "Reindexación" del Paso 7 no vuelve a crear ``fess_suggest_analyzer``, por lo que conserva los
      ajustes ``*_path`` absolutos de 15.9.0. Para crearlo de nuevo con rutas relativas, detenga |Fess|,
      elimine ``fess_suggest_analyzer`` e inicie |Fess| con ``FESS_DICTIONARY_PATH=dictionary/``: |Fess|
      lo crea de nuevo al iniciarse con rutas relativas, y las sugerencias funcionan tras la siguiente
      ejecución del trabajo "Suggest Indexer".

   4. Inicie OpenSearch desde ``$OLD``, pídale que reintente la asignación de los shards que fallaron
      (necesario cuando el clúster está en rojo porque OpenSearch se inició antes en otra ruta) y
      compruebe el estado de salud::

          $ curl -X POST "http://localhost:9200/_cluster/reroute?retry_failed=true"
          $ curl "http://localhost:9200/_cluster/health"

Paso 5: Inicio de la Nueva Versión
====================================

Con la versión ZIP, si OpenSearch no está en ejecución, inícielo primero en su directorio con ``bin/opensearch -d`` (``bin\opensearch.bat`` en Windows).

Versión ZIP::

    $ cd /path/to/fess-15.11.0
    $ ./bin/fess -d -p /path/to/fess-15.11.0/fess.pid

.. note::

   Si especifica ``-p``, se crea un archivo PID que permite detener el servicio la próxima vez
   con ``kill $(cat /path/to/fess-15.11.0/fess.pid)``.

Versión ZIP (Windows)::

    C:\> cd C:\fess-15.11.0
    C:\fess-15.11.0> bin\fess.bat

Para ejecutar |Fess| como servicio de Windows, defina las variables de entorno como ``FESS_START_TYPE`` y ejecute en su lugar ``bin\service.bat install`` y ``bin\service.bat start`` en el directorio nuevo.

Versión RPM/DEB::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Versión Docker::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

Paso 6: Verificación de Funcionamiento
========================================

1. **Verificación de registros**

   Verifique que no haya errores.

   Versión ZIP::

       $ tail -f /path/to/fess/logs/fess.log

   Versión RPM/DEB::

       $ sudo tail -f /var/log/fess/fess.log

   Versión Docker::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

   .. note::

      En el mismo directorio de registros también se generan ``fess-crawler.log`` (procesamiento
      de rastreo), ``audit.log`` (autenticación y operaciones de administración) y
      ``searchlog.log`` (solicitudes de búsqueda).

2. **Acceso a la interfaz Web**

   Acceda a http://localhost:8080/ desde el navegador.

3. **Inicio de sesión en la pantalla de administración**

   Acceda a http://localhost:8080/admin e inicie sesión con la cuenta de administrador.

4. **Verificación de la versión**

   En la pantalla de administración, haga clic en "Información del sistema" → "Información de configuración"
   y verifique que ``fess.version`` que se muestra en "Propiedades del sistema" corresponda a la nueva versión.

5. **Verificación de funcionamiento de búsqueda**

   Ejecute una búsqueda en la pantalla de búsqueda y verifique que se devuelvan resultados normalmente.

Paso 7: Recreación del Índice (Recomendado)
=============================================

Para actualizaciones de versión principal, se recomienda recrear el índice.

.. note::

   Los pasos siguientes vuelven a ejecutar el rastreo; no actualizan el mapeo del índice
   (definiciones de campos). Si necesita una reindexación que actualice el mapeo — por ejemplo,
   para habilitar recién la búsqueda por vector de chunks (búsqueda semántica) —, ejecute por
   separado la "Reindexación" en "Información del sistema" → "Mantenimiento" en la interfaz de
   administración. Consulte :ref:`semantic-search-migration` (:doc:`../config/search-semantic`)
   para más detalles.

   Si sigue usando un índice de documentos creado con 15.8 o anterior, consulte también
   :ref:`upgrade-reindex-new-fields`.

.. warning::

   OpenSearch 3.9.0 y posteriores, incluido el 3.10.1 que usa 15.11, rechazan entradas de diccionario
   que 15.8 aceptaba, como la misma entrada de ``mapping`` guardada dos veces o un token de ``kuromoji``
   que contiene un espacio. Con una entrada así, la "Reindexación" no crea el nuevo índice de
   documentos: ``fess.log`` solo dice ``Failed to create index`` y el índice antiguo sigue atendiendo
   las búsquedas. Descargue el diccionario en "Sistema" → "Diccionario", elimine las líneas duplicadas
   o no válidas, cárguelo de nuevo y ejecute otra vez la "Reindexación". Consulte :ref:`upgrade-159-api-requests` para ver las
   entradas que 15.11 ya no guarda.

1. Verifique las programaciones de rastreo existentes
2. Ejecute "Default Crawler" desde "Sistema" → "Programador"
3. Espere hasta que se complete el rastreo
4. Verifique los resultados de búsqueda

.. warning::

   Dado que la reindexación reconstruye el índice con el nuevo mapeo, fallará en un OpenSearch
   sin el plugin k-NN. Consulte las notas del Paso 4.

Actualización de 15.10 a 15.11
==============================

Los cambios de esta sección afectan a todas las actualizaciones a 15.11. Si actualiza desde 15.9 o una versión anterior, lea también las secciones siguientes.

.. _upgrade-1511-plugins:

Actualice los plugins junto con |Fess|
--------------------------------------

Las distribuciones ZIP, RPM y DEB de |Fess| no contienen ningún JAR de plugin, por lo que actualizarlas no sustituye los JAR de ``app/WEB-INF/plugin``. Con el JAR 15.10 de ``fess-webapp-v1-api`` (``/api/v1``), ``fess-webapp-classic-api`` (``/json``) o ``fess-webapp-mcp`` (la herramienta ``search`` de ``/mcp``), |Fess| 15.11 arranca, pero sus búsquedas fallan con ``AbstractMethodError``. ``/api/v1`` y ``/json`` responden ``500``, y el error se escribe en ``logs/server_0.log``. Con el JAR 15.10 de ``fess-ds-git``, el trabajo de rastreo termina correctamente, pero los archivos añadidos o modificados no se indexan (``NoSuchMethodError``), los archivos renombrados se eliminan del índice y el ID de commit guardado avanza igualmente, así que sustituya este plugin antes del siguiente rastreo. El primer rastreo con el JAR 15.11 vuelve a indexar todos los archivos, incluidos los que faltaban. Con el JAR 15.10 de ``fess-storage-gcs``, los rastreos ``gcs://`` que definen un ``endpoint`` no indexan nada y registran ``NoSuchMethodError`` como URL de fallo, aunque el trabajo termina correctamente.

Ejecute ``bin/fess-setup upgrade plugins`` después de la actualización (con Docker, cambie las versiones indicadas en ``FESS_PLUGINS``; consulte :ref:`upgrade-plugin-versions`). Vuelva a compilar los plugins propios que extiendan ``SearchRequestParams``. ``bin/fess-setup check`` informa de cada JAR compilado para otra versión.

.. _upgrade-1511-rank-fusion-mode:

Configure ``rank.fusion.mode`` para seguir buscando con vectores
----------------------------------------------------------------

La 15.11 elimina ``content_chunker.search.enabled`` (propiedad del sistema) y ``rank.fusion.engine.enabled``
(``fess_config.properties``); ambos se ignoran. Los sustituye un único ajuste de ``fess_config.properties``,
``rank.fusion.mode``. Su valor predeterminado es ``keyword``, por lo que **una instalación que tenía habilitada
la búsqueda semántica busca solo por palabras clave hasta que se configure el modo**. Se necesita un
reinicio. Con Docker, añada ``-Dfess.config.rank.fusion.mode=hybrid`` a ``FESS_JAVA_OPTS``.

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - 15.10 ``content_chunker.search.enabled``
     - 15.10 ``rank.fusion.engine.enabled``
     - 15.11 ``rank.fusion.mode``
   * - ``false`` (predeterminado)
     - cualquiera
     - ``keyword`` (predeterminado)
   * - ``true``
     - ``false`` (predeterminado)
     - ``hybrid`` (recomendado), o ``legacy`` para mantener el mismo orden
   * - ``true``
     - ``true``
     - ``hybrid``

Al iniciar, |Fess| escribe una advertencia por un ajuste eliminado que siga en ``true`` y por
``rank.fusion.mode=legacy``, que está obsoleto. Consulte :ref:`rank-fusion-mode` para los valores.

.. _upgrade-1511-bundled-theme-name:

El tema de búsqueda incluido ahora se llama ``standard``
--------------------------------------------------------

El tema de búsqueda incluido, ``bootstrap`` hasta 15.10, ahora se llama ``standard``. Está en ``app/themes/standard/``, y ``GET /api/v2/ui/config`` devuelve ``standard`` como ``theme.name``, y ``Fess Standard`` como ``theme.display_name`` y ``site_name``. ``theme.default=bootstrap``, una clave de host virtual ``bootstrap`` y las URL de ``/themes/bootstrap/`` siguen funcionando: seleccionan el tema ``standard``. El nombre ``bootstrap`` está reservado, por lo que un tema con ese nombre no se puede subir ni instalar. Un directorio ``themes/bootstrap/`` que quede en la instalación no se carga mientras haya un tema ``standard``, y puede eliminarlo (``fess.log`` advierte de él si todavía tiene su ``theme.yml``). Compruebe lo siguiente antes de la actualización.

- Si ha modificado directamente archivos del tema incluido, o ha montado en un contenedor un directorio o un archivo propio sobre ``themes/bootstrap/``, el cambio ya no se usa. Copie el tema con un nombre propio, o aplique el cambio en ``themes/standard/``. Una actualización RPM o DEB elimina los archivos que venían con el paquete, modificados o no, así que cópielos antes de actualizar.
- Si tiene un tema propio llamado ``standard``, haga una copia de seguridad y cámbiele antes el nombre: el tema incluido ocupa ese directorio, y una actualización RPM o DEB sobrescribe los archivos del mismo nombre.
- Si usa ``standard`` como clave de host virtual, ese host muestra el tema incluido aunque ``theme.default`` indique otro tema. La clave también determina qué busca y muestra el host, así que, si le cambia el nombre, modifíquela en las configuraciones de rastreo, los tipos de etiqueta, las etiquetas de usuario, las coincidencias de clave, los contenidos relacionados y las consultas relacionadas que la usen, y vuelva a rastrear.
- Si ``app/themes`` es un volumen que conserva los archivos de la versión anterior, no tiene ningún tema ``standard`` y se sigue usando el tema ``bootstrap`` de 15.10. Copie en el volumen ``themes/standard/`` de la distribución de 15.11.
- Mientras haya nodos 15.10 y 15.11 funcionando detrás de un mismo balanceador de carga, una página de un nodo 15.11 queda en blanco cuando sus archivos se piden a un nodo 15.10, que no tiene ``/themes/standard/``. Mantenga cada cliente en un mismo nodo (sesiones persistentes), o actualice todos los nodos a la vez.

.. _upgrade-1511-themes:

Vuelva a instalar los temas
---------------------------

Actualizar |Fess| no actualiza un tema que haya instalado, por ejemplo uno de `fess-themes <https://github.com/codelibs/fess-themes>`__; con la distribución solo viene el tema incluido ``standard``. Instale la compilación para 15.11 de cada uno de esos temas (``bin/fess-setup install theme <name>``, o "Sistema" → "Tema" → "Instalar" con la versión más reciente de la lista). Un tema de 15.10 que se deje instalado se comporta como sigue.

- Con la contracción de resultados activada, falta el enlace al resto de un grupo. Mientras ``query.collapse.inner.hits.name`` siga siendo ``similar_docs``, el enlace se muestra, pero no limita la búsqueda (:ref:`upgrade-1511-result-collapsing`).
- No trata una sesión que debe cambiar su contraseña: después de cerrar el paso de la nueva contraseña o de recargar la página, las búsquedas fallan aunque la página siga pareciendo tener la sesión iniciada (:ref:`upgrade-1511-password-change`).
- Con el desafío para bots activado, la primera búsqueda desde la página de inicio termina en un error (:doc:`../config/bot-challenge`).

.. _upgrade-1511-theme-yml:

``theme.yml`` admite un solo valor por campo
--------------------------------------------

Un tema cuyo ``theme.yml`` da una lista o un mapeo a un campo como ``author``, o reutiliza una lista o un mapeo mediante un alias de YAML, ya no se carga. ``fess.log`` muestra ``Skipping malformed theme``, y se usa el tema ``standard`` si el tema omitido era el tema predeterminado. Un archivo ZIP con un ``theme.yml`` así no se instala en la pantalla "Tema". Cambie el campo a un único valor. Solo ``supportedLocales`` es una lista.

.. _upgrade-1511-plugin-catalog:

Un catálogo de plugins no puede apuntar a archivos locales
----------------------------------------------------------

En un catálogo de plugins YAML (una entrada de ``plugin.repositories`` que termina en ``.yaml``), la ``url`` de cada artefacto debe empezar por ``http://`` o ``https://``. Hasta 15.10, cualquier otro valor se leía como la ruta de un archivo del servidor de |Fess|. 15.11 rechaza una URL así, pero la pantalla de plugins y ``POST /api/admin/plugin`` siguen indicando que ha ido bien; la única señal es una advertencia ``Failed to install`` en ``fess.log``. ``bin/fess-setup`` no usa estos catálogos, y ``--repository`` con una URL ``file:`` funciona como antes.

Publique los archivos JAR por HTTP o HTTPS, o suba un archivo JAR en «Archivo Jar» de la pestaña «Local» de la página de instalación de plugins, que funciona como antes (elimine la versión anterior del plugin en la lista de plugins instalados).

.. _upgrade-1511-crawl-protocols:

Un rastreo solo sigue los protocolos de su tipo de configuración
----------------------------------------------------------------

Hasta 15.10, ``crawler.web.protocols`` (de forma predeterminada, ``http,https``) y ``crawler.file.protocols`` (de forma predeterminada, ``file,smb,smb1,ftp``) solo se aplicaban a las URL y rutas de inicio, por lo que un rastreo web también podía seguir un enlace o una redirección a ``file:``, ``smb:``, ``smb1:`` o ``ftp:``. En 15.11, un rastreo web solo sigue los protocolos de ``crawler.web.protocols``, y un rastreo de archivos solo los de ``crawler.file.protocols``; en ambos casos se incluyen los protocolos que añaden los plugins. Los enlaces con otros protocolos se omiten, y esto solo se registra en el nivel DEBUG. Los rastreos de almacenes de datos no se ven afectados. Compruebe lo siguiente.

- Si indexaba archivos a través de enlaces de un sitio web, cree una configuración de rastreo de archivos para ellos.
- Si añade un protocolo a ``crawler.web.protocols``, las configuraciones de rastreo web también podrán usarlo en sus URL de inicio.
- Si ha quitado ``file`` de ``crawler.file.protocols``, ahora se omiten las rutas locales, que se rastrean como URL ``file:``.

.. _upgrade-1511-playwright-auth:

El rastreador Playwright envía la autenticación web solo a los servidores configurados
--------------------------------------------------------------------------------------

Hasta la 15.10, el rastreador Playwright entregaba el nombre de usuario y la contraseña de la primera autenticación web
BASIC, DIGEST o NTLM a cualquier servidor que los pidiera. Con el plugin ``fess-crawler-playwright`` 15.11, cada
autenticación web se entrega solo al servidor que indican su nombre de host y su puerto, y se aplican todas. Si un
rastreo también tiene que iniciar sesión en otro host o puerto, añada una autenticación web para él. Consulte
:doc:`../admin/webauth-guide`.

.. _upgrade-1511-ftps:

FTPS comprueba el certificado del servidor y transfiere los datos por TLS
-------------------------------------------------------------------------

Afecta a los rastreos de archivos con rutas ``ftp://`` que establecen ``client.isImplicit``; el FTP sin cifrar no cambia.
Hasta la 15.10, de forma predeterminada solo se comprobaba el periodo de validez del certificado, y los listados y
archivos se transferían sin cifrar. La 15.11 verifica la cadena de certificados con el almacén de
confianza de la JVM, exige que el certificado nombre el host de la ruta y protege la conexión de datos (``PROT P``). Un
servidor que no supere estas comprobaciones, como uno con un certificado autofirmado, o que exija reanudar la sesión TLS
en las conexiones de datos, ya no puede rastrearse sin cambiar la configuración. Consulte «Parámetro de configuración» en
:doc:`../admin/fileconfig-guide`.

.. _upgrade-1511-playwright-headers:

El rastreador Playwright envía los encabezados de solicitud solo al sitio rastreado
-----------------------------------------------------------------------------------

Con Chromium (predeterminado) y el plugin ``fess-crawler-playwright`` 15.11, los encabezados de solicitud de un rastreo web
(:doc:`../admin/reqheader-guide`) se añaden solo a las solicitudes cuyo esquema, host y puerto son los de la URL que se
está rastreando y, para una URL ``http`` en el puerto 80, también a ``https`` en el puerto 443 de ese host. Hasta la 15.10,
el navegador los enviaba con todas las solicitudes, incluidas las de imágenes, scripts y marcos de otros servidores.

- Una redirección a otro host, subdominios incluidos, ya no los recibe. Si ``example.com`` redirige a
  ``www.example.com``, rastree la URL ``www``.
- El robots.txt de un destino de redirección fuera del sitio rastreado se obtiene sin ellos, y una respuesta 401 o
  403 allí permite todas las URL de ese origen durante el resto del rastreo.
- Las ventanas que abre la página y las conexiones WebSocket no los reciben, y los service workers se omiten mientras
  haya encabezados configurados.

Cada URL que obtiene el propio rastreador los sigue recibiendo, sea cual sea su host. Firefox y WebKit siguen enviándolos
con todas las solicitudes y ahora registran una advertencia.

.. _upgrade-1511-crawl-limits:

Los archivos grandes y las sospechas de zip bomb se indexan
-----------------------------------------------------------

15.10 registraba como URL de fallo, sin indexarlos, un archivo o una página que superaba la longitud máxima de contenido y un documento que el extractor Tika consideraba una zip bomb. 15.11 los indexa con sus permisos: un archivo o una página que supera la longitud, sin su contenido, de modo que se puede encontrar por su nombre, y una sospecha de zip bomb con los primeros 1.000.000 de caracteres de su texto, o sin contenido cuando estos no contienen texto. Escribe una advertencia en el registro del rastreador (``The content is over the maximum length`` en el primer caso; ``The extracted text is truncated because of a suspected zip bomb`` en el segundo, o ``Could not extract a text`` cuando no se conserva texto). Un sitemap que supera el límite sigue siendo un fallo. El cambio del límite de tamaño no afecta a los rastreos de almacenes de datos. La comprobación de zip bomb más estricta que se describe abajo también se les aplica, y un rastreo de almacén de datos conserva el comienzo del texto de la misma manera. Con ``crawler.ignore.zip.bomb.exception=false`` o ``crawler.ignore.content.exception=false``, trata una sospecha de zip bomb como su plugin trata un fallo de extracción.

- Para volver a registrarlos como URL de fallo en los rastreos web y de archivos, defina ``crawler.ignore.max.content.length.exception=false`` o ``crawler.ignore.zip.bomb.exception=false`` en ``fess_config.properties``.
- La comprobación de zip bomb es más estricta. 15.10 consideraba zip bomb un texto de más de 10.000.000 de caracteres solo cuando además era más de 100 veces el tamaño del archivo; 15.11 lo hace cuando es más de 2 veces, así que un archivo comprimido o un documento de Office normal y grande puede indexarse solo con el comienzo de su texto. Defina ``crawler.document.tika.max.compression.ratio=100`` para tomar todo su texto como hacía 15.10 (esto requiere más heap del rastreador).
- Ahora los límites se pueden definir en ``fess_config.properties`` (consulte :doc:`../config/crawler-basic`). Si conserva una copia propia de ``crawler/contentlength.xml``, ``crawler_opensearch+dataService.xml`` o ``crawler/extractor+tikaExtractor.xml`` en ``app/WEB-INF/classes``, tome el archivo de 15.11 y defina sus valores con estas claves: una copia hecha para 15.10 no las lee.
- Una URL que haya alcanzado el "Umbral de recuento de fallos" de la pantalla "General" se sigue omitiendo. Elimine las URL de fallo de esos archivos para volver a rastrearlos.
- Un documento indexado no se vuelve a leer hasta que el archivo cambie. Después de cambiar un límite, ejecute un rastreo una vez con "Comprobar fecha de última modificación" de la pantalla "General" desactivado.

.. _upgrade-1511-password-change:

Un inicio de sesión con la contraseña inicial solo permite cambiarla
--------------------------------------------------------------------

Hasta 15.10, al iniciar sesión con una contraseña incluida en ``password.invalid.admin.passwords`` (de forma predeterminada, ``admin`` para el usuario ``admin``) se pedía una contraseña nueva, pero la sesión ya estaba iniciada y se podían usar la pantalla de administración y ``/api/v2`` sin cambiarla. En 15.11, una sesión que un usuario local abre con una contraseña así, en la página de inicio de sesión o mediante ``POST /api/v2/auth/login``, solo puede cambiar la contraseña hasta que se cambie. La pantalla de administración y las demás páginas se redirigen a la pantalla de cambio de contraseña, y ``/api/v2`` responde ``403 password_change_required`` (consulte en :ref:`api-password-change-required` los endpoints que siguen disponibles). Las API web que proporcionan los plugins (como ``/api/v1``, ``/json``, ``/suggest`` y ``/mcp``) también responden a una sesión así con ``403 password_change_required``. Las solicitudes sin sesión, como las llamadas a la API de administración y otras que solo usan un token de acceso, no se ven afectadas. Los usuarios de LDAP y SSO no se ven afectados. Un ``password.invalid.admin.passwords`` vacío desactiva la comprobación.

Si un script usa una sesión iniciada con la contraseña inicial, cambie antes la contraseña. En una instalación nueva, también puede ejecutar ``bin/fess-setup init`` o definir ``index.user.initial_password`` (también con la variable de entorno ``FESS_CONFIG_INDEX_USER_INITIAL_PASSWORD``) antes del primer inicio, que es cuando se crea el usuario ``admin``.

Mientras el usuario ``admin`` conserve una contraseña de la lista, |Fess| escribe una advertencia en ``fess.log`` al arrancar. Inicie sesión como ``admin`` y establezca una contraseña nueva, o cámbiela en la página de usuarios con otra cuenta de administrador.

Una sesión abierta antes de la actualización no se restringe, aunque se abriera con una contraseña así. Mientras convivan nodos 15.10 y 15.11, un nodo 15.10 no aplica la restricción, y una sesión que un nodo 15.10 haya guardado deja de estar restringida. Cambie la contraseña de esas cuentas después de la actualización.

.. _upgrade-1511-classic-login:

El plugin classic API respeta login.required
--------------------------------------------

Mientras ``login.required`` esté activado, ``/json`` y ``/suggest`` del plugin classic API (``fess-webapp-classic-api``) responden ``401`` a quien no haya iniciado sesión, igual que ``/api/v1`` y ``/api/v2``; el ping se sigue atendiendo. Con un token de acceso válido siguen funcionando la búsqueda, el scroll, las etiquetas, las palabras populares y las sugerencias, mientras que los favoritos requieren un usuario con sesión iniciada. Actualice el plugin a su versión 15.11 para obtener este comportamiento.

.. _upgrade-1511-result-collapsing:

Contracción de resultados: host y nombres nuevos
---------------------------------------------------------

«Contraer resultados duplicados» de la pantalla General (``result.collapsed``) ya no es un interruptor de activado/desactivado, sino uno de los valores ``none``, ``minhash`` (contenido similar, el antiguo «activado») y ``host``. Un ``true`` u ``on`` guardado se lee como ``minhash`` y ``false`` como ``none``, así que no hay que cambiar nada. ``host`` no necesita ningún plugin, por lo que también se puede elegir cuando ``search_engine.type`` es ``vanilla`` o ``aws`` (``minhash`` no se puede usar en ese caso). Con ``host``, ``record_count``, el número de páginas y el número de resultados del registro de búsqueda cuentan hosts, no documentos. La API de administración (``result_collapsed`` de ``/api/admin/general``) devuelve el nombre del tipo en lugar de ``true`` / ``false`` (como entrada se aceptan ambas formas).

Si tiene un cliente o un tema propio, cambie los siguientes nombres. Los nombres antiguos ya no se leen. El tema incluido usa los nombres nuevos.

.. list-table::
   :header-rows: 1

   * - Hasta 15.10
     - 15.11
   * - ``similar_docs_count`` en la respuesta
     - ``collapsed_docs_count``
   * - ``similar_docs_hash`` en la respuesta
     - ``collapsed_docs_group``
   * - Parámetro de búsqueda ``sdh``
     - ``collapse_group``

El valor predeterminado de ``query.collapse.inner.hits.name``, el prefijo de estas claves de la respuesta, pasó de ``similar_docs`` a ``collapsed_docs``. Un valor definido en ``fess_config.properties`` se conserva, y las claves mantienen ese prefijo. El tema incluido solo lee ``collapsed_docs_*``, así que si todavía figura ``query.collapse.inner.hits.name=similar_docs``, cámbielo a ``collapsed_docs``.

Cuando cambia el ajuste en 15.11, se guarda como un nombre de tipo, por ejemplo ``minhash``. 15.10 lee estos nombres como desactivado, por lo que la contracción queda desactivada si vuelve a 15.10.

.. _upgrade-1511-long-address:

Una dirección de búsqueda demasiado larga recibe un 414
-------------------------------------------------------

Con el Tomcat incluido en 15.11, una línea de solicitud más larga que ``tomcat.maxHttpHeaderSize`` (8 KB de forma predeterminada) recibe ``414 URI Too Long``; 15.10 respondía ``400 Bad Request``. Actualice la supervisión o el cliente que espere ``400``. Un encabezado de solicitud demasiado largo sigue recibiendo ``400``.

.. _upgrade-1511-carried-over-config:

Configuración heredada de 15.10
-------------------------------

A un ``fess_config.properties`` heredado de 15.10 (copiado en el procedimiento ZIP, o un ``/etc/fess/fess_config.properties`` modificado que una actualización RPM o DEB conserva) le faltan las siguientes claves que añade 15.11.

- ``api.summary.rate.limit.per.user.per.minute``, ``api.summary.stream.keepalive.interval.ms``
- ``api.suggest.max.languages``, ``api.suggest.max.terms``
- ``crawler.data.max.bytes``, ``crawler.document.max.content.length``, ``crawler.document.max.content.length.mimetypes``, ``crawler.document.tika.max.compression.ratio``, ``crawler.document.tika.max.text.bytes``, ``crawler.document.tika.max.uncompression.size``, ``crawler.ignore.max.content.length.exception``, ``crawler.ignore.zip.bomb.exception`` (consulte :ref:`upgrade-1511-crawl-limits`)
- ``bot.challenge.enabled``, ``bot.challenge.exempt.ips``, ``bot.challenge.exempt.user.agents``, ``bot.challenge.paths``, ``bot.challenge.pow.difficulty.bits``, ``bot.challenge.secret``, ``bot.challenge.ttl.seconds`` (consulte :doc:`../config/bot-challenge`)
- ``rag.summary.cache.max.entries``, ``rag.summary.cache.ttl.seconds``, ``rag.summary.circuit.breaker.seconds``, ``rag.summary.context.max.chars``, ``rag.summary.context.max.documents``, ``rag.summary.enabled``, ``rag.summary.log.enabled``, ``rag.summary.max.tokens``, ``rag.summary.rate.limit.notice.enabled`` (consulte :ref:`rag-summary`)
- ``theme.api.login.rate.limit.idle.window.seconds``, ``theme.api.login.rate.limit.sweep.interval.seconds``
- ``rank.fusion.mode`` (consulte :ref:`upgrade-1511-rank-fusion-mode`)
- ``rate.limit.ipv6.prefix.length``
- ``search_engine.http.connection_timeout``, ``search_engine.http.socket_timeout``
- ``thumbnail.html.image.max.pixels`` (consulte :doc:`../config/crawler-thumbnail`)

15.11 usa el valor que incluye para cada una y escribe una advertencia la primera vez que lee la clave, una vez por clave. La advertencia va al registro del proceso que lee la clave: ``fess.log`` para la aplicación web y, por ejemplo, ``fess-crawler.log`` para un rastreo. No se rompe nada; para que dejen de aparecer las advertencias, añada las claves del archivo de 15.11.

También cambió el valor incluido de ``query.collapse.inner.hits.name``. Un archivo heredado conserva ``similar_docs``; cámbielo a ``collapsed_docs`` (consulte :ref:`upgrade-1511-result-collapsing`).

También cambió el valor incluido de ``index.export.exclude.fields``. Con un archivo heredado, el trabajo Index Exporter escribe los vectores de los fragmentos en sus archivos; añada ``content_chunk_vector`` al valor.

También cambió el valor incluido de ``app.encrypt.property.pattern``: ahora empieza por ``(?i)``, de modo que coincide con los nombres de parámetro sin distinguir mayúsculas de minúsculas. Un archivo heredado conserva el valor antiguo y, entonces, parámetros como ``client.proxyPassword`` y ``client.secretKey`` se siguen guardando sin cifrar. Defina ``app.encrypt.property.pattern=(?i).*password|.*passphrase|.*key|.*token|.*secret``, reinicie |Fess| y vuelva a guardar cada configuración de rastreo o de autenticación que tenga un parámetro así para cifrar los valores que guardó 15.10.

.. _upgrade-1511-ai-summary:

Resumen con IA (experimental)
-----------------------------

El resumen con IA es una función experimental nueva de 15.11 y está desactivado de forma predeterminada. ``POST /api/v2/search/summary`` devuelve un resumen breve de los primeros resultados de una búsqueda. Solo puede mostrar el resumen un tema que lo admita: el tema ``standard`` incluido no lo admite, y el tema ``helpdesk`` del repositorio `fess-themes <https://github.com/codelibs/fess-themes>`__ (15.11.6 o posterior) sí. Requiere ``rag.summary.enabled=true`` y un plugin de LLM (``rag.llm.name``), pero no ``rag.chat.enabled``. Mientras está desactivado, el endpoint responde ``400`` ``invalid_request`` y ``features.ai_summary_enabled`` de ``GET /api/v2/ui/config`` es ``false``. Mientras está activado, se escribe una advertencia en ``fess.log`` al arrancar. Consulte :ref:`rag-summary` y :doc:`../api/api-summary`.

El resumen con IA es una función independiente del modo de búsqueda IA (el chat): sus llamadas al LLM usan la configuración del tipo de prompt ``searchsummary`` del plugin de LLM (``rag.llm.<name>.searchsummary.*``), no el tipo de prompt ``summary`` del chat, así que utilice los plugins de LLM de 15.11, que le asignan sus valores predeterminados. ``rag.chat.permissions`` y ``rag.chat.labels`` no se le aplican. Su uso se registra salvo que se establezca ``rag.summary.log.enabled=false``, y se muestra en la pestaña "Resumen con IA" de la pantalla de registro de búsqueda.

Cuando se supera el límite de velocidad del resumen con IA, por el LLM o por ``api.summary.rate.limit.per.user.per.minute``, ``features.ai_summary_rate_limit_notice`` de ``GET /api/v2/ui/config`` pide al tema que indique que el resumen no está disponible en lugar de limitarse a ocultarlo. El tema ``helpdesk`` lo hace. Establezca ``rag.summary.rate.limit.notice.enabled=false`` para mantener el resumen oculto. Consulte :doc:`../api/api-uiconfig`.

.. _upgrade-1511-deny-labels:

``(deny)`` oculta tipos de etiqueta y etiquetas de usuario
----------------------------------------------------------

Hasta 15.10, la lista de tipos de etiqueta y las etiquetas de usuario ignoraban las entradas ``(deny)`` de sus permisos. En 15.11, un usuario, grupo o rol denegado ya no recibe el tipo de etiqueta, ni una etiqueta de usuario que pertenezca a otro usuario (el propietario sigue viéndola). Denegar el rol de uso compartido (``{role}guest`` de forma predeterminada) oculta una etiqueta de usuario a todos excepto a su propietario. Mientras no se resuelvan los grupos de un usuario del directorio, no se muestra un tipo de etiqueta ni una etiqueta de usuario que tenga alguna entrada ``(deny)``. Elimine la entrada ``(deny)`` de los permisos del tipo de etiqueta o de la etiqueta de usuario si debe seguir mostrándose.

.. _upgrade-1511-chat-errors:

Estado de los errores del LLM en la API de chat
-----------------------------------------------

``POST /api/v2/chat`` responde a un fallo del LLM con un estado propio. Hasta 15.10, todos esos fallos eran ``500`` ``internal_error``. 15.11 responde ``503`` ``service_unavailable`` cuando el LLM limita la tasa de solicitudes, no se puede alcanzar, es demasiado lento, rechaza las credenciales, no tiene el modelo o no está disponible, y ``error.details.error_code`` contiene el código de error del LLM. Un cliente que tratara ``500`` como el único fallo debe tratar también ``503``. Consulte :doc:`../api/api-chat`.

.. _upgrade-1511-too-long-search-parameters:

Un ``collapse_group`` o ``track_total_hits`` demasiado largo es una solicitud no válida
---------------------------------------------------------------------------------------

``GET /api/v2/search`` responde ``400`` ``invalid_request`` a un ``collapse_group`` más largo que ``api.param.max.length`` y a un ``track_total_hits`` de más de 100 caracteres. Consulte :doc:`../api/api-search`.

.. _upgrade-1511-badword-length:

Las palabras no deseadas están limitadas a 120 caracteres
---------------------------------------------------------

La pantalla de palabras no deseadas y la API de administración rechazan una palabra más larga, y una carga CSV la omite y escribe una advertencia.

Actualización de 15.9 a 15.11
=============================

Los cambios de esta sección afectan a las actualizaciones a la versión 15.11 desde la 15.9 o anterior. Si actualiza desde la versión 15.8 o anterior, lea también a continuación la sección "Actualización de 15.8 a 15.11".

.. _upgrade-1510-client-ip:

Dirección IP del cliente en los registros
-----------------------------------------

Hasta 15.9, el campo ``ip`` del registro de auditoría y el campo ``clientIp`` del registro de búsqueda guardaban tal cual el valor del encabezado ``X-Forwarded-For`` de la solicitud, con independencia del origen de esta. Si el encabezado contenía varias direcciones, se guardaban todas, y un cliente podía enviar cualquier valor.
15.11 determina la dirección con las mismas reglas que el límite de tasa (:doc:`../config/rate-limiting`). Solo cuando el origen de la solicitud figura en ``rate.limit.trusted.proxies`` (valor predeterminado ``127.0.0.1,::1``) se utilizan ``X-Forwarded-For`` (todas las líneas, si está repartido en varias líneas de encabezado) y ``X-Real-IP``. ``X-Forwarded-For`` se lee de derecha a izquierda y se guarda la primera dirección que no es un proxy de confianza. En caso contrario, se guarda la dirección del origen. Estas reglas se aplican también cuando ``rate.limit.enabled`` es ``false``.

Detrás de un proxy inverso que no figura en ``rate.limit.trusted.proxies``, todas las solicitudes se guardan con la dirección del proxy. Para guardar la dirección del cliente original, añada la dirección del proxy a ``rate.limit.trusted.proxies``.

Si una solicitud procedente de una dirección que no figura en ``rate.limit.trusted.proxies`` incluye ``X-Forwarded-For`` o ``X-Real-IP``, 15.11 escribe en ``fess.log`` una advertencia que indica la dirección del origen y ``rate.limit.trusted.proxies``. La advertencia se escribe una sola vez después del inicio, no en cada solicitud, por lo que solo indica la primera dirección de este tipo y no contiene el valor del encabezado. El encabezado se sigue ignorando, de modo que solo cambia el registro. Como el formulario de inicio de sesión usa los mismos límites (consulte «Límite de intentos del formulario de inicio de sesión» más abajo), todos los clientes detrás de un proxy así se cuentan como una sola dirección y, cuando los inicios de sesión fallidos alcanzan el límite, se rechazan los inicios de sesión de todos ellos. Si ve la advertencia, añada la dirección del proxy a ``rate.limit.trusted.proxies``.

.. _upgrade-1510-cipher-key:

Comprobación de ``app.cipher.key``
----------------------------------

Si ``app.cipher.key`` está vacío, 15.11 aborta el inicio y escribe en ``fess.log`` un error que nombra la clave ``app.cipher.key``. Defina una clave de 16, 24 o 32 caracteres, o ejecute ``bin/fess-setup init`` antes del primer inicio.
Si conserva el valor incluido en ``fess_config.properties`` (``___change__me___``), el inicio continúa y 15.11 escribe una advertencia en ``fess.log``. Los procesos de trabajos, como el rastreador, no la escriben.
Esta clave cifra valores como las contraseñas guardadas en las configuraciones de rastreo y de almacén de datos, y el valor incluido es público. |Fess| no cambia la clave por sí mismo. Si la cambia, los valores cifrados con la clave anterior ya no se podrán descifrar, por lo que debe definirla antes de poner el sistema en producción.

15.11 también aborta el inicio cuando la clave tiene una longitud incorrecta. Con ``app.cipher.algorithm=aes`` (el valor incluido; cualquier valor distinto de ``blowfish``, ``des`` y ``rsa`` también selecciona AES), la clave debe tener 16, 24 o 32 bytes. El error nombra ``app.cipher.key`` y su longitud en bytes. Hasta 15.9, |Fess| se iniciaba con una clave así, y después el cifrado y el descifrado fallaban con errores como ``Invalid AES key length``. Si |Fess| no se inicia por este motivo:

- Si cambió la clave a partir de una de longitud válida, vuelva a definir esa clave. Los valores guardados que empiezan por ``{cipher}`` vuelven a poder leerse.
- Si no existe tal clave (se perdió, o |Fess| nunca funcionó con una clave de longitud válida), defina una clave nueva de 16, 24 o 32 caracteres ASCII y vuelva a introducir los valores cifrados (consulte la descripción de ``app.cipher.key`` en :ref:`upgrade-159-carried-over-config`).
- No recorte ni rellene el valor antiguo hasta una longitud válida. Es una clave distinta y no puede leer lo que guardó una clave anterior.

.. _upgrade-1510-carried-over-config:

Configuración heredada de 15.9
------------------------------

El procedimiento ZIP del Paso 3 copia ``fess_config.properties`` de la instalación anterior, y una actualización RPM o DEB conserva un ``/etc/fess/fess_config.properties`` que usted haya modificado. La versión 15.11 funciona entonces con los valores de 15.9, incluidos los de las claves cuyo valor incluido cambió en 15.11. Las siguientes claves de ``fess_config.properties`` tienen en 15.11 un valor distinto al de 15.9.0.

.. list-table::
   :header-rows: 1

   * - Clave
     - 15.9.0
     - 15.11
     - Efecto de conservar el valor de 15.9
   * - ``crawler.failure.url.status.codes``
     - ``404,403,410,401``
     - ``404,403,410,401,5xx``
     - Una página que responde con un estado HTTP 5xx, como 500, no se registra como URL de fallo (consulte "URL de fallo: HTTP 5xx y sospecha de zip bomb" más abajo). Añada ``5xx``. Un archivo de 15.8.0 contiene ``404,403,410``.
   * - ``crawler.metadata.content.excludes``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,X-FESS.*``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length``
     - Ninguno. La versión 15.11 elimina los nombres que empiezan por ``tk:``, ``X-TIKA:`` o ``zip:`` y no añade ``Content-Length`` al contenido, aparezcan o no en la lista (consulte "Nombres de metadatos" y "``Content-Length`` ya no se añade al contenido" más abajo).
   * - ``crawler.document.html.pruned.tags``
     - ``noscript,script,style,header,footer,aside,nav,a[rel=nofollow]``
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
     - Con el valor de 15.11, el contenido de un elemento ``<template>`` deja de formar parte del texto indexado de una página HTML. Si se conserva el valor de 15.9, se indexa como antes. Añada ``template`` para adoptar el nuevo comportamiento; los documentos ya indexados cambian solo cuando se vuelven a rastrear.
   * - ``query.collapse.inner.hits.name``
     - ``similar_docs``
     - ``collapsed_docs``
     - Las claves de la respuesta siguen siendo ``similar_docs_*``. El tema incluido solo lee ``collapsed_docs_*``, por lo que no se muestra el número de documentos contraídos. Cámbielo a ``collapsed_docs``.
   * - ``online.help.name.sereq``
     - ``sereq``
     - ``esreq``
     - El icono de ayuda de la pantalla "Solicitud a OpenSearch" (``/admin/sereq/``) abre ``sereq-guide.html``, que no existe. Use ``esreq``, el nombre de la guía de esa pantalla.
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*passphrase|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - Un parámetro como ``client.proxyPassword`` o ``client.secretKey`` se guarda sin cifrar. Defina el valor de 15.11 y vuelva a guardar la configuración que tiene el parámetro.
   * - ``index.export.exclude.fields``
     - ``cache,tag``
     - ``cache,tag,content_chunk_vector``
     - Los archivos que escribe el trabajo Index Exporter contienen los vectores de los fragmentos (``content_chunk_vector``). Añada ``content_chunk_vector`` al valor.

Después de 15.9 también se añadieron a ``fess_config.properties`` las claves siguientes. 15.10 añadió ``api.search.similar``, ``api.search.similar.rate.limit.per.minute``, ``authentication.local.username.policy``, ``crawler.document.ocr.pdf.max.size``, ``crawler.metadata.content.image.includes``, ``crawler.progress.interval``, ``job.stop.processes.on.shutdown``, ``passkey.enabled``, ``passkey.origins``, ``passkey.rp.id``, ``passkey.rp.name``, ``password.changed.check.interval``, ``query.boost.fuzzy.cjk.enabled``, ``query.boost.fuzzy.digit.enabled``, ``search.result.link.schemes`` y ``thumbnail.fetch.other.host.enabled``. Las claves que añadió 15.11 se indican en :ref:`upgrade-1511-carried-over-config`. En un archivo heredado de 15.9 faltan todas, por lo que 15.11 usa el valor que incluye para cada una y escribe una advertencia la primera vez que lee la clave, una vez por clave. La advertencia va al registro del proceso que lee la clave: ``fess.log`` para la aplicación web y, por ejemplo, ``fess-crawler.log`` para un rastreo. Una clave que nada lee en su configuración (por ejemplo ``passkey.rp.id``, ``passkey.origins`` y ``passkey.rp.name`` mientras las passkeys están desactivadas) no genera ninguna advertencia. No se rompe nada; añada las claves del archivo de 15.11 para que dejen de aparecer las advertencias.

.. _upgrade-1510-failure-url:

URL de fallo: HTTP 5xx y sospecha de zip bomb
---------------------------------------------

Hasta la versión 15.9, una página que respondía con HTTP 500 no se indexaba ni se registraba como URL de fallo, porque el valor por defecto de ``crawler.failure.url.status.codes`` era ``404,403,410,401``. La versión 15.10 añade ``5xx``, que representa todos los estados de 500 a 599, por lo que esa URL aparece en "Información del sistema" → "URL de fallo" (consulte :doc:`../admin/failureurl-guide` y :doc:`../config/crawler-advanced`). Un 503 se registra después de que el rastreador haya dejado de reintentarlo.

Un ``fess_config.properties`` heredado de 15.9 conserva la lista antigua, y entonces una página que responde con HTTP 500 sigue sin registrarse. Añada ``5xx`` a la lista, o compare el archivo con el de 15.11, y reinicie |Fess|. Una lista que haya definido usted mismo no la cambia la actualización, así que añada también ``5xx`` en ella si quiere que se registren esas páginas. Las versiones 15.9 y anteriores leen cada entrada de la lista como un número y no pueden leer ``5xx``, así que elimínela antes de volver atrás (consulte la advertencia de :ref:`Procedimientos de Reversión <upgrade-1510-rollback-5xx>`).

15.10 registraba además como URL de fallo, sin indexarlo, un documento que el extractor Tika rechazaba por sospecha de zip bomb. En 15.11 no es así: con la configuración predeterminada, ese documento se indexa con los primeros 1.000.000 de caracteres de su texto, o sin contenido cuando estos no contienen texto, no se registra ninguna URL de fallo y se escribe una advertencia en el registro del rastreador. Con ``crawler.ignore.zip.bomb.exception=false``, o con ``crawler.ignore.content.exception=false``, se registra como URL de fallo y no se indexa. El extractor considera que un documento es una zip bomb cuando su texto extraído supera ``crawler.document.tika.max.uncompression.size`` (10 000 000 de caracteres) y además es más de ``crawler.document.tika.max.compression.ratio`` (2) veces el tamaño del archivo en bytes. Los dos límites son ahora claves de ``fess_config.properties``, no propiedades de ``crawler/extractor+tikaExtractor.xml``; consulte :ref:`upgrade-1511-crawl-limits`.

.. _upgrade-1510-robots-txt:

Request-rate y Visit-time en robots.txt
---------------------------------------

Hasta la versión 15.9 se ignoraban las líneas ``Request-rate`` y ``Visit-time`` de robots.txt. La versión 15.11 las respeta mientras el manejo de robots.txt está activado (``crawler.ignore.robots.txt`` es ``false``, el valor predeterminado). Un sitio que declara ``Request-rate`` ahora se rastrea a un ritmo limitado: |Fess| espera el intervalo que implica la tasa (como máximo 60 segundos) antes de la siguiente URL de ese origen, por lo que el rastreo de ese sitio puede tardar más. Un sitio que declara ``Visit-time`` solo se rastrea en esa franja horaria (UTC): una URL de ese origen que se saca de la cola fuera de la franja se omite, no se reintenta en el mismo rastreo y no se registra como URL de fallo. Un trabajo de rastreo que nunca se ejecuta dentro de la franja no actualiza los documentos de ese sitio, y con el ajuste predeterminado «Eliminar documentos anteriores» (``day.for.cleanup``, 3 días) caducan unos 3 días después del último rastreo que los alcanzó. Programe el trabajo de rastreo dentro de la franja. No existe un ajuste que desactive solo ``Request-rate`` o solo ``Visit-time``; ``crawler.ignore.robots.txt=true`` desactiva todo el manejo de robots.txt. Para más detalles, consulte :doc:`../config/rate-limiting`.

.. _upgrade-1510-removed-pages-robots:

Páginas eliminadas y directivas robots
--------------------------------------

- Una página que responde ``410 Gone`` en un nuevo rastreo se elimina del índice, igual que una página que responde ``404``. Hasta 15.9, su documento permanecía en el índice hasta caducar («Eliminar documentos anteriores») y la URL se registraba como URL de fallo.
- Un documento sin fecha de última modificación (el sitio no envía el encabezado ``Last-Modified``) se elimina del índice cuando su página responde ``404`` o ``410`` en un nuevo rastreo. Hasta 15.9, ese documento seguía apareciendo en las búsquedas hasta caducar. Lo mismo se aplica ahora cuando la solicitud HEAD no permite decidir, por ejemplo cuando el servidor le responde ``405``.
- Una respuesta ``404`` o ``410`` que elimina un documento no se registra como URL de fallo. Una respuesta ``404`` o ``410`` de una URL que no tiene documento en el índice se sigue registrando.

Estos tres cambios se aplican a las URL HTTP/HTTPS mientras «Comprobar fecha de última modificación» esté habilitado (valor predeterminado; consulte :doc:`../admin/general-guide`).

- Un documento que no es HTML, como un PDF o un archivo de Office, no se indexa cuando su encabezado de respuesta ``X-Robots-Tag`` indica ``noindex`` o ``none``. Hasta 15.9 solo se comprobaban las páginas HTML. El rastreo no elimina una copia indexada antes; elimínela en la lista de búsqueda (pantalla de administración).
- La metaetiqueta robots y el encabezado ``X-Robots-Tag`` se leen directiva por directiva. Hasta 15.9 se buscaban ``none``, ``noindex`` y ``nofollow`` como texto dentro del valor, de modo que una página con ``max-image-preview:none`` no se indexaba ni se seguían sus enlaces, y una regla para otro rastreador como ``googlebot: noindex`` se aplicaba a |Fess|. Ahora se ignoran ambas.

``crawler.ignore.robots.tags=true``, o ``config.ignore.robots.tags=true`` en el «Parámetro de configuración» de una configuración de rastreo, desactiva los dos cambios de robots, como en HTML. Para saber cómo se lee el valor, consulte :doc:`../config/crawler-basic`.

.. _upgrade-1510-user-agent:

Agente de usuario guardado por la pantalla General
--------------------------------------------------

El agente de usuario por defecto del rastreador contiene la versión de |Fess| (``Mozilla/5.0 (compatible; Fess/<version>; +http://fess.codelibs.org/bot.html)``). Si guardó "Sistema" → "General" en la interfaz de administración en 15.8 o 15.9, la cadena mostrada en el campo "User Agent" se guardó como ``crawling.user.agent`` en ``system.properties``, y un valor guardado tiene prioridad sobre el valor por defecto. Después de la actualización, el rastreador sigue por tanto anunciando la versión con la que se guardó, no 15.11.

Para usar el nuevo valor por defecto, elimine la línea ``crawling.user.agent`` de ``system.properties`` (``app/WEB-INF/conf/`` en el paquete ZIP, ``/etc/fess/`` en el paquete RPM/DEB), o borre el campo "User Agent" de la pantalla General y guárdela (un campo vacío elimina la clave). Si guarda la pantalla sin borrar el campo, se vuelve a escribir el valor antiguo. Esto se aplica siempre que ``system.properties`` se traslade a 15.11, como en los procedimientos ZIP, RPM/DEB y Docker cuando conserva el archivo.

.. _upgrade-1510-link-schemes:

Esquemas de los enlaces de los resultados de búsqueda
-----------------------------------------------------

15.11 decide los esquemas que pueden usar un enlace de resultado de búsqueda y una redirección de ``/go/`` mediante ``search.result.link.schemes`` en ``fess_config.properties``. El valor predeterminado coincide con los esquemas que la pantalla de búsqueda incluida (el tema ``bootstrap``) permitía en una lista fija hasta 15.9.

::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs

Un resultado de búsqueda cuya URL tiene un esquema que no figura en la lista no se convierte en enlace. ``/go/`` responde ``404`` para un documento cuya URL, tras los mapeos de ruta de «Visualización», tiene un esquema que no figura en la lista (se escribe una advertencia en ``fess.log``). Hasta 15.9, ``/go/`` redirigía a un esquema propio (como ``hammerspoon://``) producido por un mapeo de ruta de «Visualización». Si usa un esquema así, añádalo a ``search.result.link.schemes`` sin los dos puntos. No añada ``javascript``, ``data`` ni ``vbscript``. Un valor en blanco no permite ningún esquema. Para el formato y el comportamiento, consulte :ref:`search-result-link-schemes`.

.. _upgrade-1510-session-index:

El índice ``fess_config.session`` para las sesiones
---------------------------------------------------

15.10 añade un almacén opcional que guarda las sesiones HTTP en el motor de búsqueda, para que varios nodos de |Fess| puedan compartirlas. Solo está activado cuando la variable de entorno ``FESS_SESSION_STORE`` es ``opensearch`` en el nodo; sin ella, cada nodo conserva sus sesiones en memoria como antes (consulte :doc:`../config/session-store`).

Aunque el almacén esté desactivado, |Fess| crea al arrancar el índice ``fess_config.session`` si no existe. 15.11 lo crea fuera del alias ``fess_config``, por lo que el alias tiene 26 índices, como en 15.9. Un índice creado por 15.10 permanece en el alias, que entonces tiene 27. En ambos casos, el índice se excluye de la exportación de la copia de seguridad, por lo que ``fess_config.bulk`` no contiene ningún registro de sesión aunque las sesiones se almacenen.

.. _upgrade-1510-passkey:

El índice ``fess_user.passkey`` para las passkeys
---------------------------------------------------------

15.10 añade el inicio de sesión de un usuario local con una passkey (WebAuthn). Está desactivado de forma predeterminada; para los ajustes, consulte :doc:`../config/security-passkey`.

Aunque la función esté desactivada, |Fess| crea al arrancar el nuevo índice ``fess_user.passkey``, porque lo usan la eliminación, la creación y el cambio de nombre de un usuario y la página de detalles del usuario de la pantalla de administración. Si |Fess| no tiene permiso para crear índices, cree ``fess_user.passkey`` antes de la actualización a partir de ``fess_indices/fess_user.passkey.json`` y ``fess_indices/fess_user.passkey/passkey.json`` (el prefijo es ``index.user.index``, ``fess_user`` de forma predeterminada). El índice no se une al alias ``fess_user``, por lo que las passkeys no están en la copia de seguridad ``fess_user.bulk``. Tras una restauración, los usuarios deben registrar de nuevo sus passkeys.

.. _upgrade-1510-libraries:

Bibliotecas de la pantalla de administración y de los temas
-----------------------------------------------------------

La pantalla de administración de 15.11 ya no incluye Bootstrap, AdminLTE, jQuery, Popper, moment.js, los selectores de fecha y hora ni el validador de formularios. Usa su propio ``css/admin/admin.css`` y ``js/admin/admin.js`` (JavaScript sin bibliotecas) y Font Awesome 7 Free, y sigue el ajuste oscuro o claro del sistema operativo. No cambia nada en los datos ni en la configuración. Si ha añadido una página de administración, un ajuste de tema o un script que dependa de una biblioteca eliminada, modifíquelo: ``$``, ``jQuery``, ``moment``, ``.modal()``, ``.tooltip()``, ``.daterangepicker()`` y ``.timepicker()`` no están definidos en las páginas de administración. Los atributos ``data-toggle`` (``modal``, ``collapse``, ``tab``), ``data-target`` y ``data-dismiss="modal"`` de Bootstrap siguen funcionando, un tooltip es el texto ``title`` del navegador, y una clase de Bootstrap que ``admin.css`` no define no tiene efecto. La pantalla "Registro de búsqueda" toma su período de dos campos de fecha y hora del navegador; el valor que se envía al servidor no cambia.

Un tema de búsqueda ya no recibe Bootstrap, Popper ni Font Awesome de la raíz de la aplicación web. ``css/bootstrap.min.css``, ``css/font-awesome.min.css``, ``css/fonts/``, ``js/bootstrap.min.js`` y ``js/popper.min.js`` se han eliminado y responden ``404``. El tema incluido ``standard`` lleva sus propias copias en ``themes/standard/assets/vendor/`` (Bootstrap 5.3.9, Popper 2.11.8, Font Awesome Free 7.3.1), y lo mismo ocurre con los temas del repositorio ``fess-themes`` que muestran iconos. Font Awesome 7 mantiene los nombres de iconos de las versiones 5 y 6 y, con ``v4-shims.min.css``, también los antiguos con ``-o`` (``fa fa-star-o``); solo se incluyen fuentes ``woff2``.

Un tema que sigue enlazando un archivo eliminado pierde sus estilos, scripts o iconos. Esto incluye un tema que creó o subió usted mismo en 15.9 y copia a 15.11 como describe el procedimiento de actualización (consulte :doc:`../dev/theme-development`):

- Para un tema publicado por el proyecto |Fess|, instale una compilación para 15.11 que incluya Font Awesome 7 (``bin/fess-setup install theme <name>``, o "Sistema" → "Tema" → "Instalar" con la versión más reciente de la lista).
- Para un tema propio, copie las bibliotecas dentro del tema (por ejemplo, en ``assets/vendor/``) y enlácelas desde ``index.html`` como ``{{themePath}}/assets/vendor/...``.

.. _upgrade-1510-suggest-candidates:

Candidatos de sugerencia a partir de documentos
-----------------------------------------------

15.10 añade a los candidatos de sugerencia una secuencia de sustantivos adyacentes de un documento japonés (una palabra compuesta como ``新型コロナ`` o ``健康診断``) y ya no convierte en candidato un fragmento sin sentido: una palabra formada solo por la tsu pequeña y la marca de vocal larga, una palabra sin letras ni dígitos, una forma flexionada de un adjetivo como ``なかっ`` y, en un documento cuyo idioma es ``ja`` o no está definido, una sola letra o un solo dígito ASCII o un solo carácter hiragana o katakana. Consulte :doc:`../admin/suggest-guide` para más detalles.

No es necesario hacer nada en la actualización. El índice de sugerencias creado por 15.9 se usa tal cual hasta la siguiente ejecución del trabajo "Suggest Indexer" (todos los días a las 12:00 de forma predeterminada; también puede iniciarse de inmediato desde [Sistema > Programador]). El trabajo crea un nuevo índice con los nuevos candidatos y cambia a él. Las palabras no deseadas y las palabras elevadas se registran en el nuevo índice a partir de su configuración, como antes, por lo que se conservan. No es necesario purgar los datos de sugerencias.

Para recuperar los candidatos de 15.9, añada las tres opciones siguientes a ``FESS_JAVA_OPTS``, reinicie |Fess| y ejecute el trabajo "Suggest Indexer".

::

    -Dfess.suggest.compound.enabled=false -Dfess.suggest.fragment.filter.enabled=false -Dfess.suggest.fragment.inflection.enabled=false

``fess.suggest.fragment.inflection.enabled`` no depende de ``fess.suggest.fragment.filter.enabled``, por lo que las formas flexionadas siguen excluidas a menos que también se establezca. Las opciones las usan la aplicación web, que añade los candidatos de los registros de búsqueda, y el proceso del trabajo "Suggest Indexer"; |Fess| transmite a ese proceso las opciones ``-Dfess.suggest.*`` de la aplicación web.

Otros cambios de comportamiento
-------------------------------

- «Eliminar todo» en las pantallas «Búsqueda» e «Información de rastreo» de la interfaz de administración requiere el rol de edición (``admin-searchlist``, ``admin-crawlinginfo``). Hasta 15.9, solo se ocultaba el botón: las solicitudes de un usuario que solo tenía un rol de visualización (un rol con el sufijo ``-view``) se aceptaban igualmente.
- El texto convertido (``output``) de una entrada del diccionario de mapeo es obligatorio. Hasta 15.9, la interfaz de administración y la API de administración aceptaban una entrada sin él y no guardaban nada.
- En una búsqueda, una sola palabra entre comillas dobles (como ``"less"``) coincide únicamente con esa palabra. Hasta 15.9, una palabra de al menos ``query.boost.fuzzy.min.length`` (valor predeterminado ``4``) caracteres recibía además condiciones de coincidencia difusa, de modo que los documentos que contenían ``fess`` también coincidían con ``"less"``. Las palabras sin comillas y las palabras con un campo especificado (como ``content:"less"``) no cambian.
- En una búsqueda, el valor de un parámetro ``fields.<name>`` (por ejemplo ``fields.label=a"b``) se incorpora a la consulta como un solo valor: |Fess| escapa ``\`` y ``"`` en él. Un cliente que ya había escapado la comilla (``fields.label=a\"b``) recuperaba la comilla porque el analizador de consultas eliminaba la barra invertida; en 15.11 la barra invertida se conserva como un carácter del valor, así que envíe el valor sin escapar. Un valor como ``x" OR label:"other`` es un solo valor y no puede añadir una condición. Una ``"`` sin pareja en la consulta de búsqueda ``q`` (por ejemplo ``5" pipe``) ya no termina en la página de error: la búsqueda se repite con las comillas escapadas. ``ex_q`` es sintaxis de consulta y no se escapa.
- Un usuario con sesión iniciada se identifica por la sesión, no por un parámetro ``userCode`` ni una cookie que acompañe a la solicitud (por ejemplo, en la API de favoritos). Una solicitud anónima sigue usando el parámetro ``userCode`` o la cookie que lleva, pero un código que es el de un usuario con sesión iniciada se ignora y el cliente recibe un ID propio.
- ``suggest.popular.word.cache.expire`` se lee en segundos, como describen ``fess_config.properties`` y :doc:`../config/properties`. Hasta 15.9 el valor se usaba como minutos, de modo que con el valor predeterminado ``60`` las palabras populares se guardaban en la caché durante 60 minutos; en 15.11 son 60 segundos. Para conservar la caché más larga, defina un valor mayor en segundos (``3600`` para 60 minutos). La caché también se vacía después de cada ejecución del trabajo de sugerencias.
- La búsqueda de un documento por su ID de documento aplica ahora el filtro del host virtual, igual que una búsqueda. Hasta 15.9, ``/api/v2/cache/{docId}``, la redirección ``/go/``, las miniaturas, los endpoints de favoritos y el resto de las búsquedas por ID de documento solo aplicaban el filtro de roles, por lo que, si los roles coincidían, respondían también para un documento de otro host virtual. En 15.11 ese documento se trata como no encontrado. Igual que en una búsqueda, un documento sin valor de host virtual no se devuelve cuando se determina un host virtual para la solicitud. No cambia nada para una solicitud sin host virtual determinado (host predeterminado).
- El trabajo de sugerencias ya no toma palabras de los documentos que la búsqueda oculta. Se omiten un documento sin valor ``role`` y un documento con una entrada denegada (un valor que empieza por ``role.search.denied.prefix`` (valor predeterminado ``D``) seguido del prefijo de un usuario, un grupo o un rol, es decir, por defecto ``D1``, ``D2`` o ``DR``). Hasta 15.9, las palabras de esos documentos se sugerían a todos. Un documento con entradas permitidas y denegadas se omite por completo, porque una solicitud de sugerencias no puede expresar una denegación para un solo usuario. Las entradas de sugerencias ya creadas a partir de esos documentos caducan con la purga habitual de datos antiguos de sugerencias.
- El límite de intentos de inicio de sesión ya no distingue entre mayúsculas y minúsculas en el nombre de usuario. Hasta 15.9, ``Admin`` y ``admin`` se contaban como nombres de usuario distintos, por lo que los fallos repartidos entre distintas grafías nunca alcanzaban el límite por cuenta (5 fallos). 15.11 cuenta las grafías como la misma cuenta, tanto en el formulario de inicio de sesión (``/login/``) como en ``/api/v2/auth/login``.
- Llamar a ``POST /login/changePassword`` sin la contraseña anterior devolvía HTTP 500 hasta 15.9. 15.11 devuelve un error de validación y la contraseña no cambia.
- Un POST a un formulario de la pantalla de administración que no incluye ``crudMode`` (por ejemplo, desde un script) devolvía HTTP 500 en 15.9 (15.8 y anteriores no devuelven 500). 15.11 devuelve un error de validación.
- La eliminación de un plugin solo afecta a los archivos situados directamente en el directorio de plugins. Un nombre o una versión que contenga ``../`` ya no elimina un archivo fuera del directorio; en su lugar se escribe una advertencia en ``fess.log``. Hasta 15.9, un nombre así podía eliminar archivos fuera del directorio. La eliminación se ejecuta en segundo plano, por lo que ``DELETE /api/admin/plugin`` devuelve ``status`` ``0`` tanto si la eliminación tiene éxito como si no. Compruebe el resultado en ``fess.log``.
- Cuando se cambia la contraseña de un usuario local, cuando se cambian los roles o los grupos del usuario, o cuando se elimina al usuario, las demás sesiones de inicio de sesión de ese usuario terminan en su siguiente comprobación (véase más abajo). Hasta la 15.9 las demás sesiones permanecían abiertas y solo terminaba la sesión que había realizado el cambio (y solo en un cambio de contraseña mediante ``/api/v2``); un cambio de roles o grupos y una eliminación no terminaban ninguna sesión. Esto se aplica tanto a un cambio hecho por el usuario como a uno hecho por un administrador (pantalla de administración de usuarios y API REST de administración). Cada sesión consulta el cambio en el índice de usuarios como máximo una vez cada ``password.changed.check.interval`` segundos (valor predeterminado ``60``; consulte :doc:`security`), de modo que las demás sesiones terminan dentro de ese tiempo. Los usuarios de LDAP y SSO no se comprueban. Una sesión abierta antes de la actualización (solo si las sesiones se persisten o se replican; la configuración predeterminada no conserva las sesiones tras un reinicio) termina si la contraseña se cambia después de crearse su sesión HTTP; una contraseña cambiada antes de la actualización no tiene hora registrada, por lo que esa sesión sigue abierta. El campo ``password_changed_at`` se añade al índice de usuarios al iniciar, por lo que no es necesario reindexar.
- El inicio de sesión LDAP elimina los espacios al principio y al final del nombre de usuario introducido antes de usarlo. Hasta la 15.9 el nombre se usaba tal como se escribía (por ejemplo, con un espacio delante) para el ID de usuario de la sesión, el registro de auditoría y el límite de intentos de inicio de sesión, por lo que contaba como una segunda grafía de la misma cuenta. Asimismo, hasta la 15.9 el recorte de ``ldap.max.username.length`` se aplicaba solo al bind, mientras que el nombre de usuario, la búsqueda de roles, los nombres de permiso y la sesión conservaban el nombre sin recortar. La 15.11 usa el nombre recortado en todos ellos (consulte :doc:`../config/ldap-integration`).
- Una contraseña de más de 72 bytes en UTF-8 se rechaza al establecerla o cambiarla (pantalla de gestión de usuarios, cambio de contraseña forzado en el formulario de inicio de sesión, ``/api/v2/auth/password`` y la API de administración), con independencia de lo que permita ``password.max.length`` (por defecto ``100``). BCrypt solo lee los primeros 72 bytes, por lo que hasta la versión 15.9 una contraseña más larga se aceptaba y se verificaba solo con sus primeros 72 bytes: cualquier final permitía iniciar sesión. Los caracteres que no son ASCII ocupan más de un byte (3 bytes la mayoría de los caracteres japoneses, chinos y coreanos). El rechazo dice "La contraseña no debe superar los 72 bytes." (``errors.password_too_long``), y ``/api/v2/auth/password`` devuelve esa clave como ``reason`` junto con ``max_bytes``. Las cuentas existentes no se ven afectadas: el inicio de sesión no comprueba la longitud, por lo que una contraseña de más de 72 bytes establecida antes de la actualización sigue funcionando. Aun así, se verifica solo con sus primeros 72 bytes, así que cámbiela.
- Los registros de ``audit.log`` de la versión 15.11 difieren de los de 15.9 en tres aspectos (consulte :doc:`security`). Los registros ``ACCESS`` tienen los nuevos campos ``method`` (método HTTP) e ``id`` (el parámetro de solicitud ``id``, cuando existe). Una nueva acción ``UPDATE_PASSWORD`` registra un cambio de contraseña con el usuario que lo realiza (``user``) y el usuario cuya contraseña se cambió (``target``). Las solicitudes a la API REST de administración que rechaza la comprobación del token de acceso se registran ahora como ``ACCESS_DENIED``. Si tiene un programa que analiza ``audit.log``, compruebe que admite estos cambios.
- Un enlace a ``/logout/`` desde otro sitio ya no cierra la sesión. Un navegador que sigue ese enlace lo indica en el encabezado ``Sec-Fetch-Site`` (``cross-site``, o ``same-site`` para otro nombre de host del mismo sitio), y |Fess| responde con la redirección a la página de inicio de sesión sin cerrar la sesión y sin escribir un registro de cierre de sesión. Una dirección escrita a mano, un marcador, un enlace dentro de |Fess| y el cierre de sesión de la pantalla de búsqueda y de la pantalla de administración no cambian. Por ello, deja de funcionar un enlace de cierre de sesión que ofrezca un portal propio para |Fess|; los usuarios cierran la sesión desde |Fess| mismo. Los navegadores envían el encabezado solo a direcciones HTTPS y a ``localhost``, de modo que un |Fess| servido por HTTP simple desde otro host no cambia.
- Se rechaza una edición obsoleta de un usuario. El formulario de edición de la pantalla de gestión de usuarios lleva la versión del usuario almacenado, y lo mismo hace ``version_no`` en el cuerpo de ``PUT /api/admin/user/setting``. Si el usuario se modificó después de leerlo (por otro administrador, por el propio usuario o por la eliminación de un rol o grupo que tenía), no se escribe nada: la pantalla muestra "Otra persona ha modificado el usuario. Vuelva a cargarlo e inténtelo de nuevo." y la API de administración responde con HTTP 400, ``status`` ``1`` y el mismo mensaje. Hasta 15.9, el formulario y cualquier ``version_no`` de la API se guardaban encima del cambio. La lista de usuarios devuelve el ``version_no`` real de cada usuario, de modo que un valor leído de ``GET /api/admin/user/settings`` o de ``GET /api/admin/user/setting/{id}`` se puede enviar de vuelta. Tras un rechazo, lea de nuevo el usuario. La versión también cambia cuando |Fess| escribe el usuario por sí mismo (un inicio de sesión que calcula de nuevo el hash de la contraseña, el cierre de las demás sesiones del usuario al eliminar una passkey, un cambio de contraseña), por lo que también se rechaza a un cliente que lee un usuario y espera a través de una escritura de ese tipo (:doc:`../api/admin/api-admin-user`).
- Dos solicitudes ``POST /api/v2/auth/password`` del mismo usuario local con el mismo ``current_password`` que llegan en el mismo instante ya no tienen éxito las dos. La contraseña solo se escribe mientras la almacenada siga siendo el ``current_password`` verificado, por lo que la solicitud posterior responde ``409`` (``conflict``) y no cambia nada; el cliente debe confirmar la contraseña actual y volver a intentarlo. Hasta 15.9, ambas respondían ``200`` y la última escritura prevalecía (:doc:`../api/api-auth`). Esto se aplica solo a los usuarios locales: la contraseña de un usuario que inicia sesión a través del directorio (LDAP) se cambia en el directorio, la contraseña actual no se compara con un hash local y las solicitudes simultáneas pueden tener éxito las dos.
- El algoritmo de hash de contraseñas es ahora un componente. El id de un valor almacenado ``{id}hash`` y de ``app.password.algorithm`` se resuelve como el componente DI ``<id>PasswordEncoder`` (|Fess| registra ``bcryptPasswordEncoder``), de modo que un plugin puede proporcionar otro algoritmo con su propio límite de longitud (consulte :ref:`webapp-plugin-password-encoder`). No cambia nada mientras ``app.password.algorithm`` sea ``bcrypt``. Si nombra un id sin componente (por ejemplo, tras eliminar el jar del plugin), |Fess| arranca igualmente y los usuarios cuyo hash tiene otro id siguen iniciando sesión, pero los usuarios cuyo hash tiene ese id no pueden iniciar sesión y establecer una contraseña falla con un error que nombra ``app.password.algorithm``. Una instalación nueva cuyo ``index.user.initial_password`` sea más largo de lo que acepta el algoritmo (72 bytes en BCrypt) no arranca: se detiene antes de crear el índice de usuarios, con un mensaje que nombra la propiedad. Una instalación en la que el usuario ``admin`` ya existe solo registra una advertencia.
- Nuevo ajuste ``authentication.local.username.policy`` (por defecto ``preserved``). |Fess| sigue comparando los nombres de los usuarios locales exactamente como se escriben, como en 15.9, por lo que ``Alice`` y ``alice`` son dos usuarios. Con ``mapped``, la creación o el cambio de nombre de un usuario local en la pantalla de gestión de usuarios o con la API de administración se rechaza cuando el nombre, sin tener en cuenta el ancho de los caracteres, las mayúsculas y minúsculas ni la composición Unicode, coincide con el nombre de otro usuario o es otra grafía de una entrada de ``authentication.admin.users``. El inicio de sesión, los ID de usuario, los nombres almacenados, los permisos y los documentos indexados no cambian. Para los detalles y los límites, consulte :ref:`local-username-policy`.
- Los scripts, las hojas de estilo y los archivos SVG de 1 KB o más se envían comprimidos con gzip de forma predeterminada; 15.9 no comprimía nada. Las páginas y el JSON no se comprimen. ``tomcat.compression`` (``on`` u ``off``) y ``tomcat.compression.mime`` (tipos que se añaden a la lista, separados por comas) en ``tomcat_config.properties`` lo controlan. Un ``tomcat_config.properties`` heredado de 15.9 no tiene ninguna de las dos claves, por lo que la compresión está activada. Establezca ``tomcat.compression=off`` cuando un proxy inverso situado delante de |Fess| comprima él mismo las respuestas.
- Los archivos del tema ``standard`` incluido se envían con ``Cache-Control: no-cache`` y un ``ETag``, y un navegador vuelve a preguntar con ``If-None-Match`` y recibe ``304`` mientras el archivo no cambie. Hasta 15.9 llevaban ``max-age=86400``, por lo que un navegador conservaba un archivo actualizado hasta 24 horas.
- Un ajuste puede indicarse como variable de entorno en lugar de una opción ``-D``: ``FESS_CONFIG_<KEY>`` para una clave de ``fess_config.properties`` y ``FESS_SYSTEM_<KEY>`` para una clave de ``system.properties`` (la clave en mayúsculas, con cada carácter que no sea una letra o un dígito sustituido por ``_``; ``search_engine.password`` es ``FESS_CONFIG_SEARCH_ENGINE_PASSWORD``). Una opción ``-D`` con valor prevalece sobre la variable, y la variable prevalece sobre ``fess_config.properties``; una clave que ``system.properties`` ya tiene no se sobrescribe. Una variable, a diferencia de una opción ``-D``, no aparece en ``ps`` ni en ``docker top``, y la información del sistema enmascara su valor. En 15.9.0, al guardar la pantalla General se escribían en ``system.properties`` los ajustes de General, incluidos los valores que seguían en el valor por defecto, y una clave guardada allí tiene prioridad sobre ``FESS_SYSTEM_<KEY>``, por lo que, tras la actualización, una variable ``FESS_SYSTEM_*`` no tiene efecto para una clave que un guardado de la pantalla General en 15.9.0 almacenó, hasta que se elimine esa línea de ``system.properties``. Al guardar la pantalla General, 15.11 no escribe un campo que se deja con el valor que procede de ``-Dfess.system.<key>`` o de ``FESS_SYSTEM_<KEY>`` para una clave que ``system.properties`` todavía no contiene; un valor cambiado en la pantalla se guarda y prevalece a partir de entonces.
- Cuando un secreto (una contraseña, una clave de API o una clave secreta) se indica como opción ``-Dfess.config.<key>`` o ``-Dfess.system.<key>``, 15.11 escribe al arrancar una advertencia en ``fess.log`` que nombra la clave y la variable que debe usarse en su lugar, nunca el valor.
- La variable de entorno ``FESS_SESSION_STORE=opensearch`` guarda las sesiones HTTP en el motor de búsqueda para que varios nodos las compartan. Está desactivada de forma predeterminada (consulte :ref:`El índice fess_config.session para las sesiones <upgrade-1510-session-index>` y :doc:`../config/session-store`).
- ``PUT /api/admin/<name>/setting`` de 19 API de administración más (por ejemplo ``webconfig``, ``fileconfig``, ``dataconfig``, ``role``, ``group``, ``labeltype``, ``pathmap`` y ``scheduler``; no ``tagtype``, ``general``, ``theme`` ni ``dict``) rechaza un ``version_no`` obsoleto como la API de usuarios anterior, con HTTP 400 y ``status`` ``1``. Hasta 15.9 el valor nunca se comparaba y las listas devolvían ``-1``, por lo que un script que envía un ``version_no`` constante falla ahora: envíe el valor leído de ``GET /api/admin/<name>/setting/{id}`` y vuelva a leer el ajuste tras un rechazo. También se rechazan las actualizaciones simultáneas del mismo ajuste: de 5 solicitudes ``PUT`` enviadas a la vez con el mismo ``version_no``, se aplica 1 y las otras 4 reciben HTTP 400 con ``status`` ``1``. Envíe de nuevo la actualización con el ``version_no`` actual.
- ``POST /api/admin/webconfig/setting``, ``/api/admin/fileconfig/setting`` y ``/api/admin/dataconfig/setting`` sin ``permissions`` almacenan ``{role}guest``. Hasta 15.9 no almacenaban ningún permiso. ``PUT`` sin ``permissions`` conserva el valor almacenado; en 15.9 dejaba el campo vacío.
- El formulario de inicio de sesión, el formulario de cambio de contraseña y los campos de contraseña de la pantalla de gestión de usuarios ya no eliminan los espacios al principio y al final de una contraseña. Hasta 15.9 lo hacían, mientras que ``/api/v2/auth/login`` y la API de administración no, por lo que una contraseña con espacios en los extremos establecida mediante la API no podía iniciar sesión a través del formulario. Ahora todas las entradas toman la contraseña tal como se escribe. Un usuario cuyos espacios se eliminaron al guardar la contraseña en 15.9 debe escribirla sin ellos.
- Una expresión regular que no compila se rechaza al guardar: los patrones de inclusión y exclusión de las configuraciones de rastreo web y de archivos, las rutas de un tipo de etiqueta y la expresión regular de un mapeo de rutas. Un valor guardado antes se conserva tal cual y no se puede volver a guardar sin cambios hasta que se corrija. En 15.9, un mapeo de rutas guardado con una expresión regular no válida hace que toda búsqueda devuelva cero resultados (``fess.log`` muestra ``PatternSyntaxException`` de ``PathMapping``). 15.11 omite ese mapeo: las búsquedas devuelven resultados, los demás mapeos de rutas se siguen aplicando y ``fess.log`` recibe una advertencia como ``The regex of the path mapping "(" is not valid, so the mapping is skipped``. Corrija o elimine el mapeo.
- El menú de etiquetas de la pantalla de búsqueda, las opciones de etiqueta de los formularios de administración y el etiquetado de los documentos rastreados usan todos los tipos de etiqueta. Hasta 15.9 solo se leían los primeros ``page.labeltype.max.fetch.size`` (1000) tipos de etiqueta, por lo que un tipo de etiqueta más allá de ellos faltaba en el menú y en los formularios, y los documentos que debía etiquetar no se etiquetaban. El ajuste ahora solo determina el tamaño de las páginas de la lista de tipos de etiqueta en la pantalla de administración. Con más de 1000 tipos de etiqueta, ``/api/v2/ui/config`` es más grande (unos 45 bytes por tipo de etiqueta).
- Una entrada de permiso escrita con caracteres de ancho completo, como ``（deny）{user}name`` o ``(deny)｛user｝name`` (tal como los escribe un teclado japonés), se rechaza en los campos de permisos de las pantallas de administración y en la API de administración, con un mensaje que pide la grafía de ancho medio, como ``(deny){user}name``. Hasta 15.9 se guardaba como un valor que no coincide con nadie, o se descartaba, de modo que un deny pensado para ocultar un documento no tenía efecto. El nombre que sigue al marcador no se modifica, por lo que un rol con nombre en japonés o con letras de ancho completo se sigue aceptando.
- Una entrada de permiso que tiene un carácter invisible (un espacio de ancho cero, una marca de orden de bytes o un carácter de control) donde empieza el prefijo ``(allow)`` / ``(deny)`` o el nombre, como ``(deny)<U+200B>{user}name``, se rechaza con un mensaje que pide eliminar el carácter. Un carácter así suele entrar junto con un texto pegado. Hasta 15.9 la entrada se guardaba como un valor que no coincide con nadie, o se descartaba. Un carácter de este tipo dentro de un nombre o al final de él no se rechaza. Un espacio de no separación (U+00A0), un espacio de cifra (U+2007) o un espacio estrecho de no separación (U+202F) cuenta como espacio: se elimina al principio y al final de una entrada (hasta 15.9 se guardaba con la entrada, que entonces no coincidía con nadie), una entrada con uno justo después del prefijo ``(allow)`` / ``(deny)`` o al principio del nombre, como ``(deny)<U+00A0>{user}name``, se rechaza igual que con un espacio ASCII, y un valor guardado por 15.9 de esa forma se conserva tal cual hasta que se corrija. Un ``POST`` de una configuración de rastreo a través de la API de administración cuyo ``permissions`` contiene solo esos espacios recibe ``{role}guest``, igual que uno vacío.
- Un usuario que ya ha iniciado sesión y abre ``/login/`` se redirige a la página a la que llevaría un inicio de sesión: el panel de control para un administrador, la primera pantalla de administración que permiten sus roles para un usuario con un rol de administración y la pantalla de búsqueda para cualquier otro. Un visitante anónimo sigue obteniendo el formulario de inicio de sesión. Para iniciar sesión con otra cuenta, cierre antes la sesión. Un enlace a ``/logout/`` desde otro sitio (véase más arriba) conserva la sesión y, por tanto, también termina en esa página.
- Un hash ``{bcrypt}`` almacenado con el prefijo ``$2b$`` (bcrypt de Python y muchos otros sistemas) o el prefijo ``$2y$`` (PHP, ``htpasswd -B``) ahora se verifica como uno ``$2a$``. Hasta 15.9 el inicio de sesión de un usuario así siempre fallaba. Los hashes nuevos se siguen escribiendo como ``$2a$``.
- Mientras no se puede acceder al motor de búsqueda, la pantalla de administración responde ``503`` (500 hasta 15.9), y el formulario de inicio de sesión muestra un aviso de que el motor de búsqueda no está disponible en lugar de una página de error. ``/go/`` (el enlace de un resultado de búsqueda) también responde ``503`` mientras el motor de búsqueda no está disponible (``404`` hasta 15.9). Estas respuestas ``503`` llevan ``Retry-After: 5``. Si el motor de búsqueda restablece la conexión (connection reset), también se trata como no disponible, por lo que la respuesta es ``503`` en lugar de ``500``.
- ``engine.status`` de ``GET /api/v2/health`` es ``YELLOW`` mientras un índice de |Fess| rechaza escrituras (tiene un bloqueo de escritura) y era ``GREEN`` hasta 15.9. Un bloqueo de escritura en un índice que no pertenece a |Fess| se ignora.
- El plugin SAML (``fess-sso-saml``) de 15.11 usa saml4j en lugar de java-saml. Una propiedad ``saml.*`` que la biblioteca antigua tenía y la nueva no usa, como ``saml.security.digest_algorithm`` o ``saml.sp.contact``, se ignora; se escribe en ``fess.log`` una advertencia que las nombra. El plugin OpenID Connect (``fess-sso-oidc``) de 15.11 usa PKCE (S256) de forma predeterminada. Establezca ``oic.pkce=false`` en ``system.properties`` para un proveedor OpenID que lo rechace (consulte :doc:`../config/sso-oidc`).
- Con ``entraid.use.ds=true`` (el valor predeterminado), el plugin de Entra ID (``fess-sso-entraid``) de 15.11 agrega la parte local del nombre del usuario que ha iniciado sesión (``name`` de ``name@domain``) como permiso a nivel de usuario solo para una cuenta miembro del inquilino (``userType`` es ``Member`` en Microsoft Graph). Hasta 15.9 también se agregaba para las cuentas de invitado. Un documento que un invitado solo podía encontrar mediante ese permiso ya no aparece para él; el nombre de usuario completo y el ID de objeto siguen siendo permisos. Justo después del inicio de sesión, hasta que Microsoft Graph responda, tampoco un miembro tiene todavía ese permiso. Sea cual sea ``entraid.use.ds``, si la consulta de si la cuenta es miembro falla antes de obtener respuesta, la pantalla de búsqueda indica al usuario que sus permisos de grupo y rol no se pudieron cargar por completo (consulte :doc:`../config/sso-entraid`).
- El plugin de Entra ID (``fess-sso-entraid``) de 15.11 termina la sesión de inicio de sesión en la siguiente solicitud cuando Entra ID rechaza renovar los tokens del usuario: se revocó el token de actualización, se deshabilitó la cuenta, se restableció su contraseña, se bloqueó su inicio de sesión, o Entra ID exige volver a iniciar sesión por un motivo de directiva, como el acceso condicional o una directiva de frecuencia de inicio de sesión. Esto se aplica por igual a la pantalla de búsqueda, a ``/api/v2`` y a las pantallas de administración, y el usuario vuelve a iniciar sesión a través de Entra ID. Hasta 15.9 la sesión continuaba con los grupos que tenía al iniciar sesión. La renovación se intenta cuando el token de acceso está a punto de caducar. Con ``FESS_SESSION_STORE=opensearch``, una sesión que se usa en un nodo distinto del que procesó el inicio de sesión no se termina en ese nodo (consulte :doc:`../config/sso-entraid`).
- El plugin OpenID Connect (``fess-sso-oidc``) y el plugin SAML (``fess-sso-saml``) de 15.11 leen una clave ``oic.*`` o ``saml.*`` que no está en ``system.properties`` de la opción ``-Dfess.system.<key>`` y de la variable de entorno ``FESS_SYSTEM_<KEY>``. Hasta 15.9 los plugins ignoraban ese valor en la mayoría de estas claves. Antes de actualizar, revise las opciones de la JVM y el entorno del servidor en busca de valores ``oic.*`` y ``saml.*`` que no quiera utilizar, en particular ``oic.pkce``, ``oic.jwks.uri``, ``saml.idp.x509cert*`` y ``saml.security.*``. Una opción que no corresponde a ninguna clave ``saml.*`` hace ahora que fallen todos los inicios de sesión SAML, y una opción vacía como ``-Dfess.system.oic.token.server.url=`` sustituye el valor predeterminado por un valor vacío si la variable no está definida. Un valor guardado en ``system.properties`` sigue teniendo prioridad. Para más detalles, consulte :doc:`../config/sso-oidc` y :doc:`../config/sso-saml`.
- El plugin SPNEGO (``fess-sso-spnego``) de 15.11 lee una clave ``spnego.*`` que no está en ``system.properties`` de la opción ``-Dfess.system.<key>`` y de la variable de entorno ``FESS_SYSTEM_<KEY>``. Hasta 15.9 el plugin ignoraba ese valor. Antes de actualizar, compruebe que las opciones de la JVM y el entorno del servidor no contengan valores ``spnego.*`` que no quiera usar, en particular ``spnego.allow.localhost`` y ``spnego.allow.unsecure.basic``. Un valor guardado en ``system.properties`` sigue teniendo prioridad. Consulte :doc:`../config/sso-spnego` para conocer más detalles.
- Con el plugin SPNEGO (``fess-sso-spnego``) de 15.11, un inicio de sesión Basic necesita además un ticket de servicio para el principal del servidor. En Active Directory, la cuenta del principal del servidor necesita un nombre de principal de servicio, y un usuario de otro reino necesita una relación de confianza que lleve al reino del servidor. Un inicio de sesión rechazado por este motivo responde 401, igual que una contraseña incorrecta; el motivo se registra en ``logs/server_0.log`` (distribución ZIP) como ``Basic Auth refused: ...``. Consulte :doc:`../config/sso-spnego` para conocer más detalles.
- Una llamada a la API de administración ya no crea una sesión HTTP: no se establece la cookie ``JSESSIONID`` en una llamada con un token de acceso válido o no válido, incluida una rechazada con HTTP 401. Hasta 15.9 cada una de esas llamadas creaba una sesión. Un inicio de sesión a través de ``/api/v2/auth/login`` sigue creando su sesión.
- Cuando una solicitud no tiene el encabezado ``Accept-Language``, el mensaje de un rechazo de la API está en inglés, aunque la configuración regional por defecto del servidor sea otro idioma; el código de error no cambia. Hasta 15.9 el mensaje seguía la configuración regional por defecto del servidor. Envíe ``Accept-Language`` para recibir el mensaje en otro idioma.
- Una solicitud cuyo ``Accept-Language`` es ``zh-Hans`` obtiene chino simplificado, y una cuyo ``Accept-Language`` es ``zh-Hant``, ``zh-HK`` o ``zh-MO`` obtiene chino tradicional. Hasta 15.9 recurrían al inglés.
- Una página HTML que declara ISO-8859-1 se decodifica como ``windows-1252``, de modo que los caracteres del rango 0x80-0x9F, como las comillas tipográficas y el símbolo del euro, se indexan en lugar de descartarse. Un documento rastreado antes de la actualización conserva su texto antiguo hasta que se vuelve a rastrear.
- Las pantallas de autenticación web y de autenticación de archivos nunca muestran la contraseña guardada: el campo está vacío, y guardarlo vacío conserva la contraseña guardada. Un ``PUT`` de la API de administración ``webauth`` o ``fileauth`` sin contraseña se rechaza con HTTP 400 cuando la contraseña guardada no se puede descifrar.
- Las opciones de rol del formulario de usuario en la pantalla de gestión de usuarios muestran todos los roles. Hasta 15.9 solo se ofrecían los primeros 1000 roles.
- Las pantallas de administración de un token de acceso muestran el token como una máscara de longitud fija en lugar de su valor. Copie el valor desde la página en lugar de leerlo.
- Al detener |Fess| ahora también se detienen los procesos de los trabajos en ejecución (el rastreador, Suggest Indexer, el generador de miniaturas, la generación de vectores de chunks y los trabajos de Python). Hasta 15.9 no se detenían: por ejemplo, tras enviar ``SIGTERM`` al proceso de |Fess|, un rastreador en ejecución seguía rastreando. Un trabajo interrumpido de este modo no se completa, así que vuelva a ejecutarlo. Para que los procesos sigan ejecutándose, defina ``job.stop.processes.on.shutdown=false`` en ``fess_config.properties``. Este ajuste no puede mantenerlos en ejecución cuando lo que detiene |Fess| también los termina, como la unidad de systemd de los paquetes DEB/RPM o la detención de un contenedor.

.. _upgrade-1510-experimental:

Funciones experimentales
--------------------------

A partir de la 15.10, algunas funciones se marcan como experimentales (consulte :doc:`../config/experimental-features`): el inicio de sesión con passkey (WebAuthn), el almacén de sesiones en OpenSearch, la API de documentos similares, las etiquetas de usuario, Rank Fusion en el motor de búsqueda, la búsqueda semántica, el chunking de contenido y el modo de búsqueda IA.

Las etiquetas de usuario, Rank Fusion en el motor de búsqueda, la búsqueda semántica, el chunking de contenido y el modo de búsqueda IA ya existían en versiones anteriores; la designación en sí no cambia su comportamiento ni su configuración. |Fess| escribe al arrancar una advertencia en ``fess.log`` por cada función experimental activada.

Desde la 15.11, Rank Fusion en el motor de búsqueda ya no es experimental, y el ajuste de la búsqueda semántica ha cambiado (consulte :ref:`upgrade-1511-rank-fusion-mode`).

.. _upgrade-1510-new-api:

API añadidas en 15.10
---------------------

15.10 añade las siguientes API. Los cambios de OpenAPI son solo adiciones, por lo que los clientes existentes siguen funcionando sin cambios.

- ``GET /api/v2/documents/{docId}/similar``: enumera los documentos con el mismo contenido (:doc:`../api/api-similar`). Las llamadas están limitadas por ``api.search.similar.rate.limit.per.minute`` (predeterminado ``30``). Está disponible con ``api.search.similar=true`` (desactivada de forma predeterminada); ``features.similar_documents`` de ``GET /api/v2/ui/config`` lo indica.
- ``theme_settings`` en ``GET /api/v2/ui/config``: el contenido de «Configuración del tema» en Sistema > General de la pantalla de administración (:doc:`../api/api-uiconfig`).
- ``GET /api/admin/crawlinginfo/progress``: el progreso de cada configuración de rastreo en ejecución (:doc:`../api/admin/api-admin-crawlinginfo`).
- ``mime_type``, ``http_status_code`` y ``content_length`` en ``/api/admin/failureurl``: información sobre la respuesta de la URL de fallo (:doc:`../api/admin/api-admin-failureurl`).
- ``/api/v2/auth/passkey``: inicio de sesión con una passkey (WebAuthn) y registro, listado y eliminación de passkeys. Desactivado de forma predeterminada; todos los endpoints responden ``404`` mientras está desactivado (:doc:`../config/security-passkey`).
- ``result_link_schemes`` y ``features.passkey_enabled`` en ``GET /api/v2/ui/config``: los esquemas a los que puede enlazar un resultado de búsqueda y si las passkeys están disponibles (:doc:`../api/api-uiconfig`).

.. _upgrade-1510-implicit-fuzzy:

La búsqueda difusa implícita usa el término analizado
-----------------------------------------------------

Para un término simple sin ``~``, |Fess| añade una condición difusa implícita con un peso pequeño cuando el término tiene al menos ``query.boost.fuzzy.min.length`` caracteres (valor predeterminado ``4``; consulte la nota de :doc:`../user/search-fuzzy`). Hasta 15.9, esa condición comparaba el texto escrito tal cual con los términos del índice, que se almacenan en forma analizada (en minúsculas, entre otras cosas). Por eso un término con una letra mayúscula o una palabra reducida a su raíz se medía como más alejado del término indexado de lo que estaba en realidad, y rara vez coincidía.

15.11 analiza el texto escrito con el analizador de búsqueda antes de la comparación. Una diferencia de ortografía que hasta 15.9 no coincidía ahora sí lo hace. En cambio, un término que contiene un dígito, como un número de pedido, un número de modelo o un ID de ticket (por ejemplo ``ZQFZ15`` o ``zqfz15``), ya no recibe ninguna condición difusa implícita. Un término con un dígito suele ser un identificador, y una coincidencia difusa alcanzaría también a un identificador de ortografía parecida (como ``ZQFZ14``). Es un cambio respecto a 15.9, donde un identificador escrito solo con minúsculas y dígitos (como ``zqfz15``) coincidía con identificadores parecidos; en 15.11 solo coincide consigo mismo. Un identificador formado solo por letras (como ``ABCE`` para ``ABCD``) todavía puede coincidir con un identificador de ortografía parecida. Un documento que contiene el propio término escrito suele quedar más arriba, pero también se añade a los resultados un documento que solo contiene el identificador parecido.

Para evitarlo en un identificador formado solo por letras, haga una de las siguientes cosas.

- Encierre el término entre comillas dobles (``"ABCD"``). Una sola palabra entre comillas se trata como una frase y coincide únicamente con esa palabra (consulte «Otros cambios de comportamiento» más arriba).
- Para quitar la condición difusa implícita de todas las búsquedas, establezca ``query.boost.fuzzy.min.length=-1`` en ``fess_config.properties`` y reinicie |Fess|.

Si desea que la condición difusa implícita se aplique también a los términos que contienen un dígito (un identificador volverá a coincidir con identificadores de ortografía parecida), establezca ``query.boost.fuzzy.digit.enabled`` en ``true`` (valor predeterminado ``false``). Las medidas anteriores se aplican entonces también a esos identificadores.

Al texto que contiene caracteres han, hiragana, katakana o hangul no se le añade de forma predeterminada ninguna condición difusa implícita: el ``standard_analyzer`` incluido lo divide en tokens de dos caracteres, para los que la coincidencia difusa ``AUTO`` no permite ninguna edición. La condición de 15.9 tampoco coincidía con un error tipográfico en ese texto, por lo que los resultados normalmente no cambian. Si utiliza para ``title`` y ``content`` un analizador que no genera esos tokens (por ejemplo, un analizador morfológico), establezca ``query.boost.fuzzy.cjk.enabled`` en ``true`` (valor predeterminado ``false``) para aplicar la condición también a ese texto.

.. _upgrade-1510-tika:

Apache Tika 4 y ``tika.xml``
----------------------------

La versión 15.9.0 usaba Apache Tika 3.3.2; la versión 15.11 usa Apache Tika 4.3.0.
Tika 4 no tiene archivo de configuración XML, por lo que |Fess| 15.11 construye el analizador de Tika en el código y ya no lee ``tika.xml``.
Los paquetes ZIP y RPM/DEB y las imágenes de Docker de la versión 15.11 no contienen este archivo.

Los ajustes que hizo en ``tika.xml``, como ``parser-exclude``, ya no se aplican: un analizador que excluyó allí vuelve a ejecutarse.
Si en el directorio de configuración queda un ``tika.xml`` de una versión anterior, |Fess| lo ignora y escribe una advertencia en ``fess.log`` al iniciarse. Elimine el archivo si sigue ahí después de la actualización.

- Paquete ZIP: en el ZIP de la versión 15.9 y anteriores, el archivo está en ``app/WEB-INF/classes/tika.xml``. La advertencia de inicio de la versión 15.11 comprueba tanto ``app/WEB-INF/classes`` como ``app/WEB-INF/conf``. Elimine el archivo manualmente.
- Paquete RPM/DEB: el archivo es ``/etc/fess/tika.xml`` y la actualización lo elimina si no lo ha editado. Si lo ha editado, la actualización conserva su copia como ``/etc/fess/tika.xml.rpmsave`` (RPM) o ``/etc/fess/tika.xml.dpkg-bak`` (DEB). |Fess| no lee estas copias y tampoco avisa de ellas. Elimínelas cuando ya no las necesite. Si vuelve al paquete antiguo, se vuelve a instalar el ``tika.xml`` antiguo.

.. _upgrade-1510-tika-metadata:

Nombres de metadatos
--------------------

Tika 4 cambió el nombre de muchos metadatos. Por ejemplo, ``pdf:charsPerPage`` es ahora ``pdf:chars-per-page``, ``access_permission:*`` es ahora ``access-permission:*`` y ``Message:*`` es ahora ``message:*``.
|Fess| devuelve a los nombres de Tika 3 los nombres que conoce el ``LegacyKeyMigrationFilter`` de Tika, de modo que una entrada de ``crawler.metadata.name.mapping`` que use uno de esos nombres sigue funcionando.
Un nombre que el filtro no convierte se transmite con su nombre de Tika 4. Por ejemplo, ``protected`` de un archivo Excel es ahora ``msoffice:excel:protected-worksheet``. Si una entrada de ``crawler.metadata.name.mapping`` usa un nombre así, cámbielo por el nombre de Tika 4.

Los metadatos que Tika 4 añade se tratan como los demás: se añaden al contenido salvo que ``crawler.metadata.content.excludes`` coincida con su nombre.

La excepción son los nombres que empiezan por ``tk:``, ``X-TIKA:`` o ``zip:``, que Tika usa para su gestión interna (``X-TIKA:Parsed-By`` de Tika 3 es ahora ``tk:parsed-by``). |Fess| los elimina antes de que lleguen al documento. No se restablecen a los nombres de Tika 3 y no se añaden al contenido, figuren o no en ``crawler.metadata.content.excludes``. Si asigna nombres ``X-TIKA:*`` o ``tk:*`` en ``crawler.metadata.name.mapping`` o los usa en un script, ya no obtendrá esos valores.

Metadatos de las imágenes en el contenido
-----------------------------------------

Hasta 15.9, todos los metadatos de un archivo de imagen (PNG, JPEG, TIFF, GIF, BMP, etc.) se añadían al contenido, de modo que el contenido de una imagen era una lista de valores sobre sus píxeles, su perfil de color y los ajustes de la cámara.
En 15.11, al contenido de un documento cuyo tipo MIME es ``image/*`` solo se añaden los metadatos cuyo nombre coincide con ``crawler.metadata.content.image.includes``. De forma predeterminada son el título, la descripción, el autor, las palabras clave, los comentarios, los derechos de autor y los nombres de lugar de EXIF, XMP e IPTC, las propiedades del Explorador de Windows y los fragmentos de texto de un PNG.
El resto de los metadatos se sigue extrayendo, por lo que se puede usar en ``crawler.metadata.name.mapping`` y en scripts. ``crawler.metadata.content.excludes`` también se aplica a los nombres que coinciden con la lista.

El contenido de una imagen indexada antes de la actualización no cambia hasta que se vuelve a rastrear la imagen. Con "Comprobar fecha de última modificación" (:doc:`../admin/general-guide`) activado, que es el valor por defecto, un nuevo rastreo omite una imagen que no ha cambiado, por lo que el contenido sigue como estaba. Para actualizarlo, desactive "Comprobar fecha de última modificación" durante un rastreo, o elimine los documentos del índice y vuelva a rastrear.

Archivos de propiedades de Tesseract y PDF de una configuración de rastreo
--------------------------------------------------------------------------

Si una configuración de rastreo define ``config.tika.tesseract.config`` o ``config.tika.pdf.config``, revise los archivos de propiedades, porque Tika 4 cambió el nombre de algunas propiedades o las eliminó.
Por cada clave que no puede aplicar, |Fess| escribe una advertencia en ``fess-crawler.log`` e ignora la clave.

- ``timeoutSeconds`` del archivo de Tesseract pasó a ser ``timeoutMillis``. |Fess| convierte ``timeoutSeconds`` en ``timeoutMillis`` (el valor multiplicado por 1000), pero a partir de ahora escriba ``timeoutMillis`` en milisegundos. ``crawler.document.ocr.timeout`` sigue expresándose en segundos.
- Propiedades del archivo PDF como ``ocrStrategy``, ``ocrDPI``, ``ocrImageType``, ``ocrImageFormatName``, ``ocrImageQuality``, ``ocrRenderingStrategy``, ``accessChecker`` y ``renderer`` se eliminaron de ``PDFParserConfig`` de Tika 4. |Fess| las ignora y escribe una advertencia en ``fess-crawler.log``. El OCR de los PDF sigue entonces el comportamiento predeterminado de Tika 4: automático, es decir, las páginas con poco texto pasan por el OCR cuando ``tesseract`` está disponible y el OCR está activado en |Fess|.
- La ubicación de ``tesseract`` ya no se puede definir en ``tika.xml``, y ``tesseractPath``, ``tessdataPath`` y ``imageMagickPath`` no tienen efecto en el archivo de Tesseract. El comando ``tesseract`` (e ImageMagick, si lo usa) debe encontrarse en el ``PATH`` del proceso del rastreador.

Detección de la codificación de caracteres
------------------------------------------

Los nombres de codificación de caracteres que Tika 4 informa para los archivos de texto pueden diferir de los de la versión 15.9. Por ejemplo, Shift_JIS se informa como ``windows-31j``, ISO-8859-1 como ``windows-1252`` y EUC-JP como ``x-eucJP-Open``.

``Content-Length`` ya no se añade al contenido
----------------------------------------------

Las versiones 15.8.0 y 15.9.0 añadían el valor del metadato ``Content-Length`` al contenido de un documento. En un archivo de texto plano el valor era ``0``, por lo que el contenido indexado terminaba con un espacio y ``0``.
La versión 15.11 no añade ``Content-Length`` al contenido, aparezca o no en ``crawler.metadata.content.excludes``. El valor se sigue extrayendo, por lo que puede usarse en ``crawler.metadata.name.mapping`` y en scripts.
El contenido de un documento indexado antes de la actualización no cambia hasta que se vuelve a rastrear. Como en el caso de las imágenes (consulte "Metadatos de las imágenes en el contenido" más arriba), un nuevo rastreo omite un documento que no ha cambiado; desactive "Comprobar fecha de última modificación" durante un rastreo, o elimine los documentos y vuelva a rastrear.

Límite de intentos del formulario de inicio de sesión
-----------------------------------------------------

En la versión 15.9, los límites de ``theme.api.login.rate.limit.*`` se aplicaban únicamente a ``/api/v2/auth/login`` y no al formulario de inicio de sesión de la página de inicio de sesión (``/login/``).
En la versión 15.11, el formulario usa los mismos límites y los mismos contadores. Cuando los inicios de sesión fallidos desde la misma dirección IP llegan a 10 por minuto, o la contraseña del mismo nombre de usuario es rechazada 5 veces desde la misma dirección IP, se rechazan los inicios de sesión desde esa dirección IP, o desde esa combinación de dirección IP y nombre de usuario, durante ``theme.api.login.lockout.seconds`` (900 segundos de forma predeterminada).
Al contar los inicios de sesión, los nombres de usuario se comparan sin distinguir mayúsculas de minúsculas, por lo que ``alice`` y ``Alice`` desde la misma dirección IP comparten un único contador. El nombre de usuario que se usa para la autenticación y se escribe en los registros es el que se escribió.
Mientras está bloqueado, ni siquiera la contraseña correcta permite iniciar sesión, y la página muestra el mismo mensaje que para una contraseña incorrecta. Un inicio de sesión correcto devuelve el cupo que usó el intento.
Tenga en cuenta el límite en los scripts que puedan enviar una contraseña incorrecta y en los sitios donde muchos usuarios comparten una dirección IP.

Si un proxy inverso añade ``X-Forwarded-For`` como una línea de encabezado propia (por ejemplo, ``option forwardfor`` de HAProxy), la versión 15.11 lee todas las líneas y usa como IP del cliente la primera dirección, empezando por la derecha, que no es un proxy de confianza (consulte :doc:`../config/rate-limiting`). Hasta la versión 15.9 solo se leía la primera línea, la enviada por el cliente, por lo que un cliente podía elegir la dirección que usaba el límite.

(deny) en el campo de permisos de una configuración de rastreo
--------------------------------------------------------------

Si escribe ``(deny)`` seguido de un espacio en el campo de permisos de una configuración de rastreo o de un ajuste similar, por ejemplo ``(deny) {user}name``, la versión 15.9 no lo guardaba como una denegación: guardaba el texto con el espacio tal cual. Si luego se abría esa configuración en la pantalla de administración y se guardaba, se convertía en una autorización (``{user}name``).
La versión 15.11 no convierte una entrada así. La pantalla de administración y la API de administración rechazan una entrada de permiso con un espacio después de ``(deny)`` o ``(allow)``, o con un espacio antes de ``{user}``, ``{group}`` o ``{role}``, e indican un error en el campo de permisos. Escriba la entrada sin espacios, como ``(deny){user}name`` o ``(allow){user}name``. Una línea ``(deny)`` que no tenga ``{user}``, ``{group}`` ni ``{role}`` no se guarda.

Un ajuste guardado en la versión 15.9 o anterior no se repara automáticamente, y la pantalla de administración muestra la entrada tal como se guardó, con un espacio al principio. Si se guarda sin cambios, se rechaza con el error anterior. Revise el campo de permisos de cada configuración de rastreo que use ``(deny)``, introduzca de nuevo cada una de esas líneas con el formato ``(deny){user}name`` (o ``(allow){user}name``), guárdela y vuelva a rastrear.

Caracteres de control en audit.log
----------------------------------

En el formato LTSV, todo carácter de control de un campo, y los separadores de línea Unicode NEL, LS y PS, se sustituye por un espacio (un tabulador por un guion bajo), de modo que un nombre de usuario escrito no pueda iniciar un segundo registro. La versión 15.9 solo sustituía CR y LF.

Roles de archivos leídos de las ACL
-----------------------------------

Al rastrear un sistema de archivos local (URL ``file:``) cuyos archivos tienen ACL (por ejemplo, NTFS), con ``file.role.from.file`` en su valor predeterminado ``true``, 15.9 convertía cada entrada de ACL de un archivo en un rol con permiso para leer el documento, sin tener en cuenta el tipo ni los permisos de la entrada. Un usuario al que se había denegado la lectura, o al que solo se había concedido el acceso de escritura, pasaba así a ser lector del documento indexado.

15.11 examina el tipo y los permisos de cada entrada:

- Una entrada ALLOW que incluye la lectura de datos (``READ_DATA``) concede el rol al usuario o grupo, como antes.
- Una entrada DENY que incluye ``READ_DATA`` produce un rol denegado: el rol precedido de ``role.search.denied.prefix`` (valor predeterminado ``D``), el mismo prefijo que usan los rastreos SMB. La búsqueda oculta el documento a ese usuario o grupo.
- Las entradas AUDIT y ALARM, y las entradas que no incluyen ``READ_DATA``, se ignoran.

En un sistema de archivos con permisos POSIX, hasta 15.10 el propietario y el grupo de un archivo recibían un rol pudieran o no leerlo. 15.11 da un rol al propietario solo si tiene el permiso de lectura de propietario, y al grupo solo si tiene el permiso de lectura de grupo. El permiso para otros no da ningún rol, como antes.

Un documento conserva los roles con los que se indexó hasta que se vuelve a rastrear. Para aplicar las nuevas reglas a los documentos existentes, ejecute de nuevo el rastreo de archivos. Un rastreo diferencial vuelve a obtener cada archivo cuyos roles cambian, por lo que "Comprobar fecha de última modificación" puede seguir activado.

LDAP: unidades organizativas de roles y grupos anidados
-------------------------------------------------------

Cuando |Fess| resuelve los permisos de un usuario de LDAP / Active Directory (consulte :doc:`../config/ldap-integration`), el DN de una entrada de grupo decide si es un rol (prefijo de permiso ``role.search.role.prefix``, valor predeterminado ``R``) o un grupo (``role.search.group.prefix``, valor predeterminado ``2``). Hasta 15.9, una entrada era un rol cuando su DN contenía el texto ``ou=role`` en cualquier posición; por eso una entrada bajo ``OU=Roles-Requests`` o ``OU=RoleOwners`` también era un rol.

15.11 analiza el DN y trata una entrada como rol solo cuando uno de sus componentes ``ou`` es exactamente ``Role`` o ``Roles`` (sin distinguir mayúsculas de minúsculas). Cualquier otra entrada es un grupo, igual que una entrada cuyo DN no se puede analizar.

Por tanto, las entradas bajo una OU como ``OU=Roles-Requests`` reciben el nombre de permiso de un grupo en lugar del de un rol (``2name`` en lugar de ``Rname``), y los documentos cuyos permisos contienen el nombre antiguo dejan de coincidir para los usuarios de esos grupos. Si dependía de una OU así, mueva las entradas a ``OU=Role`` o ``OU=Roles``, o actualice los ajustes de permisos que usan los nombres antiguos, y vuelva a rastrear (o a reindexar).

Cuando ``ldap.group.filter`` está definido (por defecto está vacío), |Fess| lo usa para buscar los grupos que contienen los grupos del usuario (grupos anidados). Hasta 15.9, los DN de los grupos del usuario se insertaban en ese filtro sin escapar. Un DN con un carácter escapado, como la coma de ``CN=Sales\, EMEA,...``, no coincidía, de modo que los grupos anidados de ese grupo faltaban sin ningún error, y un DN con caracteres especiales de los filtros LDAP modificaba el filtro. 15.11 escapa los DN (RFC 4515). Los grupos anidados de esos grupos ahora se encuentran, por lo que los usuarios afectados obtienen también los permisos de esos grupos.

Roles enviados en una solicitud sin cipher
------------------------------------------

|Fess| puede leer los roles de un usuario de un parámetro, un encabezado o una cookie de la solicitud cuando el componente ``roleQueryHelper`` de ``fess.xml`` define ``parameterKey``, ``headerKey`` o ``cookieKey``. Se espera que cada valor esté cifrado, salvo que ``encryptedParameterValue``, ``encryptedHeaderValue`` o ``encryptedCookieValue`` valga ``false`` (los tres valen ``true`` por defecto).

Hasta 15.9, un valor que debía estar cifrado se leía como texto sin cifrar cuando no había ``cipher``, de modo que cualquier cliente podía enviar una lista de roles. 15.11 ignora ese valor y escribe una advertencia en ``fess.log`` una sola vez después del inicio. Un valor cuyo indicador es ``false`` se sigue leyendo tal cual, y un valor se sigue descifrando cuando hay un ``cipher``.

Si su ``roleQueryHelper`` define alguna de las claves sin ``cipher``, defina un ``cipher`` y envíe valores cifrados, o ponga el indicador en ``false`` para los valores que envíe sin cifrar. En el ``fess.xml`` incluido estos ajustes están comentados, por lo que una instalación predeterminada no se ve afectada.

Cambios para desarrolladores de plugins
---------------------------------------

Los cambios siguientes afectan a los plugins que usan clases de ``fess-crawler``. Recompile un plugin así para la versión 15.11 (consulte :ref:`upgrade-plugin-versions`).

- ``ExtractData`` ya no implementa las interfaces de Tika (``TikaCoreProperties``, ``HttpHeaders``, etc.). Las constantes de tipo cadena ``CONTENT_TYPE`` y ``CONTENT_ENCODING`` las declara ahora ``ExtractData``. ``RESOURCE_NAME_KEY`` sigue siendo ``"resourceName"``.
- Se eliminaron ``TikaExtractor.setTikaConfig`` y el componente ``tikaConfig`` de ``fess.xml``.
- Con el nivel de registro ``debug``, ``CrawlJob`` ya no pasa ``-Dorg.apache.tika.service.error.warn=true`` al rastreador, porque Tika 4 no lee esa propiedad.

El ``WEB-INF/lib`` de la versión 15.11 tampoco contiene ya las bibliotecas siguientes, que la versión 15.9 incluía. Las aportaban los módulos de Tika 3; los módulos de Tika 4 que usa la versión 15.11 no dependen de ellas. Ninguna clase del WAR de la versión 15.11 hace referencia a ellas.

- Las bibliotecas retiradas son JAXB (``jakarta.xml.bind-api``, ``jaxb-core``, ``jaxb-runtime``, ``txw2`` e ``istack-commons-runtime``), ``jempbox``, ``xmpbox`` y ``juniversalchardet``. ``jakarta.activation-api`` y ``angus-activation`` se siguen incluyendo.
- Si su plugin usa clases de estas bibliotecas, inclúyalas en el JAR del plugin (por ejemplo, con el Maven Shade Plugin). Un plugin puede depender de las clases que proporciona el WAR, pero no de las de otro plugin, y el WAR de la versión 15.11 ya no proporciona estas. Las clases de ``WEB-INF/lib`` se resuelven antes que las de ``WEB-INF/plugin``, por lo que incluir una biblioteca que el WAR no contiene no genera duplicados.
- Para saber si un plugin está afectado, compruebe si las clases que necesita están en los JAR de ``WEB-INF/lib`` de la versión 15.11. Un procesamiento que use una clase retirada falla en tiempo de ejecución, por ejemplo con ``NoClassDefFoundError``; los que no usan esas clases no se ven afectados.

Un plugin o una personalización que extienda ``PasswordHashHelper`` debe modificarse. Se eliminaron las constantes públicas ``BCRYPT_PREFIX`` y ``BCRYPT_MAX_PASSWORD_BYTES`` y los miembros protegidos ``getEncoders``, ``ID_BCRYPT``, ``parseBcryptCost``, ``resolveBcryptCost`` y ``getDummyBcryptHash``. Lo específico de BCrypt pasó a ``BcryptPasswordEncoder`` (que tiene ``MAX_PASSWORD_BYTES``), y la interfaz interna ``PasswordEncoder`` es ahora la interfaz pública ``org.codelibs.fess.crypto.password.PasswordEncoder`` (consulte :ref:`webapp-plugin-password-encoder`).

Plugins compilados para la versión 15.9
---------------------------------------

Los plugins compilados para la versión 15.9.0 se instalaron, arrancaron y se usaron para rastrear en el war de la versión 15.10 sin recompilarlos. Es el resultado de una comprobación, no una garantía de compatibilidad, y un plugin que usa clases de ``fess-crawler`` sigue teniendo que recompilarse, como se describe en "Cambios para desarrolladores de plugins".

Aun así, sustituya los plugins por las versiones de la 15.11 (consulte :ref:`upgrade-plugin-versions`). ``bin/fess-setup check`` informa del jar de un plugin de la 15.9.0 como FAIL ("built for another release") y remite a ``upgrade plugins``.

En particular, no conserve los jar de la 15.9.0 de ``fess-storage-s3`` y ``fess-storage-gcs``. Estos plugins de la 15.9.0 no devuelven un error cuando falla el listado del almacenamiento. Cuando no se puede acceder al almacenamiento, las credenciales son incorrectas o el cubo no existe, ``/api/admin/storage/list`` de la API de administración sigue respondiendo, por tanto, con una lista vacía correcta, ``{"items":[],"status":0}``. Los plugins de la 15.11 lanzan el fallo y la 15.11 lo convierte en una respuesta de error. Si se dejan los jar antiguos, esta mejora de la 15.11 no surte efecto.

Actualización de 15.8 a 15.11
=============================

Si actualiza desde 15.8, los cambios siguientes no son retrocompatibles. Si actualiza desde 15.7 o
anterior, también se aplican a usted: lea todas las secciones desde "Eliminación del OpenSearch
integrado" hasta "Aplicar los nuevos campos y la normalización de kana a un índice de documentos
existente" (el OpenSearch integrado, el motor de scripting, los plugins de S3 y SSO, el trabajo
Index Exporter, etc.) y, después, "Migración según la Funcionalidad" al final de esta página.

Eliminación del OpenSearch integrado
------------------------------------

Hasta 15.8, iniciar ``bin/fess`` sin definir ``SEARCH_ENGINE_HTTP_URL`` hacía que |Fess|
ejecutara un nodo OpenSearch dentro de su propia JVM. Esa configuración desaparece en 15.11: el
motor de búsqueda es siempre un servidor independiente.

``bin/fess.in.sh`` ahora establece ``SEARCH_ENGINE_HTTP_URL=http://localhost:9200`` de forma
predeterminada. |Fess| no se inicia si no hay ningún OpenSearch accesible.
``bin/fess-setup install opensearch`` instala uno (solo Linux y Windows; OpenSearch no publica
una versión para macOS, así que utilice Homebrew o Docker en ese caso).

|Fess| también necesita que ``FESS_DICTIONARY_PATH`` coincida con ``configsync.config_path`` en el
``opensearch.yml`` de ese OpenSearch; sin ello, |Fess| no puede crear sus índices. El
``bin/fess.in.sh`` de 15.11 (``bin\fess.in.bat`` en Windows) la establece por sí mismo cuando
``opensearch/`` dentro del directorio de |Fess| contiene exactamente un OpenSearch instalado por
``bin/fess-setup install opensearch``. Para cualquier otro OpenSearch, establézcala tal como se
describe en :doc:`install-linux` o :doc:`install-windows`.

También se han eliminado:

- el directorio ``es/`` (``es/modules``, ``es/plugins`` y ``es/data``)
- ``-Dfess.es.dir`` y ``SEARCH_ENGINE_HOME``
- ``bin/module.xml`` y ``bin/plugin.xml``
- los valores de reserva de las antiguas claves de configuración ``elasticsearch.*``

Un motor anterior a OpenSearch 3 también detiene el inicio, mientras que 15.8 registraba un error
y continuaba. Esas versiones no implementan la ordenación ``_shard_doc`` de la que dependen todas
las operaciones que recorren el conjunto completo de resultados, y por HTTP una solicitud así se
queda colgada en lugar de fallar.

.. warning::

   Los datos de índice de una instalación integrada no se pueden conservar. Construya un nuevo
   servidor OpenSearch externo, traslade la configuración con la página de copia de seguridad de
   la administración y vuelva a rastrear. La copia de seguridad incluye la configuración de
   rastreo, los usuarios y los registros; **no** contiene los documentos rastreados.

.. note::

   Dos cosas que debe saber al restaurar una copia de seguridad de 15.8 en el nuevo servidor 15.11:

   - Los trabajos solo se restauran si son más recientes que los del servidor. Por eso los trabajos
     incluidos que nunca editó en 15.8 conservan su versión JavaScript de 15.11. Un trabajo que editó
     o creó en 15.8 vuelve con el motor de scripts con el que se guardó, que es ``groovy`` en un
     trabajo incluido, y sin el plugin ``fess-script-groovy`` falla con ``groovy is not found``.
     Instale el plugin o pase esos trabajos a JavaScript; ambas opciones se describen en
     :ref:`upgrade-159-script-engine`.
   - Las contraseñas y los secretos almacenados en la autenticación web, la configuración de rastreo
     y la configuración de almacenes de datos están cifrados con ``app.cipher.key``. Defina el valor
     de la instalación antigua en el ``fess_config.properties`` del nuevo servidor, como se describe
     en :ref:`upgrade-159-carried-over-config`; de lo contrario, no se pueden descifrar.

El rastreador de Playwright pasa a un plugin
--------------------------------------------

El rastreador de Playwright, y los ejecutables de Node.js que utiliza, ya no forman parte de la
distribución. En ``fess-15.8.0.zip`` (457,1 MiB), el paquete de controladores de Playwright que
contenía los ejecutables de Node.js ocupaba 204,3 MiB.

Si alguna configuración de rastreo indica el cliente de Playwright, por ejemplo con
``client.crawlerClients=playwright:http://.*`` en sus parámetros de configuración, instale tanto
el plugin como Node.js. El plugin también puede instalarse desde la página
**Sistema > Plugin** de la pantalla de administración. ``bin/fess.in.sh`` detecta Node.js y
establece ``PLAYWRIGHT_NODEJS_PATH``.

::

    $ bin/fess-setup install plugin fess-crawler-playwright
    $ bin/fess-setup install nodejs

Sin el plugin, esa configuración se sigue rastreando, pero con el cliente HTTP normal, de modo
que el texto que solo genera JavaScript no se indexa. El trabajo de rastreo termina igualmente
con éxito y no se registra ninguna URL de fallo. En cada rastreo, ``fess-crawler.log`` registra
una advertencia por cada configuración de rastreo, con el nombre del plugin y los dos comandos
anteriores.

El plugin ``fess-thumbnail-playwright``, que genera miniaturas de páginas HTML con Playwright,
también se ejecuta sobre Node.js. Si lo utiliza, instale Node.js con
``bin/fess-setup install nodejs``; la misma instalación sirve a ambos plugins.

Si no utiliza ni el rastreador de Playwright ni el plugin ``fess-thumbnail-playwright``, no hay
nada que hacer.

Google Cloud Storage pasa a un plugin
-------------------------------------

El SDK de Google Cloud Storage ya no forma parte de la distribución, por lo que el rastreo de
``gcs://`` y el tipo de almacenamiento ``gcs`` provienen ahora del plugin ``fess-storage-gcs``.
Instálelo desde la página **Sistema > Plugin** de la pantalla de administración o con el
comando siguiente.

::

    $ bin/fess-setup install plugin fess-storage-gcs

``gcs`` también ha salido del valor distribuido de ``crawler.file.protocols``, que ahora es
``file,smb,smb1,ftp``; el plugin lo vuelve a añadir al instalarse. Hasta entonces, una
configuración de rastreo de archivos cuya ruta empieza por ``gcs:`` se registra como
advertencia y no rastrea nada. Una instalación que se actualiza conserva su propio
``crawler.file.protocols``, por lo que la ruta se sigue aceptando pero ningún cliente de
rastreo la atiende; en una instalación nueva ``gcs:`` no es un protocolo configurado, así que
la pantalla de administración rechaza guardar la ruta y una ruta guardada antes se lee como
ruta de archivo local. La página de almacenamiento también registra una advertencia y muestra
el fallo como un error con el nombre del plugin que hay que instalar, donde antes solo
mostraba una lista de archivos vacía.

Si no utiliza Google Cloud Storage, no hay nada que hacer. Amazon S3 y el almacenamiento
compatible con S3 han pasado a un plugin de la misma manera; consulte la sección
siguiente.

Amazon S3 pasa a un plugin
--------------------------

El SDK de AWS ya no forma parte de la distribución, por lo que el rastreo de ``s3://`` y los
tipos de almacenamiento ``s3`` y ``s3_compat`` provienen ahora del plugin
``fess-storage-s3``. Instálelo desde la página **Sistema > Plugin** de la pantalla de
administración o con el comando siguiente.

::

    $ bin/fess-setup install plugin fess-storage-s3

``s3`` también ha salido del valor distribuido de ``crawler.file.protocols``, que ahora es
``file,smb,smb1,ftp``; el plugin lo vuelve a añadir al instalarse. ``storage.type`` sigue
teniendo el valor predeterminado ``auto``, que se resuelve como S3 cuando no hay ningún
endpoint configurado, así que la página de almacenamiento de la pantalla de administración no
funciona hasta que se instala el plugin, aunque nunca haya indicado ``s3`` explícitamente. Sus
valores ``storage.*`` se conservan, porque están en ``WEB-INF/conf/system.properties``, y un
``crawler.file.protocols`` existente tampoco se sustituye en la actualización.

Si no utiliza Amazon S3 ni almacenamiento compatible con S3, no hay nada que hacer.

La autenticación SSO pasa a plugins
-----------------------------------

Ninguno de los cuatro autenticadores SSO forma parte ya de la distribución; cada valor de
``sso.type`` proviene ahora de su propio plugin, que incluye la biblioteca de identidad que
necesita: ``saml`` de ``fess-sso-saml``, ``spnego`` de ``fess-sso-spnego``, ``entraid`` (y el
antiguo ``aad``) de ``fess-sso-entraid`` y ``oic`` de ``fess-sso-oidc``. Fíjese en el último
par: el plugin se llama ``fess-sso-oidc`` mientras que el valor de ``sso.type`` sigue siendo
``oic``, el único lugar en el que ambos difieren. Instale el que utilice desde la página
**Sistema > Plugin** de la pantalla de administración o con el comando siguiente.

::

    $ bin/fess-setup install plugin fess-sso-saml

Sus valores de configuración se conservan, porque ``sso.type`` y las claves ``saml.*``,
``spnego.*``, ``entraid.*``, ``aad.*`` y ``oic.*`` están en
``WEB-INF/conf/system.properties``. Además, "Sistema" → "General" de la pantalla de
administración sigue ofreciendo los cuatro tipos y sigue mostrando sus ajustes, porque un
plugin no puede proporcionar un JSP, así que nada en esa pantalla indica que falte un plugin.

Hasta que se instala el plugin, una solicitud a ``/sso/`` se redirige de vuelta a la página de
inicio de sesión, que informa de que el inicio de sesión SSO ha fallado, y nadie puede iniciar
sesión mediante SSO. 15.11 registra en ``fess.log`` una advertencia con el nombre del componente
que ha buscado y el del plugin que lo proporciona, donde hasta 15.8 no se registraba nada en
ningún nivel.

El plugin ``oic`` es más estricto que el autenticador de 15.8. ``oic.token.server.url`` debe ser
HTTPS (``http`` solo para ``localhost``, ``127.x.x.x`` y ``::1``), se comprueban los claims
``aud`` y ``exp`` del ID Token, y ``iss`` se comprueba cuando se define la nueva clave
``oic.issuer``. Para más detalles, consulte :doc:`../config/sso-oidc`.

En 15.8, ``oic.token.server.url`` podía ser una URL ``http`` de cualquier host. En 15.11, ``http`` hacia el nombre de un servicio de Docker Compose (como ``http://keycloak:8080/...``) o un nombre de host interno se rechaza, aunque apunte a la misma máquina. El inicio de sesión falla y ``fess.log`` registra una advertencia que empieza por ``Failed to process the OpenID Connect callback: oic.token.server.url must be https``. Cambie el endpoint de token a una URL HTTPS antes de actualizar.

Además, defina ``oic.issuer`` con el valor ``issuer`` del documento Discovery del OP. Si no se define, ``iss`` no se comprueba y se registra una advertencia en el primer inicio de sesión tras el arranque. Definir ``oic.issuer`` no relaja la regla de HTTPS.

15.11 también comprueba el ``nonce`` del ID Token. Con cada solicitud de autorización se envía un ``nonce``, y el inicio de sesión se rechaza si el ID Token no contiene un claim ``nonce`` con el mismo valor. OpenID Connect Core exige que el OP devuelva el ``nonce``, pero un OP que no lo hace ya no se puede usar para iniciar sesión, y no existe ningún ajuste para desactivar esta comprobación. Antes de actualizar, compruebe que el OP que utiliza devuelve el claim ``nonce``. Un inicio de sesión que se había comenzado antes de actualizar el plugin falla una vez; repítalo.

Si no utiliza SSO, es decir, si ``sso.type`` es ``none`` o no está definido, no hay nada que
hacer.

.. _upgrade-159-script-engine:

El motor de scripting integrado pasa de Groovy a JavaScript
-----------------------------------------------------------

Hasta 15.8 el motor de scripting integrado era Groovy y ``job.default.script`` tenía el valor
predeterminado ``groovy``. En 15.11 el motor integrado es JavaScript y el valor predeterminado es
``javascript``. Groovy ya no está integrado: lo proporciona el plugin ``fess-script-groovy``, que
debe estar instalado para que un ``scriptType`` con valor ``groovy`` se pueda resolver.

Una actualización no cambia el motor almacenado con cada ajuste, y un ajuste guardado antes de 15.9
que no registra ningún motor cuenta como ``groovy``. Sin el plugin, deja de funcionar lo siguiente:

- Los trabajos programados guardados como ``groovy``. **Esto incluye los trabajos que creó el
  propio 15.8:** Default Crawler, Suggest Indexer, Config Reloader, Log Aggregator, Doc Purger y
  los demás trabajos incluidos están guardados como ``groovy``, y al iniciarse 15.11 solo añade los
  trabajos incluidos que todavía no existen, así que no los modifica. Cada uno de ellos falla cada
  vez que se ejecuta según su programación, de modo que Default Crawler deja de rastrear. La
  mayoría de los trabajos incluidos tienen desactivado "Registro", por lo que sus fallos no
  aparecen en el registro de trabajos, sino solo como advertencias ``Failed to execute job`` en
  ``fess.log``.
- Las configuraciones de rastreo web y de archivos con scripts de campo
  (``field.script.<nombre del campo>``) en "Parámetro de configuración". Todos los documentos de
  una configuración así fallan con una ``ScriptEngineException`` y se registran como URL de
  fallo, mientras que el propio trabajo de rastreo termina correctamente.
- Las configuraciones de almacén de datos con un "Script". Los valores que no son solo un nombre de
  parámetro no se pueden evaluar; consulte :doc:`../config/datastore/ds-overview`.
- Las reglas de impulso de documentos. Una regla así no impulsa nada.
- Los mapeos de rutas cuyo "Reemplazo" empieza por ``groovy:``. Un mapeo así no se aplica y las
  URL quedan sin cambios.

Después del primer inicio, busque en ``fess.log`` una advertencia que empiece por
``Settings use the script engine groovy, which is not registered``. |Fess| comprueba los ajustes
anteriores una vez al iniciarse e indica, para cada tipo, cuántos usan un motor que ningún plugin
proporciona. También menciona ``job.default.script`` cuando un ``fess_config.properties`` traído
de 15.8 sigue indicando ``groovy``; en ese caso, los trabajos creados después de la actualización
también usan Groovy (consulte :ref:`upgrade-159-carried-over-config`). Resuélvalo de una de estas
dos maneras:

- Instale el plugin y reinicie |Fess|. Los scripts de Groovy almacenados se ejecutan entonces sin
  cambios y la advertencia deja de registrarse. El plugin también puede instalarse desde
  "Sistema" → "Plugin" en la pantalla de administración.

  ::

      $ bin/fess-setup install plugin fess-script-groovy

- Pase cada ajuste a JavaScript. Primero reescriba la sintaxis que solo acepta Groovy y después
  seleccione JavaScript:

  - Trabajos programados: en "Sistema" → "Programador", cambie "Tipo de ejecución" a
    ``javascript``. Los scripts de los trabajos incluidos son JavaScript válido tal como están, con
    dos excepciones: Thumbnail Purger usa el literal ``long`` de Groovy ``1000L``, que JavaScript
    rechaza (escriba ``1000``), e Index Exporter necesita el cambio descrito en
    :ref:`upgrade-159-index-exporter`. Un literal de array de JavaScript se convierte
    automáticamente en un ``String[]`` de Java, por lo que se omiten las conversiones
    ``as String[]`` de la forma Groovy:

    ::

        return container.getComponent("crawlJob").logLevel("info").webConfigIds(["1", "2"]).fileConfigIds(["1"]).dataConfigIds([]).execute(executor);

  - Configuraciones de rastreo web y de archivos: añada ``config.script.type=javascript`` a
    "Parámetro de configuración".
  - Configuraciones de almacén de datos: añada ``script_type=javascript`` a "Parámetro".
  - Reglas de impulso de documentos: cambie "Tipo de Script" a ``javascript``.
  - Mapeos de rutas: empiece el "Reemplazo" por ``javascript:`` en lugar de ``groovy:``.
  - ``job.default.script``: establézcalo en ``javascript`` en un ``fess_config.properties``
    traído de 15.8.

``crawler.default.script`` se ha eliminado
------------------------------------------

``crawler.default.script`` ya no existe en ``fess_config.properties``. Elimínelo de su
configuración; un valor que permanezca con ese nombre no tiene ningún efecto.

El protocolo de rastreo ``storage`` se ha eliminado
---------------------------------------------------

``storage`` ya no se admite en ``crawler.file.protocols``; el valor incluido es
``file,smb,smb1,ftp``. Utilice ``s3`` en su lugar y cambie a una ruta ``s3:`` cualquier
configuración de rastreo de archivos cuya ruta empiece por ``storage:``. ``s3`` necesita el
plugin ``fess-storage-s3``.

.. _upgrade-159-index-exporter:

El trabajo Index Exporter hace referencia a un paquete eliminado
----------------------------------------------------------------

15.11 ya no incluye las clases ``org.opensearch``; los constructores de consultas que usan los
scripts de los trabajos están ahora en ``org.codelibs.fesen.opensearch``. El script que 15.8
guardó para el trabajo Index Exporter hace referencia a
``org.opensearch.index.query.QueryBuilders``, y la actualización no lo sustituye, así que el
trabajo falla incluso con ``fess-script-groovy`` instalado. El trabajo se distribuye desactivado y
sin programación, por lo que solo le afecta si lo ejecuta. Ábralo en "Sistema" → "Programador" y
cambie el paquete de su script por el de 15.11:

::

    return new org.codelibs.fess.job.IndexExportJob().query(org.codelibs.fesen.opensearch.index.query.QueryBuilders.matchAllQuery()).execute()

Cambie de la misma manera cualquier script propio que haga referencia a
``org.opensearch.index.query``. Consulte :doc:`../config/admin-index-export` para ver más ejemplos
de consultas.

.. _upgrade-159-carried-over-config:

Archivos de configuración traídos de 15.8
-----------------------------------------

El procedimiento ZIP del Paso 3 copia ``fess_config.properties`` y ``bin/fess.in.sh`` de la
instalación antigua, y una actualización RPM conserva un ``/etc/fess/fess_config.properties`` que
haya modificado (el archivo de 15.11 se coloca junto a él como ``fess_config.properties.rpmnew``).
Una actualización DEB hace lo mismo cuando conserva su versión al responder la pregunta (el archivo
de 15.11 se coloca junto a él como ``fess_config.properties.dpkg-dist``). En ambos casos, 15.11
funciona después con los valores de 15.8, incluidos aquellos cuyo valor distribuido cambió en 15.11.
Revise al menos las claves siguientes.

.. list-table::
   :header-rows: 1

   * - Clave
     - 15.8.0
     - 15.11
     - Efecto de conservar el valor de 15.8
   * - ``job.default.script``
     - ``groovy``
     - ``javascript``
     - Los trabajos creados en "Sistema" → "Programador" usan ``groovy`` de forma predeterminada y
       fallan sin el plugin ``fess-script-groovy``.
   * - ``job.template.script``
     - Forma Groovy con ``as String[]``
     - Forma JavaScript
     - Un trabajo creado a partir de una configuración de rastreo recibe un script de Groovy.
   * - ``crawler.file.protocols``
     - ``file,smb,smb1,ftp,storage,s3,gcs``
     - ``file,smb,smb1,ftp``
     - Una ruta que empieza por ``s3:`` o ``gcs:`` se sigue aceptando sin su plugin y se omite con
       una advertencia al rastrear. ``storage`` ya no se admite.
   * - ``search_engine.http.url``
     - ``http://localhost:9201``
     - ``http://localhost:9200``
     - Se usa cuando ``SEARCH_ENGINE_HTTP_URL`` no está definido, como en un ``bin/fess.in.sh``
       copiado de 15.8 en el que no lo definió. |Fess| busca entonces OpenSearch en el puerto 9201,
       el del OpenSearch integrado que 15.11 eliminó.
   * - ``jvm.crawler.options``, ``jvm.thumbnail.options``
     - ``-Djcifs.smb.client.*``, ``-Djcifs.smb1.smb.client.*``
     - ``-Djcifs.client.*``
     - Los tiempos de espera de SMB siguen con los valores predeterminados de jcifs; consulte
       :ref:`upgrade-159-jcifs`.
   * - ``response.headers``
     - Incluye la fila ``text/html=Content-Security-Policy: reflected-xss block``
     - Fila eliminada
     - La página de inicio de sesión, la interfaz de administración y las demás páginas que |Fess|
       genera por sí mismo se envían con un encabezado ``Content-Security-Policy: reflected-xss block``
       que ningún navegador reconoce, y la consola del navegador registra
       ``Unrecognized Content-Security-Policy directive 'reflected-xss'``. El encabezado no restringe
       nada. Elimine la fila, como se describe a continuación.
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - Un parámetro cuyo nombre termina en ``passphrase`` (por ejemplo, ``ssh.passphrase`` de una
       configuración de almacén de datos) se guarda en texto plano. Lo mismo ocurre con parámetros como ``client.proxyPassword`` o ``client.secretKey``, porque el patrón anterior distingue mayúsculas de minúsculas. Un valor guardado antes sigue en
       texto plano hasta que se vuelve a guardar el ajuste con el patrón de 15.11.
   * - ``index.backup.log.targets``
     - ``click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - ``chat_log.ndjson,click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - La página "Información del sistema" → "Copia de seguridad" no ofrece ``chat_log.ndjson``.
   * - ``index.export.exclude.fields``
     - ``cache``
     - ``cache,tag,content_chunk_vector``
     - El campo ``tag``, que contiene las etiquetas de usuario, y el campo ``content_chunk_vector``, que
       contiene los vectores de los fragmentos, no se excluyen de los archivos que escribe el trabajo Index Exporter.
   * - ``crawler.default.script``, ``theme.allowed.archive.extensions``,
       ``theme.assets.cache.max.age``, ``theme.assets.precompressed``,
       ``rag.chat.message.max.length``, ``supported.uploaded.js.extentions``,
       ``supported.uploaded.css.extentions``, ``supported.uploaded.media.extentions``,
       ``supported.uploaded.files``, ``online.help.name.design``
     - Presentes
     - Eliminadas
     - Ningún efecto; elimínelas.

El valor distribuido de ``response.headers`` contiene, de 15.0 a 15.8, la fila
``text/html=Content-Security-Policy: reflected-xss block``. ``reflected-xss`` era una directiva de un
borrador temprano de Content-Security-Policy que los navegadores ya no reconocen, por lo que el
encabezado no restringe nada y solo añade el error a la consola. 15.11 ya no distribuye la fila (las
filas ``X-XSS-Protection`` y ``X-Frame-Options`` no cambian), pero un ``response.headers`` traído de
15.8 la conserva. Elimine solo esa fila de ``response.headers`` en ``fess_config.properties``. El
``\n\`` al final de cada fila continúa el valor en la línea siguiente, así que al borrar la línea
completa las demás quedan intactas::

    text/html=Content-Security-Policy: reflected-xss block\n\

Si define ``response.headers`` con ``-Dfess.config.response.headers``, elimine la misma entrada de ese
valor.

A un ``bin/fess.in.sh`` copiado de 15.8 también le faltan dos cosas que sí tiene el archivo de
15.11. Deja ``SEARCH_ENGINE_HTTP_URL`` sin definir salvo que lo haya definido usted, mientras que
15.11 define ``http://localhost:9200``, y no busca el Node.js instalado con
``bin/fess-setup install nodejs``, por lo que los plugins de Playwright no encuentran Node.js a
menos que defina ``PLAYWRIGHT_NODEJS_PATH``.

En lugar de copiar cualquiera de los dos archivos entero, parta del archivo distribuido con 15.11 y
vuelva a aplicar los valores que haya cambiado. ``diff`` los muestra::

    $ diff /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/fess_config.properties
    $ diff /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/fess.in.sh

En una actualización RPM, compare de la misma manera ``/etc/fess/fess_config.properties`` con
``/etc/fess/fess_config.properties.rpmnew``, y en una actualización DEB con
``/etc/fess/fess_config.properties.dpkg-dist``. Un ``fess_config.properties`` que nunca editó se
sustituye por el archivo de 15.11 en una actualización DEB (consulte el Paso 3), así que se parte de
los valores de 15.11.

``app.cipher.key`` es un valor que siempre debe trasladar, aunque 15.11 no lo haya cambiado. Es la
clave que cifra las contraseñas y los secretos almacenados en los parámetros de la autenticación
web, de las configuraciones de rastreo y de las configuraciones de almacenes de datos. La instalación
que actualiza o en la que restaura debe usar la misma ``app.cipher.key`` que la instalación que guardó
los datos: traslade la clave junto con la copia de seguridad.

Si la instalación funciona con una clave distinta, por ejemplo porque tomó el
``fess_config.properties`` incluido o restauró una copia de seguridad en un servidor que usa otra
clave, los valores guardados no se pueden descifrar: ``fess-crawler.log`` registra una
``CipherFailureException`` y una configuración así no se rastrea.

Solo se omiten las configuraciones con un valor que no se puede descifrar; las demás configuraciones del mismo rastreo se indexan.
Cuando se omite una configuración de rastreo web o de archivos, el trabajo de rastreo falla después de rastrear las demás. Una
configuración de almacén de datos omitida no hace fallar el trabajo. En ambos casos, el registro de trabajos indica los nombres e
ID de las configuraciones omitidas. El mensaje de ``CipherFailureException`` indica
el tipo, el nombre y el ID de la configuración y la clave del parámetro que no se pudo descifrar, y señala que ``app.cipher.key`` puede ser
distinta de la clave con la que se guardó (no se muestran ni el valor cifrado ni la propia clave). Restablezca ``app.cipher.key`` a su valor original.

Para cambiar ``app.cipher.key`` a propósito, vuelva a introducir los secretos guardados después del
cambio. Abra desde su pantalla de edición cada configuración de rastreo web o de archivos, autenticación
web o de archivos y configuración de almacén de datos que contenga valores cifrados, y sustituya cada
valor de parámetro que empiece por ``{cipher}`` por su valor sin cifrar. Mientras quede alguno, el
guardado falla con "No se pudieron actualizar los datos." y ``Failed to decrypt a parameter: key=...``,
que indica la clave. En una autenticación web o de archivos, introduzca también de nuevo la contraseña:
la pantalla muestra el campo vacío con "La contraseña guardada no se pudo descifrar con el
app.cipher.key actual. Introduzca la contraseña de nuevo." Introduzca también de nuevo la contraseña del administrador LDAP
(la contraseña del DN de enlace) de la pantalla "General": se guarda cifrada, como un valor ``{cipher}``,
en ``system.properties``. Tras un guardado fallido, vuelva a abrir la
pantalla de edición en lugar de reenviar la página de error. |Fess| cifra los valores con la nueva clave
al guardar el ajuste, y el siguiente rastreo los descifra. El código de usuario de un usuario que ha iniciado sesión es su ID
de usuario cifrado con ``app.cipher.key``, por lo que tras el cambio los usuarios con sesión iniciada
reciben códigos de usuario nuevos; los datos registrados con los códigos antiguos, como los favoritos y
los registros de búsqueda, no quedan vinculados a los nuevos.

Edite los ajustes en el mismo lugar en lugar de eliminarlos y crearlos de nuevo. Una configuración de
rastreo creada de nuevo recibe un ID nuevo, mientras que sus autenticaciones web o de archivos y sus encabezados de solicitud, los trabajos programados que indican el ID y los documentos indexados (su
``config_id``) hacen referencia al ID anterior. Eliminar una configuración de rastreo web también elimina
sus autenticaciones y encabezados de solicitud.

.. note::

   |Fess| 15.9 también guarda el ``password`` de la autenticación web y de archivos cifrado con ``app.cipher.key``, por
   lo que ``fess_basic_config.bulk`` y ``fess_config.bulk`` de una copia de seguridad contienen los valores cifrados.
   Restaure una copia así en una instalación que use la misma ``app.cipher.key``; con una clave distinta, los rastreos
   que usan estas credenciales fallan con un error hasta que se configura la clave original. Una copia de seguridad
   creada antes de 15.9 las contiene en texto sin cifrar y sigue funcionando (consulte :doc:`../admin/backup-guide`).

.. _upgrade-159-jcifs:

Los tiempos de espera de SMB usan los nombres de propiedad de jcifs 3
---------------------------------------------------------------------

jcifs, la biblioteca que |Fess| utiliza para rastrear servidores de archivos SMB, cambió el nombre
de sus propiedades en la versión 3: ``jcifs.smb.client.*`` pasó a ser ``jcifs.client.*``, y los
nombres separados ``jcifs.smb1.smb.client.*`` para SMB1 se unificaron en las mismas propiedades.
Hasta 15.8, ``jvm.crawler.options`` y ``jvm.thumbnail.options`` seguían pasando los nombres
antiguos, que jcifs ignora, por lo que los rastreos SMB se ejecutaban con los valores
predeterminados de jcifs. 15.11 pasa los nombres nuevos:

::

    -Djcifs.client.responseTimeout=30000
    -Djcifs.client.soTimeout=35000
    -Djcifs.client.connTimeout=60000
    -Djcifs.client.sessionTimeout=60000

Por tanto, los tiempos de espera de conexión y de sesión surten efecto por primera vez y pasan del
valor predeterminado de jcifs de 35 segundos a 60 segundos: un rastreo espera ahora hasta 60
segundos a un servidor SMB que no responde. Los tiempos de espera de respuesta y de socket
coinciden con los valores predeterminados de jcifs, así que no cambian.

Si cambió estos tiempos de espera, cambie sus nombres en ambas opciones. Con los nombres antiguos
tampoco tenían efecto en 15.8. Un ``fess_config.properties`` traído de 15.8 conserva los nombres
antiguos y, con ellos, los valores predeterminados de jcifs.

Se han eliminado cuatro propiedades sin efecto
----------------------------------------------

Las siguientes claves ya no existen en ``fess_config.properties``. |Fess| nunca las leyó de ese
archivo, así que un valor que permanezca con estos nombres sigue sin tener efecto.

- ``theme.allowed.archive.extensions``
- ``theme.assets.cache.max.age``
- ``theme.assets.precompressed``
- ``rag.chat.message.max.length``

El límite que establece ``rag.chat.message.max.length`` sigue funcionando, pero se lee como
propiedad del sistema: defínalo en ``app/WEB-INF/conf/system.properties`` o con
``-Dfess.system.rag.chat.message.max.length``, como se describe en :doc:`../config/rag-chat`.

.. _upgrade-159-static-theme:

La pantalla de búsqueda es ahora un tema
-------------------------------------------------

La pantalla de búsqueda la sirve el tema ``standard``, incluido con |Fess|, salvo que se
seleccione otro tema. Esto se aplica a ``/``, ``/search``, ``/advance``, ``/help``, ``/profile``,
``/cache``, ``/chat`` y a las páginas de error. Hasta 15.8, estas páginas eran JSP salvo que se
hubiera configurado un tema predeterminado.

El cambio también se produce al actualizar. Una instalación 15.8 que nunca configuró un tema
predeterminado no tiene ``theme.default`` en ``system.properties``, así que después de la
actualización muestra el tema; no se escribe nada en la configuración ni se registra nada.
No existe ninguna configuración que recupere la pantalla de búsqueda JSP. Si había configurado un
tema predeterminado en 15.8, esa configuración se conserva; instale la versión para 15.11 del tema
(``bin/fess-setup install theme <name>``), porque un tema predeterminado que nombra un tema no
instalado recurre a ``standard`` con una advertencia en ``fess.log``.

Si modificó los JSP, el CSS o las imágenes de la pantalla de búsqueda, mediante "Diseño de página"
en la pantalla de administración o en un plugin de tema JAR, esos cambios ya no se muestran.
Aplíquelos en un tema: copie el tema incluido y modifique la copia, como se describe en
:ref:`theme-customize-bundled`, o instale un tema publicado desde "Sistema" > "Tema" en la pantalla
de administración o con ``bin/fess-setup install theme <name>``. Un aspecto distinto por host
virtual es ahora un tema con el nombre del host virtual; consulte
:doc:`../config/security-virtual-host`.

También desaparecieron estas dos funciones:

- La pantalla de inicio de sesión por host virtual. Hasta 15.8, al guardar "Sistema" > "General" se
  copiaban los JSP, incluida la pantalla de inicio de sesión, en ``WEB-INF/view/<nombre del host virtual>/``,
  y se podían editar por host virtual. 15.11 ya no crea esas copias. La pantalla de inicio de sesión
  (``/login/``) sigue siendo un JSP, pero todos los hosts virtuales muestran el mismo, el de
  ``WEB-INF/view/admin/login/``. Los JSP copiados anteriormente no se utilizan.
- Los plugins de tema JAR (``fess-theme-*``). Si instala uno, solo se coloca como un JAR de propósito
  general del tipo ``jar`` y no cambia ninguna pantalla. Los JAR que queden se pueden eliminar en la
  página "Sistema" > "Plugin" o con ``bin/fess-setup remove plugin <name>`` (consulte
  :doc:`../dev/theme-development`).

Si en 15.8 mostraba campos propios en los resultados de búsqueda JSP, añada los mismos campos a
``query.additional.api.response.fields`` además de a ``query.additional.response.fields``. El tema obtiene los resultados de búsqueda de ``/api/v2/search``. ``query.additional.response.fields``
solo añade los campos que se obtienen del motor de búsqueda, y esta API incluye en la respuesta únicamente
los campos enumerados en ``query.additional.api.response.fields`` (consulte :doc:`../config/search-advanced`).
Modifique también el tema para que muestre esos campos.

Lo que ven los clientes
~~~~~~~~~~~~~~~~~~~~~~~

Ahora los errores se devuelven en la propia URL solicitada y con el código de estado HTTP
real. Un navegador (una solicitud cuyo encabezado ``Accept`` incluye ``text/html``) recibe la página
de error del tema; cualquier otro cliente recibe un cuerpo ``text/plain`` de una línea (por ejemplo
``Not Found.`` para ``404``). Hasta 15.8, la mayoría de los errores respondían con una redirección
``302`` a una página ``/error/...`` que a su vez devolvía ``200``. Revise la monitorización, las
comprobaciones de estado y los clientes que siguen los encabezados ``Location`` o esperan URL
``/error/``.

.. list-table::
   :header-rows: 1

   * - Solicitud
     - Hasta 15.8
     - 15.11
   * - ``/go/`` sin un parámetro, o para un documento que no existe
     - ``200``, o ``302`` a ``/error/``
     - ``400`` o ``404``
   * - ``/thumbnail/`` sin un parámetro, para un documento desconocido o sin miniatura
     - ``200`` o ``302``
     - ``400`` o ``404``
   * - ``/sso/metadata`` y ``/sso/logout`` cuando el tipo de SSO configurado no los gestiona
     - ``302`` a ``/error/badrequest/``
     - ``400``
   * - ``/api/v1/*``, ``/json`` y cualquier URL desconocida
     - ``302`` a ``/error/notfound/``
     - ``404``
   * - Una excepción no capturada, también en la API de administración
     - ``302`` a ``/error/systemerror/``
     - ``500`` con el cuerpo ``System Error.`` (no JSON)
   * - Las propias ``/error/notfound/``, ``/error/badrequest/``, ``/error/systemerror/``
     - ``200``
     - ``404``, ``400``, ``500``

Con ``login.required=true``, las páginas de búsqueda ya no redirigen a un usuario anónimo. Devuelven
``200`` con el tema, que pide al usuario que inicie sesión, y en su lugar se rechazan los datos que
hay detrás: todos los endpoints de ``/api/v2/`` salvo ``/health``, ``/auth/*`` y ``/ui/config``,
incluido ``/api/v2/search``, responden ``401`` hasta que el usuario inicia sesión. ``/go/``,
``/thumbnail/`` y ``/osdd`` siguen redirigiendo al inicio de sesión. Una comprobación que espera una
redirección para una solicitud anónima a ``/`` debe comprobar en su lugar que ``/api/v2/search``
devuelve ``401``.

La pantalla de búsqueda también busca a través de ``/api/v2/search``, así que una búsqueda se
registra cuando se llama a esa API, no cuando se solicita ``/search``. Un cliente que no ejecuta
JavaScript recibe la página sin resultados.

El HTML de la pantalla de búsqueda lleva ``X-Frame-Options: DENY`` y un ``Content-Security-Policy`` con
``frame-ancestors 'none'``, por lo que ninguna otra página puede mostrarlo en un marco. La pantalla de
búsqueda JSP de la 15.8 enviaba ``X-Frame-Options: SAMEORIGIN`` (el valor por defecto de
``response.headers``) y podía mostrarse en un ``iframe`` de una página del mismo origen. Si incrustaba la
pantalla de búsqueda en un ``iframe`` del mismo origen, establezca ``theme.index.frame.ancestors`` en
``fess_config.properties`` (por defecto ``'none'``) en ``'self'``. Para incrustarla desde otro origen,
indique ese origen (consulte :doc:`../dev/theme-development`).

Se ha eliminado el editor de diseño de página
---------------------------------------------

[Sistema > Diseño de página] ya no forma parte de la pantalla de administración, por lo que los
archivos JSP, CSS e imágenes de la pantalla de búsqueda ya no se pueden editar desde allí. Para
cambiar el aspecto de la pantalla de búsqueda, utilice un tema (consulte
:ref:`theme-customize-bundled`).

También se han eliminado las siguientes claves de ``fess_config.properties``. Un valor que
permanezca con estos nombres no se utiliza.

- ``supported.uploaded.js.extentions``
- ``supported.uploaded.css.extentions``
- ``supported.uploaded.media.extentions``
- ``supported.uploaded.files``
- ``online.help.name.design``

Los roles ``admin-design`` y ``admin-design-view`` ya no otorgan ningún permiso. Un usuario que solo
tenga estos roles llega a la pantalla de búsqueda, y no a la de administración, al iniciar sesión.

``api.access.token.required`` se ha eliminado
---------------------------------------------

``api.access.token.required`` ya no existe en ``fess_config.properties``. Un valor que permanezca con
ese nombre no tiene ningún efecto, incluso en un ``fess_config.properties`` conservado de la 15.8.
Con ``true``, rechazaba toda solicitud a la API de un usuario que no hubiera iniciado sesión. Como
la pantalla de búsqueda ahora busca a través de ``/api/v2/search``, además habría mostrado a los
usuarios anónimos una pantalla de búsqueda sin resultados.

Una instalación que lo tenía en ``true`` responde ahora a las solicitudes a la API de usuarios
anónimos con los roles de invitado, igual que en la pantalla de búsqueda. Para impedir que los
usuarios anónimos busquen, establezca ``login.required=true``. Los tokens de acceso funcionan como
antes: una solicitud con un token de acceso registrado recibe los permisos de ese token, y una
solicitud con un token no registrado o caducado se rechaza.

.. _upgrade-159-api-requests:

Solicitudes que la API ahora rechaza
------------------------------------

La 15.11 rechaza las siguientes solicitudes, que la 15.8 aceptaba. Revise los clientes y scripts que escribió
para la 15.8. La API de administración responde a un rechazo con HTTP ``400`` y ``status`` ``1`` en el
cuerpo.

.. list-table::
   :header-rows: 1

   * - Solicitud
     - Hasta 15.8
     - 15.11
   * - ``/api/v2/search`` con ``facet.field`` o ``facet.query`` y un ``facet.size`` de ``0`` o menos, o un ``facet.size`` o ``facet.minDocCount`` que no es un entero
     - ``200``, pero con un resultado vacío: ``record_count`` es ``0`` y ``partial`` es ``true``
     - ``400`` (``invalid_request``). ``facet.size`` debe ser ``1`` o más
   * - ``track_total_hits=false``. Con ``query.track.total.hits`` en ``false``, afecta a todas las búsquedas
     - ``200``, pero sin resultados
     - Se rechaza la búsqueda (``/api/v2/search`` responde ``400`` con ``invalid_request``). ``true`` y los enteros positivos funcionan como antes
   * - Una entrada de los diccionarios ``mapping`` o ``kuromoji`` que repite una existente, creada o actualizada mediante la API de administración
     - Se guarda. Después falla la carga del diccionario, lo que puede dejar la búsqueda sin servicio
     - ``400``
   * - Una entrada del diccionario ``kuromoji`` cuyo ``token`` contiene un espacio, o cuyos ``segmentation`` y ``reading`` tienen un número distinto de partes separadas por espacios, creada o actualizada mediante la API de administración
     - Se guarda. La carga del diccionario falla del mismo modo
     - ``400``
   * - ``DELETE /api/admin/searchlist/doc/{doc_id}`` que no elimina nada: un ``doc_id`` que no existe, o un valor que no es un ``doc_id``, como el ``_id`` que muestra la lista de documentos
     - ``200`` (``status`` ``0``); el documento no se elimina
     - ``400``
   * - Un nombre de rol o de grupo en ``roles`` o ``groups`` de un usuario de la API de administración
     - Se guarda, pero el nombre no actúa como rol. Con algunos nombres falla la lectura del usuario
     - ``400``. Indique el ID del rol o del grupo (el ``id`` que devuelven ``GET /api/admin/role/settings`` y ``GET /api/admin/group/settings``)
   * - Un usuario de la API de administración cuya contraseña incumple la política de contraseñas (por ejemplo ``password.min.length``, por defecto ``8``); una creación sin contraseña; un ``confirm_password`` distinto de ``password``
     - Se guarda; el usuario puede iniciar sesión con esa contraseña
     - ``400``
   * - ``GET /api/admin/log/file/{id}`` con un nombre no permitido para un archivo de registro (por ejemplo, que no termine en ``.log`` o ``.log.gz``), o con un archivo que no está en el directorio de registros
     - Nombre no permitido: ``200`` con respuesta vacía
     - ``400``
   * - Una entrada del diccionario ``mapping`` sin ``output``, creada o actualizada mediante la API de administración
     - ``200`` (``id`` es ``0``); no se guarda nada
     - ``400``
   * - ``GET /api/admin/storage/list`` cuando no se puede acceder al almacenamiento, incluido el caso en que no hay instalado ningún plugin de cliente de almacenamiento
     - ``200`` (``status`` ``0``) con una lista vacía
     - ``400``. ``message`` indica la causa y, si falta el plugin, el plugin que debe instalarse
   * - Inicios de sesión fallidos repetidos en el formulario de inicio de sesión (``POST /login/login``) en poco tiempo, desde una misma dirección IP o para un mismo usuario desde una misma dirección IP
     - Sin límite
     - Al superar el límite por dirección o por usuario (``theme.api.login.rate.limit.per.ip.per.minute``, ``theme.api.login.rate.limit.per.user.per.minute``), los inicios de sesión posteriores desde esa dirección (con el límite por usuario: de ese usuario desde esa dirección) se rechazan durante ``theme.api.login.lockout.seconds`` segundos, incluso con credenciales correctas. La respuesta es el mismo error de inicio de sesión que con credenciales incorrectas. Los límites y el bloqueo se comparten con ``/api/v2/auth/login`` (consulte :doc:`../api/api-auth`). Detrás de un proxy inverso cuya dirección no figura en ``rate.limit.trusted.proxies``, todos los clientes se cuentan como una sola dirección, por lo que los fallos repetidos pueden bloquear a todos los usuarios. Añada la dirección del proxy a ``rate.limit.trusted.proxies`` (cuando ``X-Forwarded-For`` llega de un origen que no es de confianza, se registra una advertencia una sola vez en ``fess.log``).

Las filas de ``/api/v2/documents/all`` ya no llevan ``score``. Hasta la 15.8 cada documento tenía su
puntuación de búsqueda; la 15.11 recorre todo el resultado con un point in time y ``search_after``, que no
produce puntuación. ``/json?type=scroll`` y ``/api/v1/documents/all`` de los plugins de las API antiguas se
comportan igual. Un script que lea ``score`` debe tolerar que falte.

Las subidas de archivos de la API de administración (los seis diccionarios, ``badword``, ``elevateword`` y
``storage``) se aceptan con ``POST``. La documentación de la 15.8 indicaba ``PUT``, pero un ``PUT`` con
``multipart/form-data`` nunca entrega el archivo, así que tanto en la 15.8 como en la 15.11 falla con el
error de validación de que el archivo es obligatorio. Los endpoints ``PUT`` siguen existiendo; utilice
``POST`` para las subidas.

Los siguientes cambios no son rechazos, pero pueden afectar a los scripts y clientes de la API y de la pantalla de administración.

- Las solicitudes ``GET`` de las API de administración ``webauth`` y ``fileauth`` (``/api/admin/webauth/settings``, ``/api/admin/webauth/setting/{id}`` y los mismos endpoints de ``fileauth``) ya no devuelven la contraseña almacenada. Un ``PUT`` que omite la contraseña o la envía en blanco conserva la contraseña almacenada; una contraseña no vacía la sustituye.
- Un usuario con sesión iniciada se identifica por la sesión, no por un parámetro ``userCode`` ni una cookie que acompañe a la solicitud (por ejemplo, en la API de favoritos). Una solicitud anónima sigue usando el parámetro ``userCode`` o la cookie que lleva, pero un código que es el de un usuario con sesión iniciada se ignora y el cliente recibe un ID propio.
- «Eliminar todo» en las pantallas «Búsqueda» e «Información de rastreo» de la pantalla de administración requiere el rol de edición (``admin-searchlist``, ``admin-crawlinginfo``). La solicitud de un usuario que solo tiene el rol de visualización (el rol con el sufijo ``-view``) se rechaza.
- Si activó ``parameterKey``, ``headerKey`` o ``cookieKey`` en el componente ``roleQueryHelper`` de ``fess.xml`` pero no configuró ningún ``cipher``, y el indicador de cifrado (``encryptedParameterValue``, ``encryptedHeaderValue`` o ``encryptedCookieValue``) sigue en ``true``, su valor predeterminado, la 15.8 leía el valor como información de roles sin cifrar. La 15.11 ignora el valor y registra una advertencia una sola vez. Configure un ``cipher`` si los valores están cifrados, o ponga el indicador en ``false`` si deben llegar sin cifrar.
- Una solicitud cuyo ``Content-Type`` indica un juego de caracteres que la JVM no conoce (por ejemplo, ``charset=nope``) se trata como una solicitud sin juego de caracteres. Antes, ``/api/v2/search`` respondía ``500`` (``internal_error``).
- Cuando falla una carga o descarga mediante la API de administración del diccionario ``kuromoji``, ``mapping``, ``stemmeroverride`` o ``synonym``, el mensaje ahora nombra ese diccionario. En la 15.8 decía «protwords file» en todos ellos.

``search_engine.type=cloud`` está obsoleto
------------------------------------------

La versión 15.9 añade el valor ``vanilla`` a ``search_engine.type`` para un OpenSearch puro sin los plugins de CodeLibs (consulte :doc:`../config/search-engine-type`). ``cloud`` pasa a ser un alias obsoleto de ``vanilla``: sigue funcionando, pero |Fess| registra una advertencia al iniciarse. Cámbielo a ``vanilla`` cuando la instalación ya se ejecute con la 15.11. ``aws`` sigue funcionando como antes.

* ``vanilla`` requiere la 15.9. |Fess| 15.8 y anteriores no reconocen el valor, así que mantenga ``cloud`` mientras todavía pueda volver a la 15.8.
* Las definiciones de índice de ``aws`` y ``cloud`` se leen ahora de ``fess_indices/_vanilla/``. Los directorios ``fess_indices/_aws/`` y ``fess_indices/_cloud/`` incluidos ya no existen, y un directorio ``fess_indices/_aws/`` o ``fess_indices/_cloud/`` que usted haya añadido ya no se lee. Traslade sus cambios a ``fess_indices/_vanilla/``. Los índices ya existentes no se modifican.
* La configuración de sugerencias que la 15.8 guardó en el motor de búsqueda se migra automáticamente; no tiene que hacer nada.

El almacén de datos CSV interpreta los campos entrecomillados
-------------------------------------------------------------

El plugin ``fess-ds-csv`` de 15.11 interpreta las comillas de forma predeterminada. Un campo como
``"Yamada, Taro"`` es una sola columna, mientras que el plugin de 15.8.0 lo dividía en la coma.
Después de ``bin/fess-setup upgrade plugins``, revise las configuraciones de almacén de datos que
leen archivos CSV con campos entrecomillados. Para mantener el comportamiento de 15.8, añada
``quote_disabled=true`` a "Parámetro"; consulte :doc:`../config/datastore/ds-csv`, que también
describe qué ocurre con una comilla sin pareja.

.. _upgrade-reindex-new-fields:

Aplicar los nuevos campos y la normalización de kana a un índice de documentos existente
----------------------------------------------------------------------------------------

Al iniciarse, 15.11 añade campos nuevos a los índices de configuración, de registros y de usuarios.
En el índice de documentos añade únicamente el campo ``tag`` (``keyword``), que contiene las
etiquetas de usuario; el resto del mapeo y la configuración de análisis no cambian. Si sigue usando
un índice de documentos creado con 15.8 o anterior, los siguientes cambios de 15.11 no tienen efecto.

- **Propietario y último modificador de un archivo** (``owner``, ``last_modifier``): campos nuevos
  que indexan los rastreos del sistema de archivos, SMB y FTP. El índice de documentos existente no
  los define, por lo que el primer valor rastreado los mapea dinámicamente como ``text`` y las
  búsquedas como ``owner:alice`` o ``facet.field=owner`` no funcionan como se espera.
- **ETag** (``etag``): el campo en el que el rastreador guarda el ETag de una página rastreada, que
  15.11 devuelve como ``If-None-Match`` para no volver a obtener una página sin cambios. El índice de
  documentos existente tampoco lo define, por lo que se mapea dinámicamente como ``text`` en lugar
  del ``keyword`` no indexado incluido. Las solicitudes condicionales siguen funcionando con ese
  mapeo.
- **Normalización de variantes de kana y de guiones escritos en lugar de la marca de vocal larga**
  (por ejemplo, ``サ―バ－`` se trata como la misma palabra que ``サーバー``): las reglas están en la
  configuración de análisis del índice de documentos y en el diccionario ``mapping.txt``, por lo que
  un índice existente no las recibe.

Para aplicar ambos, habilite "Actualizar alias" y "Restablecer diccionarios" en "Información del
sistema" → "Mantenimiento" en la interfaz de administración y ejecute la "Reindexación". La
reindexación copia los documentos existentes a un índice nuevo, por lo que no es necesario volver a
rastrear.

.. warning::

   "Restablecer diccionarios" sobrescribe los diccionarios del lado de OpenSearch con los archivos de
   diccionario incluidos. Si ha editado sinónimos u otros diccionarios en "Diccionario" de la
   interfaz de administración, descárguelos antes y vuelva a aplicarlos después de la reindexación:
   elimine las entradas duplicadas o no válidas de los archivos descargados (consulte el Paso 7),
   cárguelos y, después, haga clic en [Recargar] en «Recargar índice de documentos» en "Información
   del sistema" → "Mantenimiento". Hasta que lo haga, los analizadores del índice de documentos
   siguen usando los diccionarios incluidos y un sinónimo restaurado no coincide, por mucho que
   espere. Un diccionario que se aplica al indexar también requiere volver a rastrear los
   documentos; consulte :ref:`dict-apply-changes`.

.. note::

   Los archivos indexados con 15.8 o anterior no tienen valores de propietario ni de último
   modificador. El rastreo incremental no vuelve a obtener los archivos sin cambios, así que, para
   añadir los valores, deshabilite temporalmente "Comprobar fecha de última modificación" en
   "Sistema" → "General" y rastree.


Migración según la Funcionalidad
================================

Si actualiza desde la versión 15.7 o anterior a la 15.11, es posible que deba realizar las
siguientes tareas según las funciones que utilice.

Si Utilizaba la Búsqueda Semántica
------------------------------------

El plugin ``fess-webapp-semantic-search``, que proporcionaba la búsqueda semántica en las
versiones 15.7 y anteriores, ya no es necesario (y queda obsoleto) porque se integró en el
núcleo en la versión 15.8. Debe eliminar el plugin, eliminar ``-Dfess.semantic_search.*`` y
``-Drank.fusion.searchers=default,semantic``, y separar el antiguo ingest pipeline. Consulte
:ref:`semantic-search-migration` (:doc:`../config/search-semantic`) para conocer el
procedimiento.

Si Utilizaba el Modo de Búsqueda IA (Chat RAG)
-----------------------------------------------------

A partir de la versión 15.6, la función del modo de búsqueda IA (chat RAG) se separó en
plugins independientes, como ``fess-llm-ollama``, ``fess-llm-openai`` y ``fess-llm-gemini``.
Instale el plugin correspondiente al proveedor que utilice desde "Sistema" → "Plugin" en la
pantalla de administración. La versión 15.9 añade además ``fess-llm-bedrock`` para Amazon Bedrock.

Si Utilizaba SPNEGO (Autenticación Integrada de Windows)
--------------------------------------------------------

A partir de la versión 15.8, un inicio de sesión SPNEGO se rechaza cuando el reino Kerberos del
principal del cliente difiere del reino del servidor. Si sus usuarios inician sesión desde un
dominio secundario de un árbol de dominios de AD o desde un bosque de confianza, indique esos
reinos, separados por comas, en ``spnego.allowed.realms`` desde "Sistema" → "General" en la
pantalla de administración o en ``app/WEB-INF/conf/system.properties``. De lo contrario, los
usuarios que podían iniciar sesión hasta la versión 15.7 son rechazados con
``Kerberos realm is not allowed``. Consulte :doc:`../config/sso-spnego` para conocer más
detalles.

Además, en la versión 15.8 los valores predeterminados definidos en el código de
``spnego.allow.unsecure.basic`` y ``spnego.allow.localhost`` cambiaron de ``true`` a ``false``.
Una instalación en la que estas claves no estén presentes en
``app/WEB-INF/conf/system.properties`` adopta el comportamiento más estricto al actualizar. En
particular, con ``spnego.allow.unsecure.basic=false`` la biblioteca SPNEGO solo ofrece la
autenticación básica en las solicitudes en las que ``HttpServletRequest#isSecure()`` devuelve
``true``, por lo que, detrás de un proxy inverso que termina TLS y reenvía la solicitud por HTTP,
los clientes que antes recurrían a la autenticación básica ya no pueden iniciar sesión. En ese
caso, establezca ``tomcat.secure=true`` en ``tomcat_config.properties``; consulte
:doc:`../config/sso-spnego` para conocer más detalles.

.. warning::

   Un valor predeterminado definido en el código solo se aplica mientras la clave está ausente, y
   "Sistema" → "General" de la pantalla de administración escribe todas las claves ``spnego.*``
   cada vez que se guarda. Por lo tanto, una instalación en la que alguna vez se pulsó Actualizar
   en esa pantalla con la versión 15.7 sigue teniendo almacenados
   ``spnego.allow.unsecure.basic=true`` y ``spnego.allow.localhost=true``, y actualizar a 15.11 no
   la refuerza: mantiene el comportamiento permisivo de forma silenciosa y 15.11 solo registra una
   advertencia en ``fess.log`` al inicializar SPNEGO. Abra "Sistema" → "General" (o edite
   ``system.properties``) y desactive ambas opciones de forma deliberada.
   ``spnego.allow.localhost=true`` es la más peligrosa de las dos: la biblioteca SPNEGO autentica
   las solicitudes procedentes del mismo host como el usuario del sistema operativo del servidor,
   sin ninguna verificación de Kerberos, lo que resulta inseguro detrás de un proxy inverso
   situado en el mismo host.

.. _upgrade-159-saml:

Si Utilizaba la Autenticación SAML (SSO)
----------------------------------------

A partir de la versión 15.8, |Fess| vincula cada respuesta SAML al identificador de la
AuthnRequest que envió, por lo que el SSO iniciado por el IdP (no solicitado) ya no funciona. Un
inicio de sesión que comienza en un icono de |Fess| dentro de un portal del IdP, como el panel de
Okta o el portal "Mis aplicaciones" de Microsoft Entra ID, no tiene ninguna AuthnRequest con la
que emparejarse y se rechaza. Hasta la versión 15.7 funcionaba porque |Fess| devolvía al IdP la
respuesta que no podía emparejar y el IdP entregaba de inmediato una aserción solicitada. Si
coloca un icono en el lado del IdP, haga que apunte al endpoint ``/sso/`` de |Fess| para que el
inicio de sesión lo inicie el SP.

Además, el IdP devuelve la aserción mediante un POST entre sitios, por lo que
``tomcat.sameSiteCookies`` debe establecerse en ``none`` en ``tomcat_config.properties``. Con el
valor predeterminado ``lax`` que se incluye, la cookie de sesión no se envía en esa solicitud y el
inicio de sesión SAML no puede completarse. Este archivo se encuentra en ``lib/classes/`` en el
paquete ZIP y en ``/etc/fess/`` en los paquetes DEB/RPM, y es necesario reiniciar |Fess| tras el
cambio. Los navegadores solo aceptan ``none`` en una cookie que además tenga el atributo
``Secure``, por lo que |Fess| debe servirse mediante HTTPS. Hasta la versión 15.7, esta
configuración incorrecta no producía un error claro, sino un bucle interminable de redirecciones
al IdP, así que compruebe el ajuste incluso en un sitio que parecía funcionar; en la versión 15.11
falla una sola vez en lugar de entrar en bucle. Consulte :doc:`../config/sso-saml` para conocer
más detalles.

Si Utilizaba Microsoft Entra ID (Azure AD)
------------------------------------------

A partir de la versión 15.8, el modo de respuesta solicitado al endpoint de autorización es
``query`` por defecto, en lugar de ``form_post``. Hasta la versión 15.7 el callback se devolvía
como un POST entre sitios, y con el valor por defecto de |Fess| ``tomcat.sameSiteCookies = lax``
la cookie de sesión no se envía en esa solicitud, por lo que era necesario
``tomcat.sameSiteCookies = none``. Si estableció ``none`` únicamente por ese motivo, puede volver
al valor por defecto. Para mantener el comportamiento anterior, establezca
``entraid.response.mode=form_post`` y conserve ``tomcat.sameSiteCookies = none``. Los navegadores
solo aceptan ``none`` en una cookie que además tenga el atributo ``Secure``, por lo que esa vía
también exige servir |Fess| mediante HTTPS.

A partir de la versión 15.8, |Fess| también resuelve la pertenencia a grupos y roles del usuario
en segundo plano una vez completado el inicio de sesión, en lugar de bloquear el inicio de sesión
a la espera de Microsoft Graph. Hasta que la resolución termina — o si no se completa del todo —,
el usuario solo tiene su propio permiso a nivel de usuario y lo que aporten
``entraid.default.groups`` y ``entraid.default.roles``. Si no se ha configurado ninguno de los
dos —el valor por defecto que se incluye—, una búsqueda hecha en esa ventana no devuelve ningún
documento, porque una configuración de rastreo creada con los valores por defecto que se incluyen
concede ``{role}guest`` y un usuario con la sesión iniciada no tiene ese rol. Mientras la
resolución está en curso, la pantalla de búsqueda lo indica, y muestra otro mensaje distinto si no
se completó del todo: la resolución solo se considera correcta si han tenido éxito tanto la
consulta de pertenencias directas como el recorrido de los grupos anidados. La resolución se
reintenta cada vez que se renueva el token de acceso, y un éxito posterior hace desaparecer el
mensaje, por lo que un fallo no es definitivo en una sesión que dura más que el token; para
reintentarlo de inmediato, cierre la sesión y vuelva a iniciarla. Consulte
:doc:`../config/sso-entraid` para conocer más detalles.

Una consecuencia de resolver en segundo plano: hasta que la resolución llega, los roles resueltos
del usuario todavía no se conocen. Por eso, un administrador es redirigido a la pantalla de
búsqueda en lugar de al panel de administración, y si abre una página del panel de administración
durante esa ventana vuelve a la pantalla de búsqueda. La ventana dura hasta aproximadamente un
segundo de retardo de planificación más las propias llamadas a Microsoft Graph — una para las
pertenencias directas y luego una más por cada uno de esos grupos para recorrer los grupos
anidados, emitidas una tras otra con la caché fría —, por lo que crece con el número de grupos a
los que pertenece el usuario. En esa ventana el acceso solo se deniega, nunca se concede, y no
hace falta ninguna configuración para superarla: la autorización se evalúa de nuevo en cada
solicitud de la misma sesión, así que una vez terminada la resolución las pantallas de
administración se abren con normalidad, sin volver a iniciar sesión.

.. warning::

   No acorte esa ventana poniendo el rol de administrador de |Fess| en ``entraid.default.roles``.
   Esa propiedad es un valor global único que |Fess| aplica a todos los usuarios de Entra ID al
   iniciar sesión y vuelve a aplicar en cada resolución posterior, por lo que concedería a todos
   los usuarios del inquilino permisos permanentes de administrador de |Fess|.

Si Utilizaba LDAP / Active Directory
------------------------------------

A partir de 15.8, el nombre de permiso de un grupo o rol es el valor del RDN de la entrada y no un
fragmento del texto del DN. Por tanto, un grupo cuyo CN contiene un carácter que el DN escapa --la
coma es el caso habitual-- obtiene un nombre de permiso distinto al de 15.7.

.. list-table::
   :header-rows: 1

   * - DN de la entrada del grupo
     - Nombre de permiso hasta 15.7
     - Nombre de permiso en 15.11
   * - ``CN=Sales\, EMEA,CN=Users,...``
     - ``2Sales``
     - ``2Sales, EMEA``
   * - ``CN=Sales\, APAC,CN=Users,...``
     - ``2Sales``
     - ``2Sales, APAC``

Hasta 15.7, varios grupos que coincidían hasta la coma se reducían a un mismo nombre de permiso, de
modo que los miembros de ``Sales, EMEA`` y ``Sales, APAC`` podían leer los documentos del otro grupo
y los del grupo ``Sales``. En 15.11 cada uno obtiene su propio nombre de permiso y ese acceso entre
grupos no se produce.

A cambio, **los documentos indexados con el nombre de permiso antiguo dejan de ser visibles para los
miembros de ese grupo**. Si la configuración de permisos de un rastreo contiene un nombre de permiso
antiguo, actualícelo al nuevo y vuelva a rastrear (o reindexar). Si no utiliza ningún grupo cuyo CN
contenga una coma u otro carácter escapado, ningún nombre de permiso cambia.

Cambio en ``ldap.role.search.user.enabled``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Hasta 15.7, el permiso derivado del nombre de usuario (``role.search.user.prefix`` seguido del
nombre de usuario) se concedía incluso con ``ldap.role.search.user.enabled=false``. A partir de 15.8
la opción surte efecto y el permiso no se concede cuando está desactivada.

En una instalación que la tenga en ``false``, los usuarios pierden tras la actualización el permiso
que lleva su propio nombre, por lo que los documentos asignados a un usuario concreto dejan de
aparecer para ese usuario. Para mantener el comportamiento anterior, restaure el valor
predeterminado ``true``.

Si Había Modificado las Claves de Configuración de /api/v2
----------------------------------------------------------

En 15.8.0, cuatro claves de configuración perdieron su prefijo ``api.v2.``. Sus valores, valores
predeterminados y comportamiento no cambian, pero **no se conserva ningún alias retrocompatible**:
una configuración que permanezca con su nombre antiguo se ignora sin ninguna advertencia y se
aplica el valor predeterminado incluido.

.. list-table::
   :header-rows: 1

   * - Hasta 15.7
     - 15.8.0 en adelante
     - Valor predeterminado
   * - ``api.v2.chat.stream.keepalive.interval.ms``
     - ``api.chat.stream.keepalive.interval.ms``
     - ``15000``
   * - ``api.v2.param.max.length``
     - ``api.param.max.length``
     - ``1000``
   * - ``api.v2.param.max.array.size``
     - ``api.param.max.array.size``
     - ``100``
   * - ``api.v2.click.max.rt``
     - ``api.click.max.timestamp``
     - ``9999999999999``

Si estableció alguna de ellas en ``fess_config.properties`` o como argumento de JVM
``-Dfess.config.<clave>``, cámbieles el nombre. Solo se ven afectadas las configuraciones
explícitas; una instalación que nunca las modificó no requiere ninguna acción.

La primera clave controla con qué frecuencia se envía una trama de keep-alive mientras
``POST /api/v2/chat/stream`` espera al modelo, por lo que el modo de búsqueda IA es donde se
nota una configuración perdida. La última clave también se renombró por precisión: limita el
valor ``rt`` que puede llevar un registro de clic, que es una marca de tiempo y no un tiempo de
respuesta.


.. _upgrade-plugin-versions:

Actualización de la Versión de los Plugins
---------------------------------------------

Los plugins instalados en ``app/WEB-INF/plugin/`` deben reemplazarse por los correspondientes a
la versión de |Fess|. ``bin/fess-setup upgrade plugins`` lo hace para todos los plugins
instalados: instala la versión compilada para este |Fess| y elimina la anterior. Después, reinicie
|Fess|. A continuación, ``bin/fess-setup check`` informa sobre OpenSearch, sus plugins y los
plugins de |Fess| instalados, y termina con el código 1 cuando algo va mal. No lee
``bin/fess.in.sh``, ``/etc/sysconfig/fess`` ni ``/etc/default/fess``, así que, cuando OpenSearch no
está en ``http://localhost:9200``, indique ``--url`` o defina ``SEARCH_ENGINE_HTTP_URL`` en el shell
que lo ejecuta; de lo contrario, informa de que el motor no es accesible.

::

    $ bin/fess-setup upgrade plugins
    $ bin/fess-setup check

``upgrade plugins`` solo trata los plugins que ya están instalados. Instale con
``bin/fess-setup install plugin``, como se indica en las secciones anteriores, los plugins que
sustituyen a partes eliminadas de la distribución en 15.9, como ``fess-script-groovy``.

Si utiliza ``FESS_PLUGINS`` en la versión Docker, actualice la parte de la versión, por ejemplo a
``fess-ds-wikipedia:15.11.0``.

Procedimientos de Reversión
=============================

Si la actualización falla, puede revertir con los siguientes procedimientos.

Paso 1: Detención de la Nueva Versión
--------------------------------------

Versión RPM/DEB::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Versión ZIP (Linux / macOS)::

    $ kill <fess_pid>
    $ kill <opensearch_pid>

Con el paquete ZIP para Windows, presione ``Ctrl+C`` en las consolas donde se ejecutan ``fess.bat`` y OpenSearch. Si registró la nueva versión como servicio de Windows, ejecute ``bin\service.bat stop`` y ``bin\service.bat remove`` en el directorio nuevo.

Paso 2: Restauración de la Versión Antigua
-------------------------------------------

Restaure los archivos de configuración y datos desde el respaldo.

En la versión ZIP, utilice tal cual el directorio anterior a la actualización. Los archivos de configuración solo se copiaron al directorio nuevo, por lo que los del directorio antiguo siguen sirviendo (para OpenSearch, consulte el Paso 3).
Si eliminó el directorio antiguo, vuelva a extraer el ZIP de la versión antigua en la misma ruta y restaure los archivos de configuración que respaldó en el Paso 1. Si había añadido plugins o temas, vuelva a instalar las versiones correspondientes a la versión antigua.
Si utiliza un servicio de Windows, vuelva a registrarlo ejecutando ``bin\service.bat install`` en el directorio antiguo.

Para la versión RPM/DEB::

    $ sudo rpm -Uvh --oldpackage --nodeps fess-<old-version>.rpm

O::

    $ sudo dpkg -i fess-<old-version>.deb

.. note::

   ``--nodeps`` es necesario para el RPM. El paquete 15.8.0 requiere los usuarios y grupos ``fess`` y
   ``opensearch``, y sin esa opción ``rpm`` rechaza la reversión con ``Failed dependencies:
   group(fess) is needed by fess-15.8.0``.

.. warning::

   El paquete DEB 15.8.0 no registra ``/etc/fess/*`` como conffile, por lo que ``dpkg -i`` sobrescribe
   los archivos que haya editado, como ``/etc/fess/fess_config.properties``, sin conservar una copia.
   Restáurelos desde el respaldo que hizo en el Paso 1.

En la versión RPM/DEB, al reinstalar el paquete antiguo los JAR de plugins de 15.11 permanecen en ``/usr/share/fess/app/WEB-INF/plugin``, y el |Fess| antiguo no funciona con ellos (por ejemplo, ``/api/v1`` responde ``500``). Para 15.9 o 15.10, ejecute ``sudo /usr/share/fess/bin/fess-setup upgrade plugins`` antes de iniciar |Fess|, lo que restablece los plugins correspondientes a esa versión. El comando se detiene en un plugin que no tenga ninguna release para la versión antigua y deja los siguientes en 15.11, así que elimine antes los JAR de esos plugins. Las versiones anteriores no tienen ``fess-setup``: elimine los JAR de 15.11 e instale de nuevo los plugins.

.. _upgrade-1510-rollback-5xx:

.. warning::

   **Elimine 5xx de la lista de estados de las URL de fallo antes de iniciar la versión antigua.**
   La versión 15.11 incluye ``crawler.failure.url.status.codes`` con el valor ``404,403,410,401,5xx``. Las
   versiones |Fess| 15.9.0 y anteriores leen cada entrada de esta lista como un número, así que, con un
   ``fess_config.properties`` que contiene ``5xx``, lanzan una ``NumberFormatException`` por cada página
   rastreada, y todas las páginas, incluso las que se obtuvieron correctamente, se registran como URL de
   fallo (el registro muestra la ``NumberFormatException``). Abra el ``fess_config.properties`` que usa la
   versión antigua (``/etc/fess/fess_config.properties`` en RPM/DEB, ``app/WEB-INF/classes/fess_config.properties``
   en ZIP), elimine ``5xx`` para que la línea sea ``crawler.failure.url.status.codes=404,403,410,401`` (el
   valor de 15.9) y elimínelo también del argumento de JVM ``-Dfess.config.crawler.failure.url.status.codes``
   si lo ha definido. Hágalo antes de iniciar |Fess|; un cambio solo surte efecto tras reiniciar. Un archivo
   que restaure desde la copia de seguridad hecha antes de la actualización contiene el valor de 15.9 y no
   necesita cambios.

.. _upgrade-1510-rollback-opensearch:

Paso 3: Restauración de Datos
------------------------------

.. warning::

   **Si antes de la actualización el directorio de diccionarios estaba fuera del directorio de configuración de OpenSearch, vuelva a la versión de OpenSearch que usaba antes, no a la 3.8.0 o posterior.** Las guías de la 15.7 y anteriores situaban ``configsync.config_path`` bajo el directorio de datos, por lo que esto afecta a las instalaciones hechas según ellas, y entonces prevalece sobre cualquier otra versión de OpenSearch que indique este procedimiento. OpenSearch 3.8.0 y posteriores rechazan los archivos situados fuera de su directorio de configuración, por lo que los índices que usan los diccionarios quedan en rojo tras restaurarlos allí (``Resource path must be inside config directory``).

   Si conservó el OpenSearch anterior tal como estaba, con su directorio de datos, vuelva a iniciarlo: no hace falta restaurar. En caso contrario, dé al OpenSearch anterior, con los plugins de su versión, un directorio de datos vacío y devuelva ``configsync.config_path`` a su valor anterior. Al vaciar el directorio de datos se eliminan los archivos de diccionario, y un índice restaurado sin ellos queda en rojo, así que antes de restaurar cópielos de nuevo desde donde los movió la actualización. Si cambió diccionarios después de la actualización, tome en su lugar los archivos de una copia de seguridad hecha antes de ella. En la versión RPM/DEB::

       $ sudo mkdir -p /var/lib/opensearch/data/config
       $ sudo cp -a /etc/opensearch/dictionary/. /var/lib/opensearch/data/config/
       $ sudo chown -R opensearch:opensearch /var/lib/opensearch/data

   En la versión ZIP, copie ``config/dictionary/`` del OpenSearch más nuevo. Después restaure como se describe a continuación.

.. warning::

   **Tras una actualización desde 15.10.x, conserve OpenSearch 3.10.1**, que 15.10 también usa: déjelo como
   está y restaure la copia de seguridad que hizo antes de la actualización como se describe a continuación.

   **Tras una actualización desde 15.9 o anterior, vuelva también a OpenSearch 3.9.x; los datos de OpenSearch 3.10.1 no se pueden llevar hacia atrás.**
   OpenSearch 3.9.0 no arranca con un directorio de datos que un nodo 3.10.1 haya abierto (termina con
   ``IndexFormatTooNewException``), y una instantánea tomada con 3.10.1 no se puede restaurar en 3.9.x
   (``the snapshot was created with OpenSearch version [3.10.1] which is higher than the version of
   this node``). Vuelva al estado anterior a la actualización de esta manera:

   1. Detenga OpenSearch 3.10.1.
   2. Instale OpenSearch 3.9.x, la versión que usaba su |Fess| antiguo (3.9.0 para 15.9.0), y sus cuatro
      plugins compilados para la misma versión (las URL de :ref:`Paso 4: Actualización de OpenSearch <upgrade-opensearch>` con ``3.9.0`` en
      lugar de ``3.10.1``; elimine antes los plugins de otra versión), con un **directorio de datos
      vacío**. No copie los datos de 3.10.1. Conserve el directorio de diccionarios y
      ``configsync.config_path`` como estaban, en la misma ruta absoluta.
   3. Inicie OpenSearch 3.9.x y restaure la instantánea que tomó antes de la actualización (consulte
      "Paso 1: Respaldo de Datos") como se describe a continuación, incluida la eliminación del
      índice que el plugin creó al arrancar (``configsync``).

   Se observó que |Fess| 15.9.0 ejecutado contra un OpenSearch 3.10.1 que se deja en su sitio arranca y
   busca después de restaurar la instantánea en él, pero no es una combinación compatible.

   En la versión Docker, tras una actualización desde 15.9 o anterior, se aplica lo mismo: los volúmenes en los que OpenSearch 3.10.1 ha escrito no
   se pueden reutilizar con 3.9.0. Inicie un nodo 3.9.0 nuevo con volúmenes vacíos y restaure la
   instantánea, o restaure el archivo de los volúmenes tomado antes de la actualización, como se
   muestra a continuación.

.. note::

   En la versión ZIP, si apartó el directorio principal antiguo de OpenSearch con el procedimiento "mantenga el directorio principal de OpenSearch en su ruta anterior" del Paso 4, al devolverlo a su ruta original se vuelve al OpenSearch y a los datos anteriores a la actualización (en ese caso no es necesario restaurar ninguna instantánea).
   Detenga OpenSearch 3.10.1 y ejecute lo siguiente::

       $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
       $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
       $ mv $OLD /path/to/opensearch-3.10.1
       $ mv /path/to/opensearch-3.9.0-orig $OLD

Restaure desde instantánea. OpenSearch debe estar en ejecución y |Fess| detenido:

1. Inicie OpenSearch::

       $ sudo systemctl start opensearch.service

   En la versión ZIP, inícielo con ``bin/opensearch -d`` en el directorio de OpenSearch (``bin\opensearch.bat`` en Windows).

   Antes de eliminar nada, compruebe que el snapshot existe y que su ``state`` es ``SUCCESS``. En un OpenSearch donde el repositorio no esté registrado (por ejemplo, con un directorio de datos vacío), regístrelo primero (consulte "Paso 1: Respaldo de Datos")::

       $ curl "http://localhost:9200/_snapshot/fess_backup/snapshot_1?pretty"

2. Una instantánea no se puede restaurar sobre un índice que existe, así que elimine antes todos los
   índices de |Fess|, incluidos los creados después de la actualización (por ejemplo, con la
   reindexación) y el índice ``configsync`` que crea el plugin de OpenSearch. Si elimina solo los
   índices que están en la instantánea, un índice creado por la reindexación se queda, ``fess.search``
   apunta a dos índices y 15.8.0 no se inicia::

       $ curl "http://localhost:9200/_cat/indices/fess*,configsync?h=index"
       $ curl -X DELETE "http://localhost:9200/<index name>"

   Ejecute el segundo comando para cada índice que liste la primera.

3. Restaure la instantánea indicando los índices que se van a restaurar::

       $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" \
           -H 'Content-Type: application/json' \
           -d '{"indices":"fess*,.fess*,configsync,.configsync*","include_global_state":false}'

   Una instantánea tomada como en el Paso 1 contiene todos los índices del clúster, incluidos índices de sistema de plugins de OpenSearch como ``.plugins-ml-config`` o ``.opensearch-sap-log-types-config``. Un índice así está abierto en el clúster en ejecución, por lo que una restauración sin el ajuste ``indices`` se rechaza con ``cannot restore index [<index>] because an open index with same name already exists``. Con el ajuste solo se restauran los índices de |Fess| y el índice ``configsync``.

.. note::

   El directorio de diccionarios debe existir como antes (``configsync.config_path``, con los
   archivos de diccionario). En una máquina que lo haya perdido, la restauración termina, pero los
   índices que usan los diccionarios se quedan en rojo.

O restaure el directorio desde el respaldo (use el nombre del archivo que creó en el Paso 1). Compruebe primero el archivo y continúe solo si este comando muestra una ruta que empiece por ``var/lib/opensearch/nodes/`` (use sus propias rutas si son distintas)::

    $ sudo gzip -t /backup/opensearch-data-<YYYYMMDD>.tar.gz && sudo tar tzf /backup/opensearch-data-<YYYYMMDD>.tar.gz | grep -m 1 var/lib/opensearch/nodes/

Después, restáurelo::

    $ sudo systemctl stop opensearch
    $ sudo find /var/lib/opensearch -mindepth 1 -delete
    $ sudo tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /
    $ sudo systemctl start opensearch

``old-opensearch`` es el OpenSearch de la versión de la que hizo la copia de seguridad. Si apartó el directorio principal antiguo de OpenSearch, siga la nota anterior y omita esta restauración de directorios.

En la versión ZIP (Linux / macOS), detenga OpenSearch y restaure de la siguiente manera::

    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ rm -rf /path/to/old-opensearch/data /path/to/old-opensearch/config/dictionary
    $ tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /path/to/old-opensearch

Con el paquete ZIP para Windows, detenga OpenSearch y restaure de la siguiente manera::

    C:\> robocopy C:\backup\opensearch-data-<YYYYMMDD> C:\path\to\old-opensearch\data /MIR
    C:\> robocopy C:\backup\opensearch-dictionary-<YYYYMMDD> C:\path\to\old-opensearch\config\dictionary /MIR

En la versión Docker, vuelva al archivo Compose de la versión anterior y restaure el contenido
de los volúmenes::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu \
        sh -c "rm -rf /data/* && tar xzf /backup/search01-data-backup.tar.gz -C /"
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   Los datos de configuración descargados desde la pantalla de administración pueden reimportarse
   desde la función de carga en la página "Información del sistema" → "Copia de seguridad" después
   de iniciar |Fess|. Solo se pueden cargar archivos ``*.bulk``, archivos ``*.properties`` que
   comiencen con ``system``, archivos ``*.xml`` que comiencen con ``gsa``, archivos ``*.json`` que
   comiencen con ``fess`` y archivos ``*.json`` que comiencen con ``doc``, y solo un archivo por
   operación. Los archivos ``*.ndjson``, como los registros de búsqueda, no se aceptan y producen
   un error.

.. warning::

   Cargar ``fess.json`` y ``doc.json`` sobrescribe los propios archivos de definición de índice
   incluidos con |Fess|. Si después de la actualización carga la versión antigua de ``fess.json``
   o ``doc.json``, se perderán la configuración y el mapeo del índice de la nueva versión. No los
   cargue salvo con fines de reversión.

.. note::

   El archivo ``system.properties`` cargado se lee únicamente en memoria y no se escribe en disco.
   Por lo tanto, su contenido se pierde al reiniciar |Fess|. Para restaurarlo de forma fiable,
   coloque directamente el archivo respaldado en su ubicación correspondiente (``app/WEB-INF/conf/``
   en la versión ZIP, ``/etc/fess/`` en la versión RPM/DEB) antes de iniciar el servicio.

.. note::

   La importación se ejecuta de forma asíncrona y la pantalla solo muestra que se inició el
   proceso. Para confirmar si realmente se completó con éxito, consulte ``fess.log``.

.. warning::

   15.11 escribe un campo numérico ``password_changed_at`` (la hora del cambio de contraseña) en el documento de usuario (índice ``fess_user``) cuando se crea un usuario y cuando se cambia su contraseña. Las versiones 15.9 y anteriores, incluida la 15.9.0 publicada, no pueden leer este campo. Si las inicia con un índice que aún contiene un usuario creado o con la contraseña cambiada en 15.11, el inicio de sesión de ese usuario y la lista de usuarios de la API de administración fallan con HTTP 500 (``ClassCastException``). Una instantánea tomada antes de la actualización y restaurada en el Paso 3 no contiene esos usuarios. En caso contrario, elimine los usuarios creados o modificados en 15.11 y créelos de nuevo, o elimine ``password_changed_at`` del índice de usuarios antes de la reversión.

Paso 4: Inicio y Verificación del Servicio
-------------------------------------------

Versión RPM/DEB::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

En la versión ZIP (Linux / macOS), inicie OpenSearch y después |Fess| en el directorio antiguo::

    $ /path/to/old-opensearch/bin/opensearch -d
    $ /path/to/old-fess/bin/fess -d

Con el paquete ZIP para Windows, ejecute ``bin\opensearch.bat`` de OpenSearch y después ``bin\fess.bat`` en el directorio antiguo (``bin\service.bat start`` en el caso de un servicio de Windows).

Verifique el funcionamiento y confirme que volvió a la normalidad.

Preguntas Frecuentes
====================

P: ¿Se puede actualizar sin tiempo de inactividad?
---------------------------------------------------

R: La actualización de |Fess| requiere la detención del servicio. Para minimizar el tiempo de inactividad, considere:

- Verificar los procedimientos con anticipación en un entorno de prueba
- Hacer el respaldo con anticipación
- Asegurar suficiente tiempo de mantenimiento

P: ¿Es necesario actualizar también OpenSearch?
------------------------------------------------

R: Cada versión de |Fess| se publica para una versión específica de OpenSearch.
|Fess| 15.11 es compatible con OpenSearch 3.10.1. No comprueba en qué versión 3.x de OpenSearch se
ejecuta cuando arranca, pero cualquier otra versión, 3.9.0 por ejemplo, no es compatible.
Los plugins de OpenSearch para |Fess|, como ``opensearch-analysis-fess``, deben coincidir exactamente con
la versión de OpenSearch; por lo tanto, si actualiza OpenSearch, actualice también los plugins a la
versión correspondiente (3.10.1).

Tenga en cuenta que |Fess| 15.11 requiere el plugin k-NN y siempre envía
``knn.derived_source.enabled`` en la configuración del índice. Con un OpenSearch antiguo, la
creación de nuevos índices fallará, por lo que en la práctica es necesario actualizar OpenSearch.
Para más detalles, consulte el Paso 4.

P: ¿Es necesario recrear el índice?
------------------------------------

R: Para una actualización de versión menor de |Fess| (15.x → 15.11) en la que no se utilice la
búsqueda por vector de chunks, generalmente no es necesario. El índice existente puede seguir
utilizándose tal cual, y como ``content_chunker.enabled`` y otras opciones similares están
deshabilitadas de forma predeterminada, el comportamiento no cambia.

En los siguientes casos sí es necesario recrear el índice y reindexar:

- **Si habilita recién la búsqueda por vector de chunks (búsqueda semántica)**: el índice
  existente no adopta el nuevo mapeo, por lo que la reindexación es obligatoria. Para más
  detalles, consulte :ref:`semantic-search-migration` (:doc:`../config/search-semantic`).
- **Si actualiza desde 14.x**: dado que OpenSearch pasa de la serie 2.x a la 3.x (actualización
  de versión principal), se recomienda recrear el índice.
- **Si usa la búsqueda por propietario o la normalización de kana con un índice de documentos creado
  con 15.8 o anterior**: se necesita una reindexación. Consulte :ref:`upgrade-reindex-new-fields`.

.. warning::

   Las operaciones que crean un índice nuevo (incluida la reindexación) fallarán en un OpenSearch
   sin el plugin k-NN. Consulte las notas del Paso 4.

P: Después de la actualización, no se muestran los resultados de búsqueda
--------------------------------------------------------------------------

R: Verifique lo siguiente:

1. Verifique que OpenSearch esté en ejecución
2. Verifique que exista el índice (``curl http://localhost:9200/_cat/indices``)
3. Vuelva a ejecutar el rastreo

Próximos Pasos
==============

Una vez completada la actualización:

- :doc:`run` - Verificación de inicio y configuración inicial
- :doc:`security` - Revisión de configuración de seguridad
- :doc:`../config/search-semantic` - Configuración y pasos de migración de la búsqueda por
  vector de chunks (búsqueda semántica)
- Verifique las notas de lanzamiento para nuevas funciones
