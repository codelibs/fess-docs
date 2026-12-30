===================================
Compartir sesiones HTTP entre nodos
===================================

.. note::

   Esta función es experimental. En una versión futura puede cambiar de forma incompatible o eliminarse (consulte :doc:`experimental-features`). Si observa algún problema, háganoslo saber en el foro o por otra vía.

Descripción general
===================

De forma predeterminada, cada nodo de |Fess| guarda sus sesiones HTTP en su propia memoria. Si ejecuta varios nodos de |Fess| detrás de un balanceador de carga, configure sesiones persistentes (sticky sessions) para que el balanceador de carga dirija a cada cliente siempre al mismo nodo, tanto si los nodos comparten las sesiones como si no. Para que un usuario siga con la sesión iniciada cuando un nodo se detiene o el balanceador de carga tiene que dirigirlo a otro nodo, comparta las sesiones: defina la variable de entorno ``FESS_SESSION_STORE=opensearch`` en todos los nodos. Las sesiones se guardan entonces en el índice ``fess_config.session`` del motor de búsqueda, y un nodo puede leer una sesión creada por otro. Esto incluye el estado de inicio de sesión y lo que una operación con passkey o un inicio de sesión SSO conserva en la sesión entre dos solicitudes (consulte :doc:`security-passkey` y :doc:`sso-saml`). Sin valor, con un valor vacío o con ``memory``, las sesiones permanecen en la memoria de cada nodo. Un valor desconocido se notifica en la salida de error estándar y se trata como ``memory``.

Para añadir o quitar un plugin SSO, lo que invalida todas las sesiones guardadas, consulte la nota de :doc:`sso-saml`.

Definir la variable
===================

Defina ``FESS_SESSION_STORE=opensearch`` en todos los nodos como se indica a continuación y reinicie |Fess|.

- Paquete ZIP: ejecute ``export FESS_SESSION_STORE=opensearch`` en el shell que arranca ``bin/fess``, o añada esa línea a ``bin/fess.in.sh``. En Windows, si arranca ``bin\fess.bat``, añada ``set FESS_SESSION_STORE=opensearch`` a ``bin\fess.in.bat``. Un servicio de Windows registrado con ``service.bat`` no recibe ``FESS_SESSION_STORE`` desde ``fess.in.bat``; defínala como variable de entorno del sistema. Después reinicie el servicio y, si el servicio no recoge la variable, reinicie también Windows.
- Paquete RPM/DEB: añada ``FESS_SESSION_STORE=opensearch`` al archivo de entorno, ``/etc/sysconfig/fess`` (RPM) o ``/etc/default/fess`` (DEB).
- Docker: añada la variable a ``environment`` del servicio de |Fess| en ``compose.yaml``::

      services:
        fess01:
          environment:
            - "FESS_SESSION_STORE=opensearch"

Para cambiar el tiempo de espera de la sesión, consulte :ref:`session-timeout`. Use el mismo valor en todos los nodos. El nombre de la cookie de sesión (:ref:`session-cookie-name`) también debe ser el mismo en todos los nodos.

Guardado y fallos
=================

Un nodo guarda en el motor de búsqueda las sesiones que ha tocado una solicitud antes de enviar la respuesta, por lo que un cliente que envía su siguiente solicitud a otro nodo justo después de la respuesta, por ejemplo directamente tras iniciar sesión, encuentra allí la sesión. Los cambios realizados una vez iniciada la respuesta se guardan al final de la solicitud.

Cuando el motor de búsqueda no se puede leer o escribir, la solicitud se responde igualmente y se escribe en el registro una advertencia como «Failed to save the session to the session store.» o «Failed to load the session from the session store. The session is kept in memory only.» (como máximo una vez por minuto). El nodo conserva entonces la sesión solo en su propia memoria, y los demás nodos no la ven hasta que pueda guardarse de nuevo. Cuando un nodo que no tiene una copia de la sesión no puede leerla, esa solicitud se trata como si no se hubiera iniciado sesión, la cookie de sesión se conserva y la sesión se vuelve a leer en la siguiente solicitud. Cuando la lectura de esa sesión lleva un minuto fallando sin cesar, el cliente recibe en su lugar una cookie de sesión nueva, para que los inicios de sesión con el formulario de inicio de sesión o mediante SSO no queden bloqueados. Cuando un cierre de sesión no puede eliminar la sesión almacenada, el nodo rechaza esa sesión a partir de ese momento, pero los demás nodos la aceptan hasta que caduque. El nodo recuerda las sesiones rechazadas solo en memoria (las últimas 1024) y las olvida al reiniciarse.

Sin ``FESS_SESSION_STORE``, cada nodo conserva sus sesiones solo en su propia memoria, y un cliente que se dirige a otro nodo no tiene la sesión iniciada allí.

Qué no se comparte entre nodos
==============================

- Las condiciones de búsqueda y los números de página de las listas de la interfaz de administración se guardan en cada nodo, por lo que no acompañan a un cliente que se dirige a otro nodo.
- Cuando varios nodos atienden a la vez solicitudes de la misma sesión, el último guardado sustituye la sesión completa y se pierde lo que cambió otro nodo.

Eliminar el índice de sesiones
==============================

Si el índice ``fess_config.session`` se elimina mientras hay nodos en marcha, el siguiente guardado lo vuelve a crear sin el mapping correcto. Para eliminarlo, detenga todos los nodos, elimine el índice y arranque los nodos, que lo crean con la definición correcta. Todos los usuarios tienen que volver a iniciar sesión.
