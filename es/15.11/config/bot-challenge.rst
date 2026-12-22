===================================
Configuración del desafío para bots
===================================

.. note::

   El desafío para bots es una :doc:`función experimental <experimental-features>`. Está desactivado de forma predeterminada y, en una versión futura, puede cambiar de forma incompatible o eliminarse.

Descripción general
===================

El desafío para bots exige un «pase (cookie)» a las solicitudes que realizan una búsqueda. A los clientes sin pase se les devuelve una página que hace que el navegador resuelva un pequeño cálculo (proof-of-work), y solo se emite un pase a los clientes que lo resuelven. Se utiliza para reducir la carga que producen los scrapers que envían un gran número de solicitudes a la página de búsqueda y a la API de búsqueda.

Funcionamiento
==============

1. Cuando un cliente sin pase accede a una ruta objetivo (de forma predeterminada, la página de búsqueda, la página de chat, la API de búsqueda y la API de chat), se devuelve HTTP 403. Para el acceso a páginas se devuelve la página de desafío, y para el acceso a la API se devuelve JSON (``{"error":"challenge_required",...}``).
2. El script de la página de desafío resuelve un proof-of-work SHA-256 y envía la solución a |Fess| junto con el valor de ``navigator.webdriver`` del navegador.
3. |Fess| verifica la solución y rechaza a los clientes cuyo ``webdriver`` es ``true`` y a los clientes cuyo User-Agent o ``Sec-CH-UA`` contiene ``HeadlessChrome``.
4. A los clientes que lo superan se les emite una cookie de pase firmada (``fess_bot_pass``, HttpOnly, SameSite=Lax). La página se vuelve a cargar automáticamente y se muestran los resultados de búsqueda.
5. Mientras el pase sea válido, se puede buscar sin desafío.

El pase y el desafío son cadenas firmadas con HMAC que incluyen una fecha de caducidad, y están asociadas al User-Agent (no a la dirección IP). |Fess| no las almacena.

Configuración
=============

Se configura en ``app/WEB-INF/classes/fess_config.properties``.

::

    # Habilitar el desafío para bots (predeterminado: false)
    bot.challenge.enabled=true

    # Clave utilizada para la firma. Con varios nodos, establezca el mismo valor en todos los nodos
    bot.challenge.secret=<cadena aleatoria>

.. list-table::
   :header-rows: 1
   :widths: 34 20 46

   * - Configuración
     - Valor predeterminado
     - Descripción
   * - ``bot.challenge.enabled``
     - ``false``
     - Habilita el desafío para bots.
   * - ``bot.challenge.secret``
     - (vacío)
     - Clave de firma del pase y del desafío. Si está vacía, se genera una clave aleatoria por cada proceso.
   * - ``bot.challenge.ttl.seconds``
     - ``1800``
     - Periodo de validez del pase (en segundos).
   * - ``bot.challenge.pow.difficulty.bits``
     - ``16``
     - Número de bits cero iniciales que debe tener el hash del proof-of-work. Cada incremento de 1 duplica la cantidad media de cálculo. Si se establece en 0, no se realiza el proof-of-work y solo se comprueba lo que declara el navegador.
   * - ``bot.challenge.paths``
     - ``/search,/chat,/api/v2/search,/api/v2/chat,/api/v2/documents,/api/v2/related-content,/api/v2/related-queries,/api/v1,/json,/suggest``
     - Rutas que exigen un pase (sin incluir la ruta de contexto). Se aplica a las rutas indicadas y a todo lo que cuelga de ellas (para ``/search``, ``/search/...``). Las comprobaciones de estado (``/api/v1/health``, ``/api/v2/health``) nunca se ven afectadas.
   * - ``bot.challenge.exempt.ips``
     - (vacío)
     - IP de clientes exentas del desafío. Indique, por ejemplo, las IP utilizadas para la monitorización. Detrás de un proxy inverso que no envía ``X-Forwarded-For``, todos los clientes aparecen con la IP del proxy, por lo que no debe indicar ``127.0.0.1``.
   * - ``bot.challenge.exempt.user.agents``
     - ``Googlebot,bingbot``
     - Subcadenas de User-Agent exentas del desafío (no distingue entre mayúsculas y minúsculas).

Después de cambiar la configuración, reinicie |Fess|.

Exenciones
==========

No se exige pase a las siguientes solicitudes.

