======================
Der Befehl fess-setup
======================

``bin/fess-setup`` (unter Windows ``bin\fess-setup.bat``) liegt den ZIP-, RPM- und DEB-Paketen von |Fess| bei (die Beispielpfade unten sind die des ZIP-Pakets).
Es installiert, was |Fess| benötigt, aber nicht mitliefert: OpenSearch mit den von |Fess|
benötigten Plugins, Node.js für die Playwright-Plugins, |Fess|-Plugins und Themes. Außerdem prüft es eine
Installation. Zudem setzt es das Anfangspasswort des Benutzers ``admin`` und den Chiffrierschlüssel (``init``). Außerdem kann der Befehl gespeicherte Werte auf einen neuen Verschlüsselungsschlüssel umstellen (``rekey``).

Führen Sie es im |Fess|-Verzeichnis aus. Ohne Argumente gibt es die Liste der Befehle aus.

::

    $ cd /path/to/fess-15.11.0
    $ bin/fess-setup <command> [options]

.. note::

   Bei den RPM-/DEB-Paketen gehören ``fess``, ``fess-setup``, ``fess.in.sh`` und ``generate-thumbnail`` in ``/usr/share/fess/bin`` dem Benutzer ``fess`` und können vom Benutzer ``fess`` verändert werden. Führt ein Administrator ``fess-setup`` mit ``sudo`` aus, wird ein Skript, das der Benutzer ``fess`` verändern kann, als ``root`` ausgeführt. Prüfen Sie vor der Ausführung, dass das Skript nicht verändert wurde.

Exit-Codes
==========

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Code
     - Bedeutung
   * - ``0``
     - Der Befehl war erfolgreich.
   * - ``1``
     - Der Befehl ist fehlgeschlagen: zum Beispiel ist ein Download fehlgeschlagen, die angeforderte
       Version existiert nicht, OpenSearch veröffentlicht für diese Plattform keinen Build, oder
       ``check`` hat ein Problem gefunden.
   * - ``2``
     - Die Befehlszeile ist fehlerhaft: ein unbekannter Befehl oder ein fehlendes Argument wie ein
       Plugin-Name.

Installation von OpenSearch und Node.js
=======================================

install opensearch
------------------

::

    $ bin/fess-setup install opensearch [--dest <dir>] [--version <version>] [--keep-bundled-plugins]

Lädt die von diesem |Fess| unterstützte OpenSearch-Version nach ``opensearch/`` im
|Fess|-Verzeichnis herunter, installiert die vier von |Fess| benötigten Plugins
(``opensearch-analysis-fess``, ``opensearch-analysis-extension``, ``opensearch-minhash`` und
``opensearch-configsync``) und fügt der ``config/opensearch.yml`` dieser Installation die folgenden
Einstellungen hinzu:

- ``configsync.config_path``, gesetzt auf das Verzeichnis ``config/dictionary`` dieses OpenSearch
- ``plugins.security.disabled: true``

Außerdem entfernt der Befehl die mitgelieferten Plugins ``opensearch-security-analytics`` und
``opensearch-performance-analyzer``, die |Fess| nicht verwendet; auch das OpenSearch im Docker-Image
enthält sie nicht. Ein Plugin, das im Download nicht enthalten ist, wird übersprungen.

Eine Einstellung, die ``opensearch.yml`` bereits enthält, wird nicht erneut hinzugefügt, und
``plugins.security.disabled: true`` wird nicht hinzugefügt, wenn die Datei irgendeine
``plugins.security.*``-Einstellung enthält. Existiert das OpenSearch-Verzeichnis bereits, wird der
Download übersprungen; ein erneuter Aufruf für eine vorhandene Installation fügt daher nur die
fehlenden Einstellungen hinzu.

