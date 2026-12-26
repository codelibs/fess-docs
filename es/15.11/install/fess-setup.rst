==================
Comando fess-setup
==================

``bin/fess-setup`` (``bin\fess-setup.bat`` en Windows) se incluye con los paquetes ZIP, RPM y DEB de |Fess| (las rutas de los ejemplos siguientes son las del paquete ZIP).
Instala lo que |Fess| necesita pero no incluye: OpenSearch con los plugins que requiere |Fess|,
Node.js para los plugins de Playwright, los plugins de |Fess| y los temas. También informa sobre el estado
de una instalación y establece la contraseña inicial del usuario ``admin`` y la clave de cifrado (``init``). También permite pasar los valores guardados a una nueva clave de cifrado (``rekey``).

Ejecútelo desde el directorio de |Fess|. Sin argumentos, muestra la lista de comandos.

::

    $ cd /path/to/fess-15.11.0
    $ bin/fess-setup <command> [options]

.. note::

   En los paquetes RPM / DEB, ``fess``, ``fess-setup``, ``fess.in.sh`` y ``generate-thumbnail`` de ``/usr/share/fess/bin`` pertenecen al usuario ``fess``, que puede modificarlos. Si un administrador ejecuta ``fess-setup`` con ``sudo``, ejecuta como ``root`` un script que el usuario ``fess`` puede modificar. Antes de ejecutarlo, compruebe que el script no ha sido modificado.

Códigos de Salida
=================

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Código
     - Significado
   * - ``0``
     - El comando se completó correctamente.
   * - ``1``
     - El comando falló: por ejemplo, falló una descarga, la versión solicitada no existe,
       OpenSearch no publica ninguna versión para esta plataforma o ``check`` detectó un problema.
   * - ``2``
     - La línea de comandos es incorrecta: un comando desconocido o falta un argumento, como el
       nombre de un plugin.

Instalación de OpenSearch y Node.js
===================================

install opensearch
------------------

::

    $ bin/fess-setup install opensearch [--dest <dir>] [--version <version>] [--keep-bundled-plugins]

Descarga la versión de OpenSearch compatible con este |Fess| en ``opensearch/`` dentro del
directorio de |Fess|, instala los cuatro plugins que requiere |Fess| (``opensearch-analysis-fess``,
``opensearch-analysis-extension``, ``opensearch-minhash`` y ``opensearch-configsync``) y añade la
siguiente configuración a su ``config/opensearch.yml``:

- ``configsync.config_path``, con el directorio ``config/dictionary`` de ese OpenSearch como valor
- ``plugins.security.disabled: true``

Además, elimina los plugins incluidos ``opensearch-security-analytics`` y
``opensearch-performance-analyzer``, que |Fess| no utiliza; el OpenSearch de la imagen Docker
tampoco los incluye. Si la descarga no incluye alguno de ellos, se omite.

Una opción que ``opensearch.yml`` ya contiene no se vuelve a añadir, y
``plugins.security.disabled: true`` no se añade si el archivo contiene cualquier opción
``plugins.security.*``. Si el directorio de OpenSearch ya existe, se omite la descarga, de modo que
volver a ejecutar el comando sobre una instalación existente solo añade las opciones que faltan.

