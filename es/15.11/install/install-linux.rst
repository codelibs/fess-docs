========================================================
Instalación en Linux (Procedimientos Detallados)
========================================================

Esta página describe los procedimientos de instalación de |Fess| en entornos Linux.
Es compatible con los formatos de paquete ZIP, RPM y DEB.

.. note::

   |Fess| no incluye un motor de búsqueda. Se requiere un servidor OpenSearch, que los
   pasos siguientes configuran.

Requisitos Previos
===================

- Cumplir con los requisitos del sistema descritos en :doc:`prerequisites`
- Java 21 instalado
- OpenSearch 3.10.1 disponible (o nueva instalación)

Selección del Método de Instalación
=====================================

En entornos Linux, puede seleccionar entre los siguientes métodos de instalación:

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - Método
     - Entorno Recomendado
     - Características
   * - ZIP
     - Entornos que ejecutan |Fess| desde el directorio que elija, sin gestor de paquetes
     - Expandible en cualquier directorio (no incluye unidad de systemd)
   * - RPM
     - Sistemas basados en RHEL, CentOS, Fedora
     - Gestión de servicios posible con systemd
   * - DEB
     - Sistemas basados en Debian, Ubuntu
     - Gestión de servicios posible con systemd

Configuración del Sistema para Ejecutar OpenSearch
=====================================================

Para que OpenSearch funcione de manera estable en Linux, configure los siguientes parámetros del kernel y límites de recursos.
Estos son necesarios principalmente para la versión TAR.GZ (cuando OpenSearch se instala manualmente).
En las versiones RPM / DEB, los paquetes de OpenSearch y |Fess| configuran el número de descriptores de archivo, entre otros, a través de systemd, pero dado que ``vm.max_map_count`` es una configuración del kernel del lado del host, verifíquela con cualquiera de los dos métodos.

Número Máximo de Mapas de Memoria Virtual
--------------------------------------------

Dado que OpenSearch utiliza numerosos mapas de memoria, configure ``vm.max_map_count`` en ``262144`` o más.

Para configurarlo de forma temporal::

    $ sudo sysctl -w vm.max_map_count=262144

Para configurarlo de forma permanente::

    $ echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
    $ sudo sysctl -p

Número de Descriptores de Archivo
--------------------------------------------

Cuando ejecute OpenSearch manualmente (versión TAR.GZ), configure el límite superior del número de descriptores de archivo del usuario que ejecuta OpenSearch en ``65535`` o más.

Agregue lo siguiente a ``/etc/security/limits.conf`` (reemplace ``opensearch`` por el nombre del usuario que ejecuta OpenSearch)::

    opensearch  -  nofile  65535

.. note::

   En las versiones RPM / DEB, esta configuración no es necesaria, ya que el límite superior del número de descriptores de archivo se establece en la definición del servicio systemd.

Instalación con Versión ZIP
=================================

Paso 1: Instalación de OpenSearch
------------------------------------

.. important::

   Instale y ejecute OpenSearch con un usuario normal, no como ``root``: OpenSearch se niega a
   iniciarse como ``root``. Ejecute también ``bin/fess-setup`` con ese usuario, para que los
   archivos que extrae pertenezcan a ese usuario. Consulte :doc:`run` si ya se ha rechazado un
   inicio como ``root``.