Der Befehl gibt jede hinzugefügte Einstellung aus und anschließend, ob ``bin/fess.in.sh`` dieses
OpenSearch selbst findet. Das ist der Fall, wenn es das einzige OpenSearch mit einem Verzeichnis
``config/dictionary`` unter ``opensearch/`` im |Fess|-Verzeichnis ist: ``bin/fess.in.sh`` (unter
Windows ``bin\fess.in.bat``) setzt dann ``FESS_DICTIONARY_PATH`` auf ``dictionary/``, was OpenSearch
relativ zu seinem eigenen Konfigurationsverzeichnis auflöst; der Wert bezeichnet also das
Verzeichnis ``config/dictionary`` dieses OpenSearch. Für ein OpenSearch auf demselben Host ist
nichts weiter zu konfigurieren. Andernfalls gibt der Befehl die Werte für ``SEARCH_ENGINE_HTTP_URL``
und ``FESS_DICTIONARY_PATH`` aus, die zu setzen sind, wie in :doc:`install-linux` oder
:doc:`install-windows` beschrieben. Ein relativer Pfad sorgt dafür, dass die von |Fess| angelegten
Indizes weiter funktionieren, wenn das OpenSearch-Verzeichnis verschoben wird, etwa bei einem
Upgrade in ein benachbartes Verzeichnis. Ein absoluter ``FESS_DICTIONARY_PATH`` kann weiterhin
gesetzt werden.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Beschreibung
   * - ``--dest <dir>``
     - Das Verzeichnis, in das OpenSearch entpackt wird, anstelle von ``opensearch/`` im
       |Fess|-Verzeichnis. ``bin/fess.in.sh`` sucht außerhalb dieses Verzeichnisses nicht nach
       OpenSearch.
   * - ``--version <version>``
     - Die zu installierende OpenSearch-Version. Die Plugins werden in derselben Version installiert.
   * - ``--keep-bundled-plugins``
     - Behält die mitgelieferten Plugins (``opensearch-security-analytics`` und ``opensearch-performance-analyzer``), statt sie zu entfernen, und belässt sie so, wie sie im Download enthalten sind.

OpenSearch veröffentlicht offizielle Builds nur für Linux und Windows. Auf anderen Plattformen wie
macOS beendet sich der Befehl vor jedem Download mit dem Exit-Code ``1`` und schlägt vor, OpenSearch
mit Homebrew zu installieren und die Plugins mit ``install opensearch-plugins`` hinzuzufügen oder
Docker zu verwenden.

.. warning::

   Mit ``plugins.security.disabled: true`` nimmt OpenSearch Anfragen ohne Authentifizierung an.
   OpenSearch lauscht nur auf der Loopback-Adresse, sofern ``network.host`` nicht gesetzt ist. Bevor
   es auf einer anderen Adresse lauscht, konfigurieren Sie stattdessen das Sicherheits-Plugin; siehe
   :doc:`security`.

install opensearch-plugins
--------------------------

::

    $ bin/fess-setup install opensearch-plugins --opensearch-home <dir> [--version <version>]

Installiert die vier von |Fess| benötigten Plugins in ein bereits vorhandenes OpenSearch, anstatt
dessen ``bin/opensearch-plugin install`` viermal auszuführen. ``--opensearch-home`` ist das
Installationsverzeichnis von OpenSearch und muss angegeben werden. ``--version`` legt die
Plugin-Version fest, die mit der OpenSearch-Version übereinstimmen muss.

Ein Plugin, das bereits in der angeforderten Version installiert ist, bleibt unverändert. Ist ein Plugin in einer anderen Version installiert, etwa in einem OpenSearch-Verzeichnis, das noch die Plugins des vorigen Release enthält, versucht der Befehl trotzdem die übrigen Plugins, nennt dann jedes solche Plugin mit der installierten und der angeforderten Version sowie dem Befehl ``opensearch-plugin remove`` und endet mit Exit-Code ``1``. Entfernen Sie diese Plugins und führen Sie den Befehl erneut aus (siehe :doc:`upgrade`).

Dieser Befehl ändert ``opensearch.yml`` nicht. Fügen Sie ``configsync.config_path`` und die übrigen
Einstellungen selbst hinzu, wie in :doc:`install-linux` oder :doc:`install-windows` beschrieben.

install nodejs
--------------

::

    $ bin/fess-setup install nodejs [--dest <dir>] [--version <version>]