El comando muestra cada opción que ha añadido y, a continuación, indica si ``bin/fess.in.sh``
encuentra este OpenSearch por sí mismo. Lo encuentra cuando es el único OpenSearch con un directorio
``config/dictionary`` dentro de ``opensearch/`` en el directorio de |Fess|: en ese caso
``bin/fess.in.sh`` (``bin\fess.in.bat`` en Windows) establece ``FESS_DICTIONARY_PATH`` en
``dictionary/``, que OpenSearch resuelve respecto a su propio directorio de configuración, por lo
que designa el directorio ``config/dictionary`` de ese OpenSearch. No hace falta configurar nada más
para un OpenSearch en el mismo host. En caso contrario, el comando muestra los valores de
``SEARCH_ENGINE_HTTP_URL`` y ``FESS_DICTIONARY_PATH`` que debe establecer, tal como se describe en
:doc:`install-linux` o :doc:`install-windows`. Una ruta relativa hace que los índices que crea
|Fess| sigan funcionando si se mueve el directorio de OpenSearch, por ejemplo al actualizar a un
directorio contiguo. También se puede establecer un ``FESS_DICTIONARY_PATH`` absoluto.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Opción
     - Descripción
   * - ``--dest <dir>``
     - El directorio en el que extraer OpenSearch, en lugar de ``opensearch/`` dentro del
       directorio de |Fess|. ``bin/fess.in.sh`` no busca OpenSearch fuera de ese directorio.
   * - ``--version <version>``
     - La versión de OpenSearch que se instala. Los plugins se instalan en la misma versión.
   * - ``--keep-bundled-plugins``
     - Conserva los plugins incluidos (``opensearch-security-analytics`` y ``opensearch-performance-analyzer``) en lugar de eliminarlos, y deja la descarga tal como se distribuye.

OpenSearch publica versiones oficiales solo para Linux y Windows. En otras plataformas, como macOS,
el comando termina con el código ``1`` antes de descargar nada y sugiere instalar OpenSearch con
Homebrew y añadir los plugins con ``install opensearch-plugins``, o bien utilizar Docker.

.. warning::

   Con ``plugins.security.disabled: true``, OpenSearch acepta peticiones sin autenticación.
   OpenSearch solo escucha en la dirección de loopback a menos que se establezca ``network.host``.
   Antes de que escuche en cualquier otra dirección, configure en su lugar el plugin de seguridad;
   consulte :doc:`security`.

install opensearch-plugins
--------------------------

::

    $ bin/fess-setup install opensearch-plugins --opensearch-home <dir> [--version <version>]

Instala los cuatro plugins que requiere |Fess| en un OpenSearch que ya tenga, en lugar de ejecutar
cuatro veces su ``bin/opensearch-plugin install``. ``--opensearch-home`` es el directorio de
instalación de OpenSearch y es obligatorio. ``--version`` establece la versión de los plugins, que
debe coincidir con la versión de OpenSearch.

Un plugin que ya está instalado en la versión solicitada se deja como está. Cuando un plugin está instalado en otra versión, por ejemplo en un directorio de OpenSearch que aún tiene los plugins de la versión anterior, el comando intenta igualmente los demás plugins, después indica cada uno de esos plugins con la versión instalada y la solicitada y el comando ``opensearch-plugin remove``, y termina con el código ``1``. Elimine esos plugins y vuelva a ejecutar el comando (consulte :doc:`upgrade`).

Este comando no modifica ``opensearch.yml``. Añada usted mismo ``configsync.config_path`` y el
resto de la configuración, tal como se describe en :doc:`install-linux` o :doc:`install-windows`.

install nodejs
--------------

::

    $ bin/fess-setup install nodejs [--dest <dir>] [--version <version>]

Descarga Node.js, que necesitan los plugins de Playwright (``fess-crawler-playwright`` para el
rastreador de Playwright y ``fess-thumbnail-playwright`` para las miniaturas), en ``nodejs/`` dentro
del directorio de |Fess|. ``bin/fess.in.sh`` (``bin\fess.in.bat`` en Windows) lo encuentra allí y establece
``PLAYWRIGHT_NODEJS_PATH``. Con ``--dest`` fuera del directorio de |Fess|, el comando muestra en su
lugar la línea ``PLAYWRIGHT_NODEJS_PATH`` que debe añadir a ``bin/fess.in.sh``. ``--version``
selecciona otra versión de Node.js. Consulte :doc:`../config/crawler-advanced` para el rastreador de
Playwright.

Un servicio de Windows no recibe las variables de entorno que define ``fess.in.bat``, así que defina ``PLAYWRIGHT_NODEJS_PATH`` como variable de entorno del sistema para usarla en un servicio.

Configuración inicial
=====================

init
----

