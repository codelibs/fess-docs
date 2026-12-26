================================
Configuración de Puerto y Red
================================

Descripción General
===================

Esta sección describe la configuración relacionada con la red en |Fess|.
Abarca configuraciones de conexión de red como cambios de números de puerto, configuración de proxy y configuración de comunicación HTTP.

Configuración de Puertos Utilizados
====================================

Puertos Predeterminados
-----------------------

|Fess| utiliza los siguientes puertos por defecto.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Servicio
     - Número de Puerto
   * - Aplicación Web |Fess|
     - 8080
   * - OpenSearch (HTTP)
     - 9200
   * - OpenSearch (Transport)
     - 9300

Cambio de Puerto de la Aplicación Web |Fess|
---------------------------------------------

Configuración en Entorno Linux
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Para cambiar el número de puerto en Linux / macOS, establezca ``FESS_PORT`` cerca del principio de ``bin/fess.in.sh``.

::

    FESS_PORT=8080

Por ejemplo, para usar el puerto 80:

::

    FESS_PORT=80

.. note::
   Para usar números de puerto inferiores a 1024, se requieren privilegios de root o la configuración de permisos apropiada (CAP_NET_BIND_SERVICE).

Configuración mediante Variables de Entorno
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

También puede especificar el número de puerto mediante una variable de entorno.

::

    export FESS_PORT=8080

.. warning::
   La variable de entorno ``FESS_PORT`` solo está disponible en Linux / macOS. En Windows, edite ``-Dfess.port`` directamente en ``bin\fess.in.bat``.

Para Paquetes RPM/DEB
~~~~~~~~~~~~~~~~~~~~~~

Para paquetes RPM edite ``/etc/sysconfig/fess``, para paquetes DEB edite ``/etc/default/fess``.

::

    FESS_PORT=8080

Configuración en Entorno Windows
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

En entornos Windows, edite ``bin\fess.in.bat``.

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.port=8080

Al Registrar como Servicio de Windows
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Si utiliza el registro como servicio en entorno Windows, cambie también la configuración de puerto en ``bin\service.bat``.
Consulte :doc:`setup-windows-service` para más detalles.

Configuración de Ruta de Contexto
----------------------------------

Si publica |Fess| en un subdirectorio, puede configurar la ruta de contexto.

En Linux:

::

    export FESS_CONTEXT_PATH=/search

En Windows, edite ``-Dfess.context.path`` directamente en ``bin\fess.in.bat``.

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.context.path=/search

Con esta configuración, podrá acceder mediante ``http://localhost:8080/search/``.

.. warning::
   La variable de entorno ``FESS_CONTEXT_PATH`` solo está disponible en Linux / macOS. En Windows, edite ``bin\fess.in.bat`` directamente.
   En un servicio de Windows registrado con ``service.bat``, tiene prioridad ``-Dfess.context.path`` de ``FESS_PARAMS``, así que edite también ``service.bat`` y vuelva a registrar el servicio.

.. warning::
   Si cambia la ruta de contexto, también debe configurar apropiadamente las rutas de los archivos estáticos.

Configuración de Proxy
======================

Descripción General
-------------------

Al rastrear sitios externos desde dentro de una intranet o al acceder a APIs externas,
las comunicaciones pueden ser bloqueadas por un firewall.
En tales entornos, es necesario configurar la comunicación a través de un servidor proxy.

Configuración de Proxy para el Rastreador
------------------------------------------

Configuración Básica
~~~~~~~~~~~~~~~~~~~~

En la configuración de rastreo de la pantalla de administración, especifique los parámetros de configuración de la siguiente manera.

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

Configuración de Proxy con Autenticación
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Si el servidor proxy requiere autenticación, agregue lo siguiente.

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

Exclusión de Hosts Específicos del Proxy
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

La configuración de proxy del rastreador no soporta nonProxyHosts.
Para excluir hosts específicos del proxy, utilice la variable de entorno ``FESS_NON_PROXY_HOSTS``.
Esta configuración se convierte en la propiedad del sistema Java ``http.nonProxyHosts`` y se aplica a toda la comunicación HTTP de |Fess|.

