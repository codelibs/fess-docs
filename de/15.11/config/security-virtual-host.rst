================
Virtueller Host
================

Über virtuelle Hosts
====================

|Fess| kann Suchergebnisse basierend auf dem Hostnamen (dem Wert des HTTP-``Host``-Headers) differenzieren, mit dem auf |Fess| zugegriffen wird.
Ein einzelner |Fess|-Server kann unter mehreren Hostnamen veröffentlicht werden, wobei je nach Hostname unterschiedliche Suchziele (Crawl-Konfigurationen) und Seitendesigns bereitgestellt werden können.
Auch der Suchbildschirm kann für jeden Host anders aussehen: Für einen Host wird das Theme verwendet, dessen Name mit dem virtuellen Hostnamen übereinstimmt.

Die Funktion für virtuelle Hosts ist standardmäßig deaktiviert (nicht konfiguriert). Die Einrichtung erfolgt mit den folgenden Schritten.

Systemkonfiguration
-------------------

Konfigurieren Sie unter :doc:`Administratorhandbuch > Allgemeine Einstellungen <../admin/general-guide>` im Abschnitt „Virtueller Host“ die Zuordnung zwischen dem Hostnamen der Anfrage und dem virtuellen Hostnamen. Geben Sie den hier konfigurierten virtuellen Hostnamen in der Crawl-Konfiguration an.

**Format**

Tragen Sie einen virtuellen Host pro Zeile im folgenden Format ein:

::

   Headername:Headerwert=VirtuellerHostname

.. list-table::

   * - *Headername*
     - Name des HTTP-Anfrage-Headers, der für die Auswertung verwendet wird. Normalerweise wird ``Host`` angegeben. Bei Zugriffen über einen Reverse-Proxy kann auch ``X-Forwarded-Host`` angegeben werden.
   * - *Headerwert*
     - Der im obigen Header enthaltene Hostname (bei Bedarf im Format ``Hostname:Portnummer``). Wenn der vom Client beim Zugriff gesendete Headerwert vollständig übereinstimmt (Groß-/Kleinschreibung wird nicht berücksichtigt), wird dieser virtuelle Host angewendet.
   * - *VirtuellerHostname*
     - Virtueller Hostname, der in der Crawl-Konfiguration angegeben wird

**Beispiel**

::

   Host:abc.example.com=host1
   Host:192.168.1.123:8080=host2

.. note::

   Die Auswertung erfolgt nicht durch Namensauflösung (DNS), sondern durch Zeichenkettenvergleich mit dem Wert des Anfrage-Headers.
   Der vom Browser gesendete ``Host``-Header enthält bei Standardports (HTTP: 80, HTTPS: 443) keine Portnummer; bei anderen Ports wird die Portnummer im Format ``Hostname:Portnummer`` mitgesendet.
   Wenn der Dienst daher über einen Nicht-Standardport erreichbar ist, muss die Portnummer explizit angegeben werden, z. B. ``Host:abc.example.com:8080=host1``.

.. note::

   Für virtuelle Hostnamen können nur alphanumerische Zeichen und Unterstriche ( ``a-z`` , ``A-Z`` , ``0-9`` , ``_`` ) verwendet werden.
   Andere Zeichen werden automatisch entfernt.

   Die folgenden Namen sind reserviert und können nicht als virtuelle Hostnamen verwendet werden:
   ``admin`` , ``common`` , ``error`` , ``login`` , ``profile``

Seitendesign pro virtuellem Host
--------------------------------

Um einem virtuellen Host einen eigenen Suchbildschirm zu geben, installieren Sie ein Theme, dessen ``name`` in ``theme.yml`` der virtuelle Hostname in Kleinbuchstaben ist (zum Beispiel ``host1``).
Eine Anfrage, die dem virtuellen Host entspricht, wird mit diesem Theme ausgeliefert; jede andere Anfrage mit dem Standardtheme.
Das Theme muss nicht als Standard festgelegt werden. Wie Sie aus einem mitgelieferten Theme ein eigenes Theme erstellen, lesen Sie unter :ref:`theme-customize-bundled`; wie Sie es installieren, unter :doc:`../admin/theme-guide`.

.. note::

   Seit |Fess| 15.9 werden beim Speichern der Konfiguration keine JSPs mehr unter ``WEB-INF/view/VirtuellerHostname`` generiert.
   Der Anmeldebildschirm (``/login/``) ist für alle virtuellen Hosts derselbe (``WEB-INF/view/admin/login/``) und kann nicht pro virtuellem Host geändert werden.
   Ein eigenes Aussehen pro virtuellem Host erhalten Sie, wie oben beschrieben, mit einem Theme, das nach dem virtuellen Host benannt ist.


Crawl-Konfiguration
-------------------

Geben Sie „Virtueller Host“ in der Web-Crawl-Konfiguration, der Datei-Crawl-Konfiguration oder der Datenspeicher-Crawl-Konfiguration an.
Unter „Virtueller Host“ wird einer der in der Systemkonfiguration definierten virtuellen Hostnamen angegeben. Einer Crawl-Konfiguration können auch mehrere virtuelle Hosts zugewiesen werden (ein Eintrag pro Zeile).

Suchanfragen, die über einen virtuellen Host eingehen, zeigen ausschließlich Dokumente aus den Crawl-Konfigurationen an, denen dieser virtuelle Host zugewiesen ist.
Bei Zugriffen, die keinem virtuellen Host entsprechen (normaler Zugriff ohne konfigurierte virtuelle Hosts), wird diese Einschränkung nicht angewendet, und alle Suchergebnisse werden wie gewohnt angezeigt.

.. note::

   Virtuelle Hosts teilen die Suchziele auf; sie sind kein Mittel zur Zugriffsbeschränkung. Wenn Sie virtuelle Hosts verwenden, greifen Sie immer über den Namen eines virtuellen Hosts zu. Ein Zugriff über die IP-Adresse oder mit einem ``Host``-Header, der nicht zur Einstellung passt (zum Beispiel wenn ein Reverse-Proxy ``Host`` umschreibt), entspricht keinem virtuellen Host, und auch Dokumente mit einem virtuellen Host werden zurückgegeben. Beschränken Sie Dokumente, die bestimmte Benutzer nicht sehen dürfen, über Rollen.

**Beispiel**

.. list-table::

   * - *Virtueller Host*
     - ``host1``


Benutzer-Tags
-------------

Auch die Tags, die angemeldete Benutzer an Suchergebnisse vergeben („Meine Tags“), folgen dem virtuellen Host, wenn die Tag-Funktion aktiviert ist. Ein auf einem virtuellen Host erstelltes Tag wird nur auf diesem virtuellen Host aufgelistet und kann nur dort verwendet werden. Eine Anfrage, die zu keinem virtuellen Host passt, sieht alle Tags. Ein Tag mit virtuellem Host wird nur an die Dokumente der Crawl-Konfigurationen vergeben, die diesen virtuellen Host haben. Weitere Informationen finden Sie unter :doc:`../admin/tagtype-guide` und :doc:`../api/api-tag`.