::

    $ bin/fess-setup init [--admin-password <password>] [--cipher-key <key>] [--config <file>] [--force]

Establece en ``fess_config.properties`` dos valores que se distribuyen con valores predeterminados conocidos: la contraseña inicial del usuario ``admin`` (``index.user.initial_password``, distribuida como ``admin``) y la clave de cifrado (``app.cipher.key``, distribuida como ``___change__me___``). Ejecútelo una sola vez, antes de que |Fess| se inicie por primera vez. Una clave que no esté en el archivo se añade al final, con un comentario que indica que la añadió ``fess-setup``.

La contraseña inicial se lee cuando |Fess| crea el índice de usuarios, en su primer inicio. Después, la cuenta ``admin`` queda almacenada en el índice, por lo que ejecutar ``init`` más tarde no cambia la contraseña del usuario ``admin``.

La clave de cifrado cifra las contraseñas que |Fess| guarda en las configuraciones de rastreo y de almacenes de datos, y un valor guardado con una clave no se puede leer con otra. Por eso ``init`` solo sustituye la clave de cifrado mientras conserve el valor distribuido (o esté vacía). Por este motivo, una segunda ejecución falla sin modificar ninguno de los dos valores, salvo que indique ``--force``.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Opción
     - Descripción
   * - ``--admin-password <password>``
     - La contraseña inicial. Si se omite, ``init`` genera una contraseña aleatoria de 16 letras y dígitos y la muestra una sola vez, después de ``Password of the admin user:``. La contraseña también se escribe en texto plano en el archivo. Una contraseña indicada en la línea de comandos es visible para otros usuarios de la máquina. No puede ser ``admin``, no puede estar vacía, no puede empezar ni terminar con espacios en blanco y no puede contener caracteres de control. Cuando ``app.password.algorithm`` es ``bcrypt`` (el valor predeterminado) o no está definido, tampoco puede superar los 72 bytes en UTF-8.
   * - ``--cipher-key <key>``
     - La clave de cifrado. Si se omite, ``init`` genera una clave aleatoria de 32 letras y dígitos. Una clave que usted indique debe tener 16, 24 o 32 caracteres ASCII imprimibles sin espacios (las longitudes de clave de AES) y no puede ser el valor distribuido. Conserve la clave: los valores que |Fess| guarda con ella no se pueden leer con otra.
   * - ``--config <file>``
     - El ``fess_config.properties`` que se modificará. El valor predeterminado es ``app/WEB-INF/classes/fess_config.properties`` en el directorio de |Fess|; si la instalación no tiene ese archivo, como en los paquetes RPM y DEB, ``/etc/fess/fess_config.properties``.
   * - ``--force``
     - Sustituye una clave de cifrado que ya no tiene el valor distribuido. Los valores que |Fess| guardó con la clave anterior no se podrán leer hasta que ``rekey`` los convierta.

``init`` termina con el código ``1`` y no cambia nada cuando un valor no es aceptable (vea las opciones anteriores), cuando el archivo indicado con ``--config`` no existe, cuando la clave de cifrado ya se ha cambiado y no se indica ``--force``, o cuando ``app.cipher.algorithm`` en el archivo tiene un valor distinto de ``aes`` (``init`` solo establece una clave para ``aes``). Una opción desconocida, o una opción sin valor, termina con el código ``2``.

rekey
-----

::

    $ bin/fess-setup rekey [--apply] [--old-key <key>] [--config <file>] [--system-properties <file>] [--url <engine url>]

Tras cambiar ``app.cipher.key``, los valores guardados con la clave anterior no se pueden leer. ``rekey`` los vuelve a cifrar con la clave que se usa ahora. Convierte:

- las contraseñas y los valores ``{cipher}`` de las autenticaciones web y de archivos, de las configuraciones de rastreo y de las configuraciones de almacén de datos
- los valores ``{cipher}`` de ``system.properties``, como la contraseña del administrador LDAP
- los favoritos de los usuarios que han iniciado sesión (el código de usuario se genera con la clave)

