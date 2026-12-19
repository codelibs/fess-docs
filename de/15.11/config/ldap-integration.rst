=====================================
LDAP-Integrationsleitfaden
=====================================

Übersicht
=========

|Fess| unterstützt die Integration mit LDAP-Servern (Lightweight Directory Access Protocol)
und ermöglicht damit Authentifizierung und Benutzerverwaltung in Unternehmensumgebungen.

Die LDAP-Integration ermöglicht:

- Benutzerauthentifizierung (Anmeldung) über Active Directory oder OpenLDAP
- Gruppen- und rollenbasierte Zugriffskontrolle
- Verwaltung von LDAP-Benutzern, -Rollen und -Gruppen über die Verwaltungsoberfläche (optional)

Unterstützte LDAP-Server
========================

|Fess| unterstützt die Integration mit folgenden LDAP-Servern:

- Microsoft Active Directory
- OpenLDAP
- 389 Directory Server
- Apache Directory Server
- Andere LDAP-v3-kompatible Server

Voraussetzungen
===============

- Netzwerkzugriff auf den LDAP-Server
- Dienstkonto für LDAP-Suchen (Bind-DN)
- Kenntnisse der LDAP-Struktur (Base-DN, Attributnamen usw.)

Übersicht der Konfigurationsmethoden
=====================================

Die LDAP-Konfiguration von |Fess| wird je nach Verwendungszweck an zwei Stellen verwaltet.

Verbindungs- und Authentifizierungseinstellungen (Verwaltungsoberfläche / ``system.properties``)
   Dies sind Einstellungen für die Verbindung zum LDAP-Server und die Anmeldeauthentifizierung.
   Sie können im Abschnitt „LDAP“ auf der Seite **„System > Allgemein“** der Verwaltungsoberfläche
   konfiguriert werden und werden in ``app/WEB-INF/conf/system.properties`` gespeichert.

LDAP-Verwaltungsfunktionen und Verhaltenseinstellungen (``fess_config.properties``)
   Dies sind Einstellungen für die Funktion zur Verwaltung von LDAP-Benutzern, -Rollen und
   -Gruppen über die Verwaltungsoberfläche sowie für das Verhalten bei der Rollenauflösung.
   Diese sind in ``app/WEB-INF/classes/fess_config.properties`` definiert.
   Zum Ändern von Werten bearbeiten Sie diese Datei direkt.

.. note::

   Wenn Sie ausschließlich die Anmeldeauthentifizierung verwenden möchten, genügen die
   „Verbindungs- und Authentifizierungseinstellungen“. Die „LDAP-Verwaltungsfunktion“
   (``ldap.admin.enabled``) ist nur erforderlich, wenn Sie LDAP-Benutzer, -Rollen oder
   -Gruppen über die Verwaltungsoberfläche erstellen, aktualisieren oder löschen möchten.

Verbindungs- und Authentifizierungseinstellungen
================================================

Diese Einstellungen können im Abschnitt „LDAP“ unter „System > Allgemein“ der
Verwaltungsoberfläche konfiguriert werden und werden in
``app/WEB-INF/conf/system.properties`` gespeichert. Sie können die Datei auch direkt
bearbeiten.

