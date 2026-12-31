======================================================
Installation unter Linux (Detaillierte Anleitung)
======================================================

Diese Seite beschreibt die Installationsschritte von |Fess| in Linux-Umgebungen.
Sie behandelt die Paketformate ZIP, RPM und DEB.

.. note::

   |Fess| enthält keine Suchmaschine. Ein OpenSearch-Server ist erforderlich; die
   folgenden Schritte richten ihn ein.

Voraussetzungen
====================

- Die in :doc:`prerequisites` beschriebenen Systemanforderungen sind erfüllt
- Java 21 ist installiert
- OpenSearch 3.10.1 ist verfügbar (oder wird neu installiert)

Auswahl der Installationsmethode
=====================================

In Linux-Umgebungen können Sie aus folgenden Installationsmethoden wählen:

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - Methode
     - Empfohlene Umgebung
     - Merkmale
   * - ZIP
     - Umgebungen, die |Fess| ohne Paketmanager aus einem Verzeichnis Ihrer Wahl ausführen
     - Kann in beliebiges Verzeichnis entpackt werden (ohne systemd-Unit)
   * - RPM
     - RHEL, CentOS, Fedora-Systeme
     - Dienstverwaltung mit systemd möglich
   * - DEB
     - Debian, Ubuntu-Systeme
     - Dienstverwaltung mit systemd möglich

Systemkonfiguration für den Betrieb von OpenSearch
=======================================================

Um OpenSearch unter Linux stabil zu betreiben, müssen die folgenden Kernel-Parameter und Ressourcenbegrenzungen konfiguriert werden.
Diese sind hauptsächlich für die TAR.GZ-Version erforderlich (wenn OpenSearch manuell installiert wird).
Bei den RPM-/DEB-Versionen legen die Pakete von OpenSearch und |Fess| die Anzahl der Dateideskriptoren usw. über systemd fest, aber da ``vm.max_map_count`` eine Kernel-Einstellung auf Host-Ebene ist, sollten Sie diese unabhängig von der gewählten Methode überprüfen.

Maximale Anzahl virtueller Speicher-Mappings
-------------------------------------------------

Da OpenSearch eine große Anzahl an Speicher-Mappings verwendet, setzen Sie ``vm.max_map_count`` auf mindestens ``262144``.

Für eine temporäre Einstellung::

    $ sudo sysctl -w vm.max_map_count=262144

Für eine dauerhafte Einstellung::

    $ echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
    $ sudo sysctl -p

Anzahl der Dateideskriptoren
---------------------------------

Wenn Sie OpenSearch manuell ausführen (TAR.GZ-Version), setzen Sie das Limit für die Anzahl der Dateideskriptoren des Benutzers, der OpenSearch ausführt, auf mindestens ``65535``.

Fügen Sie Folgendes zu ``/etc/security/limits.conf`` hinzu (ersetzen Sie ``opensearch`` durch den Benutzernamen, unter dem OpenSearch ausgeführt wird)::

    opensearch  -  nofile  65535

.. note::

   Bei den RPM-/DEB-Versionen wird das Limit für die Anzahl der Dateideskriptoren bereits in der systemd-Dienstdefinition festgelegt, sodass diese Einstellung nicht erforderlich ist.

Installation mit ZIP-Version
====================================

Schritt 1: Installation von OpenSearch
-------------------------------------------

.. important::

   Installieren und betreiben Sie OpenSearch als normaler Benutzer, nicht als ``root``: OpenSearch
   verweigert den Start als ``root``. Führen Sie auch ``bin/fess-setup`` unten als dieser Benutzer
   aus, damit die entpackten Dateien diesem Benutzer gehören. Siehe :doc:`run`, falls ein Start als
   ``root`` bereits verweigert wurde.

