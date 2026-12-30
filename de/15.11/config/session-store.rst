=====================================
HTTP-Sitzungen zwischen Knoten teilen
=====================================

.. note::

   Diese Funktion ist experimentell. Sie kann in einer zukünftigen Version inkompatibel geändert oder entfernt werden (siehe :doc:`experimental-features`). Wenn Ihnen etwas auffällt, lassen Sie es uns bitte im Forum oder auf anderem Weg wissen.

Überblick
=========

Standardmäßig hält jeder |Fess|-Knoten seine HTTP-Sitzungen im eigenen Arbeitsspeicher. Wenn Sie mehrere |Fess|-Knoten hinter einem Load Balancer betreiben, richten Sie Sticky Sessions ein, sodass der Load Balancer jeden Client immer demselben Knoten zuweist, unabhängig davon, ob die Knoten die Sitzungen teilen. Damit ein Benutzer angemeldet bleibt, wenn ein Knoten gestoppt wird oder der Load Balancer ihn an einen anderen Knoten leiten muss, teilen Sie die Sitzungen: Setzen Sie auf jedem Knoten die Umgebungsvariable ``FESS_SESSION_STORE=opensearch``. Die Sitzungen werden dann im Index ``fess_config.session`` der Suchmaschine gespeichert, und ein Knoten kann eine Sitzung lesen, die ein anderer Knoten angelegt hat. Das umfasst den Anmeldestatus sowie das, was ein Passkey-Vorgang oder eine SSO-Anmeldung zwischen zwei Anfragen in der Sitzung hält (siehe :doc:`security-passkey` und :doc:`sso-saml`). Ohne Wert, mit leerem Wert oder mit ``memory`` bleiben die Sitzungen im Arbeitsspeicher des jeweiligen Knotens. Ein unbekannter Wert wird auf der Standardfehlerausgabe gemeldet und wie ``memory`` behandelt.

Zum Hinzufügen oder Entfernen eines SSO-Plugins, wodurch alle gespeicherten Sitzungen ungültig werden, siehe den Hinweis in :doc:`sso-saml`.

Die Variable setzen
===================

Setzen Sie ``FESS_SESSION_STORE=opensearch`` auf jedem Knoten wie folgt und starten Sie |Fess| neu.

- ZIP-Paket: Führen Sie ``export FESS_SESSION_STORE=opensearch`` in der Shell aus, die ``bin/fess`` startet, oder fügen Sie diese Zeile in ``bin/fess.in.sh`` ein. Wenn Sie unter Windows ``bin\fess.bat`` starten, fügen Sie ``set FESS_SESSION_STORE=opensearch`` in ``bin\fess.in.bat`` ein. Ein mit ``service.bat`` registrierter Windows-Dienst erhält ``FESS_SESSION_STORE`` nicht aus ``fess.in.bat``; legen Sie dafür eine Systemumgebungsvariable an. Starten Sie danach den Dienst neu und, falls er die Variable nicht übernimmt, auch Windows.
- RPM/DEB-Paket: Fügen Sie ``FESS_SESSION_STORE=opensearch`` in die Umgebungsdatei ein, ``/etc/sysconfig/fess`` (RPM) bzw. ``/etc/default/fess`` (DEB).
- Docker: Tragen Sie die Variable unter ``environment`` des |Fess|-Dienstes in ``compose.yaml`` ein::

      services:
        fess01:
          environment:
            - "FESS_SESSION_STORE=opensearch"

Wie Sie den Sitzungs-Timeout ändern, lesen Sie unter :ref:`session-timeout`. Verwenden Sie auf allen Knoten denselben Wert. Auch der Name des Sitzungs-Cookies (:ref:`session-cookie-name`) muss auf allen Knoten gleich sein.

Speichern und Fehlerfälle
=========================

Ein Knoten speichert die Sitzungen, die eine Anfrage berührt hat, in der Suchmaschine, bevor er die Antwort sendet. Ein Client, der seine nächste Anfrage direkt nach der Antwort an einen anderen Knoten sendet, zum Beispiel direkt nach der Anmeldung, findet die Sitzung dort daher. Änderungen, die nach dem Beginn der Antwort erfolgen, werden am Ende der Anfrage gespeichert.

Kann die Suchmaschine nicht gelesen oder beschrieben werden, wird die Anfrage dennoch beantwortet, und im Protokoll erscheint eine Warnung wie „Failed to save the session to the session store.“ oder „Failed to load the session from the session store. The session is kept in memory only.“ (höchstens einmal pro Minute). Der Knoten hält die Sitzung dann nur in seinem eigenen Arbeitsspeicher, und die anderen Knoten sehen sie nicht, bis sie wieder gespeichert werden kann. Kann ein Knoten, der keine Kopie der Sitzung besitzt, sie nicht lesen, wird diese Anfrage als nicht angemeldet behandelt, das Sitzungs-Cookie bleibt erhalten, und die Sitzung wird bei der nächsten Anfrage erneut gelesen. Schlägt das Lesen dieser Sitzung eine Minute lang immer wieder fehl, erhält der Client danach stattdessen ein neues Sitzungs-Cookie, damit Anmeldungen über das Anmeldeformular oder per SSO nicht blockiert werden. Kann eine Abmeldung die gespeicherte Sitzung nicht löschen, lehnt der Knoten diese Sitzung fortan ab, die anderen Knoten akzeptieren sie jedoch, bis sie abläuft. Der Knoten merkt sich die abgelehnten Sitzungen nur im Arbeitsspeicher (die letzten 1.024) und vergisst sie beim Neustart.

Ohne ``FESS_SESSION_STORE`` hält jeder Knoten seine Sitzungen nur im eigenen Arbeitsspeicher, und ein Client, der an einen anderen Knoten geleitet wird, ist dort nicht angemeldet.

Was die Knoten nicht teilen
===========================

- Die Suchbedingungen und Seitennummern der Listen in der Verwaltungsoberfläche werden je Knoten gehalten und daher nicht übernommen, wenn ein Client an einen anderen Knoten geleitet wird.
- Bearbeiten mehrere Knoten gleichzeitig Anfragen derselben Sitzung, ersetzt der letzte Speichervorgang die gesamte Sitzung, und die Änderungen eines anderen Knotens gehen verloren.

Den Sitzungsindex löschen
=========================

Wird der Index ``fess_config.session`` gelöscht, während Knoten laufen, legt der nächste Speichervorgang ihn ohne das richtige Mapping neu an. Zum Löschen stoppen Sie alle Knoten, löschen den Index und starten dann die Knoten; dabei wird er mit der richtigen Definition angelegt. Alle Benutzer müssen sich neu anmelden.