.. list-table:: Verbindungs- und Authentifizierungseigenschaften
   :header-rows: 1
   :widths: 30 15 55

   * - Eigenschaft
     - Standardwert
     - Beschreibung
   * - ``ldap.provider.url``
     - (keiner)
     - URL des LDAP-Servers. Beispiel: ``ldap://ldap.example.com:389``. Für LDAPS: ``ldaps://ldap.example.com:636``. Mehrere URLs durch Leerzeichen getrennt ermöglichen Failover.
   * - ``ldap.base.dn``
     - (keiner)
     - Basis-DN für die LDAP-Suche. Beispiel: ``dc=example,dc=com``
   * - ``ldap.security.principal``
     - (keiner)
     - DN-Vorlage für die Benutzerauthentifizierung (Bind). ``%s`` wird durch den Benutzernamen ersetzt. Beispiel: ``uid=%s,ou=People,dc=example,dc=com``
   * - ``ldap.security.authentication``
     - ``simple``
     - LDAP-Authentifizierungsmethode (JNDI ``java.naming.security.authentication``). In der Regel wird ``simple`` verwendet.
   * - ``ldap.initial.context.factory``
     - ``com.sun.jndi.ldap.LdapCtxFactory``
     - JNDI-Klasse für die initiale Kontextfabrik. In der Regel ist keine Änderung erforderlich.
   * - ``ldap.admin.security.principal``
     - (keiner)
     - Bind-DN des Dienstkontos für LDAP-Suchen. Beispiel: ``cn=fess,ou=services,dc=example,dc=com``
   * - ``ldap.admin.security.credentials``
     - (keiner)
     - Passwort des oben genannten Dienstkontos.
   * - ``ldap.account.filter``
     - (keiner)
     - Filter zur Suche nach Benutzereinträgen bei der Rollenauflösung. ``%s`` wird durch den Benutzernamen ersetzt. Beispiel: ``uid=%s``
   * - ``ldap.group.filter``
     - (leer)
     - Suchfilter für die Gruppenauflösung. ``%s`` wird durch den DN des Benutzers o. Ä. ersetzt. Beispiel: ``(member=%s)``
   * - ``ldap.memberof.attribute``
     - ``memberOf``
     - Attributname für die Gruppenmitgliedschaft. Wird zur Rollenauflösung bei Active Directory und Servern mit diesem Attribut verwendet.

Konfigurationsbeispiel (bei direkter Bearbeitung von ``system.properties``):

::

    # URL des LDAP-Servers
    ldap.provider.url=ldap://ldap.example.com:389

    # Basis-DN
    ldap.base.dn=dc=example,dc=com

    # Bind-DN-Vorlage für die Benutzerauthentifizierung (%s wird durch den Benutzernamen ersetzt)
    ldap.security.principal=uid=%s,ou=People,dc=example,dc=com

    # Bind-DN und Passwort des Dienstkontos für Suchen
    ldap.admin.security.principal=cn=fess,ou=services,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # Filter für die Rollenauflösung
    ldap.account.filter=uid=%s
    ldap.group.filter=(member=%s)

.. note::

   Der ``%s``-Platzhalter wird durch Javas ``String.format()`` verarbeitet.
   ``ldap.security.principal``, ``ldap.account.filter``, ``ldap.group.filter`` und
   alle administrativen Filter verwenden das ``%s``-Format (nicht das ``{0}``-Format).
   Der an die Filter übergebene Benutzername wird in |Fess| intern automatisch
   gegen LDAP-Injection-Angriffe maskiert.

LDAP-Verwaltungsfunktionen und Verhaltenseinstellungen
======================================================

Die folgenden Eigenschaften sind in ``app/WEB-INF/classes/fess_config.properties``
definiert. Zum Ändern von Werten bearbeiten Sie diese Datei.

Aktivierung der Verwaltungsfunktion
------------------------------------

.. list-table:: Eigenschaften der Verwaltungsfunktion
   :header-rows: 1
   :widths: 35 15 50

   * - Eigenschaft
     - Standardwert
     - Beschreibung
   * - ``ldap.admin.enabled``
     - ``false``
     - Aktiviert die Funktion zum Erstellen, Aktualisieren und Löschen von LDAP-Benutzern, -Rollen und -Gruppen über die Verwaltungsoberfläche. **Nicht erforderlich für die Anmeldeauthentifizierung** — die LDAP-Anmeldung funktioniert auch ohne Aktivierung.
   * - ``ldap.admin.sync.password``
     - ``true``
     - Synchronisiert das |Fess|-Passwort mit LDAP, wenn ein Benutzer über die Verwaltungsoberfläche aktualisiert wird.
   * - ``ldap.auth.validation``
     - ``true``
     - Überprüft die LDAP-Authentifizierung beim Anmelden.

Filter und Basis-DNs für die Benutzer-/Rollen-/Gruppenverwaltung
-----------------------------------------------------------------

