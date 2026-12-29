.. _experimental-features:

================================
Fonctionnalités expérimentales
================================

Une fonctionnalité expérimentale pourra changer de manière incompatible ou être supprimée dans une version future. La migration des données des index ou des champs qu'elle a créés n'est pas garantie. Les changements, les suppressions et le passage en fonctionnalité standard sont annoncés dans les notes de version et dans ``UPGRADING.md``. Si vous remarquez un problème, signalez-le-nous, par exemple sur le forum.

Règles applicables
====================

- Toutes les fonctionnalités expérimentales sont désactivées par défaut. Rien ne change tant que vous ne les activez pas.
- Lorsqu'une fonctionnalité devient standard, la mention expérimentale est retirée et les notes de version l'indiquent.
- Une suppression est décrite dans les notes de version et dans ``UPGRADING.md``. Il peut ne pas y avoir de période de dépréciation préalable.

Fonctionnalités expérimentales de cette version
=================================================

.. list-table::
   :header-rows: 1
   :widths: 28 14 34 24

   * - Fonctionnalité
     - Ajoutée dans
     - Activée par
     - Documentation
   * - Connexion par clé d'accès (WebAuthn)
     - 15.10
     - ``passkey.enabled=true``
     - :doc:`security-passkey`
   * - Stockage des sessions dans OpenSearch
     - 15.10
     - Variable d'environnement ``FESS_SESSION_STORE=opensearch``
     - :doc:`session-store`
   * - API des documents similaires
     - 15.10
     - ``api.search.similar=true``
     - :doc:`../api/api-similar`
   * - Résumé IA
     - 15.11
     - ``rag.summary.enabled=true``
     - :ref:`rag-summary`, :doc:`../api/api-summary`
   * - Défi anti-bot
     - 15.11
     - ``bot.challenge.enabled=true``
     - :doc:`bot-challenge`
   * - Tags utilisateur
     - 15.9
     - ``user.tag.enabled=true``
     - :doc:`../admin/tagtype-guide`, :doc:`../api/api-tag`
   * - Recherche sémantique
     - 15.8
     - ``rank.fusion.mode`` autre que ``keyword``
     - :doc:`search-semantic`
   * - Mode ``fusion`` du Rank Fusion
     - 15.11
     - ``rank.fusion.mode=fusion``
     - :ref:`rank-fusion-mode-fusion`
   * - Chunking de contenu
     - 15.8
     - ``content_chunker.enabled=true`` (``system.properties``)
     - :doc:`search-semantic`
   * - Mode de recherche IA (RAG)
     - 15.5
     - ``rag.chat.enabled=true``
     - :doc:`rag-chat`, :doc:`../api/api-chat`

Un plugin qui utilise la recherche sémantique, comme ``fess-webapp-multimodal``, utilise une fonctionnalité expérimentale.

Certains connecteurs de magasins de données sont aussi expérimentaux : voir la colonne « Experimental » du tableau de :doc:`datastore/ds-support-matrix`. ``auth_type=oauth_client_credentials`` du :doc:`datastore/ds-salesforce` et la synchronisation des permissions du :doc:`datastore/ds-atlassian` sont également expérimentaux. Ils n'émettent aucun avertissement au démarrage.

Le Rank Fusion dans le moteur de recherche, expérimental jusqu'à la 15.10 (``rank.fusion.engine.enabled``), n'est plus expérimental : il s'agit de ``rank.fusion.mode=hybrid`` (voir :ref:`rank-fusion-mode`).

Journal au démarrage
======================

Lorsqu'une fonctionnalité expérimentale est activée, |Fess| écrit au démarrage un avertissement par fonctionnalité dans ``fess.log`` :

::

    Experimental feature is enabled: feature=passkey, key=passkey.enabled. It may change or be removed in a future release. If you notice any issue, please let us know: https://discuss.codelibs.org/c/FessEN/

Contact
=========

- Forum : https://discuss.codelibs.org/c/FessEN/
- GitHub Issues : https://github.com/codelibs/fess/issues