Lädt Node.js, das die Playwright-Plugins benötigen (``fess-crawler-playwright`` für den
Playwright-Crawler und ``fess-thumbnail-playwright`` für Thumbnails), nach ``nodejs/`` im
|Fess|-Verzeichnis herunter.
``bin/fess.in.sh`` (unter Windows ``bin\fess.in.bat``) findet es dort und setzt
``PLAYWRIGHT_NODEJS_PATH``. Liegt das mit ``--dest`` angegebene Verzeichnis außerhalb des
|Fess|-Verzeichnisses, gibt der Befehl stattdessen die ``PLAYWRIGHT_NODEJS_PATH``-Zeile aus, die in
``bin/fess.in.sh`` einzutragen ist. ``--version`` wählt eine andere Node.js-Version. Zum
Playwright-Crawler siehe :doc:`../config/crawler-advanced`.

Ein Windows-Dienst erhält die von ``fess.in.bat`` gesetzten Umgebungsvariablen nicht. Setzen Sie ``PLAYWRIGHT_NODEJS_PATH`` daher als Systemumgebungsvariable, um es in einem Dienst zu verwenden.

Anfangseinstellungen
====================

init
----

::

    $ bin/fess-setup init [--admin-password <password>] [--cipher-key <key>] [--config <file>] [--force]

Setzt in ``fess_config.properties`` zwei Werte, die mit allgemein bekannten Standardwerten ausgeliefert werden: das Anfangspasswort des Benutzers ``admin`` (``index.user.initial_password``, ausgeliefert als ``admin``) und den Verschlüsselungsschlüssel (``app.cipher.key``, ausgeliefert als ``___change__me___``). Führen Sie den Befehl einmal aus, bevor |Fess| zum ersten Mal startet. Ein Schlüssel, der in der Datei fehlt, wird angehängt, mit einem Kommentar, dass ``fess-setup`` ihn hinzugefügt hat.

Das Anfangspasswort wird gelesen, wenn |Fess| beim ersten Start den Benutzerindex anlegt. Danach ist das Konto ``admin`` im Index gespeichert; ein späterer Aufruf von ``init`` ändert das Passwort des Benutzers ``admin`` daher nicht.

Der Verschlüsselungsschlüssel verschlüsselt die Passwörter, die |Fess| in den Crawl- und Datenspeicher-Konfigurationen speichert, und ein mit einem Schlüssel gespeicherter Wert lässt sich mit einem anderen nicht lesen. ``init`` ersetzt den Schlüssel deshalb nur, solange er noch dem ausgelieferten Wert entspricht (oder leer ist). Ein zweiter Aufruf schlägt aus diesem Grund fehl, ohne einen der beiden Werte zu ändern, es sei denn, Sie geben ``--force`` an.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Beschreibung
   * - ``--admin-password <password>``
     - Das Anfangspasswort. Ohne Angabe erzeugt ``init`` ein zufälliges Passwort aus 16 Buchstaben und Ziffern und gibt es einmalig nach ``Password of the admin user:`` aus. Das Passwort wird außerdem im Klartext in die Datei geschrieben. Ein auf der Kommandozeile angegebenes Passwort ist für andere Benutzer des Rechners sichtbar. Es darf weder ``admin`` noch leer sein, nicht mit Leerraum beginnen oder enden und kein Steuerzeichen enthalten. Ist ``app.password.algorithm`` ``bcrypt`` (Standard) oder nicht gesetzt, darf es außerdem in UTF-8 höchstens 72 Byte lang sein.
   * - ``--cipher-key <key>``
     - Der Verschlüsselungsschlüssel. Ohne Angabe erzeugt ``init`` einen zufälligen Schlüssel aus 32 Buchstaben und Ziffern. Ein angegebener Schlüssel muss aus 16, 24 oder 32 druckbaren ASCII-Zeichen ohne Leerzeichen bestehen (die AES-Schlüssellängen) und darf nicht dem ausgelieferten Wert entsprechen. Bewahren Sie den Schlüssel auf: Werte, die |Fess| mit ihm speichert, lassen sich mit einem anderen Schlüssel nicht lesen.
   * - ``--config <file>``
     - Die zu ändernde ``fess_config.properties``. Standard ist ``app/WEB-INF/classes/fess_config.properties`` im |Fess|-Verzeichnis; gibt es diese Datei nicht, wie bei den RPM- und DEB-Paketen, ``/etc/fess/fess_config.properties``.
   * - ``--force``
     - Ersetzt einen Verschlüsselungsschlüssel, der nicht mehr dem ausgelieferten Wert entspricht. Werte, die |Fess| mit dem alten Schlüssel gespeichert hat, lassen sich erst wieder lesen, nachdem ``rekey`` sie umgestellt hat.