Wird verwendet, um LDAP-Einträge über die Verwaltungsoberfläche zu bearbeiten, wenn ``ldap.admin.enabled=true`` gesetzt ist.

.. list-table:: Administrative Filter und Basis-DNs
   :header-rows: 1
   :widths: 38 47 15

   * - Eigenschaft
     - Beschreibung
     - Standardwert
   * - ``ldap.admin.user.filter``
     - Benutzer-Suchfilter (``%s`` wird durch den Benutzernamen ersetzt)
     - ``uid=%s``
   * - ``ldap.admin.user.base.dn``
     - Basis-DN für die Benutzersuche
     - ``ou=People,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.user.object.classes``
     - objectClass bei der Benutzererstellung
     - ``organizationalPerson,top,person,inetOrgPerson``
   * - ``ldap.admin.role.filter``
     - Rollen-Suchfilter
     - ``cn=%s``
   * - ``ldap.admin.role.base.dn``
     - Basis-DN für die Rollensuche
     - ``ou=Role,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.role.object.classes``
     - objectClass bei der Rollenerstellung
     - ``groupOfNames``
   * - ``ldap.admin.group.filter``
     - Gruppen-Suchfilter
     - ``cn=%s``
   * - ``ldap.admin.group.base.dn``
     - Basis-DN für die Gruppensuche
     - ``ou=Group,dc=fess,dc=codelibs,dc=org``
   * - ``ldap.admin.group.object.classes``
     - objectClass bei der Gruppenerstellung
     - ``groupOfNames``

Steuerung der Rollenauflösung und des Verhaltens
-------------------------------------------------

Steuert das Verhalten bei der Rollen- und Gruppenauflösung nach der Anmeldung.

.. list-table:: Verhaltenssteuerungseigenschaften
   :header-rows: 1
   :widths: 40 15 45

   * - Eigenschaft
     - Standardwert
     - Beschreibung
   * - ``ldap.role.search.user.enabled``
     - ``true``
     - Weist Rollen basierend auf dem Benutzernamen zu.
   * - ``ldap.role.search.group.enabled``
     - ``true``
     - Weist Rollen basierend auf Gruppen zu.
   * - ``ldap.role.search.role.enabled``
     - ``true``
     - Weist Rollen basierend auf Rollen zu.
   * - ``ldap.allow.empty.permission``
     - ``true``
     - Erlaubt die Anmeldung für Benutzer ohne Gruppen oder Rollen.
   * - ``ldap.ignore.netbios.name``
     - ``true``
     - Entfernt NetBIOS-Präfixe (Format ``DOMAIN\``) aus Gruppennamen u. Ä.
   * - ``ldap.group.name.with.underscores``
     - ``false``
     - Erlaubt Unterstriche in Gruppennamen.
   * - ``ldap.lowercase.permission.name``
     - ``false``
     - Konvertiert Berechtigungsnamen in Kleinbuchstaben.
   * - ``ldap.samaccountname.group``
     - ``false``
     - Vergibt die Berechtigung jeder Gruppe zusätzlich zum Namen (CN) auch unter ihrem Attribut ``sAMAccountName`` (für Active Directory). Das Administratorkonto (``ldap.admin.security.principal``) muss ``sAMAccountName`` der Gruppen lesen können. Liefert das Verzeichnis für eine Gruppe keinen Eintrag oder kein Attribut, wird die Auflösung ohne diesen Namen abgeschlossen, und ein mit ihm geschriebenes Verbot (deny) wird nicht angewendet.
   * - ``ldap.max.username.length``
     - ``-1``
     - Ist ein eingegebener Benutzername länger als diese Zeichenanzahl, wird er auf seine ersten Zeichen in dieser Anzahl gekürzt (gedacht für den 20 Zeichen langen Anmeldenamen eines älteren Active Directory). Der gekürzte Name wird für den Bind, den Benutzernamen, die Rollensuche, die Berechtigungsnamen und die Sitzung verwendet; die Anmeldung wird nie wegen der Länge abgelehnt. Ein negativer Wert (Standard ``-1``) kürzt nicht.