.. tip::

   ``bin/fess-setup``, incluido con |Fess|, realiza los pasos 1 a 3 siguientes en una sola orden.
   Descarga y extrae OpenSearch en ``opensearch/`` dentro del directorio de |Fess|, instala los
   plugins necesarios y añade ``configsync.config_path`` y ``plugins.security.disabled: true`` a
   su ``config/opensearch.yml``. Extraiga primero el ZIP de |Fess|, tal como se describe en el
   Paso 2.

   ::

       $ cd /path/to/fess-15.11.0
       $ bin/fess-setup install opensearch

   ``bin/fess.in.sh`` encuentra un OpenSearch instalado de esta forma y establece
   ``FESS_DICTIONARY_PATH`` por sí mismo, por lo que "Configuración de |Fess|" en el Paso 2 no
   requiere cambios mientras OpenSearch se ejecute en el mismo host. El comando muestra la
   configuración que ha añadido y si ``bin/fess.in.sh`` encuentra la instalación. Lea la
   advertencia del paso 3 antes de que OpenSearch escuche en cualquier dirección distinta de
   ``localhost``.

   Siga los pasos siguientes para revisarlos uno a uno, o cuando utilice un OpenSearch que ya
   tenga. Para instalar únicamente los plugins en un OpenSearch existente, utilice
   ``bin/fess-setup install opensearch-plugins --opensearch-home /path/to/opensearch``.
   Consulte :doc:`fess-setup` para ver todos los comandos.

.. note::

   OpenSearch no publica ninguna versión para macOS, por lo que en macOS
   ``bin/fess-setup install opensearch`` termina con un error. Instale OpenSearch con Homebrew y
   añada los plugins con ``bin/fess-setup install opensearch-plugins``, o bien utilice
   :doc:`install-docker`::

       $ brew install opensearch
       $ bin/fess-setup install opensearch-plugins --opensearch-home $(brew --prefix opensearch)

   A continuación, configure ese OpenSearch como en el paso 3 y establezca
   ``FESS_DICTIONARY_PATH`` tal como se describe en "Configuración de |Fess|" en el Paso 2.

1. Descarga de OpenSearch

   Descargue la versión TAR.GZ desde `Download OpenSearch <https://opensearch.org/downloads.html>`__.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.tar.gz
       $ tar -xzf opensearch-3.10.1-linux-x64.tar.gz
       $ cd opensearch-3.10.1

   En un equipo arm64 (aarch64), reemplace ``linux-x64`` por ``linux-arm64`` en los nombres de archivo anteriores (por ejemplo, ``opensearch-3.10.1-linux-arm64.tar.gz``).

   .. note::

      En este ejemplo se utiliza OpenSearch 3.10.1.
      |Fess| 15.11 es compatible con OpenSearch 3.10.1.

2. Instalación de plugins de OpenSearch

   Instale los plugins que requiere |Fess|.

   ::

       $ cd /path/to/opensearch-3.10.1
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   Si no hay un terminal conectado (por ejemplo, en un script, en la construcción de un contenedor o en una herramienta de automatización), nadie puede responder a la confirmación ``Continue with installation?`` que ``opensearch-plugin install`` pide para un plugin que solicita permisos adicionales, y ese plugin no se instala: con la entrada desde ``/dev/null`` (o ``sudo`` sin terminal), el comando termina con el código ``1`` al cabo de unos segundos con ``IllegalStateException: unable to read from standard input``, y con una entrada que sigue abierta pero nunca responde, espera y no termina. Añada ``--batch`` (``-b``) al comando para omitir la confirmación.

   .. important::

      Las versiones de los plugins deben coincidir con la versión de OpenSearch.
      En el ejemplo anterior, se especifica 3.10.1 para todos.

      Los cuatro plugins de |Fess| se publican en maven.codelibs.org, por lo que se instalan
      mediante su URL. La forma ``groupId:artifactId:version`` de ``opensearch-plugin install`` solo
      busca en Maven Central.