``init`` endet mit dem Exit-Code ``1`` und ändert nichts, wenn ein Wert nicht zulässig ist (siehe die Optionen oben), wenn die mit ``--config`` angegebene Datei nicht existiert, wenn der Verschlüsselungsschlüssel bereits geändert wurde und ``--force`` fehlt oder wenn ``app.cipher.algorithm`` in der Datei auf etwas anderes als ``aes`` gesetzt ist (``init`` setzt nur einen Schlüssel für ``aes``). Eine unbekannte Option oder eine Option ohne Wert endet mit ``2``.

rekey
-----

::

    $ bin/fess-setup rekey [--apply] [--old-key <key>] [--config <file>] [--system-properties <file>] [--url <engine url>]

Nach einer Änderung von ``app.cipher.key`` lassen sich Werte, die mit dem früheren Schlüssel gespeichert wurden, nicht mehr lesen. ``rekey`` verschlüsselt sie mit dem jetzt verwendeten Schlüssel neu. Umgestellt werden:

- die Passwörter und ``{cipher}``-Werte der Web- und Dateiauthentifizierungen, der Crawl-Konfigurationen und der Datenspeicher-Konfigurationen
- die ``{cipher}``-Werte in ``system.properties``, etwa das Passwort des LDAP-Administrators
- die Favoriten angemeldeter Benutzer (der Benutzercode wird mit dem Schlüssel erzeugt)

Such-, Klick- und Chat-Protokolle werden nicht umgeschrieben. In Auswertungen zählt ein Benutzer über den Schlüsselwechsel hinweg daher doppelt.

Gehen Sie wie folgt vor.

#. Sichern Sie die Daten der Suchmaschine und ``system.properties``.
#. Beenden Sie |Fess|. Die Suchmaschine läuft weiter.
#. Setzen Sie einen neuen Schlüssel aus 16, 24 oder 32 ASCII-Zeichen als ``app.cipher.key`` in ``fess_config.properties`` oder in der Umgebungsvariablen ``FESS_CONFIG_APP_CIPHER_KEY``.
#. Führen Sie ``bin/fess-setup rekey`` aus, um zu sehen, was umgestellt würde. Es wird nichts geschrieben.
#. Führen Sie ``bin/fess-setup rekey --apply`` aus, um umzustellen.
#. Starten Sie |Fess|.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Beschreibung
   * - ``--apply``
     - Führt die Umstellung aus. Ohne diese Option wird nur berichtet.
   * - ``--old-key <key>``
     - Der Schlüssel, mit dem die Werte gespeichert wurden. Standard ist der mitgelieferte Wert ``___change__me___``. Ein auf der Befehlszeile angegebener Schlüssel ist für andere Benutzer des Rechners sichtbar.
   * - ``--config <file>``
     - Die zu lesende ``fess_config.properties``. Standard wie bei ``init``.
   * - ``--system-properties <file>``
     - Die umzustellende ``system.properties``. Standard ist die Datei in ``FESS_CONF_PATH``, falls gesetzt, sonst in ``app/WEB-INF/conf`` beim ZIP-Paket und in ``/etc/fess`` bei den RPM- und DEB-Paketen.
   * - ``--url <engine url>``
     - Die URL der Suchmaschine. Ohne Angabe werden die Umgebungsvariable ``SEARCH_ENGINE_HTTP_URL`` und danach ``search_engine.http.url`` verwendet.

Schlüssel und Verbindungseinstellungen der Suchmaschine werden aus ``fess_config.properties`` und aus den ``FESS_CONFIG_*``-Umgebungsvariablen der Shell gelesen, in der der Befehl läuft. ``/etc/sysconfig/fess``, ``/etc/default/fess`` und ``bin/fess.in.sh`` werden nicht gelesen; exportieren Sie dort gesetzte Werte vorher. ``system.properties`` gehört zum jeweiligen Server: Führen Sie den Befehl auf jedem Server aus, der dort ein Passwort speichert. ``sudo`` kann exportierte Variablen verwerfen; prüfen Sie daher die Dateien und die URL, die der Befehl ausgibt.