.. note::
   Bei einer Anmeldung mit LDAP-Benutzername und -Passwort werden Leerzeichen vor und nach dem eingegebenen Benutzernamen entfernt (Leerzeichen innerhalb des Namens bleiben erhalten). Danach wird gekürzt; ein Leerzeichen am Ende des gekürzten Namens wird ebenfalls entfernt.

LDAP: Organisationseinheiten für Rollen und verschachtelte Gruppen
------------------------------------------------------------------

Ob ein Gruppeneintrag eine Rolle (Berechtigungspräfix ``role.search.role.prefix``, Standard ``R``) oder eine Gruppe (``role.search.group.prefix``, Standard ``2``) ergibt, richtet sich nach seinem DN. Änderungen gegenüber 15.9 finden Sie unter :doc:`../install/upgrade`.

15.11 zerlegt den DN und behandelt einen Eintrag nur dann als Rolle, wenn eine seiner ``ou``-Komponenten genau ``Role`` oder ``Roles`` lautet (ohne Beachtung der Groß- und Kleinschreibung). Jeder andere Eintrag ist eine Gruppe, ebenso ein Eintrag, dessen DN sich nicht zerlegen lässt.

Ist ``ldap.group.filter`` gesetzt (standardmäßig ist er leer), sucht |Fess| mit diesem Filter die Gruppen, die die Gruppen des Benutzers enthalten (verschachtelte Gruppen). Bis 15.9 wurden die DNs der Gruppen des Benutzers ohne Maskierung in diesen Filter eingesetzt. Ein DN mit einem maskierten Zeichen, etwa dem Komma in ``CN=Sales\, EMEA,...``, passte nicht, sodass die verschachtelten Gruppen einer solchen Gruppe ohne Fehlermeldung fehlten, und ein DN mit für LDAP-Filter besonderen Zeichen veränderte den Filter. 15.11 maskiert die DNs (RFC 4515). Die verschachtelten Gruppen solcher Gruppen werden nun gefunden, sodass die betroffenen Benutzer auch die Berechtigungen dieser Gruppen erhalten.

Reservierte Administrator-Benutzernamen
---------------------------------------

Die in ``authentication.admin.users`` aufgeführten Namen reserviert |Fess| für sich selbst. Für SSO
wirken sie als Sperrliste: ``SpnegoAuthenticator`` löst für einen übereinstimmenden Namen keine
Anmeldeinformationen auf, und auch die Formularanmeldung führt einen solchen Namen nicht zu LDAP.

Ein Verzeichnis unterscheidet bei einem Kontonamen nicht zwischen Groß- und Kleinschreibung --
Active Directory stellt für jede Schreibweise ein Ticket aus. Ein exakter Vergleich lässt dasselbe
Konto daher allein durch eine andere Schreibweise herein. ``authentication.admin.users.ignore.case``
bestimmt, wie verglichen wird.

.. list-table:: Vergleich reservierter Namen
   :header-rows: 1
   :widths: 40 15 45

   * - Eigenschaft
     - Standardwert
     - Beschreibung
   * - ``authentication.admin.users``
     - ``admin``
     - Reservierte Administrator-Benutzernamen, durch Kommas getrennt.
   * - ``authentication.admin.users.ignore.case``
     - ``auto``
     - Wie die reservierten Namen verglichen werden. ``auto`` ignoriert die Groß- und Kleinschreibung nur, wenn ``ldap.provider.url`` gesetzt ist, andernfalls wird exakt verglichen. ``true`` und ``false`` legen den Vergleich ausdrücklich fest.

.. note::
   Ist ``ldap.provider.url`` gesetzt, ignoriert ``auto`` die Groß- und Kleinschreibung. Ein Verzeichniskonto, dessen Name sich von einem reservierten nur in der Schreibweise unterscheidet, kann sich dann nicht mehr anmelden und wird nicht mehr aus der Verwaltungsoberfläche in das Verzeichnis synchronisiert. Setzen Sie ``authentication.admin.users.ignore.case=false``, um weiterhin exakt zu vergleichen.