3. Configuración de OpenSearch

   Agregue la siguiente configuración a ``config/opensearch.yml``.

   ::

       # Ruta para sincronización de configuración (especificar ruta absoluta)
       configsync.config_path: /path/to/opensearch-3.10.1/config/dictionary/

       # Desactivación del plugin de seguridad (solo entorno de desarrollo)
       plugins.security.disabled: true

   .. important::

      Especifique en ``configsync.config_path`` un directorio dentro del directorio de configuración de OpenSearch (``/path/to/opensearch-3.10.1/config/`` en este ejemplo).
      OpenSearch 3.8.0 y versiones posteriores rechazan la creación de índices cuando los archivos de diccionario están fuera del directorio de configuración.
      Si especifica un directorio fuera del directorio de configuración, como ``/path/to/opensearch-3.10.1/data/config/``, |Fess| no puede crear sus índices y no se inicia.

   .. warning::

      **Nota Importante sobre Seguridad**

      ``plugins.security.disabled: true`` debe usarse únicamente en entornos de desarrollo o de prueba.
      En entornos de producción, habilite el plugin de seguridad de OpenSearch y configure adecuadamente la autenticación y la autorización.
      Si habilita el plugin de seguridad en OpenSearch 2.12 o posterior, es necesario configurar la contraseña de administrador (variable de entorno ``OPENSEARCH_INITIAL_ADMIN_PASSWORD``) en el primer inicio.
      Para más detalles, consulte :doc:`security`.

   .. tip::

      Ajuste otras configuraciones, como el nombre del clúster y la configuración de red, según su entorno.
      Ejemplo de configuración::

          cluster.name: fess-cluster
          node.name: fess-node-1
          network.host: 0.0.0.0
          discovery.type: single-node

   .. tip::

      El tamaño de heap de OpenSearch se configura mediante ``-Xms`` / ``-Xmx`` en ``config/jvm.options``.
      Se recomienda especificar el mismo valor en ``-Xms`` y ``-Xmx``, tomando como referencia la mitad o menos de la memoria física disponible, y menos de 32 GB.

Paso 2: Instalación de |Fess|
--------------------------------

1. Descarga y extracción de |Fess|

   Descargue la versión ZIP desde el `sitio de descargas <https://fess.codelibs.org/es/downloads.html>`__.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip
       $ cd fess-15.11.0

   .. note::

      Seleccione un directorio que no contenga espacios en la ruta (también en macOS). ``bin/fess`` se inicia aunque la ruta contenga un espacio, pero los valores que pase a ``bin/fess`` como argumento (por ejemplo, con ``-p`` o ``-D``) o que escriba usted mismo en ``FESS_JAVA_OPTS`` se siguen dividiendo en los espacios.