::

    FESS_NON_PROXY_HOSTS="localhost|*.local|192.168.*"

Configuración de Proxy Predeterminado del Rastreador
-----------------------------------------------------

Para establecer un proxy predeterminado cuando ``client.proxyHost`` no se especifica en las configuraciones individuales de rastreo, configure en ``fess_config.properties``.
Esta configuración se aplica al proxy predeterminado del rastreador, así como a la comunicación HTTP de la integración con LLM y a las descargas de plugins. Sin embargo, no se aplica a la comunicación de algunas bibliotecas de Java, como la autenticación SSO. Para aplicar un proxy a toda la aplicación |Fess| (incluida la autenticación SSO), utilice las variables de entorno descritas más adelante (``FESS_PROXY_HOST``, etc.).

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

.. warning::
   Las contraseñas se almacenan sin cifrar. Configure los permisos de archivo apropiados.

.. note::
   Las configuraciones ``http.proxy.*`` no se aplican a la autenticación SSO, etc. Para usar un proxy en toda la aplicación |Fess|, incluida la autenticación SSO (comunicación HTTP a nivel de toda la JVM), defina las variables de entorno ``FESS_PROXY_HOST`` y ``FESS_PROXY_PORT``. Para más detalles, consulte «Configuración de Proxy mediante Variables de Entorno» más adelante.

Configuración de Proxy mediante Variables de Entorno
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Cuando las bibliotecas Java como la autenticación SSO necesitan usar un proxy, debe configurarlo mediante variables de entorno.
Estas variables de entorno se convierten en propiedades del sistema Java (``http.proxyHost``, ``https.proxyHost``, etc.).

::

    FESS_PROXY_HOST=proxy.example.com
    FESS_PROXY_PORT=8080
    FESS_NON_PROXY_HOSTS="localhost|*.local|192.168.*"

Para paquetes RPM, configure en ``/etc/sysconfig/fess``. Para paquetes DEB, configure en ``/etc/default/fess``.

Para indicar los hosts que se excluyen del proxy con la versión ZIP en Windows, añada la siguiente línea al final de ``bin\fess.in.bat``. El valor contiene ``|``, así que enciérrelo entre comillas.

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|*.local|192.168.*"

Si ejecuta |Fess| como servicio de Windows, vuelva a registrarlo después del cambio con ``bin\service.bat remove`` y ``bin\service.bat install``.

.. note::
   Las configuraciones ``http.proxy.*`` en ``fess_config.properties`` se utilizan para el proxy predeterminado del rastreador, así como para la integración con LLM y las descargas de plugins. Para usar un proxy en toda la aplicación |Fess|, incluida la autenticación SSO (comunicación HTTP a nivel de toda la JVM), defina las variables de entorno anteriores.

Configuración de Comunicación HTTP
===================================

Límites de Carga de Archivos
-----------------------------

Puede limitar el tamaño de carga de archivos desde la pantalla de administración.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Elemento de Configuración
     - Descripción
   * - ``http.fileupload.max.size``
     - Tamaño máximo de carga de archivo (predeterminado: 262144000 bytes = 250MB)
   * - ``http.fileupload.threshold.size``
     - Tamaño umbral para mantener en memoria (predeterminado: 262144 bytes = 256KB)
   * - ``http.fileupload.max.file.count``
     - Número de archivos que se pueden cargar a la vez (predeterminado: 10)

Ejemplo de configuración en ``fess_config.properties``:

::

    http.fileupload.max.size=524288000
    http.fileupload.threshold.size=524288
    http.fileupload.max.file.count=20

Configuración de Conexión de OpenSearch
----------------------------------------