Fügen Sie bei Docker ``FESS_CONFIG_APP_CIPHER_KEY`` zur Umgebung des |Fess|-Dienstes hinzu und führen Sie den Befehl in einem neuen Container aus, während |Fess| angehalten ist. Wie das Image liest der Befehl ``fess_config.properties`` und ``system.properties`` aus ``/opt/fess``, wenn sie dort vorhanden sind.

::

    $ docker compose stop fess01
    $ docker compose run --rm --entrypoint /usr/share/fess/bin/fess-setup fess01 rekey --apply
    $ docker compose up -d

Eine ``system.properties``, die nicht auf einem Volume liegt, ist im neuen Container nicht sichtbar und geht beim Neuerstellen des Containers verloren. Geben Sie das Passwort des LDAP-Administrators danach erneut ein.

Ein Wert, den keiner der beiden Schlüssel lesen kann, bleibt unverändert und wird aufgelistet; der Befehl endet dann mit Status ``1``. Ein erneuter Lauf ändert umgestellte Werte nicht. Hat die Suchmaschine keinen Konfigurationsindex von |Fess|, wird nichts geändert. Vor dem Wechsel erstellte Sicherungen oder Konfigurationsexporte enthalten Werte mit dem alten Schlüssel; führen Sie den Befehl nach einer Wiederherstellung erneut aus.

Verwaltung von Plugins
======================

Diese Befehle arbeiten mit dem Plugin-Verzeichnis ``app/WEB-INF/plugin`` der |Fess|-Installation.
Starten Sie |Fess| neu, nachdem Sie Plugins installiert, aktualisiert oder entfernt haben. Plugins
lassen sich auch über die Seite **System > Plugin** in der Verwaltungsoberfläche verwalten; siehe
:doc:`../admin/plugin-guide`.

``install plugin``, ``list plugins``, ``list installed``, ``upgrade plugins``, ``remove plugin`` und ``check`` akzeptieren ``--dest <dir>``. Damit wird das Plugin-Verzeichnis angegeben, das anstelle von ``app/WEB-INF/plugin`` verwendet wird: das Verzeichnis, das die Plugin-JARs selbst enthält, nicht dessen übergeordnetes Verzeichnis. Ein relativer Pfad wird ab dem aktuellen Verzeichnis aufgelöst, nicht ab dem |Fess|-Verzeichnis. Bei ``install opensearch`` und ``install nodejs`` ist ``--dest`` dagegen das Verzeichnis, in das das Archiv entpackt wird.

``install plugin``, ``list plugins`` und ``upgrade plugins`` akzeptieren ``--repository <url>``.
Damit werden die Versionsliste, die JARs und ihre Prüfsummen aus diesem einen Maven-Repository
bezogen, etwa einem internen Mirror, statt aus den standardmäßigen Release- und
Snapshot-Repositories und von GitHub.

``--repository`` akzeptiert auch eine URL, die mit ``file:///`` beginnt. Legen Sie auf einem Server
ohne Internetzugang eine Kopie des Maven-Repositorys ab und geben Sie dieses Verzeichnis an. Anzugeben
ist das Verzeichnis, das die Verzeichnisse der einzelnen Plugins enthält (``<name>/maven-metadata.xml``
usw.), also die Stelle, die ``https://maven.codelibs.org/release/org/codelibs/fess/`` des
Standard-Repositorys entspricht. Versionen werden wie bei einem HTTP-Repository aufgelöst und
Prüfsummen ebenso geprüft.

::

    $ bin/fess-setup install plugin fess-ds-csv --repository file:///opt/maven-repo/org/codelibs/fess/

Ein anderes Schema als ``http``, ``https`` und ``file`` oder eine URL ohne Schema wird mit einer
einzeiligen Fehlermeldung abgelehnt.

install plugin
--------------

::

    $ bin/fess-setup install plugin <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