Los registros de búsqueda, de clics y de chat no se reescriben, por lo que los análisis cuentan a un mismo usuario dos veces a ambos lados del cambio de clave.

Proceda como sigue.

#. Haga una copia de seguridad de los datos del motor de búsqueda y de ``system.properties``.
#. Detenga |Fess|. Deje el motor de búsqueda en ejecución.
#. Defina una clave nueva de 16, 24 o 32 caracteres ASCII como ``app.cipher.key`` en ``fess_config.properties`` o en la variable de entorno ``FESS_CONFIG_APP_CIPHER_KEY``.
#. Ejecute ``bin/fess-setup rekey`` para ver qué se convertiría. No se escribe nada.
#. Ejecute ``bin/fess-setup rekey --apply`` para convertir.
#. Inicie |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Opción
     - Descripción
   * - ``--apply``
     - Convierte. Sin ella el comando solo informa.
   * - ``--old-key <key>``
     - La clave con la que se guardaron los valores. De forma predeterminada es el valor distribuido ``___change__me___``. Una clave indicada en la línea de comandos es visible para otros usuarios del equipo.
   * - ``--config <file>``
     - El ``fess_config.properties`` que se lee. El predeterminado es el de ``init``.
   * - ``--system-properties <file>``
     - El ``system.properties`` que se convierte. De forma predeterminada es el de ``FESS_CONF_PATH`` si está definida; si no, el de ``app/WEB-INF/conf`` en el paquete ZIP y el de ``/etc/fess`` en los paquetes RPM y DEB.
   * - ``--url <engine url>``
     - La URL del motor de búsqueda. Sin ella se usa la variable de entorno ``SEARCH_ENGINE_HTTP_URL`` y después ``search_engine.http.url``.

La clave y los ajustes de conexión del motor de búsqueda se leen de ``fess_config.properties`` y de las variables de entorno ``FESS_CONFIG_*`` del shell que ejecuta el comando. No se leen ``/etc/sysconfig/fess``, ``/etc/default/fess`` ni ``bin/fess.in.sh``, así que exporte antes lo que haya definido en ellos. ``system.properties`` es propio de cada servidor: ejecute el comando en todos los servidores que guarden en él una contraseña. ``sudo`` puede descartar las variables exportadas, así que compruebe los archivos y la URL que muestra el comando.

Con Docker, añada ``FESS_CONFIG_APP_CIPHER_KEY`` al entorno del servicio de |Fess| y ejecute el comando en un contenedor nuevo mientras |Fess| está detenido. Al igual que la imagen, el comando lee ``fess_config.properties`` y ``system.properties`` de ``/opt/fess`` cuando están allí.

::

    $ docker compose stop fess01
    $ docker compose run --rm --entrypoint /usr/share/fess/bin/fess-setup fess01 rekey --apply
    $ docker compose up -d

El contenedor nuevo no ve un ``system.properties`` que no esté en un volumen, y al recrear el contenedor ese archivo se pierde, así que vuelva a introducir después la contraseña del administrador LDAP.

Un valor que ninguna de las dos claves puede leer se deja como está y se muestra en una lista, y el comando termina con estado ``1``. Volver a ejecutarlo no cambia los valores ya convertidos. Si el motor de búsqueda no tiene ningún índice de configuración de |Fess|, no se cambia nada. Una copia de seguridad o exportación de la configuración hecha antes del cambio contiene valores con la clave antigua; vuelva a ejecutar el comando después de restaurarla.

Gestión de Plugins
==================

Estos comandos trabajan sobre el directorio de plugins ``app/WEB-INF/plugin`` de la instalación de
|Fess|. Reinicie |Fess| después de instalar, actualizar o eliminar plugins. Los plugins también se
pueden gestionar desde la página Sistema > Plugin de la pantalla de administración; consulte
:doc:`../admin/plugin-guide`.

