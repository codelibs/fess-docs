=================
Palabra sugerida
=================

Descripción general
===================

La página de palabras sugeridas administra las palabras que se muestran en las sugerencias de palabras clave.

Método de gestión
==================

Método de visualización
-----------------------

Para abrir la página de lista de palabras sugeridas que se muestra a continuación, haga clic en [Sugerir > Palabra sugerida] en el menú izquierdo.

|image0|

Si desea eliminar las palabras de un tipo de palabra, haga clic en el botón Eliminar de ese tipo. Aparecerá un cuadro de diálogo de confirmación.


Tipo de palabra
:::::::::::::::

- Todo: Todas las palabras registradas
- Documento: Palabras generadas a partir de documentos indexados
- Término de búsqueda: Palabras generadas a partir de registros de búsqueda

Número de palabras
::::::::::::::::::

Número de palabras registradas

.. note::
   Eliminar todas las palabras (tipo "Todo") no quita las palabras adicionales de las sugerencias: se vuelven a registrar a partir de la configuración de palabras adicionales justo después de la eliminación. Para que una palabra adicional deje de sugerirse, elimine su configuración en [Sugerir > Palabra elevada] (consulte :doc:`elevateword-guide`).

Candidatos de sugerencia a partir de documentos
===============================================

El trabajo "Suggest Indexer" crea candidatos de sugerencia a partir de las palabras de los documentos indexados. |Fess| 15.10 añade dos pasos:

- Palabras compuestas: una secuencia de sustantivos adyacentes (``新型コロナ``, ``健康診断``) se añade como un único candidato; se detecta a partir de las categorías gramaticales que devuelve el analizador japonés. Solo se usa una secuencia de 2 a ``fess.suggest.compound.max.tokens`` tokens con un máximo de ``fess.suggest.compound.max.length`` caracteres, y no se crea ninguna parte de una secuencia más larga. Las palabras de la secuencia siguen siendo candidatos por sí mismas. Un documento en un idioma cuyo analizador no devuelve categorías gramaticales no obtiene palabras compuestas.
- Exclusión de fragmentos: no se convierten en candidatos una palabra formada solo por la tsu pequeña y la marca de vocal larga (``ッ``, ``ー``), una palabra sin letras ni dígitos (un símbolo, un emoji) ni una forma flexionada de un adjetivo que no es una palabra (``なかっ``, ``大き``). En un documento cuyo idioma es ``ja`` o no está definido, tampoco una sola letra o un solo dígito ASCII ni un solo carácter hiragana o katakana. Los candidatos de los registros de búsqueda se excluyen solo con las dos primeras reglas, de modo que se conservan términos de búsqueda cortos como ``ai`` y ``月``.

Las siguientes propiedades del sistema cambian este comportamiento.

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - Propiedad
     - Valor predeterminado
     - Descripción
   * - ``fess.suggest.compound.enabled``
     - ``true``
     - Crea las palabras compuestas. Cualquier valor distinto de ``true`` (sin distinguir mayúsculas y minúsculas) lo desactiva.
   * - ``fess.suggest.compound.max.tokens``
     - ``5``
     - El número máximo de tokens de una palabra compuesta. Un valor menor que 2, o un valor que no es un número, vuelve al valor predeterminado.
   * - ``fess.suggest.compound.max.length``
     - ``20``
     - El número máximo de caracteres de una palabra compuesta. Un valor mayor que 30 se usa como 30. Un valor de 0 o menor, o un valor que no es un número, vuelve al valor predeterminado.
   * - ``fess.suggest.compound.break.chars``
     - Los paréntesis, corchetes, llaves y corchetes angulares ``()[]{}<>`` y sus formas de ancho completo y japonesas (``（）［］｛｝＜＞〈〉《》「」『』【】〔〕``)
     - Los caracteres que interrumpen una palabra compuesta; cada carácter del valor es uno de ellos. Un token que contiene uno de ellos no se incluye en una palabra compuesta, y la secuencia termina antes de él. El valor sustituye al valor predeterminado en lugar de añadirse a él. Un valor vacío significa que no hay ningún carácter de interrupción.
   * - ``fess.suggest.compound.break.tokens``
     - ``ら``
     - Las formas superficiales de los tokens que interrumpen una palabra compuesta, separadas por comas (por ejemplo, ``ら,たち,等``). Un token cuya forma superficial es exactamente una de ellas (distinguiendo mayúsculas y minúsculas) se trata como un token con un carácter de interrupción. El valor sustituye al valor predeterminado. Un valor vacío significa que no hay ningún token de interrupción.
   * - ``fess.suggest.fragment.filter.enabled``
     - ``true``
     - Excluye los fragmentos descritos arriba. ``false`` (cualquier valor distinto de ``true``) desactiva todas las reglas excepto la de los adjetivos flexionados, incluidas las reglas de las dos propiedades siguientes. Los símbolos de ambos extremos de una palabra compuesta se eliminan sea cual sea este valor.
   * - ``fess.suggest.fragment.inflection.enabled``
     - ``true``
     - Excluye las formas flexionadas de adjetivos que no son palabras (``なかっ``, ``大き``, ``難し``). No depende de ``fess.suggest.fragment.filter.enabled``; cualquier valor distinto de ``true`` lo desactiva.
   * - ``fess.suggest.fragment.latin.short.enabled``
     - ``false``
     - ``true`` excluye también las palabras de 2 letras o dígitos ASCII (``jp``, y también ``ai``). Solo se usa mientras ``fess.suggest.fragment.filter.enabled`` está activado.
   * - ``fess.suggest.fragment.single.han.enabled``
     - ``false``
     - ``true`` excluye también un solo carácter han (``月``). Solo se usa mientras ``fess.suggest.fragment.filter.enabled`` está activado.

Las palabras compuestas y los adjetivos flexionados se detectan con una solicitud adicional al analizador por cada bloque de texto. La solicitud solo deja de enviarse cuando tanto ``fess.suggest.compound.enabled`` como ``fess.suggest.fragment.inflection.enabled`` están desactivados.

Añada las propiedades como opciones de JVM a ``FESS_JAVA_OPTS``: en ``bin/fess.in.sh`` (``bin\fess.in.bat`` en Windows) o, con Docker, en la variable de entorno ``FESS_JAVA_OPTS`` del contenedor.

::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Dfess.suggest.compound.max.length=15"

Las propiedades se leen cuando |Fess| se inicia. Después de un cambio, reinicie |Fess| y ejecute el trabajo "Suggest Indexer" para actualizar los candidatos de sugerencia. Las leen tanto la aplicación web, que añade los candidatos de los registros de búsqueda, como el trabajo "Suggest Indexer", que se ejecuta como un proceso independiente; |Fess| transmite a ese proceso las opciones ``-Dfess.suggest.*`` de la aplicación web.

Para recuperar los candidatos de 15.9, establezca las tres opciones ``-Dfess.suggest.compound.enabled=false``, ``-Dfess.suggest.fragment.filter.enabled=false`` y ``-Dfess.suggest.fragment.inflection.enabled=false`` (consulte :ref:`upgrade-1510-suggest-candidates`).


.. |image0| image:: ../../../resources/images/es/15.11/admin/suggest-1.png