.. tip::

   ``bin/fess-setup``, das |Fess| beiliegt, führt die Punkte 1 bis 3 unten in einem Befehl aus.
   Es lädt OpenSearch herunter und entpackt es nach ``opensearch/`` im |Fess|-Verzeichnis,
   installiert die benötigten Plugins und fügt ``configsync.config_path`` und
   ``plugins.security.disabled: true`` zu dessen ``config/opensearch.yml`` hinzu. Entpacken Sie
   zuerst das ZIP von |Fess|, wie in Schritt 2 beschrieben.

   ::

       $ cd /path/to/fess-15.11.0
       $ bin/fess-setup install opensearch

   ``bin/fess.in.sh`` findet ein so installiertes OpenSearch und setzt ``FESS_DICTIONARY_PATH``
   selbst, sodass „Konfiguration von |Fess|“ in Schritt 2 keine Änderung erfordert, solange OpenSearch
   auf demselben Host läuft. Der Befehl gibt die hinzugefügten Einstellungen aus und ob
   ``bin/fess.in.sh`` die Installation findet. Lesen Sie die Warnung in Punkt 3, bevor OpenSearch
   auf einer anderen Adresse als ``localhost`` lauscht.

   Folgen Sie den Schritten unten, um sie einzeln durchzugehen oder ein vorhandenes OpenSearch
   zu verwenden. Um nur die Plugins in ein vorhandenes OpenSearch zu installieren, verwenden Sie
   ``bin/fess-setup install opensearch-plugins --opensearch-home /path/to/opensearch``.
   Alle Befehle finden Sie unter :doc:`fess-setup`.

.. note::

   OpenSearch veröffentlicht keinen Build für macOS, daher bricht
   ``bin/fess-setup install opensearch`` unter macOS mit einem Fehler ab. Installieren Sie
   OpenSearch mit Homebrew und fügen Sie die Plugins mit ``bin/fess-setup install opensearch-plugins``
   hinzu, oder verwenden Sie stattdessen :doc:`install-docker`::

       $ brew install opensearch
       $ bin/fess-setup install opensearch-plugins --opensearch-home $(brew --prefix opensearch)

   Konfigurieren Sie dieses OpenSearch anschließend wie in Punkt 3, und setzen Sie
   ``FESS_DICTIONARY_PATH`` wie unter „Konfiguration von |Fess|“ in Schritt 2 beschrieben.

1. Download von OpenSearch

   Laden Sie die TAR.GZ-Version von `Download OpenSearch <https://opensearch.org/downloads.html>`__ herunter.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.tar.gz
       $ tar -xzf opensearch-3.10.1-linux-x64.tar.gz
       $ cd opensearch-3.10.1

   Auf einem arm64-Rechner (aarch64) ersetzen Sie in den obigen Dateinamen ``linux-x64`` durch ``linux-arm64`` (zum Beispiel ``opensearch-3.10.1-linux-arm64.tar.gz``).

   .. note::

      In diesem Beispiel wird OpenSearch 3.10.1 verwendet.
      |Fess| 15.11 unterstützt OpenSearch 3.10.1.

2. Installation der OpenSearch-Plugins

   Installieren Sie die von |Fess| benötigten Plugins.

   ::

       $ cd /path/to/opensearch-3.10.1
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ ./bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   Ist kein Terminal angeschlossen (zum Beispiel in einem Skript, einem Container-Build oder einem Automatisierungswerkzeug), kann niemand die Bestätigung ``Continue with installation?`` beantworten, die ``opensearch-plugin install`` bei einem Plugin verlangt, das zusätzliche Berechtigungen anfordert, und ein solches Plugin wird nicht installiert: Bei Eingabe von ``/dev/null`` (oder ``sudo`` ohne Terminal) endet der Befehl nach einigen Sekunden mit dem Code ``1`` und ``IllegalStateException: unable to read from standard input``; bei einer Eingabe, die offen bleibt, aber nie antwortet, wartet er und wird nicht beendet. Fügen Sie dem Befehl ``--batch`` (``-b``) hinzu, um die Bestätigung zu überspringen.

   .. important::

      Die Plugin-Version muss mit der OpenSearch-Version übereinstimmen.
      Im obigen Beispiel sind alle auf 3.10.1 gesetzt.

      Die vier Plugins für |Fess| werden auf maven.codelibs.org veröffentlicht und daher per URL
      installiert. Die Form ``groupId:artifactId:version`` von ``opensearch-plugin install`` sucht
      nur in Maven Central.