2. Configuración de |Fess|

   La información de conexión a OpenSearch está en ``bin/fess.in.sh``. Con un OpenSearch que
   ``bin/fess-setup install opensearch`` instaló en ``opensearch/`` dentro del directorio de |Fess|
   y que se ejecuta en el mismo host, este archivo no requiere cambios: ``SEARCH_ENGINE_HTTP_URL``
   tiene como valor predeterminado ``http://localhost:9200``, y ``FESS_DICTIONARY_PATH`` se
   establece en ``dictionary/``. OpenSearch resuelve esta ruta relativa respecto a su propio
   directorio de configuración, por lo que designa el directorio ``config/dictionary`` de ese
   OpenSearch. |Fess| escribe el valor en la configuración de los analizadores de cada índice que
   crea, de modo que una ruta relativa mantiene el índice en funcionamiento si se mueve el
   directorio de OpenSearch, por ejemplo al actualizar a un directorio contiguo. Aún se puede
   establecer una ruta absoluta, como se describe a continuación.

   .. note::

      Un índice creado con un ``FESS_DICTIONARY_PATH`` absoluto, por ejemplo por |Fess| 15.9.0,
      conserva esa ruta absoluta. Solo los índices creados después obtienen la ruta relativa.

   Edite ``bin/fess.in.sh`` en cualquiera de los siguientes casos:

   - OpenSearch se instaló de otra forma, como con los pasos 1 a 3 anteriores o con Homebrew, o con
     ``--dest`` fuera del directorio de |Fess|.
   - ``opensearch/`` dentro del directorio de |Fess| contiene más de un OpenSearch instalado por
     ``bin/fess-setup``, por ejemplo dos versiones. ``bin/fess.in.sh`` no puede saber cuál está en
     uso, así que muestra una advertencia y deja ``FESS_DICTIONARY_PATH`` sin establecer.
   - OpenSearch se ejecuta en otro host o puerto.

   ::

       $ vi bin/fess.in.sh

   Cerca del principio del archivo, elimine el ``#`` inicial de la línea ``FESS_DICTIONARY_PATH`` y
   establezca la ruta, y cambie la URL de la línea ``SEARCH_ENGINE_HTTP_URL`` si es necesario.

   Antes del cambio (estado predeterminado, sin las líneas de comentario)::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       #FESS_DICTIONARY_PATH=/var/lib/opensearch/config/

   Después del cambio::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       FESS_DICTIONARY_PATH=/path/to/opensearch-3.10.1/config/dictionary/

   .. note::

      - Configure ``FESS_DICTIONARY_PATH`` con la misma ruta que especificó en ``configsync.config_path`` dentro de ``opensearch.yml`` de OpenSearch. Si no la configura, |Fess| no puede crear sus índices y no se inicia.
      - Si ``configsync.config_path`` es el directorio ``config/dictionary`` de ese OpenSearch, como lo escribe ``bin/fess-setup``, puede establecer ``FESS_DICTIONARY_PATH=dictionary/`` en lugar de la ruta absoluta.
      - Si ejecuta OpenSearch en otro host, cambie la URL de la línea ``SEARCH_ENGINE_HTTP_URL`` por la de ese host. Ejemplo: ``SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://192.168.1.100:9200}``. En ese caso, ``FESS_DICTIONARY_PATH`` es el ``configsync.config_path`` de ese servidor.
      - En lugar de editar el archivo, puede exportar ambas variables en el entorno desde el que se inicia |Fess|. Un ``SEARCH_ENGINE_HTTP_URL`` exportado tiene prioridad sobre la URL del archivo, y un ``FESS_DICTIONARY_PATH`` exportado se utiliza mientras su línea en el archivo siga comentada.
      - No agregue una nueva línea ``SEARCH_ENGINE_HTTP_URL=...``; en su lugar, edite la línea existente.

   .. tip::

      Para cambiar el tamaño de heap de |Fess|, edite ``FESS_MIN_MEM`` (predeterminado: ``256m``) y ``FESS_MAX_MEM`` (predeterminado: ``2g``) en ``bin/fess.in.sh``, o configure la variable de entorno ``FESS_HEAP_SIZE``.

3. Verificación de la instalación

   Verifique que el archivo de configuración se haya editado correctamente::

       $ grep "SEARCH_ENGINE_HTTP_URL" bin/fess.in.sh
       $ grep "FESS_DICTIONARY_PATH" bin/fess.in.sh

   Una vez que OpenSearch esté en ejecución, ``bin/fess-setup check`` informa de si es accesible,
   si tiene los plugins que requiere |Fess| y si ``configsync`` responde. Termina con el código
   ``0`` cuando ninguna comprobación ha fallado. Indique ``--url`` cuando OpenSearch no esté en
   ``http://localhost:9200``.

Paso 3: Inicio
------------------

Para conocer los procedimientos de inicio, consulte :doc:`run`.

Instalación con Versión RPM
==============================

La versión RPM se utiliza en distribuciones Linux basadas en RPM, como Red Hat Enterprise Linux, CentOS, Fedora, entre otras.

Paso 1: Instalación de OpenSearch
------------------------------------

