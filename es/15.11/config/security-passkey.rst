=================================================================
Configuración del inicio de sesión con passkey (WebAuthn)
=================================================================

.. note::

   Esta función es experimental. En una versión futura puede cambiar de forma incompatible o eliminarse (consulte :doc:`experimental-features`). Si observa algún problema, háganoslo saber en el foro o por otra vía.

Descripción general
===================

|Fess| permite que un usuario local (un usuario creado en «Usuario» de la pantalla de administración) inicie sesión con una passkey (WebAuthn) en lugar de una contraseña. La función es nueva en 15.10 y está desactivada de forma predeterminada.

- Un usuario puede iniciar sesión con la contraseña o con una passkey. No es una autenticación multifactor que exija ambas.
- Solo se contemplan los usuarios locales del índice ``fess_user``. Un usuario de LDAP o SSO no puede registrar una passkey, y un inicio de sesión con passkey nunca consulta a LDAP.
- |Fess| almacena la clave pública, el nombre de la passkey y datos similares. La clave privada permanece en el autenticador del usuario (un navegador, un sistema operativo, una llave de seguridad, etc.) y nunca llega a |Fess|.

Configuración
=============

Los ajustes de las passkeys se escriben en ``fess_config.properties`` (``app/WEB-INF/classes/fess_config.properties`` en la versión ZIP, ``/etc/fess/fess_config.properties`` en las versiones RPM/DEB). No hay ningún elemento para ellos en «Sistema» > «General» de la pantalla de administración, y no se pueden definir en ``system.properties``. Para aplicar un cambio es necesario reiniciar |Fess|. Con Docker, puede pasarlos como ``-Dfess.config.passkey.enabled=true`` en ``FESS_JAVA_OPTS`` (consulte :doc:`../install/install-docker`).