3. Konfiguration von OpenSearch

   Fügen Sie in ``config/opensearch.yml`` folgende Einstellungen hinzu.

   ::

       # Pfad für Konfigurationssynchronisation (als absoluter Pfad angeben)
       configsync.config_path: /path/to/opensearch-3.10.1/config/dictionary/

       # Deaktivierung des Sicherheits-Plugins (nur Entwicklungsumgebung)
       plugins.security.disabled: true

   .. important::

      Geben Sie für ``configsync.config_path`` ein Verzeichnis unterhalb des OpenSearch-Konfigurationsverzeichnisses an (in diesem Beispiel ``/path/to/opensearch-3.10.1/config/``).
      Ab OpenSearch 3.8.0 wird die Erstellung eines Index verweigert, wenn sich Wörterbuchdateien außerhalb des Konfigurationsverzeichnisses befinden.
      Wenn Sie ein Verzeichnis außerhalb des Konfigurationsverzeichnisses angeben, z. B. ``/path/to/opensearch-3.10.1/data/config/``, kann |Fess| seine Indizes nicht erstellen und startet nicht.

   .. warning::

      **Wichtiger Sicherheitshinweis**

      ``plugins.security.disabled: true`` sollte nur in Entwicklungs- oder Testumgebungen verwendet werden.
      In Produktionsumgebungen aktivieren Sie bitte das Sicherheits-Plugin von OpenSearch und konfigurieren Sie entsprechende Authentifizierungs- und Autorisierungseinstellungen.
      Wenn Sie das Sicherheits-Plugin unter OpenSearch 2.12 oder höher aktivieren, muss beim ersten Start ein Administratorpasswort (Umgebungsvariable ``OPENSEARCH_INITIAL_ADMIN_PASSWORD``) festgelegt werden.
      Weitere Informationen finden Sie unter :doc:`security`.

   .. tip::

      Passen Sie andere Einstellungen wie Clustername und Netzwerkeinstellungen entsprechend Ihrer Umgebung an.
      Konfigurationsbeispiel::

          cluster.name: fess-cluster
          node.name: fess-node-1
          network.host: 0.0.0.0
          discovery.type: single-node

   .. tip::

      Die Heap-Größe von OpenSearch wird über ``-Xms`` / ``-Xmx`` in ``config/jvm.options`` konfiguriert.
      Es wird empfohlen, für ``-Xms`` und ``-Xmx`` denselben Wert anzugeben, der höchstens die Hälfte des verfügbaren physischen Arbeitsspeichers beträgt und unter 32 GB liegt.

Schritt 2: Installation von |Fess|
---------------------------------------

1. Download und Entpacken von |Fess|

   Laden Sie die ZIP-Version von der `Download-Site <https://fess.codelibs.org/de/downloads.html>`__ herunter.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip
       $ cd fess-15.11.0

   .. note::

      Wählen Sie ein Verzeichnis ohne Leerzeichen im Pfad (auch unter macOS). ``bin/fess`` startet auch dann, wenn der Pfad ein Leerzeichen enthält. Werte, die Sie ``bin/fess`` als Argument übergeben (z. B. mit ``-p`` oder ``-D``) oder selbst in ``FESS_JAVA_OPTS`` eintragen, werden jedoch weiterhin an Leerzeichen getrennt.