- Solicitudes desde una dirección IP incluida en ``bot.challenge.exempt.ips``
- Solicitudes cuyo User-Agent contiene alguno de los valores de ``bot.challenge.exempt.user.agents``
- Solicitudes a la API que llevan un token de acceso registrado y dentro de su periodo de validez (consulte :doc:`../admin/accesstoken-guide`)

Si su monitorización llama a ``/json?type=ping``, incluya su dirección IP en ``bot.challenge.exempt.ips`` o envíe un token de acceso. Las comprobaciones de estado (``/api/v1/health``, ``/api/v2/health``) no requieren pase, por lo que no necesitan ninguna exención.

Si desea que los motores de búsqueda indexen una instancia pública, conserve el valor predeterminado ``Googlebot,bingbot``. Como el User-Agent se puede falsificar, esta exención significa que toda la comprobación se puede eludir con un solo encabezado.

Uso con varios nodos
====================

Si ``bot.challenge.secret`` está vacío, cada proceso utiliza una clave distinta. Si coloca varios nodos detrás de un balanceador de carga, establezca el mismo valor en todos los nodos. De lo contrario, un nodo rechazará el pase emitido por otro nodo.

Utilice para ``bot.challenge.secret`` un valor distinto de ``app.cipher.key``. El valor predeterminado de ``app.cipher.key`` es público.

Temas
=====

El tema ``bootstrap`` incluido vuelve a cargar la página para superar el desafío cuando la API de búsqueda devuelve ``challenge_required`` (como máximo una vez cada 10 segundos).

Si utiliza un tema SPA propio, necesita el mismo tratamiento. Cuando la respuesta de la API de búsqueda (incluida la API de chat) es HTTP 403 y el cuerpo es ``{"error":"challenge_required","challenge_url":"..."}``, vuelva a cargar la página manteniendo abierta la dirección de la página de búsqueda, o navegue a ``challenge_url``.

Limitaciones
============

- El desafío para bots sirve para detener a los clientes que no contemplan este mecanismo. Se detiene a los clientes HTTP que no ejecutan JS y a los clientes que automatizan un navegador con la configuración predeterminada.
- No se puede detener a los scrapers creados teniendo en cuenta este mecanismo. Un cliente que obtiene el desafío, resuelve por su cuenta el proof-of-work y envía ``webdriver=false`` y un User-Agent normal puede obtener un pase. Lo mismo ocurre con un navegador que oculta los indicios de automatización.
- Como el pase se puede reutilizar hasta que caduca, el cálculo del proof-of-work se realiza una vez por pase, no una vez por solicitud.
- Los clientes que llaman a la API desde un navegador de otro origen (como los widgets que usan CORS) siempre son rechazados, porque no se envía la cookie ``SameSite=Lax``.
- La página de desafío muestra textos breves (mientras calcula, cuando falla la comprobación y para un navegador sin JavaScript) en el idioma de mayor prioridad del encabezado ``Accept-Language`` del navegador, si es uno de los 16 idiomas de la consola. Solo se lee ese primer idioma: con ``sr, ja;q=0.9`` la página está en inglés, no en japonés. Si no hay traducción para el idioma, o la solicitud no lleva el encabezado, se usa el inglés.
- De forma predeterminada no se incluyen las siguientes rutas.

  - ``/api/v2/suggest-words`` y ``/api/v2/popular-words``: el tema incluido las llama desde la página principal. La página principal no está afectada, por lo que en el primer acceso el visitante no tiene pase allí; si añade estas rutas, dejan de mostrarse las sugerencias y las palabras populares.
  - ``/api/v2/labels``: algunos temas la llaman desde la página principal.
  - ``/mcp`` (plugin de servidor MCP): los clientes MCP no pueden ejecutar el desafío. Para protegerla, establezca ``mcp.auth.mode`` en ``fess_token`` para que se exija un token de acceso. No se admite añadir ``/mcp`` a ``bot.challenge.paths``: devuelve la página HTML del desafío incluso con un token de acceso.
  - ``/go/`` y las miniaturas: añádalas a ``bot.challenge.paths`` si lo necesita.

- Si necesita bloquear de forma fiable, utilice un proxy inverso o un WAF situado delante (límite de tasa, servicios de protección contra bots, etc.).

Registros
=========

- Al habilitarlo, se escribe en ``fess.log`` al iniciar una línea de advertencia que indica que se ha habilitado una función experimental.
- Cuando ``bot.challenge.secret`` está vacío, se escribe una línea INFO que indica que se ha generado una clave.
- Las solicitudes rechazadas solo se registran en el nivel DEBUG.