1. Descarga e instalación del RPM de OpenSearch

   Descargue e instale el paquete RPM desde `Download OpenSearch <https://opensearch.org/downloads.html>`__.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.rpm
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> rpm -ivh opensearch-3.10.1-linux-x64.rpm

   En un equipo arm64 (aarch64), reemplace ``linux-x64`` por ``linux-arm64`` en los nombres de archivo anteriores (por ejemplo, ``opensearch-3.10.1-linux-arm64.rpm``).

   .. note::

      A partir de OpenSearch 2.12, al instalar el paquete también se crea la configuración de seguridad de demostración, que requiere una contraseña de administrador de OpenSearch (distinta de la cuenta ``admin`` de |Fess|). Indíquela en la variable de entorno ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` como se muestra arriba. Sin ella, la configuración que realiza el paquete falla: rpm muestra ``%post scriptlet failed``, pero aun así termina con el código 0 y deja el paquete instalado. En ese caso, elimine el paquete con ``sudo rpm -e opensearch`` y vuelva a instalarlo con la variable.

      Sustituya ``<password>`` por una contraseña segura: de 8 a 100 caracteres, con al menos una letra mayúscula, una minúscula, un dígito y un carácter especial, y que la comprobación de robustez ``zxcvbn`` de OpenSearch valore como ``strong`` o superior. Si la contraseña contiene caracteres que interpreta el shell, enciérrela entre comillas simples. Lo mismo se aplica si instala desde un repositorio.

      Esto solo es necesario para instalar el paquete. ``plugins.security.disabled: true`` en el punto 3 siguiente sigue desactivando el plugin de seguridad para desarrollo. Para la configuración de seguridad en entornos de producción, consulte :doc:`security`.

   Alternativamente, también puede agregar un repositorio para instalarlo.
   Para más detalles, consulte `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/rpm/>`__.

2. Instalación de plugins de OpenSearch

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   Si no hay un terminal conectado (por ejemplo, en un script, en la construcción de un contenedor o en una herramienta de automatización), nadie puede responder a la confirmación ``Continue with installation?`` que ``opensearch-plugin install`` pide para un plugin que solicita permisos adicionales, y ese plugin no se instala: con la entrada desde ``/dev/null`` (o ``sudo`` sin terminal), el comando termina con el código ``1`` al cabo de unos segundos con ``IllegalStateException: unable to read from standard input``, y con una entrada que sigue abierta pero nunca responde, espera y no termina. Añada ``--batch`` (``-b``) al comando para omitir la confirmación.

3. Configuración de OpenSearch

   Agregue la siguiente configuración a ``/etc/opensearch/opensearch.yml``.

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   Configuración a agregar::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   Cree el directorio para los archivos de diccionario::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      Especifique en ``configsync.config_path`` un directorio dentro del directorio de configuración de OpenSearch ``/etc/opensearch/``.
      OpenSearch 3.8.0 y versiones posteriores rechazan la creación de índices cuando los archivos de diccionario están fuera del directorio de configuración.
      Si especifica un directorio fuera del directorio de configuración, como ``/var/lib/opensearch/data/config/``, |Fess| no puede crear sus índices y no se inicia.

   .. warning::

      No utilice ``plugins.security.disabled: true`` en entornos de producción.
      Consulte :doc:`security` para configurar la seguridad de manera adecuada.

Paso 2: Instalación de |Fess|
--------------------------------

1. Instalación del RPM de |Fess|

   Descargue e instale el paquete RPM desde el `sitio de descargas <https://fess.codelibs.org/es/downloads.html>`__.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.rpm
       $ sudo rpm -ivh fess-15.11.0.rpm

2. Configuración de |Fess|

   En la versión RPM, edite el archivo de configuración de variables de entorno ``/etc/sysconfig/fess``.
   Este archivo se conserva incluso al actualizar el paquete (no edite directamente ``/usr/share/fess/bin/fess.in.sh``, ya que se sobrescribe durante la actualización).

   ::

       $ sudo vi /etc/sysconfig/fess

   Configure la información de conexión a OpenSearch. El valor predeterminado de ``FESS_DICTIONARY_PATH``, ``/var/lib/opensearch/config/``, difiere de ``configsync.config_path`` del paso 3, así que cámbielo como se indica a continuación. Cambie ``SEARCH_ENGINE_HTTP_URL`` según sea necesario::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      Especifique en ``FESS_DICTIONARY_PATH`` la misma ruta que en ``configsync.config_path`` de ``opensearch.yml``.