Puede configurar la URL de conexión de OpenSearch y el intervalo de comprobación de estado (heartbeat).

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Elemento de Configuración
     - Descripción
   * - ``search_engine.http.url``
     - URL de OpenSearch (predeterminado: http://localhost:9200). La variable de entorno ``SEARCH_ENGINE_HTTP_URL`` tiene prioridad (véase más abajo).
   * - ``search_engine.heartbeat_interval``
     - Intervalo de verificación de estado (milisegundos, predeterminado: 10000)

Cambio de Destino de Conexión de OpenSearch
--------------------------------------------

La URL a la que se conecta |Fess| se especifica con la variable de entorno
``SEARCH_ENGINE_HTTP_URL``. Tiene prioridad sobre ``search_engine.http.url`` de
``fess_config.properties``. El ``bin/fess.in.sh`` de la versión ZIP y el archivo
de entorno de las versiones RPM/DEB asignan a esta variable
``http://localhost:9200`` de forma predeterminada, por lo que cambiar
``search_engine.http.url`` no cambia el destino de la conexión. La versión ZIP
en Windows no lee esta variable.

Dónde se establece depende del tipo de instalación:

- Versión ZIP: edite la línea ``SEARCH_ENGINE_HTTP_URL`` de
  ``bin/fess.in.sh`` o exporte ``SEARCH_ENGINE_HTTP_URL`` en el entorno que
  inicia |Fess| (consulte :doc:`../install/install-linux`).
- Versiones RPM/DEB: ``SEARCH_ENGINE_HTTP_URL`` en ``/etc/sysconfig/fess`` (RPM)
  o ``/etc/default/fess`` (DEB).
- Docker: la variable de entorno del contenedor ``SEARCH_ENGINE_HTTP_URL``
  (consulte :doc:`../install/install-docker`).
- Versión ZIP en Windows: la línea ``-Dfess.search_engine.http_address`` de
  ``bin\fess.in.bat`` (consulte :doc:`../install/install-windows`).

::

    SEARCH_ENGINE_HTTP_URL=http://opensearch-cluster.example.com:9200

Conexión a Múltiples Nodos
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Para conectarse a varios nodos de OpenSearch, separe las URL con comas. Si
algunos de los nodos están detenidos, |Fess| se conecta a los restantes.

::

    SEARCH_ENGINE_HTTP_URL=http://node1:9200,http://node2:9200,http://node3:9200

Configuración de Conexión SSL/TLS
----------------------------------

Para conectarse a OpenSearch mediante HTTPS, especifique una URL ``https://``
de la misma manera que arriba:

::

    SEARCH_ENGINE_HTTP_URL=https://opensearch.example.com:9200

Configure el certificado de la CA y las credenciales en
``fess_config.properties``:

::

    search_engine.http.ssl.certificate_authorities=/path/to/ca.crt
    search_engine.username=admin
    search_engine.password=admin_password

.. note::
   Para verificar certificados, especifique la ruta al certificado CA en ``certificate_authorities``.

Configuración de Host Virtual
==============================

Descripción General
-------------------

Puede diferenciar los resultados de búsqueda según el nombre de host con el que se accede a |Fess|.
Consulte :doc:`security-virtual-host` para más detalles.

Configuración Básica
--------------------

Configure los hosts virtuales desde la interfaz de administración «Sistema > General» (``virtual.host.headers``). Especifique un host virtual por línea con el formato ``Host:nombredehost[:puerto]=nombredehostvirtual``. El valor predeterminado está vacío (sin definir) y la función de host virtual está deshabilitada.

::

    Host:search1.example.com=site1
    Host:search2.example.com=site2

.. note::
   El valor de ``virtual.host.headers`` NO es una lista de nombres de encabezado como ``X-Forwarded-Host,Host``. Cada línea describe una correspondencia con el formato ``NombreDeEncabezado:ValorDeEncabezado=nombredehostvirtual``. Para el formato detallado y las restricciones, consulte :doc:`security-virtual-host`.

Integración con Proxy Inverso
==============================

Ejemplo de Configuración de Nginx
----------------------------------

::

    server {
        listen 80;
        server_name search.example.com;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_set_header X-Forwarded-Host $host;
        }
    }

Ejemplo de Configuración de Apache
-----------------------------------

::

    <VirtualHost *:80>
        ServerName search.example.com

        ProxyPreserveHost On
        ProxyPass / http://localhost:8080/
        ProxyPassReverse / http://localhost:8080/

        RequestHeader set X-Forwarded-Proto "http"
        RequestHeader set X-Forwarded-Host "search.example.com"
    </VirtualHost>

Terminación SSL/TLS
-------------------