2. Konfiguration von |Fess|

   Die Verbindungsinformationen zu OpenSearch stehen in ``bin/fess.in.sh``. Bei einem OpenSearch, das
   ``bin/fess-setup install opensearch`` nach ``opensearch/`` im |Fess|-Verzeichnis installiert hat
   und das auf demselben Host läuft, muss diese Datei nicht geändert werden:
   ``SEARCH_ENGINE_HTTP_URL`` ist standardmäßig ``http://localhost:9200``, und
   ``FESS_DICTIONARY_PATH`` wird auf ``dictionary/`` gesetzt.
   OpenSearch löst diesen relativen Pfad relativ zu seinem eigenen Konfigurationsverzeichnis auf, sodass
   er das Verzeichnis ``config/dictionary`` dieses OpenSearch bezeichnet. |Fess| schreibt den Wert in
   die Analyzer-Einstellungen jedes Index, den es anlegt; ein relativer Pfad hält den Index daher
   funktionsfähig, wenn das OpenSearch-Verzeichnis verschoben wird, etwa bei einem Upgrade in ein
   benachbartes Verzeichnis. Ein absoluter Pfad kann weiterhin gesetzt werden, wie unten beschrieben.

   .. note::

      Ein Index, der mit einem absoluten ``FESS_DICTIONARY_PATH`` angelegt wurde, zum Beispiel von
      |Fess| 15.9.0, behält diesen absoluten Pfad. Nur danach angelegte Indizes erhalten den
      relativen Pfad.

   Bearbeiten Sie ``bin/fess.in.sh`` in den folgenden Fällen:

   - OpenSearch wurde auf andere Weise installiert, etwa mit den Punkten 1 bis 3 oben oder mit
     Homebrew, oder mit ``--dest`` außerhalb des |Fess|-Verzeichnisses.
   - ``opensearch/`` im |Fess|-Verzeichnis enthält mehr als ein von ``bin/fess-setup``
     installiertes OpenSearch, zum Beispiel zwei Versionen. ``bin/fess.in.sh`` kann nicht erkennen,
     welches davon verwendet wird, gibt daher eine Warnung aus und lässt ``FESS_DICTIONARY_PATH``
     ungesetzt.
   - OpenSearch läuft auf einem anderen Host oder Port.

   ::

       $ vi bin/fess.in.sh

   Entfernen Sie in der Nähe des Dateianfangs das führende ``#`` der Zeile ``FESS_DICTIONARY_PATH``
   und setzen Sie den Pfad; ändern Sie bei Bedarf die URL in der Zeile ``SEARCH_ENGINE_HTTP_URL``.

   Vor der Änderung (Standardzustand, Kommentarzeilen ausgelassen)::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       #FESS_DICTIONARY_PATH=/var/lib/opensearch/config/

   Nach der Änderung::

       SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://localhost:9200}
       FESS_DICTIONARY_PATH=/path/to/opensearch-3.10.1/config/dictionary/

   .. note::

      - Setzen Sie für ``FESS_DICTIONARY_PATH`` denselben Pfad wie den in ``opensearch.yml`` von OpenSearch angegebenen ``configsync.config_path``. Ohne diese Einstellung kann |Fess| seine Indizes nicht anlegen und startet nicht.
      - Ist ``configsync.config_path`` das Verzeichnis ``config/dictionary`` dieses OpenSearch (so schreibt es ``bin/fess-setup``), kann statt des absoluten Pfads ``FESS_DICTIONARY_PATH=dictionary/`` gesetzt werden.
      - Wenn OpenSearch auf einem anderen Host ausgeführt wird, ändern Sie die URL in der Zeile ``SEARCH_ENGINE_HTTP_URL`` auf diesen Host. Beispiel: ``SEARCH_ENGINE_HTTP_URL=${SEARCH_ENGINE_HTTP_URL:-http://192.168.1.100:9200}``. ``FESS_DICTIONARY_PATH`` ist dann der ``configsync.config_path`` dieses Servers.
      - Statt die Datei zu bearbeiten, können beide Variablen auch in der Umgebung exportiert werden, aus der |Fess| gestartet wird. Eine exportierte ``SEARCH_ENGINE_HTTP_URL`` hat Vorrang vor der URL in der Datei, und ein exportierter ``FESS_DICTIONARY_PATH`` wird verwendet, solange die entsprechende Zeile in der Datei auskommentiert bleibt.
      - Fügen Sie keine neue Zeile ``SEARCH_ENGINE_HTTP_URL=...`` hinzu, sondern bearbeiten Sie die vorhandene.

   .. tip::

      Um die Heap-Größe von |Fess| zu ändern, bearbeiten Sie ``FESS_MIN_MEM`` (Standard: ``256m``) und ``FESS_MAX_MEM`` (Standard: ``2g``) in ``bin/fess.in.sh``, oder setzen Sie die Umgebungsvariable ``FESS_HEAP_SIZE``.

3. Überprüfung der Installation

   Überprüfen Sie, ob die Konfigurationsdatei korrekt bearbeitet wurde::

       $ grep "SEARCH_ENGINE_HTTP_URL" bin/fess.in.sh
       $ grep "FESS_DICTIONARY_PATH" bin/fess.in.sh

   Sobald OpenSearch läuft, meldet ``bin/fess-setup check``, ob es erreichbar ist, ob es die von
   |Fess| benötigten Plugins enthält und ob ``configsync`` antwortet. Der Befehl endet mit dem
   Exit-Code ``0``, wenn keine Prüfung fehlgeschlagen ist. Geben Sie ``--url`` an, wenn OpenSearch
   nicht unter ``http://localhost:9200`` erreichbar ist.

Schritt 3: Start
---------------------

Die Startanleitung finden Sie unter :doc:`run`.

Installation mit RPM-Version
=================================

Die RPM-Version wird für RPM-basierte Linux-Distributionen wie Red Hat Enterprise Linux, CentOS und Fedora verwendet.

Schritt 1: Installation von OpenSearch
-------------------------------------------

1. Download und Installation des OpenSearch-RPM

   Laden Sie das RPM-Paket von `Download OpenSearch <https://opensearch.org/downloads.html>`__ herunter und installieren Sie es.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.rpm
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> rpm -ivh opensearch-3.10.1-linux-x64.rpm

   Auf einem arm64-Rechner (aarch64) ersetzen Sie in den obigen Dateinamen ``linux-x64`` durch ``linux-arm64`` (zum Beispiel ``opensearch-3.10.1-linux-arm64.rpm``).

   .. note::

      Ab OpenSearch 2.12 richtet die Installation des Pakets auch die Demo-Sicherheitskonfiguration ein. Dafür ist ein Administratorpasswort für OpenSearch erforderlich (nicht das Konto ``admin`` von |Fess|). Übergeben Sie es wie oben gezeigt in der Umgebungsvariablen ``OPENSEARCH_INITIAL_ADMIN_PASSWORD``. Ohne diese Variable schlägt die Einrichtung im Paket fehl: rpm meldet ``%post scriptlet failed``, beendet sich aber trotzdem mit 0 und lässt das Paket installiert. Entfernen Sie das Paket in diesem Fall mit ``sudo rpm -e opensearch`` und installieren Sie es mit der Variablen erneut.

      Ersetzen Sie ``<password>`` durch ein starkes Passwort: 8 bis 100 Zeichen mit mindestens einem Großbuchstaben, einem Kleinbuchstaben, einer Ziffer und einem Sonderzeichen; die Stärkeprüfung ``zxcvbn`` von OpenSearch muss das Passwort mindestens mit ``strong`` bewerten. Enthält das Passwort Zeichen, die die Shell interpretiert, setzen Sie es in einfache Anführungszeichen. Dasselbe gilt, wenn Sie das Paket aus einem Repository installieren.

      Diese Angabe ist nur für die Installation des Pakets nötig. ``plugins.security.disabled: true`` in Punkt 3 weiter unten deaktiviert das Sicherheits-Plugin für die Entwicklung weiterhin. Die Sicherheitskonfiguration für Produktionsumgebungen finden Sie unter :doc:`security`.

   Alternativ können Sie auch ein Repository hinzufügen und die Installation durchführen.
   Details finden Sie unter `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/rpm/>`__.

2. Installation der OpenSearch-Plugins

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   Ist kein Terminal angeschlossen (zum Beispiel in einem Skript, einem Container-Build oder einem Automatisierungswerkzeug), kann niemand die Bestätigung ``Continue with installation?`` beantworten, die ``opensearch-plugin install`` bei einem Plugin verlangt, das zusätzliche Berechtigungen anfordert, und ein solches Plugin wird nicht installiert: Bei Eingabe von ``/dev/null`` (oder ``sudo`` ohne Terminal) endet der Befehl nach einigen Sekunden mit dem Code ``1`` und ``IllegalStateException: unable to read from standard input``; bei einer Eingabe, die offen bleibt, aber nie antwortet, wartet er und wird nicht beendet. Fügen Sie dem Befehl ``--batch`` (``-b``) hinzu, um die Bestätigung zu überspringen.

3. Konfiguration von OpenSearch

   Fügen Sie in ``/etc/opensearch/opensearch.yml`` folgende Einstellungen hinzu.

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   Hinzuzufügende Einstellungen::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   Erstellen Sie das Verzeichnis für die Wörterbuchdateien::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      Geben Sie für ``configsync.config_path`` ein Verzeichnis unterhalb des OpenSearch-Konfigurationsverzeichnisses ``/etc/opensearch/`` an.
      Ab OpenSearch 3.8.0 wird die Erstellung eines Index verweigert, wenn sich Wörterbuchdateien außerhalb des Konfigurationsverzeichnisses befinden.
      Wenn Sie ein Verzeichnis außerhalb des Konfigurationsverzeichnisses angeben, z. B. ``/var/lib/opensearch/data/config/``, kann |Fess| seine Indizes nicht erstellen und startet nicht.

   .. warning::

      Verwenden Sie ``plugins.security.disabled: true`` nicht in Produktionsumgebungen.
      Siehe :doc:`security` für entsprechende Sicherheitseinstellungen.

Schritt 2: Installation von |Fess|
---------------------------------------

1. Installation des |Fess|-RPM

   Laden Sie das RPM-Paket von der `Download-Site <https://fess.codelibs.org/de/downloads.html>`__ herunter und installieren Sie es.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.rpm
       $ sudo rpm -ivh fess-15.11.0.rpm

2. Konfiguration von |Fess|

   Bei der RPM-Version bearbeiten Sie die Umgebungsvariablen-Konfigurationsdatei ``/etc/sysconfig/fess``.
   Diese Datei bleibt auch bei einem Paket-Upgrade erhalten (``/usr/share/fess/bin/fess.in.sh`` wird bei einem Upgrade überschrieben, bearbeiten Sie diese Datei daher nicht direkt).

   ::

       $ sudo vi /etc/sysconfig/fess

   Konfigurieren Sie die Verbindungsinformationen zu OpenSearch. Der Standardwert ``/var/lib/opensearch/config/`` von ``FESS_DICTIONARY_PATH`` weicht von ``configsync.config_path`` aus Punkt 3 ab. Ändern Sie ihn daher wie folgt. Ändern Sie ``SEARCH_ENGINE_HTTP_URL`` bei Bedarf::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      Geben Sie für ``FESS_DICTIONARY_PATH`` denselben Pfad wie ``configsync.config_path`` in ``opensearch.yml`` an.

3. Dienstregistrierung und -aktivierung

   Aktivieren Sie den Dienst mit systemd (bei RHEL 8 oder höher und CentOS 8 oder höher ist systemd der Standard)::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      Da der |Fess|-Dienst vom OpenSearch-Dienst abhängt, muss OpenSearch zuerst gestartet werden.

   .. note::

      In älteren Umgebungen ohne systemd können Sie |Fess| mit ``chkconfig`` registrieren::

          $ sudo /sbin/chkconfig --add fess

Schritt 3: Start
---------------------

Die Startanleitung finden Sie unter :doc:`run`.

Installation mit DEB-Version
=================================

Die DEB-Version wird für DEB-basierte Linux-Distributionen wie Debian und Ubuntu verwendet.

Schritt 1: Installation von OpenSearch
-------------------------------------------

1. Download und Installation des OpenSearch-DEB

   Laden Sie das DEB-Paket von `Download OpenSearch <https://opensearch.org/downloads.html>`__ herunter und installieren Sie es.

   ::

       $ wget https://artifacts.opensearch.org/releases/bundle/opensearch/3.10.1/opensearch-3.10.1-linux-x64.deb
       $ sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<password> dpkg -i opensearch-3.10.1-linux-x64.deb

   Auf einem arm64-Rechner (aarch64) ersetzen Sie in den obigen Dateinamen ``linux-x64`` durch ``linux-arm64`` (zum Beispiel ``opensearch-3.10.1-linux-arm64.deb``).

   .. note::

      Ab OpenSearch 2.12 richtet die Installation des Pakets auch die Demo-Sicherheitskonfiguration ein. Dafür ist ein Administratorpasswort für OpenSearch erforderlich (nicht das Konto ``admin`` von |Fess|). Übergeben Sie es wie oben gezeigt in der Umgebungsvariablen ``OPENSEARCH_INITIAL_ADMIN_PASSWORD``. Ohne diese Variable schlägt die Installation fehl (dpkg meldet ``error processing package opensearch``).

      Ersetzen Sie ``<password>`` durch ein starkes Passwort: 8 bis 100 Zeichen mit mindestens einem Großbuchstaben, einem Kleinbuchstaben, einer Ziffer und einem Sonderzeichen; die Stärkeprüfung ``zxcvbn`` von OpenSearch muss das Passwort mindestens mit ``strong`` bewerten. Enthält das Passwort Zeichen, die die Shell interpretiert, setzen Sie es in einfache Anführungszeichen. Dasselbe gilt, wenn Sie das Paket aus einem Repository installieren.

      Diese Angabe ist nur für die Installation des Pakets nötig. ``plugins.security.disabled: true`` in Punkt 3 weiter unten deaktiviert das Sicherheits-Plugin für die Entwicklung weiterhin. Die Sicherheitskonfiguration für Produktionsumgebungen finden Sie unter :doc:`security`.

   Alternativ können Sie auch ein Repository hinzufügen und die Installation durchführen.
   Details finden Sie unter `Installing OpenSearch <https://opensearch.org/docs/latest/install-and-configure/install-opensearch/debian/>`__.

2. Installation der OpenSearch-Plugins

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   Ist kein Terminal angeschlossen (zum Beispiel in einem Skript, einem Container-Build oder einem Automatisierungswerkzeug), kann niemand die Bestätigung ``Continue with installation?`` beantworten, die ``opensearch-plugin install`` bei einem Plugin verlangt, das zusätzliche Berechtigungen anfordert, und ein solches Plugin wird nicht installiert: Bei Eingabe von ``/dev/null`` (oder ``sudo`` ohne Terminal) endet der Befehl nach einigen Sekunden mit dem Code ``1`` und ``IllegalStateException: unable to read from standard input``; bei einer Eingabe, die offen bleibt, aber nie antwortet, wartet er und wird nicht beendet. Fügen Sie dem Befehl ``--batch`` (``-b``) hinzu, um die Bestätigung zu überspringen.

3. Konfiguration von OpenSearch

   Fügen Sie in ``/etc/opensearch/opensearch.yml`` folgende Einstellungen hinzu.

   ::

       $ sudo vi /etc/opensearch/opensearch.yml

   Hinzuzufügende Einstellungen::

       configsync.config_path: /etc/opensearch/dictionary/
       plugins.security.disabled: true

   Erstellen Sie das Verzeichnis für die Wörterbuchdateien::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary

   .. important::

      Geben Sie für ``configsync.config_path`` ein Verzeichnis unterhalb des OpenSearch-Konfigurationsverzeichnisses ``/etc/opensearch/`` an.
      Ab OpenSearch 3.8.0 wird die Erstellung eines Index verweigert, wenn sich Wörterbuchdateien außerhalb des Konfigurationsverzeichnisses befinden.
      Wenn Sie ein Verzeichnis außerhalb des Konfigurationsverzeichnisses angeben, z. B. ``/var/lib/opensearch/data/config/``, kann |Fess| seine Indizes nicht erstellen und startet nicht.

   .. warning::

      Verwenden Sie ``plugins.security.disabled: true`` nicht in Produktionsumgebungen.
      Siehe :doc:`security` für entsprechende Sicherheitseinstellungen.

Schritt 2: Installation von |Fess|
---------------------------------------

1. Installation des |Fess|-DEB

   Laden Sie das DEB-Paket von der `Download-Site <https://fess.codelibs.org/de/downloads.html>`__ herunter und installieren Sie es.

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.deb
       $ sudo dpkg -i fess-15.11.0.deb

2. Konfiguration von |Fess|

   Bei der DEB-Version bearbeiten Sie die Umgebungsvariablen-Konfigurationsdatei ``/etc/default/fess``.
   Diese Datei bleibt auch bei einem Paket-Upgrade erhalten (``/usr/share/fess/bin/fess.in.sh`` wird bei einem Upgrade überschrieben, bearbeiten Sie diese Datei daher nicht direkt).

   ::

       $ sudo vi /etc/default/fess

   Konfigurieren Sie die Verbindungsinformationen zu OpenSearch. Der Standardwert ``/var/lib/opensearch/config/`` von ``FESS_DICTIONARY_PATH`` weicht von ``configsync.config_path`` aus Punkt 3 ab. Ändern Sie ihn daher wie folgt. Ändern Sie ``SEARCH_ENGINE_HTTP_URL`` bei Bedarf::

       SEARCH_ENGINE_HTTP_URL=http://localhost:9200
       FESS_DICTIONARY_PATH=/etc/opensearch/dictionary/

   .. note::

      Geben Sie für ``FESS_DICTIONARY_PATH`` denselben Pfad wie ``configsync.config_path`` in ``opensearch.yml`` an.

3. Dienstregistrierung und -aktivierung

   Aktivieren Sie den Dienst mit systemd::

       $ sudo systemctl daemon-reload
       $ sudo systemctl enable opensearch.service
       $ sudo systemctl enable fess.service

   .. note::

      Da der |Fess|-Dienst vom OpenSearch-Dienst abhängt, muss OpenSearch zuerst gestartet werden.

Schritt 3: Start
---------------------

Die Startanleitung finden Sie unter :doc:`run`.

Überprüfung nach der Installation
======================================

Überprüfen Sie nach Abschluss der Installation Folgendes:

1. **Überprüfung der Konfigurationsdateien**

   - Konfigurationsdatei von OpenSearch (opensearch.yml)
   - Konfigurationsdatei von |Fess|

     - ZIP-Version: ``bin/fess.in.sh``
     - RPM-Version: ``/etc/sysconfig/fess``
     - DEB-Version: ``/etc/default/fess``

2. **Verzeichnisberechtigungen**

   Überprüfen Sie, ob das in der Konfiguration angegebene Verzeichnis (``configsync.config_path`` / ``FESS_DICTIONARY_PATH``) existiert und die entsprechenden Berechtigungen gesetzt sind.

   Bei der ZIP-Version::

       $ ls -ld /path/to/opensearch-3.10.1/config/dictionary/

   Bei der RPM-/DEB-Version::

       $ sudo ls -ld /etc/opensearch/dictionary/

3. **Überprüfung der Kernel-Parameter**

   ::

       $ sysctl vm.max_map_count

   Überprüfen Sie, dass der Wert mindestens ``262144`` beträgt.

4. **Überprüfung der Java-Version**

   ::

       $ java -version

   Überprüfen Sie, ob Java 21 installiert ist.

Nächste Schritte
=====================

Nach Abschluss der Installation lesen Sie bitte folgende Dokumentation:

- :doc:`run` - Start und Ersteinrichtung von |Fess|
- :doc:`security` - Sicherheitseinstellungen für Produktionsumgebungen
- :doc:`troubleshooting` - Fehlerbehebung

Häufig gestellte Fragen
============================

F: Funktioniert OpenSearch auch mit anderen Versionen?
-----------------------------------------------------------

A: |Fess| hängt von einer bestimmten Version von OpenSearch ab.
Um die Plugin-Kompatibilität zu gewährleisten, wird die Verwendung der empfohlenen Version (3.10.1) dringend empfohlen.
Bei Verwendung anderer Versionen muss auch die Plugin-Version entsprechend angepasst werden.

F: Können mehrere |Fess|-Instanzen denselben OpenSearch teilen?
--------------------------------------------------------------------

A: Möglich, aber nicht empfohlen. Es wird empfohlen, für jede |Fess|-Instanz einen eigenen OpenSearch-Cluster bereitzustellen.
Bei gemeinsamer Nutzung von OpenSearch durch mehrere |Fess|-Instanzen ist auf Indexnamen-Konflikte zu achten.

F: Wie konfiguriert man OpenSearch als Cluster?
----------------------------------------------------

A: Siehe die offizielle OpenSearch-Dokumentation `Cluster formation <https://opensearch.org/docs/latest/tuning-your-cluster/cluster/>`__.
Bei Cluster-Konfiguration muss die Einstellung ``discovery.type: single-node`` entfernt und entsprechende Cluster-Einstellungen hinzugefügt werden.