.. _local-username-policy:

Richtlinie für Namen lokaler Benutzer
-------------------------------------

|Fess| vergleicht die Namen lokaler Benutzer (der Benutzer der Benutzerverwaltung, nicht der LDAP- oder SSO-Benutzer) genau so, wie sie eingegeben werden. ``Alice``, ``alice`` und ``ＡＬＩＣＥ`` (Buchstaben in Vollbreite) sind drei Benutzer mit jeweils eigener Anmeldung. ``authentication.local.username.policy`` legt fest, ob beim Anlegen oder Umbenennen eines lokalen Benutzers auch ein Name abgelehnt wird, der sich vom Namen eines anderen Benutzers nur in Groß-/Kleinschreibung, Zeichenbreite oder Unicode-Zusammensetzung unterscheidet.

.. list-table:: Richtlinie für Namen lokaler Benutzer
   :header-rows: 1
   :widths: 40 15 45

   * - Eigenschaft
     - Standard
     - Beschreibung
   * - ``authentication.local.username.policy``
     - ``preserved``
     - ``preserved`` vergleicht Namen genau wie eingegeben, wie in 15.9. ``mapped`` lehnt einen neuen oder umbenannten Namen ab, der nach der Abbildung (siehe unten) mit dem Namen eines anderen Benutzers übereinstimmt. Der Wert wird ohne Beachtung der Groß-/Kleinschreibung verglichen. Ein unbekannter Wert wird wie ``preserved`` behandelt und einmal als Warnung protokolliert.

Mit ``mapped`` wird das Anlegen oder Umbenennen eines Benutzers in der Benutzerverwaltung oder mit der Admin-API (``POST`` und ``PUT`` von ``/api/admin/user/setting``) in zwei Fällen abgelehnt:

- Der abgebildete Name ist der abgebildete Name eines anderen Benutzers. Die Abbildung ist die von RFC 8265 ``UsernameCaseMapped``: Vollbreiten- und Halbbreitenformen (etwa Halbbreiten-Katakana) und das ideographische Leerzeichen werden durch ihre Zerlegungsabbildung ersetzt, die Groß-/Kleinschreibung wird mit dem Root-Locale in Kleinbuchstaben umgewandelt, und das Ergebnis wird in die Unicode-Normalisierungsform C gebracht (nicht NFKC). ``Alice``, ``alice`` und ``ＡＬＩＣＥ`` sind nach der Abbildung derselbe Name.
- Der Name ist eine andere Schreibweise eines Eintrags von ``authentication.admin.users`` (siehe oben). ``admin`` kann weiterhin erneut angelegt werden, weil es der Eintrag in genau dieser Schreibweise ist, während ``Admin``, ``ADMIN`` und die Vollbreiten-Schreibweise abgelehnt werden.

Ein Benutzer, der unter dem Namen gespeichert wird, den er bereits hat, wird nie abgelehnt; Benutzer, die heute schon kollidieren, lassen sich daher weiter bearbeiten. Startet |Fess| mit ``mapped``, schreibt es eine Warnung in ``fess.log``, die bis zu 20 Gruppen gespeicherter Namen auflistet, die nach der Abbildung gleich sind, sowie bis zu 20 gespeicherte Namen mit Leerraum oder Steuerzeichen. Dabei wird nichts geändert: Diese Benutzer können sich weiterhin anmelden und bearbeitet werden.