Installiert ein oder mehrere |Fess|-Plugins, zum Beispiel ``fess-script-groovy`` oder
``fess-ds-git``. Ein Name ohne Version installiert die neueste für dieses |Fess| gebaute Version.
``<name>:<version>`` legt die Version dieses Plugins fest, und ``--version`` gilt für alle Namen ohne
eigene Version. Die zuvor installierte Version eines Plugins wird gelöscht, nachdem die neue
installiert wurde.

Ein JAR wird aus dem GitHub-Release des Plugins bezogen oder aus dem Maven-Repository, wenn das
Release keine solche Datei enthält, und wird gegen die SHA-1-Prüfsumme geprüft, die das
Maven-Repository veröffentlicht. Ein Entwicklungs-Build von |Fess| installiert auch die
Snapshot-Builds seiner eigenen Versionslinie und bevorzugt diese.

Beispiele finden Sie unter :doc:`../admin/plugin-guide`.

Installiert werden können nur die Plugin-Typen, die |Fess| lädt: Namen, die mit ``fess-ds-``,
``fess-ingest-``, ``fess-script-``, ``fess-webapp-``, ``fess-thumbnail-``, ``fess-crawler-``,
``fess-llm-``, ``fess-storage-`` oder ``fess-sso-`` beginnen, also dieselben, die ``list plugins``
anzeigt. Jeder andere Name (``fess-theme-*`` oder eine Bibliothek wie ``fess`` oder ``fess-crawler``)
wird vor jedem Download mit einer einzeiligen Fehlermeldung und Exit-Code 2 abgelehnt. Wird einer von
mehreren Namen abgelehnt, wird keiner installiert. Ein Theme installieren Sie mit
``install theme``.

list plugins
------------

::

    $ bin/fess-setup list plugins [--repository <url>] [--dest <dir>]

Listet die für dieses |Fess| veröffentlichten Plugins auf und kennzeichnet die installierten mit
``(installed: <version>)``. Plugins, die installiert, aber nicht im Repository veröffentlicht sind,
etwa ein lokal gebautes JAR, werden gesondert aufgeführt. Ein Entwicklungs-Build von |Fess|
berücksichtigt zusätzlich das Snapshot-Repository.

Ein Plugin, das das Repository veröffentlicht, für das es aber keinen Build für diese |Fess|-Linie gibt, wird mit ``(no build for <line>)`` gekennzeichnet, zum Beispiel ``(no build for 15.11)``. ``install plugin`` weist ein solches Plugin ab. Wenn sich die veröffentlichten Versionen eines Plugins nicht lesen lassen, wird nichts gekennzeichnet.

list installed
--------------

::

    $ bin/fess-setup list installed [--dest <dir>]

Listet die installierten Plugins und ihre Versionen auf, ohne das Repository abzufragen.

upgrade plugins
---------------

::

    $ bin/fess-setup upgrade plugins [--repository <url>] [--dest <dir>]

Installiert jedes installierte Plugin in der Version neu, die zu diesem |Fess| passt. Ein Plugin, das
bereits diese Version hat, bleibt unverändert. Die Plugins in ``app/WEB-INF/plugin`` sind für ein
bestimmtes |Fess|-Release gebaut; führen Sie diesen Befehl daher nach einem Upgrade von |Fess| aus.

remove plugin
-------------

::

    $ bin/fess-setup remove plugin <name>... [--dest <dir>]

Löscht die installierten JARs der angegebenen Plugins. Ein Name, der nicht installiert ist, wird
gemeldet und ändert den Exit-Code nicht.

.. _fess-setup-offline:

Umgebungen ohne Internetzugang
------------------------------

``install plugin``, ``list plugins`` und ``upgrade plugins`` beziehen Plugins aus Repositorys im
Internet. Auch die Installationsseite unter **System > Plugin** in der Verwaltungsoberfläche
bezieht die Liste der installierbaren Plugins aus den Repositorys (``plugin.repositories``) und kann
sie daher ohne Zugang nach außen nicht anzeigen.

Bringen Sie in einer solchen Umgebung die JARs der Plugins selbst mit:

1. Laden Sie in einer Umgebung mit Internetzugang das |Fess|-ZIP-Paket und die JARs der benötigten
   Plugins herunter. Ein JAR erhalten Sie unter
   ``https://maven.codelibs.org/release/org/codelibs/fess/<name>/<version>/<name>-<version>.jar``.
   Wählen Sie die Version für dieses |Fess| (15.11.x für |Fess| 15.11).
2. Entpacken Sie in der Zielumgebung das ZIP und legen Sie die JARs in ``app/WEB-INF/plugin/`` ab.
   Nach dem Start von |Fess| können Sie sie auch auf der Registerkarte „Lokal“ der
   Plugin-Installationsseite in der Verwaltungsoberfläche hochladen; siehe :doc:`../admin/plugin-guide`.
3. Starten Sie |Fess|. Wenn Sie die JARs während des Betriebs abgelegt haben, starten Sie es neu.

Statt jedes JAR einzeln mitzubringen, können Sie auch den benötigten Teil des Maven-Repositorys (die
Verzeichnisse ``org/codelibs/fess/<name>/``) auf den Server kopieren und mit ``install plugin`` und
``--repository file:///...`` installieren. Auch dabei werden die Prüfsummen geprüft.

Themes verwalten
================

Diese Befehle arbeiten auf dem Theme-Verzeichnis ``app/themes`` der |Fess|-Installation. Starten
Sie |Fess| nach dem Installieren oder Entfernen eines Themes neu, oder klicken Sie auf der Seite
System > Theme auf [Neu laden]. Themes lassen sich auch dort hochladen; siehe
:doc:`../admin/theme-guide`.

``install theme``, ``list themes`` und ``remove theme`` akzeptieren ``--dest <dir>`` auf dieselbe Weise und geben das Theme-Verzeichnis an, das anstelle von ``app/themes`` verwendet wird.

Die Version eines Themes benennt die |Fess|-Linie, für die es gebaut ist: ``15.11.0`` ist ein Theme
für |Fess| 15.11. Ein Name ohne Version wird deshalb zu dem Theme aufgelöst, das für dieses |Fess|
gebaut wurde -- genau wie bei einem Plugin.

install theme
-------------

::

    $ bin/fess-setup install theme <name>[:<version>]... [--version <version>] [--repository <url>] [--dest <dir>]

Installiert ein oder mehrere Themes, zum Beispiel ``docuforge`` oder ``voicebox``. Ein
Name ohne Version installiert die neueste für dieses |Fess| gebaute Version. ``<name>:<version>``
legt die Version dieses Themes fest, und ``--version`` gilt für jeden Namen, der keine eigene hat.

Das Archiv wird gegen die SHA-1-Prüfsumme geprüft, die das Maven-Repository veröffentlicht, und
nach ``app/themes/<name>`` entpackt. Ein unter diesem Namen bereits installiertes Theme wird
ebenso lange als Sicherung aufbewahrt wie eines, das über die Verwaltungsoberfläche ersetzt
wurde (Standard 7 Tage, ``theme.upload.attic.retention.days``).

Herunterladen, Entpacken und die Prüfung des Manifests geschehen alle, bevor etwas Installiertes
angefasst wird: Ein bereits vorhandenes Theme übersteht eine fehlgeschlagene Installation
unverändert. Ein Archiv, dessen ``theme.yml`` ein anderes Theme nennt, wird abgelehnt.

list themes
-----------

::

    $ bin/fess-setup list themes [--repository <url>] [--dest <dir>]

Listet die für dieses |Fess| veröffentlichten Themes auf und kennzeichnet die installierten mit
``(installed: <version>)``. Themes, die installiert sind, aber nicht im Repository gelistet werden,
erscheinen getrennt.

Die Liste stammt aus dem Verzeichnisindex des Repositorys, der periodisch erzeugt wird. Lässt er
sich nicht lesen, nennt der Befehl die versuchte URL und listet die installierten Themes trotzdem
auf: Ein Theme lässt sich über seinen Namen installieren, ob der Index es führt oder nicht.

remove theme
------------

::

    $ bin/fess-setup remove theme <name>... [--dest <dir>]

Löscht die genannten Themes aus ``app/themes`` und bewahrt jedes für die Aufbewahrungsfrist als
Sicherung auf. Ein nicht installierter Name wird gemeldet und ändert den Exit-Code nicht.

