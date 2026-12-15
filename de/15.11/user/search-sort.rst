==================
Sortierte Suche
==================

Sie können Suchergebnisse nach Feldern wie dem Suchdatum sortieren.

Sortierbare Felder
--------------------

Standardmäßig können die folgenden Felder zum Sortieren angegeben werden.

.. list-table::
   :header-rows: 1

   * - Feldname
     - Beschreibung
   * - created
     - Datum und Uhrzeit des Crawlings
   * - content_length
     - Größe des gecrawlten Dokuments
   * - last_modified
     - Datum und Uhrzeit der letzten Änderung des gecrawlten Dokuments
   * - filename
     - Dateiname
   * - score
     - Punktzahl (Score)
   * - timestamp
     - Datum und Uhrzeit der Dokumentindizierung
   * - click_count
     - Anzahl der Klicks auf das Dokument
   * - favorite_count
     - Anzahl der Favorisierungen des Dokuments

Tabelle: Liste der sortierbaren Felder


Sie können auch eigene Felder als Sortierziel hinzufügen. Geben Sie dazu in ``query.additional.sort.fields`` in ``fess_config.properties`` die gewünschten Feldnamen durch Kommas getrennt an (der Standardwert ist leer). Die hier angegebenen Felder werden zu den oben genannten Standardfeldern hinzugefügt und stehen dann zur Sortierung zur Verfügung. Zu beachten ist, dass die als Sortierziel vorgesehenen Felder zuvor im Index registriert sein müssen.

Verwendung
-----------

Bei der Suche können Sortierkriterien ausgewählt werden. Sortierkriterien können im Suchoptionen-Dialog ausgewählt werden, der durch Klicken auf die Schaltfläche „Optionen“ angezeigt wird.

|image0|

Um im Suchfeld zu sortieren, geben Sie „sort:Feldname“ in das Suchformular ein, wobei sort und Feldname durch einen Doppelpunkt (:) getrennt sind.

Das Folgende sucht nach fess und sortiert nach Dokumentgröße in aufsteigender Reihenfolge.

::

    fess sort:content_length

Um in absteigender Reihenfolge zu sortieren, fügen Sie ``.desc`` hinter dem Feldnamen an.

::

    fess sort:content_length.desc

Als Suffix nach dem Feldnamen kann ``.asc`` (aufsteigend) oder ``.desc`` (absteigend) angegeben werden; wird es weggelassen, wird aufsteigend sortiert.

Um nach mehreren Feldern zu sortieren, geben Sie diese wie folgt durch Kommas (,) getrennt an. Das zuerst angegebene Feld hat Vorrang, und Dokumente mit demselben Wert für dieses Feld werden anhand des nächsten Feldes sortiert.

::

    fess sort:content_length.desc,last_modified

.. note::
   Wenn Sie in ``sort:`` in den Suchbegriffen einen Feldnamen angeben, der nicht in der Liste der sortierbaren Felder enthalten ist, oder eine andere Sortierreihenfolge als ``asc`` oder ``desc``, führt das nicht zu einem Fehler.
   Stattdessen wird ``sort:`` nicht als Sortierbedingung behandelt, und die Suche wird erneut ausgeführt, wobei die Sonderzeichen im gesamten Suchbegriff (etwa ``:``) als gewöhnliche Zeichen behandelt werden.
   Die Ergebnisse werden nicht sortiert, und in den meisten Fällen werden keine Dokumente gefunden.

   Wird derselbe Wert im Parameter ``sort`` der Such-API angegeben, führt das zu einem Fehler (400 Bad Request).

.. |image0| image:: ../../../resources/images/en/15.11/user/search-sort-1.png
.. pdf            :width: 300 px