``install plugin``, ``list plugins``, ``list installed``, ``upgrade plugins``, ``remove plugin`` y ``check`` aceptan ``--dest <dir>``. Indica el directorio de plugins que se usa en lugar de ``app/WEB-INF/plugin``: el directorio que contiene los jar de los plugins, no su directorio padre. Una ruta relativa se resuelve desde el directorio actual, no desde el directorio de |Fess|. En ``install opensearch`` e ``install nodejs``, en cambio, ``--dest`` es el directorio en el que se extrae el archivo.

``install plugin``, ``list plugins`` y ``upgrade plugins`` aceptan ``--repository <url>``. Con esta
opción, la lista de versiones, los jar y sus sumas de comprobación se obtienen de ese único
repositorio Maven, como un espejo interno, en lugar de los repositorios predeterminados de
versiones publicadas y de snapshots y de GitHub.

``--repository`` también acepta una URL que empiece por ``file:///``. En un servidor sin acceso a
Internet, coloque una copia del repositorio Maven en el servidor e indique ese directorio. Indique el
directorio que contiene el directorio de cada plugin (``<name>/maven-metadata.xml``, etc.), es decir,
el lugar que corresponde a ``https://maven.codelibs.org/release/org/codelibs/fess/`` del repositorio
predeterminado. Las versiones se resuelven y las sumas de comprobación se verifican igual que con un
repositorio HTTP.

::

    $ bin/fess-setup install plugin fess-ds-csv --repository file:///opt/maven-repo/org/codelibs/fess/

Un esquema distinto de ``http``, ``https`` y ``file``, o una URL sin esquema, se rechaza con un error
de una línea.

install plugin
--------------

::

    $ bin/fess-setup install plugin <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

Instala uno o varios plugins de |Fess|, por ejemplo ``fess-script-groovy`` o ``fess-ds-git``. Un
nombre sin versión instala la versión más reciente compilada para este |Fess|.
``<name>:<version>`` fija la versión de ese plugin, y ``--version`` es la versión para todos los
nombres que no indican una propia. La versión instalada anteriormente de un plugin se elimina una
vez instalada la nueva.

Cada jar se obtiene de la release de GitHub del plugin, o del repositorio Maven cuando la release
no contiene ese archivo, y se verifica con la suma de comprobación SHA-1 que publica el repositorio
Maven. Una versión de desarrollo de |Fess| también instala las compilaciones snapshot de su propia
línea, y les da preferencia.

Consulte :doc:`../admin/plugin-guide` para ver ejemplos.

Solo se pueden instalar los tipos de plugin que |Fess| carga: nombres que empiezan por ``fess-ds-``,
``fess-ingest-``, ``fess-script-``, ``fess-webapp-``, ``fess-thumbnail-``, ``fess-crawler-``,
``fess-llm-``, ``fess-storage-`` o ``fess-sso-``, los mismos que muestra ``list plugins``. Cualquier
otro nombre (``fess-theme-*`` o una biblioteca como ``fess`` o ``fess-crawler``) se rechaza con un error
de una línea y el código de salida 2 antes de descargar nada. Si se rechaza uno de varios nombres, no
se instala ninguno. Instale un tema con ``install theme``.

list plugins
------------

::

    $ bin/fess-setup list plugins [--repository <url>] [--dest <dir>]

Lista los plugins publicados para este |Fess| y marca los instalados con
``(installed: <version>)``. Los plugins que están instalados pero no publicados en el repositorio,
como un jar compilado localmente, se listan por separado. Una versión de desarrollo de |Fess| lista
también el repositorio de snapshots.

Un plugin que el repositorio publica pero que no tiene compilación para esta línea de |Fess| se marca con ``(no build for <line>)``, por ejemplo ``(no build for 15.11)``. ``install plugin`` rechaza un plugin así. No se marca nada cuando no se pueden leer las versiones publicadas de un plugin.

list installed
--------------

::

    $ bin/fess-setup list installed [--dest <dir>]

Lista los plugins instalados y sus versiones, sin consultar el repositorio.

upgrade plugins
---------------

::

    $ bin/fess-setup upgrade plugins [--repository <url>] [--dest <dir>]