War ein entferntes Theme das Standard-Theme, fällt |Fess| auf das mitgelieferte
``bootstrap``-Theme zurück, bis ein anderes gewählt wird.

Prüfen einer Installation
=========================

list
----

::

    $ bin/fess-setup list

Zeigt die Komponenten, die ``install`` herunterlädt, ``opensearch`` und ``nodejs``, jeweils mit ihrer
Version.

check
-----

::

    $ bin/fess-setup check [--url <engine url>] [--playwright] [--dest <dir>]

Prüft die Installation und gibt je Prüfung eine Zeile aus, gekennzeichnet mit ``OK``, ``WARN`` oder
``FAIL``:

- Die Suchmaschine: ob sie erreichbar ist, ihre Version (eine Warnung, wenn die Knoten
  unterschiedliche Versionen melden), ob die vier von |Fess| benötigten Plugins darin installiert
  sind und ob ``configsync`` antwortet.
- |Fess|: ob das Plugin-Verzeichnis existiert und beschreibbar ist, jedes installierte Plugin (ein
  Fehler für ein Plugin, das für ein anderes |Fess|-Release gebaut wurde, und für ein Plugin, das
  in zwei Versionen installiert ist) und ob Node.js in ``nodejs/`` im
  |Fess|-Verzeichnis installiert ist.

Die Version ist auch dann eine Warnung, wenn die Suchmaschine eine andere Version hat als die, deren Plugins
``install opensearch-plugins`` ohne ``--version`` installiert. Um die Plugins in einer solchen Suchmaschine zu
installieren, geben Sie diesem Befehl ``--version <Version der Suchmaschine>`` an.

Ist ``search_engine.type`` auf ``vanilla`` oder ``aws`` gesetzt,
prüft der Befehl statt der vier Plugins und ``configsync``, ob die Plugins ``analysis-kuromoji``,
``analysis-nori``, ``analysis-smartcn`` und k-NN installiert sind, und vergleicht die Version der
Suchmaschine nicht mit einer Plugin-Version. Den Typ liest er im Docker-Image aus der Umgebungsvariable
``SEARCH_ENGINE_TYPE``, dann aus ``FESS_CONFIG_SEARCH_ENGINE_TYPE``, dann aus
``fess_config.properties``. Ein zu ``FESS_JAVA_OPTS`` hinzugefügtes
``-Dfess.config.search_engine.type`` sieht er nicht; setzen Sie den Typ daher in
``fess_config.properties``, wenn Sie ``check`` verwenden (siehe :doc:`../config/search-engine-type`).
Bei ``aws`` ist ein fehlendes Plugin eine Warnung und kein Fehler. Kann
``fess_config.properties`` nicht gelesen werden, warnt der Befehl und prüft wie bei ``default``.

Die URL der Suchmaschine ist ``--url``, andernfalls die Umgebungsvariable
``SEARCH_ENGINE_HTTP_URL``, andernfalls ``search_engine.http.url`` in ``fess_config.properties`` (Standard
``http://localhost:9200``). Der Befehl meldet sich mit ``search_engine.username`` und
``search_engine.password`` an und vertraut den Zertifikaten aus
``search_engine.http.ssl.certificate_authorities``; wie bei ``rekey`` funktionieren auch die
Umgebungsvariablen ``FESS_CONFIG_*``. ``bin/fess-setup`` liest
``bin/fess.in.sh`` nicht; geben Sie daher ``--url`` an, wenn OpenSearch woanders läuft. Ein
fehlendes Node.js wird nur gemeldet, es sei denn, ``--playwright`` ist angegeben; dann gilt es als
Fehler.
Ein mit ``bin/fess`` gestartetes |Fess| zieht ``SEARCH_ENGINE_HTTP_URL`` aus ``bin/fess.in.sh``
``search_engine.http.url`` vor; prüfen Sie daher die URL in der Zeile ``Engine``.

Der Befehl endet mit dem Exit-Code ``0``, wenn keine Prüfung fehlgeschlagen ist, auch wenn einige
Prüfungen Warnungen ausgegeben haben, und andernfalls mit dem Exit-Code ``1``.