.. note::

   Die Richtlinie entscheidet nur, ob ein Name akzeptiert wird. Sie ändert weder die Anmeldung, die einen Benutzer über den Namen genau wie eingegeben sucht, noch die Benutzer-ID oder den gespeicherten Namen. Sie ändert auch nicht die aus einem Namen gebildeten Berechtigungszeichenfolgen (``{user}Alice`` und ``{user}alice`` in einem Rollenfilter, in den Berechtigungen einer Crawl-Konfiguration oder in einem Dokument) und nicht die bereits indexierten Dokumente. Die Zeichenregeln von RFC 8265 werden ebenfalls nicht erzwungen: Ein Name mit Leerzeichen, Symbolen oder Steuerzeichen wird weiterhin akzeptiert.

   Die Prüfung wird bei einer Wiederherstellung aus einem Backup, beim Anlegen des anfänglichen Benutzers ``admin`` beim ersten Start und bei einem direkten Schreibzugriff auf den Benutzerindex nicht angewendet. Legen zwei Administratoren gleichzeitig ``Alice`` und ``alice`` an, können beide erfolgreich sein, weil kein abgebildeter Name gespeichert wird. Das Vereinheitlichen von Namen bei der Anmeldung und in Berechtigungen würde eine Migration der gespeicherten Benutzer, Rollen und indexierten Dokumente erfordern und ist nicht Teil dieser Einstellung.

Attributzuordnung
-----------------

Die Zuordnung von LDAP-Attributen zu |Fess|-Benutzerattributen wird über
``ldap.attr.*``-Eigenschaften definiert. In der Regel ist keine Änderung erforderlich,
sie kann jedoch bei abweichendem Schema angepasst werden. Typische Beispiele:

::

    ldap.attr.surname=sn
    ldap.attr.givenName=givenName
    ldap.attr.mail=mail
    ldap.attr.displayName=displayName
    ldap.attr.telephoneNumber=telephoneNumber

.. note::

   Einige Eigenschaften stimmen nicht mit dem LDAP-Attributnamen überein, z. B. wird
   ``ldap.attr.state`` auf ``st`` und ``ldap.attr.city`` auf ``l`` abgebildet.
   Die vollständige Liste finden Sie in ``fess_config.properties`` in den Zeilen,
   die mit ``ldap.attr.`` beginnen.

Active-Directory-Konfiguration
==============================

Konfigurationsbeispiel für Microsoft Active Directory (``system.properties`` oder Verwaltungsoberfläche).

::

    ldap.provider.url=ldap://ad.example.com:389
    ldap.base.dn=dc=example,dc=com

    # Bind-DN-Vorlage für die Benutzerauthentifizierung (UPN-Format)
    ldap.security.principal=%s@example.com

    # Dienstkonto für Suchen
    ldap.admin.security.principal=cn=fess,cn=Users,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # Kontofilter
    ldap.account.filter=sAMAccountName=%s

    # memberOf-Attribut verwenden
    ldap.memberof.attribute=memberOf

    # Gruppenfilter
    ldap.group.filter=(member=%s)

Zur Auflösung verschachtelter Gruppen (Nested Groups) kann die Active-Directory-spezifische
``LDAP_MATCHING_RULE_IN_CHAIN``-Regel verwendet werden.

::

    ldap.group.filter=(member:1.2.840.113556.1.4.1941:=%s)

OpenLDAP-Konfiguration
======================

Konfigurationsbeispiel für OpenLDAP.

::

    ldap.provider.url=ldap://openldap.example.com:389
    ldap.base.dn=dc=example,dc=com

    # Bind-DN-Vorlage für die Benutzerauthentifizierung
    ldap.security.principal=uid=%s,ou=People,dc=example,dc=com

    # Dienstkonto für Suchen
    ldap.admin.security.principal=cn=admin,dc=example,dc=com
    ldap.admin.security.credentials=your_password

    # Kontofilter
    ldap.account.filter=uid=%s

    # Gruppenfilter (für posixGroup)
    ldap.group.filter=(memberUid=%s)

.. note::

   Standard-OpenLDAP verfügt nicht über das Attribut ``memberOf``, daher werden
   Gruppen über ``ldap.group.filter`` aufgelöst. Wenn das ``memberof``-Overlay
   aktiviert ist, kann auch ``ldap.memberof.attribute`` verwendet werden.

Sicherheitseinstellungen
========================

LDAPS (SSL/TLS)
---------------

Verschlüsselte Verbindung verwenden:

::

    # LDAPS verwenden
    ldap.provider.url=ldaps://ldap.example.com:636