Ejemplo de configuración para terminación SSL/TLS en el proxy inverso (Nginx):

::

    server {
        listen 443 ssl http2;
        server_name search.example.com;

        ssl_certificate /path/to/cert.pem;
        ssl_certificate_key /path/to/key.pem;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto https;
            proxy_set_header X-Forwarded-Host $host;
        }
    }

.. note::
   Pasar el encabezado ``X-Forwarded-Proto`` no cambia el esquema que |Fess| usa para construir URL absolutas (por ejemplo, en el documento de descripción de OpenSearch y en el destino de SAML). El esquema lo determina la configuración del conector. Configure ``tomcat.secure=true``, ``tomcat.scheme=https`` y ``tomcat.proxyPort=443`` en ``tomcat_config.properties`` (están comentadas de forma predeterminada), haga que el proxy inverso pase sin cambios el encabezado ``Host`` original y reinicie |Fess|.

Configuración de Firewall
==========================

Apertura de Puertos Necesarios
-------------------------------

Para hacer |Fess| accesible desde el exterior, abra los siguientes puertos.

**Ejemplo de configuración de iptables:**

::

    # Aplicación Web Fess
    iptables -A INPUT -p tcp --dport 8080 -j ACCEPT

    # Para acceso HTTPS (vía proxy inverso)
    iptables -A INPUT -p tcp --dport 443 -j ACCEPT

**Ejemplo de configuración de firewalld:**

::

    # Aplicación Web Fess
    firewall-cmd --permanent --add-port=8080/tcp
    firewall-cmd --reload

Configuración de Grupo de Seguridad (Entornos en la Nube)
----------------------------------------------------------

En entornos de nube como AWS, GCP, Azure, abra los puertos apropiados
con grupos de seguridad o ACLs de red.

Configuración recomendada:

- Entrada: Puertos 80/443 (vía proxy inverso HTTP)
- Puerto 8080 restringido solo para acceso interno
- Puertos 9200/9300 de OpenSearch restringidos solo para acceso interno

Solución de Problemas
======================

No se Puede Acceder Después de Cambiar el Puerto
-------------------------------------------------

1. Verifique que haya reiniciado |Fess|.
2. Verifique que el puerto correspondiente esté abierto en el firewall.
3. Verifique errores en el archivo de registro (``fess.log``).

No se Puede Rastrear a Través del Proxy
----------------------------------------

1. Verifique que el nombre de host y puerto del servidor proxy sean correctos.
2. Si el servidor proxy requiere autenticación, configure el nombre de usuario y contraseña.
3. Verifique que los intentos de conexión queden registrados en los registros del servidor proxy.
4. Verifique que la configuración de ``nonProxyHosts`` sea apropiada.

No se Puede Conectar a OpenSearch
----------------------------------

1. Verifique que OpenSearch esté en ejecución.
2. Verifique que la configuración de ``search_engine.http.url`` sea correcta.
3. Verifique la conexión de red: ``curl http://localhost:9200``
4. Verifique errores en los registros de OpenSearch.

No Funciona Correctamente al Acceder Vía Proxy Inverso
-------------------------------------------------------

1. Verifique que el encabezado ``X-Forwarded-Host`` esté configurado correctamente.
2. Verifique que el encabezado ``X-Forwarded-Proto`` esté configurado correctamente. Este encabezado por sí solo no cambia el esquema de las URL absolutas que construye |Fess|; también se necesitan ``tomcat.secure``, ``tomcat.scheme`` y ``tomcat.proxyPort`` (consulte la nota de la sección de terminación SSL/TLS anterior).
3. Verifique que la ruta de contexto esté configurada correctamente.
4. Verifique errores en los registros del proxy inverso.

Información de Referencia
==========================

- :doc:`setup-memory` - Configuración de Memoria
- :doc:`setup-windows-service` - Configuración de Servicio de Windows
- :doc:`security-virtual-host` - Configuración de Host Virtual
- :doc:`crawler-advanced` - Configuración Avanzada del Rastreador
- `OpenSearch Configuration <https://opensearch.org/docs/latest/install-and-configure/configuration/>`_
