==========================================
Partager les sessions HTTP entre les nœuds
==========================================

.. note::

   Cette fonctionnalité est expérimentale. Elle pourra changer de manière incompatible ou être supprimée dans une version future (voir :doc:`experimental-features`). Si vous remarquez un problème, signalez-le-nous, par exemple sur le forum.

Présentation
============

Par défaut, chaque nœud |Fess| conserve ses sessions HTTP dans sa propre mémoire. Si vous exécutez plusieurs nœuds |Fess| derrière un répartiteur de charge, configurez des sessions persistantes (sticky sessions) pour que le répartiteur de charge dirige toujours chaque client vers le même nœud, que les nœuds partagent les sessions ou non. Pour qu'un utilisateur reste connecté lorsqu'un nœud s'arrête ou que le répartiteur de charge doit le diriger vers un autre nœud, partagez les sessions : définissez la variable d'environnement ``FESS_SESSION_STORE=opensearch`` sur chaque nœud. Les sessions sont alors conservées dans l'index ``fess_config.session`` du moteur de recherche, et un nœud peut lire une session créée par un autre nœud. Cela comprend l'état de connexion ainsi que ce qu'une opération par clé d'accès ou une connexion SSO conserve dans la session entre deux requêtes (voir :doc:`security-passkey` et :doc:`sso-saml`). Sans valeur, avec une valeur vide ou avec ``memory``, les sessions restent dans la mémoire de chaque nœud. Une valeur inconnue est signalée sur la sortie d'erreur standard et traitée comme ``memory``.

Pour l'ajout ou la suppression d'un plugin SSO, qui invalide toutes les sessions stockées, voir la note de :doc:`sso-saml`.

Définir la variable
===================

Définissez ``FESS_SESSION_STORE=opensearch`` sur chaque nœud comme suit, puis redémarrez |Fess|.

- Paquet ZIP : exécutez ``export FESS_SESSION_STORE=opensearch`` dans le shell qui lance ``bin/fess``, ou ajoutez cette ligne à ``bin/fess.in.sh``. Sous Windows, si vous lancez ``bin\fess.bat``, ajoutez ``set FESS_SESSION_STORE=opensearch`` à ``bin\fess.in.bat``. Un service Windows enregistré avec ``service.bat`` ne reçoit pas ``FESS_SESSION_STORE`` depuis ``fess.in.bat`` ; définissez-la comme variable d'environnement système. Redémarrez ensuite le service, et aussi Windows si le service ne prend pas en compte la variable.
- Paquet RPM/DEB : ajoutez ``FESS_SESSION_STORE=opensearch`` au fichier d'environnement, ``/etc/sysconfig/fess`` (RPM) ou ``/etc/default/fess`` (DEB).
- Docker : ajoutez la variable à ``environment`` du service |Fess| dans ``compose.yaml``::

      services:
        fess01:
          environment:
            - "FESS_SESSION_STORE=opensearch"

Pour modifier le délai d'expiration de session, voir :ref:`session-timeout`. Utilisez la même valeur sur tous les nœuds. Le nom du cookie de session (:ref:`session-cookie-name`) doit lui aussi être identique sur tous les nœuds.

Enregistrement et pannes
========================

Un nœud enregistre dans le moteur de recherche les sessions qu'une requête a utilisées avant d'envoyer la réponse ; un client qui envoie sa requête suivante à un autre nœud juste après la réponse, par exemple juste après une connexion, y retrouve donc la session. Les modifications faites après le début de la réponse sont enregistrées à la fin de la requête.

Lorsque le moteur de recherche ne peut pas être lu ou écrit, la requête reçoit tout de même sa réponse et un avertissement tel que « Failed to save the session to the session store. » ou « Failed to load the session from the session store. The session is kept in memory only. » est écrit dans le journal (au plus une fois par minute). Le nœud ne conserve alors la session que dans sa propre mémoire, et les autres nœuds ne la voient pas tant qu'elle ne peut pas être de nouveau enregistrée. Lorsqu'un nœud qui ne possède pas de copie de la session ne peut pas la lire, cette requête est traitée comme non connectée, le cookie de session est conservé et la session est relue à la requête suivante. Lorsque la lecture de cette session échoue sans cesse depuis une minute, le client reçoit à la place un nouveau cookie de session, afin que les connexions par le formulaire de connexion ou par SSO ne soient pas bloquées. Lorsqu'une déconnexion ne peut pas supprimer la session stockée, le nœud refuse désormais cette session, mais les autres nœuds l'acceptent jusqu'à son expiration. Le nœud ne mémorise les sessions refusées qu'en mémoire (les 1 024 dernières) et les oublie à son redémarrage.

Sans ``FESS_SESSION_STORE``, chaque nœud ne conserve ses sessions que dans sa propre mémoire, et un client dirigé vers un autre nœud n'y est pas connecté.

Ce qui n'est pas partagé entre les nœuds
========================================

- Les critères de recherche et les numéros de page des listes de l'interface d'administration sont conservés par chaque nœud ; ils ne suivent donc pas un client dirigé vers un autre nœud.
- Lorsque plusieurs nœuds traitent en même temps des requêtes de la même session, le dernier enregistrement remplace la session entière et les changements d'un autre nœud sont perdus.

Supprimer l'index des sessions
==============================

Si l'index ``fess_config.session`` est supprimé pendant que des nœuds fonctionnent, le prochain enregistrement le recrée sans le mapping voulu. Pour le supprimer, arrêtez tous les nœuds, supprimez l'index, puis démarrez les nœuds, qui le créent avec la bonne définition. Tous les utilisateurs doivent se reconnecter.