Bei selbstsignierten Zertifikaten importieren Sie das Zertifikat in den Java-Truststore.

::

    keytool -import -alias ldap-server -keystore $JAVA_HOME/lib/security/cacerts \
            -file ldap-server.crt

Passwortschutz
--------------

``ldap.admin.security.credentials`` wird in ``system.properties`` gespeichert.
Die über die Verwaltungsoberfläche eingegebenen Anmeldedaten werden intern
verschlüsselt abgelegt. Beschränken Sie die Dateizugriffsberechtigungen
entsprechend.

Wenn die LDAP-Verwaltungsfunktion (``ldap.admin.enabled``) einen Benutzer anlegt oder aktualisiert oder ein Passwort ändert, schreibt |Fess| das Passwort ungehasht in das Attribut ``userPassword``. Konfigurieren Sie das Hashen von Passwörtern und die Passwortrichtlinien auf dem Verzeichnisserver. Mit der Direktive ``ppolicy_hash_cleartext`` des ppolicy-Overlays von OpenLDAP werden beispielsweise Klartextpasswörter in Add- und Modify-Anfragen vor dem Speichern gehasht. Verwenden Sie ``ldaps://``, um die Verbindung zu schützen (siehe oben „LDAPS (SSL/TLS)“).

Failover
========

Um ein Failover auf mehrere LDAP-Server zu konfigurieren, geben Sie in
``ldap.provider.url`` mehrere URLs durch Leerzeichen getrennt an.

::

    ldap.provider.url=ldap://ldap1.example.com:389 ldap://ldap2.example.com:389

Fehlerbehebung
==============

Verbindungsfehler
-----------------

**Symptom**: LDAP-Verbindung schlägt fehl

**Zu prüfen**:

1. Ist der LDAP-Server gestartet?
2. Ist der Port in der Firewall geöffnet (389 oder 636)?
3. Ist ``ldap.provider.url`` korrekt (``ldap://`` oder ``ldaps://``)?
4. Sind ``ldap.admin.security.principal`` und das Passwort korrekt?

Authentifizierungsfehler
------------------------

**Symptom**: Benutzerauthentifizierung schlägt fehl

**Zu prüfen**:

1. Ist die Vorlage in ``ldap.security.principal`` korrekt (enthält sie ``%s``)?
2. Existiert der Benutzer innerhalb des angegebenen Basis-DN?
3. Ist ``ldap.account.filter`` korrekt?

Gruppen/Rollen können nicht abgerufen werden
--------------------------------------------

**Symptom**: Gruppen oder Rollen des Benutzers können nicht abgerufen werden

**Zu prüfen**:

1. Ist ``ldap.group.filter`` korrekt?
2. Ist ``ldap.memberof.attribute`` korrekt (bei Active Directory)?
3. Befinden sich die Gruppen innerhalb des Such-Basis-DN?
4. Sind die ``ldap.role.search.*.enabled``-Einstellungen aktiviert?

Benutzerverwaltung über die Verwaltungsoberfläche nicht möglich
---------------------------------------------------------------

**Symptom**: LDAP-Benutzer können über die Verwaltungsoberfläche nicht erstellt, bearbeitet oder gelöscht werden

**Zu prüfen**:

1. Ist ``ldap.admin.enabled`` auf ``true`` gesetzt?
2. Sind die administrativen Basis-DNs wie ``ldap.admin.user.base.dn`` korrekt?
3. Hat das Dienstkonto von ``ldap.admin.security.principal`` Schreibrechte?

Debug-Einstellungen
-------------------

Um detaillierte Protokolle auszugeben, fügen Sie einen Logger in
``app/WEB-INF/classes/log4j2.xml`` hinzu.

::

    <Logger name="org.codelibs.fess.ldap" level="DEBUG"/>

Referenzinformationen
=====================

- :doc:`security-role` - Rollenbasierte Zugriffskontrolle
- :doc:`sso-spnego` - SPNEGO (Kerberos)-Authentifizierung
- :doc:`../admin/user-guide` - Benutzerverwaltungsleitfaden