Vuelve a instalar cada plugin instalado en la versión adecuada para este |Fess|. Un plugin que ya
está en esa versión se deja como está. Los plugins de ``app/WEB-INF/plugin`` se compilan para una
versión concreta de |Fess|, así que ejecute este comando después de actualizar |Fess|.

remove plugin
-------------

::

    $ bin/fess-setup remove plugin <name>... [--dest <dir>]

Elimina los jar instalados de los plugins indicados. Un nombre que no está instalado se notifica y
no cambia el código de salida.

.. _fess-setup-offline:

Entornos sin conexión a Internet
--------------------------------

``install plugin``, ``list plugins`` y ``upgrade plugins`` obtienen los plugins de repositorios en
Internet. La pantalla de instalación de la página Sistema > Plugin de la pantalla de administración
también obtiene de los repositorios (``plugin.repositories``) la lista de plugins que se pueden
instalar, por lo que no puede mostrar la lista en un entorno sin conexión al exterior.

En un entorno así, lleve los jar de los plugins e instálelos de esta forma:

1. En un entorno con conexión a Internet, descargue el paquete ZIP de |Fess| y los jar de los plugins
   necesarios. Los jar se pueden obtener de
   ``https://maven.codelibs.org/release/org/codelibs/fess/<name>/<version>/<name>-<version>.jar``.
   Elija la versión que corresponde a este |Fess| (15.11.x para |Fess| 15.11).
2. En el entorno de destino, descomprima el ZIP y coloque los jar en ``app/WEB-INF/plugin/``.
   También puede subirlos, después de iniciar |Fess|, desde la pestaña «Local» de la pantalla de
   instalación de plugins de la pantalla de administración (consulte :doc:`../admin/plugin-guide`).
3. Inicie |Fess|. Si colocó los jar con |Fess| en ejecución, reinícielo.

En lugar de llevar cada jar, también puede copiar la parte necesaria del repositorio Maven (los
directorios ``org/codelibs/fess/<name>/``) al servidor e instalar con ``install plugin`` y
``--repository file:///...``. En este caso también se verifican las sumas de comprobación.

Gestión de Temas
================

Estos comandos actúan sobre el directorio de temas ``app/themes`` de la instalación de |Fess|.
Reinicie |Fess| después de instalar o eliminar un tema, o pulse [Recargar] en la página
Sistema > Tema. Los temas también pueden subirse desde esa página; consulte
:doc:`../admin/theme-guide`.

``install theme``, ``list themes`` y ``remove theme`` aceptan ``--dest <dir>`` de la misma forma e indican el directorio de temas que se usa en lugar de ``app/themes``.

La versión de un tema indica la línea de |Fess| a la que está destinado: ``15.11.0`` es un tema
para |Fess| 15.11. Por eso un nombre sin versión se resuelve al tema construido para este |Fess|,
igual que ocurre con un plugin.

install theme
-------------

::

    $ bin/fess-setup install theme <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

Instala uno o varios temas, por ejemplo ``docuforge`` o ``voicebox``. Un nombre sin
versión instala la más reciente construida para este |Fess|. ``<name>:<version>`` fija la versión
de ese tema, y ``--version`` es la versión para todos los nombres que no lleven una propia.

El archivo se comprueba contra la suma SHA-1 que publica el repositorio Maven y se extrae en
``app/themes/<name>``. Un tema ya instalado con ese nombre se conserva como copia de seguridad
durante el mismo periodo que uno reemplazado desde la pantalla de administración (7 días por
omisión, ``theme.upload.attic.retention.days``).

La descarga, la extracción y la comprobación del manifiesto ocurren antes de tocar nada
instalado, de modo que un tema que ya esté ahí sobrevive a una instalación fallida. Se rechaza un
archivo cuyo ``theme.yml`` nombre un tema distinto.

list themes
-----------

::

    $ bin/fess-setup list themes [--repository <url>] [--dest <dir>]

Lista los temas publicados para este |Fess| y marca los instalados con
``(installed: <version>)``. Los temas instalados que el repositorio no lista aparecen por
separado.