3. Registro y habilitación del servicio

   Habilite el servicio utilizando systemd (systemd es el estándar en RHEL 8 y posteriores, y CentOS 8 y posteriores)::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      El servicio de |Fess| depende del servicio de OpenSearch, por lo que es necesario iniciar OpenSearch primero.

   .. note::

      En entornos tradicionales que no utilizan systemd, puede registrar |Fess| con ``chkconfig``::

          $ sudo /sbin/chkconfig --add fess

Paso 3: Inicio
------------------

Para conocer los procedimientos de inicio, consulte :doc:`run`.

Instalación con Versión DEB
==============================

La versión DEB se utiliza en distribuciones Linux basadas en DEB, como Debian, Ubuntu, entre otras.

Paso 1: Instalación de OpenSearch
------------------------------------

1. Descarga e instalación del DEB de OpenSearch

   Descargue e instale el paquete DEB desde `Download OpenSearch <https://opensearch.org/downloads.html>`__.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.deb
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> dpkg -i opensearch-3.10.1-linux-x64.deb

   En un equipo arm64 (aarch64), reemplace ``linux-x64`` por ``linux-arm64`` en los nombres de archivo anteriores (por ejemplo, ``opensearch-3.10.1-linux-arm64.deb``).

   .. note::

      A partir de OpenSearch 2.12, al instalar el paquete también se crea la configuración de seguridad de demostración, que requiere una contraseña de administrador de OpenSearch (distinta de la cuenta ``admin`` de |Fess|). Indíquela en la variable de entorno ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` como se muestra arriba. Sin ella, la instalación falla (dpkg muestra ``error processing package opensearch``).

      Sustituya ``<password>`` por una contraseña segura: de 8 a 100 caracteres, con al menos una letra mayúscula, una minúscula, un dígito y un carácter especial, y que la comprobación de robustez ``zxcvbn`` de OpenSearch valore como ``strong`` o superior. Si la contraseña contiene caracteres que interpreta el shell, enciérrela entre comillas simples. Lo mismo se aplica si instala desde un repositorio.

      Esto solo es necesario para instalar el paquete. ``plugins.security.disabled: true`` en el punto 3 siguiente sigue desactivando el plugin de seguridad para desarrollo. Para la configuración de seguridad en entornos de producción, consulte :doc:`security`.

   Alternativamente, también puede agregar un repositorio para instalarlo.
   Para más detalles, consulte `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/debian/>`__.

2. Instalación de plugins de OpenSearch

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   Si no hay un terminal conectado (por ejemplo, en un script, en la construcción de un contenedor o en una herramienta de automatización), nadie puede responder a la confirmación ``Continue with installation?`` que ``opensearch-plugin install`` pide para un plugin que solicita permisos adicionales, y ese plugin no se instala: con la entrada desde ``/dev/null`` (o ``sudo`` sin terminal), el comando termina con el código ``1`` al cabo de unos segundos con ``IllegalStateException: unable to read from standard input``, y con una entrada que sigue abierta pero nunca responde, espera y no termina. Añada ``--batch`` (``-b``) al comando para omitir la confirmación.

3. Configuración de OpenSearch

   Agregue la siguiente configuración a ``/etc/opensearch/opensearch.yml``.

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   Configuración a agregar::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   Cree el directorio para los archivos de diccionario::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      Especifique en ``configsync.config_path`` un directorio dentro del directorio de configuración de OpenSearch ``/etc/opensearch/``.
      OpenSearch 3.8.0 y versiones posteriores rechazan la creación de índices cuando los archivos de diccionario están fuera del directorio de configuración.
      Si especifica un directorio fuera del directorio de configuración, como ``/var/lib/opensearch/data/config/``, |Fess| no puede crear sus índices y no se inicia.

   .. warning::

      No utilice ``plugins.security.disabled: true`` en entornos de producción.
      Consulte :doc:`security` para configurar la seguridad de manera adecuada.

Paso 2: Instalación de |Fess|
--------------------------------

1. Instalación del DEB de |Fess|

   Descargue e instale el paquete DEB desde el `sitio de descargas <https://fess.codelibs.org/es/downloads.html>`__.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.deb
       $ sudo dpkg -i fess-15.11.0.deb