.. list-table::
   :header-rows: 1
   :widths: 22 18 60

   * - Clave
     - Valor predeterminado
     - Descripción
   * - ``passkey.enabled``
     - ``false``
     - Habilita el inicio de sesión con passkey. Aunque sea ``true``, la función permanece desactivada a menos que ``passkey.rp.id`` y ``passkey.origins`` (más abajo) contengan valores utilizables.
   * - ``passkey.rp.id``
     - (vacío)
     - ID de la parte confiante (relying party): el dominio al que quedan vinculadas las passkeys (por ejemplo, ``example.com``). Una passkey funciona solo en este host y en sus subdominios.
   * - ``passkey.rp.name``
     - ``Fess``
     - El nombre de la parte confiante que muestra el navegador al crear una passkey.
   * - ``passkey.origins``
     - (vacío)
     - Los orígenes (separados por comas) desde los que se acepta una ceremonia de passkey (por ejemplo, ``https://fess.example.com``). Cada entrada debe ser un origen ``http`` o ``https`` con un nombre de host.

Un ejemplo que activa la función:
::

    passkey.enabled=true
    passkey.rp.id=example.com
    passkey.rp.name=Fess
    passkey.origins=https://fess.example.com

- ``passkey.rp.id`` es el dominio al que quedan vinculadas todas las passkeys. Si se cambia después de que los usuarios hayan registrado passkeys, todas dejan de ser utilizables y los usuarios deben registrarlas de nuevo con el nuevo ID, así que elíjalo una sola vez. El host de cada origen de ``passkey.origins`` debe ser ``passkey.rp.id`` o un subdominio de él.
- ``passkey.origins`` enumera tal cual los orígenes (esquema, host y puerto) con los que los usuarios abren |Fess| en el navegador, no las direcciones que hay detrás de un proxy inverso. Una ceremonia desde cualquier otro origen se rechaza.

Cuándo permanece desactivada la función
---------------------------------------

Incluso con ``passkey.enabled=true``, las passkeys **permanecen desactivadas sin ningún error en pantalla** en los casos siguientes. Las pantallas de inicio de sesión no muestran ningún botón de passkey, todas las API bajo ``/api/v2/auth/passkey`` responden ``404`` y ``features.passkey_enabled`` de ``/api/v2/ui/config`` es ``false``. El motivo consta en una advertencia de ``fess.log``; cada advertencia se escribe solo una vez tras el arranque.

- ``passkey.rp.id`` o ``passkey.origins`` está vacío: ``passkey.enabled is true but passkey.rp.id or passkey.origins is empty, so passkeys are disabled.``
- ``passkey.origins`` no contiene ninguna entrada: ``passkey.enabled is true but passkey.origins holds no origin, so passkeys are disabled.``
- ``passkey.origins`` contiene una entrada que no es un origen ``http`` o ``https`` (un valor sin nombre de host, otro esquema, etc.): ``passkey.origins holds an entry that is not an http or https origin, so passkeys are disabled: entry=...``

Cuando ``passkey.origins`` es utilizable pero el origen con el que el usuario abre |Fess| no figura en él, se rechazan todos los registros y todos los inicios de sesión. La pantalla del usuario no muestra el motivo, así que consulte ``fess.log``: ``A passkey response came from an origin that is not in passkey.origins: origin=...`` indica el origen rechazado y el ajuste (solo se escribe el primero). Añada ese origen a ``passkey.origins``.

Uso
===

Inicio de sesión
----------------

Cuando las passkeys están activadas y el navegador admite WebAuthn, aparece un botón «Iniciar sesión con una llave de acceso» en el inicio de sesión de la pantalla de búsqueda y en la página de inicio de sesión de la pantalla de administración. El navegador solicita el autenticador y el usuario inicia sesión sin escribir un nombre de usuario.

Un inicio de sesión con passkey usa el mismo límite de tasa por dirección IP (``theme.api.login.*``) que un inicio de sesión con contraseña. Un fallo cuenta para el límite y un éxito devuelve el recuento (consulte :doc:`rate-limiting`). La pantalla no indica el motivo del fallo; muestra el mismo mensaje que ante una contraseña incorrecta.

Registro y eliminación de passkeys
------------------------------------------

Un usuario local registra y elimina sus propias passkeys en «Llaves de acceso» dentro de «Cambiar contraseña» (``/profile``) en el menú de usuario de la pantalla de búsqueda.

1. Introduzca un nombre para la passkey (hasta 64 caracteres) y la contraseña actual, y pulse «Registrar una llave de acceso».
2. Siga las indicaciones del navegador para crear la passkey en un autenticador.

- La contraseña actual es necesaria en cada registro. Un usuario local cuyo nombre y contraseña también acepta el directorio (LDAP) no puede registrar una passkey, porque la comprobación de la contraseña no puede saber qué cuenta ha verificado.
- Un usuario puede tener hasta 20 passkeys.
- La sección «Llaves de acceso» no se muestra a un usuario que no tiene passkeys y no puede registrar ninguna (un usuario de LDAP o SSO, o un navegador sin WebAuthn).
- Eliminar una passkey **cierra las demás sesiones de inicio de sesión** del usuario, para que no sobreviva una sesión abierta con un autenticador perdido. Funciona igual que un cambio de contraseña (consulte «Relación con la contraseña» más abajo). La sesión que realizó la eliminación se mantiene.

Acciones del administrador
--------------------------

La página de detalles de un usuario en «Usuario» de la pantalla de administración enumera las passkeys del usuario (etiqueta, hora de creación, hora del último uso). Un administrador no puede registrar una passkey, pero un administrador con permiso de edición puede eliminar una con «Restablecer», por ejemplo cuando el usuario ha perdido el autenticador. A continuación, el usuario puede registrar una passkey nueva. Un restablecimiento también cierra las sesiones de inicio de sesión de ese usuario (consulte «Relación con la contraseña» más abajo). Establecer una nueva contraseña para el usuario también elimina todas sus passkeys.

Después de volver a establecer ``passkey.enabled`` en ``false``, la página de detalles sigue enumerando las passkeys de un usuario que las tenga, y pueden eliminarse. Desactivar la función no elimina los datos de las passkeys.

Relación con la contraseña
==========================

- Una passkey y una contraseña son credenciales independientes. Cuando un usuario cambia su propia contraseña en «Cambiar contraseña» (``/profile``), con el cambio de contraseña forzado en el formulario de inicio de sesión o con ``POST /api/v2/auth/password``, las passkeys registradas se conservan y siguen pudiendo usarse para iniciar sesión.
- Cuando se establece una nueva contraseña para un usuario en «Usuario» de la pantalla de administración (una contraseña introducida al editar el usuario) o con ``password`` en ``PUT /api/admin/user/setting``, se eliminan todas las passkeys de ese usuario, para que una passkey registrada por alguien que conocía la contraseña anterior no sobreviva al restablecimiento. Esto también se aplica cuando un administrador edita allí su propia cuenta. Por cada passkey eliminada se escribe un registro ``DELETE_PASSKEY`` en el registro de auditoría (consulte :doc:`../install/security`). Una edición que no establece una nueva contraseña (por ejemplo, una que solo cambia los roles) conserva las passkeys, al igual que una edición rechazada porque el usuario se modificó después de leerlo. Para eliminar passkeys sin cambiar la contraseña, un administrador usa «Restablecer» en la página de detalles del usuario (consulte «Acciones del administrador» más arriba).
- Cuando se cambia una contraseña, las demás sesiones de inicio de sesión del usuario terminan (consulte :doc:`../install/security`). Esto incluye una sesión abierta con una passkey. Cada sesión comprueba como máximo una vez cada ``password.changed.check.interval`` segundos (valor predeterminado ``60``), por lo que las sesiones terminan dentro de ese tiempo.
- Una sesión que termina por un cambio de contraseña no puede registrar una passkey mientras tanto: un registro que se completa en ella se rechaza con ``401``, aunque se haya iniciado antes del cambio, y no se guarda ninguna passkey.
- Eliminar una passkey cierra las demás sesiones de la misma manera (véase más arriba).

Eliminación y cambio de nombre de usuarios
==========================================

Una passkey se vincula a un usuario únicamente por su nombre de usuario. Para que otro usuario con el mismo nombre no la herede, las passkeys también se eliminan en estos casos:

- Cuando se elimina un usuario.
- Cuando se crea un usuario (se elimina cualquier passkey que quede con ese nombre).
- Cuando se cambia el nombre de un usuario (se eliminan las passkeys del nombre anterior y del nuevo). Una passkey no sigue al cambio de nombre, por lo que el usuario debe registrarla de nuevo. Un cambio de nombre a uno que ya tiene otro usuario se rechaza antes de eliminar ninguna passkey.

Almacenamiento y copia de seguridad
===================================

Las passkeys se almacenan en el índice ``fess_user.passkey`` (el prefijo es ``index.user.index``, ``fess_user`` de forma predeterminada). El índice se crea cuando arranca |Fess| aunque las passkeys estén desactivadas, y se usa al eliminar o cambiar el nombre de un usuario y en la página de detalles del usuario. Si |Fess| no tiene permiso para crear índices, créelo antes de la actualización (consulte :ref:`upgrade-1510-passkey`).

El índice no se une al alias ``fess_user``, por lo que ``fess_user.bulk`` de «Copia de seguridad» en la pantalla de administración no contiene passkeys. Tras restaurar una copia de seguridad, los usuarios deben registrar de nuevo sus passkeys.

Requisitos
==========

- **HTTPS**: los navegadores permiten WebAuthn solo en un contexto seguro (HTTPS o ``localhost``). |Fess| también acepta un origen ``http`` en ``passkey.origins``, pero en producción sirva |Fess| mediante HTTPS e indique orígenes ``https://`` (consulte «Habilitación de HTTPS» en :doc:`../install/security`).
- **Navegador**: se requiere un navegador que ofrezca la API WebAuthn (``PublicKeyCredential``). En un navegador que no la tenga, no se muestra ni el botón de inicio de sesión ni la sección de registro.
- **Autenticador**: debe admitir credenciales detectables (discoverable credentials) y verificación de usuario (un PIN, biometría, etc.). |Fess| exige ambas, admite los algoritmos de firma ES256 y RS256 y no usa atestación.
- **Varios nodos**: el desafío (challenge) de una ceremonia de passkey se conserva en la sesión HTTP durante 5 minutos. Si ejecuta varios nodos detrás de un balanceador de carga, configure sesiones persistentes (sticky sessions) en el balanceador de carga. Para que el usuario siga con la sesión iniciada cuando un nodo se detiene, comparta además las sesiones entre los nodos (variable de entorno ``FESS_SESSION_STORE=opensearch``). Con el almacén compartido, añadir o quitar un plugin SSO invalida todas las sesiones almacenadas (consulte la nota de :doc:`sso-saml`). Para saber qué se comparte y qué ocurre cuando no se puede acceder al almacén de sesiones, consulte :doc:`session-store`.

API
===

Las API de passkeys están bajo ``/api/v2/auth/passkey``. Todas responden ``404`` mientras las passkeys están desactivadas, una vez que la solicitud ha superado las comprobaciones que todo endpoint v2 realiza primero. Los dos endpoints de inicio de sesión (``login/options`` y ``login/verify``) no necesitan token CSRF, por lo que siempre responden ``404``. Los demás endpoints responden ``403`` a un ``POST`` o ``DELETE`` sin sesión ni token CSRF válido, y ``404`` a una solicitud con sesión y token CSRF y a un ``GET``. Con ``login.required``, una llamada anónima a un endpoint distinto de los dos de inicio de sesión responde ``401``. ``features.passkey_enabled`` de ``/api/v2/ui/config`` indica si la función está disponible (consulte :doc:`../api/api-uiconfig`).

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Endpoint
     - Descripción
   * - ``POST /api/v2/auth/passkey/login/options``
     - Obtiene las opciones de inicio de sesión (el desafío).
   * - ``POST /api/v2/auth/passkey/login/verify``
     - Verifica la respuesta del autenticador e inicia sesión.
   * - ``GET /api/v2/auth/passkey``
     - Enumera las passkeys del usuario con sesión iniciada e indica si el usuario puede registrar una (``can_register``).
   * - ``POST /api/v2/auth/passkey/register/options``
     - Comprueba la contraseña actual (``current_password``) y obtiene las opciones de registro.
   * - ``POST /api/v2/auth/passkey/register/verify``
     - Verifica el nombre (``label``) y la respuesta del autenticador, y registra la passkey.
   * - ``DELETE /api/v2/auth/passkey/{credentialId}``
     - Elimina una passkey del usuario con sesión iniciada.

Las llamadas ``register`` y la eliminación necesitan el encabezado ``X-Fess-CSRF-Token``. Las dos llamadas de inicio de sesión no necesitan token CSRF, igual que ``/api/v2/auth/login``.

Solución de problemas
=====================

No se muestra el botón de passkey
-----------------------------------------

- Compruebe ``features.passkey_enabled`` de ``/api/v2/ui/config``. Si es ``false``, busque una advertencia en ``fess.log`` para ver si los ajustes son utilizables (consulte «Cuándo permanece desactivada la función» más arriba).
- Compruebe que |Fess| se reinició tras el cambio.
- Compruebe que el navegador admite WebAuthn y que la página se abre mediante HTTPS (o ``localhost``).
- Si usa un tema distinto del incluido, el tema debe admitir el botón de passkey.

Falla el registro o el inicio de sesión
---------------------------------------

- Si ``fess.log`` contiene una advertencia con ``is not in passkey.origins``, añada a ``passkey.origins`` el origen abierto en el navegador.
- Después de cambiar ``passkey.rp.id``, las passkeys registradas antes del cambio no se pueden usar. Elimine las passkeys antiguas y regístrelas de nuevo.