La lista se lee del índice de directorio del repositorio, que se genera periódicamente. Cuando no
puede leerse, el comando informa de la URL que intentó y sigue listando los temas instalados: un
tema puede instalarse nombrándolo, figure o no en el índice.

remove theme
------------

::

    $ bin/fess-setup remove theme <name>... [--dest <dir>]

Elimina de ``app/themes`` los temas indicados y conserva cada uno como copia de seguridad durante
el periodo de retención. Un nombre que no esté instalado se informa y no cambia el código de
salida.

Si el tema eliminado era el predeterminado, |Fess| vuelve al tema ``bootstrap`` incluido hasta que
se elija otro.

Comprobación de una Instalación
===============================

list
----

::

    $ bin/fess-setup list

Muestra los componentes que descarga ``install``, ``opensearch`` y ``nodejs``, con la versión de
cada uno.

check
-----

::

    $ bin/fess-setup check [--url <engine url>] [--playwright] [--dest <dir>]

Informa sobre la instalación, con una línea por comprobación, marcada como ``OK``, ``WARN`` o
``FAIL``:

- El motor de búsqueda: si es accesible, su versión (una advertencia si los nodos indican versiones
  distintas), si los cuatro plugins que requiere |Fess| están instalados en él y si ``configsync``
  responde.
- |Fess|: si el directorio de plugins existe y admite escritura, cada plugin instalado (un fallo
  para un plugin compilado para otra versión de |Fess| y para un plugin instalado en dos
  versiones) y si Node.js está instalado en ``nodejs/`` dentro del directorio de
  |Fess|.

La versión también es una advertencia cuando el motor tiene una versión distinta de aquella cuyos plugins
instala ``install opensearch-plugins`` sin ``--version``. Para instalar los plugins en un motor así, indique
``--version <versión del motor>`` a ese comando.

Cuando ``search_engine.type`` es ``vanilla`` o ``aws``, el comando
comprueba los plugins ``analysis-kuromoji``, ``analysis-nori``, ``analysis-smartcn`` y k-NN en lugar
de los cuatro plugins y ``configsync``, y no compara la versión del motor con la de ningún plugin. Lee el
tipo primero de la variable de entorno ``SEARCH_ENGINE_TYPE`` (en la imagen de Docker), luego de
``FESS_CONFIG_SEARCH_ENGINE_TYPE`` y, por último, de ``fess_config.properties``. No ve un
``-Dfess.config.search_engine.type`` añadido a ``FESS_JAVA_OPTS``, así que defina el tipo en
``fess_config.properties`` si usa ``check`` (consulte :doc:`../config/search-engine-type`).
Con ``aws``, un plugin que falta es una advertencia y no un fallo. Cuando no se puede leer
``fess_config.properties``, el comando advierte y comprueba como ``default``.

La URL del motor es ``--url``; si no se indica, la variable de entorno ``SEARCH_ENGINE_HTTP_URL``;
y si tampoco existe, ``search_engine.http.url`` de ``fess_config.properties``
(``http://localhost:9200`` de forma predeterminada). El comando inicia sesión con
``search_engine.username`` y ``search_engine.password`` y confía en los certificados de
``search_engine.http.ssl.certificate_authorities``; como con ``rekey``, también sirven las
variables de entorno ``FESS_CONFIG_*``. ``bin/fess-setup`` no lee ``bin/fess.in.sh``, así
que indique ``--url`` cuando OpenSearch esté en otro lugar. La ausencia de Node.js solo se
notifica, salvo que se indique ``--playwright``, que la convierte en un fallo.
Un |Fess| iniciado con ``bin/fess`` prefiere el ``SEARCH_ENGINE_HTTP_URL`` de ``bin/fess.in.sh`` a
``search_engine.http.url``, así que compruebe la URL de la línea ``Engine``.

El comando termina con el código ``0`` cuando ninguna comprobación ha fallado, aunque alguna haya
producido advertencias, y con el código ``1`` en caso contrario.
