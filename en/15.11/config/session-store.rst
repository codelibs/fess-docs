===================================
Sharing HTTP Sessions Between Nodes
===================================

.. note::

   This feature is experimental. It may change incompatibly or be removed in a future release (see :doc:`experimental-features`). If you notice any issue, please let us know on the forum or elsewhere.

Overview
========

By default, each |Fess| node keeps its HTTP sessions in its own memory. When you run several |Fess| nodes behind a load balancer, set up sticky sessions so that the load balancer sends each client to the same node, whether or not the nodes share the sessions. To keep a user logged in when a node stops or the load balancer has to move them to another node, share the sessions: set the environment variable ``FESS_SESSION_STORE=opensearch`` on every node. The sessions are then kept in the ``fess_config.session`` index of the search engine, and a node can read a session that another node created. This includes the login state and what a passkey ceremony or an SSO login keeps in the session between two requests (see :doc:`security-passkey` and :doc:`sso-saml`). With no value, an empty value or ``memory``, the sessions stay in the memory of each node. An unknown value is reported on the standard error output and treated as ``memory``.

For adding or removing an SSO plugin, which invalidates every stored session, see the note in :doc:`sso-saml`.

Setting the Variable
====================

Set ``FESS_SESSION_STORE=opensearch`` on every node as follows, then restart |Fess|.

- ZIP package: run ``export FESS_SESSION_STORE=opensearch`` in the shell that starts ``bin/fess``, or add that line to ``bin/fess.in.sh``. On Windows, when you start ``bin\fess.bat``, add ``set FESS_SESSION_STORE=opensearch`` to ``bin\fess.in.bat``. A Windows service registered with ``service.bat`` does not get ``FESS_SESSION_STORE`` from ``fess.in.bat``, so set it as a system environment variable. Then restart the service, and restart Windows too if the service does not pick up the variable.
- RPM/DEB package: add ``FESS_SESSION_STORE=opensearch`` to the environment file, ``/etc/sysconfig/fess`` (RPM) or ``/etc/default/fess`` (DEB).
- Docker: add it to ``environment`` of the |Fess| service in ``compose.yaml``::

      services:
        fess01:
          environment:
            - "FESS_SESSION_STORE=opensearch"

To change the session timeout, see :ref:`session-timeout`. Use the same value on every node. The session cookie name (:ref:`session-cookie-name`) must also be the same on every node.

Saving and Failures
===================

A node saves the sessions that a request touched to the search engine before it sends the response, so a client that sends its next request to another node right after the response, for example directly after a login, finds the session there. Changes made after the response has been started are saved at the end of the request.

When the search engine cannot be read or written, the request is still answered, and a warning such as "Failed to save the session to the session store." or "Failed to load the session from the session store. The session is kept in memory only." is written to the log (at most once a minute). The node then keeps the session only in its own memory, and the other nodes do not see it until it can be saved again. When a node that has no copy of the session cannot read it, that request is treated as not logged in, the session cookie is kept, and the session is read again on the next request. Once the reads of that session have kept failing for one minute, the client gets a new session cookie instead, so that logins with the login form or SSO are not blocked. When a logout cannot delete the stored session, the node refuses that session from then on, but the other nodes accept it until it expires. The node remembers the sessions it refuses only in memory (the latest 1,024), and forgets them when it restarts.

Without ``FESS_SESSION_STORE``, each node keeps its sessions only in its own memory, and a client that is sent to another node is not logged in there.

What Is Not Shared Between Nodes
================================

- The search conditions and page numbers of the admin lists are kept on each node, so they do not follow a client that is moved to another node.
- When several nodes handle requests of the same session at the same time, the last save replaces the whole session, and what another node changed is lost.

Deleting the Session Index
==========================

If the ``fess_config.session`` index is deleted while nodes are running, the next save creates it again without its proper mapping. To delete it, stop all nodes, delete the index, and then start the nodes, which create it with the correct definition. Everyone has to log in again.