2. Configuración de |Fess|

   En la versión DEB, edite el archivo de configuración de variables de entorno ``/etc/default/fess``.
   Este archivo se conserva incluso al actualizar el paquete (no edite directamente ``/usr/share/fess/bin/fess.in.sh``, ya que se sobrescribe durante la actualización).

   ::

       $ sudo vi /etc/default/fess

   Configure la información de conexión a OpenSearch. El valor predeterminado de ``FESS_DICTIONARY_PATH``, ``/var/lib/opensearch/config/``, difiere de ``configsync.config_path`` del paso 3, así que cámbielo como se indica a continuación. Cambie ``SEARCH_ENGINE_HTTP_URL`` según sea necesario::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      Especifique en ``FESS_DICTIONARY_PATH`` la misma ruta que en ``configsync.config_path`` de ``opensearch.yml``.

3. Registro y habilitación del servicio

   Habilite el servicio utilizando systemd::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      El servicio de |Fess| depende del servicio de OpenSearch, por lo que es necesario iniciar OpenSearch primero.

Paso 3: Inicio
------------------

Para conocer los procedimientos de inicio, consulte :doc:`run`.

Verificación Posterior a la Instalación
==========================================

Después de completar la instalación, verifique lo siguiente:

1. **Verificación de los archivos de configuración**

   - Archivo de configuración de OpenSearch (opensearch.yml)
   - Archivo de configuración de |Fess|

     - Versión ZIP: ``bin/fess.in.sh``
     - Versión RPM: ``/etc/sysconfig/fess``
     - Versión DEB: ``/etc/default/fess``

2. **Permisos de directorio**

   Verifique que exista el directorio especificado en la configuración (``configsync.config_path`` / ``FESS_DICTIONARY_PATH``) y que tenga los permisos apropiados.

   Para la versión ZIP::

       $ ls -ld /path/to/opensearch-3.10.1/config/dictionary/

   Para las versiones RPM/DEB::

       $ sudo ls -ld /etc/opensearch/dictionary/

3. **Verificación de los parámetros del kernel**

   ::

       $ sysctl vm.max_map_count

   Confirme que el valor sea ``262144`` o superior.

4. **Verificación de la versión de Java**

   ::

       $ java -version

   Verifique que esté instalado Java 21.

Próximos Pasos
=================

Después de completar la instalación, consulte la siguiente documentación:

- :doc:`run` - Inicio de |Fess| y configuración inicial
- :doc:`security` - Configuración de seguridad para entornos de producción
- :doc:`troubleshooting` - Solución de problemas

Preguntas Frecuentes
=======================

P: ¿Funciona con otras versiones de OpenSearch?
--------------------------------------------------

R: |Fess| depende de una versión específica de OpenSearch.
Para garantizar la compatibilidad de los plugins, se recomienda encarecidamente utilizar la versión recomendada (3.10.1).
Si utiliza otra versión, también deberá ajustar adecuadamente las versiones de los plugins.

P: ¿Se puede compartir el mismo OpenSearch entre varias instancias de |Fess|?
----------------------------------------------------------------------------------

R: Es posible, pero no se recomienda. Se recomienda preparar un clúster de OpenSearch dedicado para cada instancia de |Fess|.
Si comparte OpenSearch entre varias instancias de |Fess|, tenga cuidado con las colisiones de nombres de índice.

P: ¿Cómo configurar OpenSearch en modo clúster?
--------------------------------------------------

R: Consulte la documentación oficial de OpenSearch `Cluster formation <https://opensearch.org/docs/latest/tuning-your-cluster/cluster/>`__.
Para configurar un clúster, debe eliminar la configuración ``discovery.type: single-node`` y agregar la configuración de clúster apropiada.
