=============================================================
Recherche hybride et Rank Fusion (sémantique + mots-clés)
=============================================================

Aperçu
======

La **recherche hybride** dans |Fess| combine la recherche traditionnelle par mots-clés (BM25) avec la **recherche sémantique (vectorielle)**, puis fusionne les deux ensembles de résultats grâce au **Rank Fusion** afin de produire des classements plus précis et plus pertinents. Le Rank Fusion intègre les résultats de plusieurs moteurs de recherche en un classement unique optimisé.

Depuis |Fess| 15.8, la recherche sémantique (chunking de contenu + recherche vectorielle) est
fournie comme une fonctionnalité du cœur. En 15.11, lorsque ``rank.fusion.mode`` n'est pas ``keyword`` (valeur par
défaut), le moteur de recherche sémantique est enregistré automatiquement auprès du Rank Fusion (voir
:ref:`rank-fusion-mode`). Voir :doc:`search-semantic` pour sa configuration.

La fonctionnalité Rank Fusion de |Fess| intègre plusieurs résultats de recherche pour
fournir des résultats de recherche plus précis.

Qu'est-ce que le Rank Fusion
==============================

Le Rank Fusion est une technique qui combine les résultats de plusieurs algorithmes
de recherche ou méthodes de notation (par exemple mots-clés/BM25 et recherche sémantique/vectorielle) pour générer un classement unique optimisé.

Principaux avantages :

- Combine les forces de différents algorithmes
- Améliore la précision de la recherche
- Fournit des résultats de recherche diversifiés

Algorithmes pris en charge
===========================

|Fess| prend en charge l'algorithme RRF (Reciprocal Rank Fusion) pour le Rank Fusion.

RRF (Reciprocal Rank Fusion)
----------------------------

RRF calcule un score en additionnant l'inverse du rang de chaque document dans chaque
résultat de recherche. Lorsqu'un document est récupéré par plusieurs moteurs de recherche,
ses scores sont cumulés.

Formule :

::

    score(d) = Σ 1 / (k + rank(d))

- ``k`` : Paramètre constant qui contrôle l'influence du rang (par défaut : 20)
- ``rank(d)`` : Rang du document d dans chaque résultat de recherche (base 0)
- ``Σ`` : Somme sur tous les moteurs de recherche dans lesquels le document d apparaît

.. note::

   Lorsque |Fess| effectue la fusion (``rank.fusion.mode=legacy``, ou une recherche que le moteur de recherche ne peut pas fusionner), l'algorithme est fixé à RRF et la pondération
   par moteur de recherche n'est pas prise en charge : la contribution de chaque moteur est
   additionnée avec le même poids, et le seul paramètre permettant d'ajuster la tendance du
   classement est ``rank.fusion.rank_constant``. Lorsque la fusion est effectuée côté moteur de
   recherche, d'autres techniques de combinaison et une pondération par moteur sont disponibles
   (voir :ref:`rank-fusion-engine`).

.. _rank-fusion-mode:

Mode de recherche (rank.fusion.mode)
====================================

``rank.fusion.mode`` dans ``fess_config.properties`` détermine la façon dont une recherche de documents
combine la recherche par mots-clés avec la recherche vectorielle. Une modification nécessite un redémarrage
de |Fess|. Avec Docker, ajoutez ``-Dfess.config.rank.fusion.mode=hybrid`` à ``FESS_JAVA_OPTS``.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Valeur
     - Comportement
   * - ``keyword``
     - Valeur par défaut. Le moteur sémantique ne participe pas : avec les moteurs fournis avec |Fess|, il s'agit donc d'une recherche par mots-clés uniquement. Un moteur ajouté par un plugin est toujours fusionné par |Fess|.
   * - ``hybrid``
     - Recommandé pour la recherche hybride. Le moteur de recherche fusionne les moteurs en une seule requête (voir :ref:`rank-fusion-engine`). Une recherche qu'il ne peut pas fusionner est fusionnée par |Fess|.
   * - ``legacy``
     - Obsolète. |Fess| exécute chaque moteur et fusionne lui-même leurs résultats.
   * - ``fusion``
     - Expérimental. Comme ``hybrid``, mais le moteur de recherche fusionne avec le bloc ``fusion`` d'OpenSearch 3.10 ou version ultérieure au lieu d'un pipeline de recherche (voir :ref:`rank-fusion-mode-fusion`).

Une valeur vide signifie ``keyword``. Une valeur inconnue est également traitée comme ``keyword``, et |Fess|
écrit un journal ERROR au démarrage.

``content_chunker.search.enabled`` et ``rank.fusion.engine.enabled`` des versions 15.10 et antérieures ont été
supprimés et sont ignorés. Lors d'une mise à niveau, voir :ref:`upgrade-1511-rank-fusion-mode`. Indiquer
``legacy`` dans ``rank.fusion.searchers`` n'a aucun rapport avec ``rank.fusion.mode=legacy`` : cela désigne un
moteur limité aux mots-clés, que ``rank.fusion.mode=keyword`` remplace.

Configuration
=============

fess_config.properties
----------------------

Configuration de base :

::

    # Taille de la fenêtre (nombre de résultats à fusionner)
    # Remarque : doit être >= paging.search.page.max.size × 2.
    # Si la valeur est inférieure à ce minimum, le minimum est utilisé automatiquement.
    rank.fusion.window_size=200

    # Constante de rang (paramètre k pour RRF)
    rank.fusion.rank_constant=20

    # Nombre de threads pour le traitement parallèle
    # (si 0 ou moins, availableProcessors × 3 ÷ 2 + 1 est utilisé)
    rank.fusion.threads=-1

    # Nom du champ de score (champ stockant le score fusionné)
    rank.fusion.score_field=rf_score

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Propriété
     - Défaut
     - Description
   * - ``rank.fusion.window_size``
     - ``200``
     - Nombre maximum de résultats récupérés depuis chaque moteur de recherche pour la fusion. Doit être >= ``paging.search.page.max.size × 2`` (``200`` par défaut) ; si une valeur inférieure est définie, elle est automatiquement relevée à ce minimum (un avertissement WARN est alors consigné au démarrage).
   * - ``rank.fusion.rank_constant``
     - ``20``
     - La constante ``k`` dans la formule RRF. Une valeur plus élevée réduit la différence de score entre les résultats mieux et moins bien classés.
   * - ``rank.fusion.threads``
     - ``-1``
     - Nombre de threads du pool de threads fixe utilisé pour exécuter plusieurs moteurs de recherche en parallèle. Si ``0`` ou moins est spécifié, ``availableProcessors × 3 ÷ 2 + 1`` est utilisé automatiquement (le calcul étant effectué en arithmétique entière, la partie décimale est tronquée ; par exemple : 4 cœurs → 7, 5 cœurs → 8).
   * - ``rank.fusion.score_field``
     - ``rf_score``
     - Nom du champ du document résultat utilisé pour stocker le score fusionné.

.. note::

   **Moment de prise en compte des réglages**

   Les quatre réglages ci-dessus nécessitent tous un redémarrage de |Fess| pour que leur
   modification prenne effet. Les valeurs lues depuis ``fess_config.properties`` sont mises en
   cache dans la JVM : modifier le fichier pendant que |Fess| est en cours d'exécution reste donc
   sans effet.

   À titre indicatif, ``rank.fusion.window_size`` n'est lu qu'une seule fois au démarrage, et
   ``rank.fusion.threads`` au moment de la création du pool de threads. Le pool de threads étant
   créé lorsqu'un moteur de recherche autre que ``default`` (le moteur de recherche sémantique,
   par exemple) est enregistré, aucun pool n'est créé lorsque la recherche sémantique est
   désactivée.

Propriétés système JVM
----------------------

Les moteurs de recherche à utiliser sont spécifiés en tant que propriété système JVM. Ajoutez la
ligne suivante dans ``fess.in.sh`` :

::

    FESS_JAVA_OPTS="$FESS_JAVA_OPTS -Drank.fusion.searchers=default,semantic_chunk"

Pour ``fess.in.bat``, écrivez plutôt :

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Drank.fusion.searchers=default,semantic_chunk

Ce paramètre se comporte comme suit :

- Il est défini en tant qu'option JVM, et non dans ``fess_config.properties``. Le nom de la clé
  doit être exactement ``rank.fusion.searchers``. Les formes préfixées couramment employées pour
  les autres réglages, ``-Dfess.config.`` ou ``-Dfess.system.`` (par exemple
  ``-Dfess.config.rank.fusion.searchers``), ne sont pas reconnues.
- À la place d'une option JVM, vous pouvez également le saisir sur une seule ligne, sous la forme
  ``rank.fusion.searchers=default,semantic_chunk``, dans le champ « Propriété système » de la
  page « Système > Général » de l'interface d'administration. Notez que la valeur de ce champ
  n'est appliquée que si aucune propriété système du même nom n'est déjà définie. Une option
  ``-D`` est donc prioritaire, et modifier une valeur déjà appliquée nécessite un redémarrage de
  |Fess|.
- ``default`` est le moteur qui effectue la recherche standard par mots-clés ; il est toujours disponible.
- Le nom d'un moteur de recherche est dérivé du nom de sa classe d'implémentation : on en retire
  le suffixe ``Searcher``, puis on convertit le reste en snake_case minuscule
  (``SemanticChunkSearcher`` → ``semantic_chunk``). Le moteur de recherche sémantique intégré au
  cœur (:doc:`search-semantic`) est enregistré sous le nom ``semantic_chunk``.
- Si ce paramètre n'est pas spécifié, tous les moteurs enregistrés sont utilisés. Si aucun des noms spécifiés ne correspond à un moteur enregistré, seul le moteur ``default`` est utilisé. Si vous utilisez le moteur de recherche sémantique intégré au cœur (:doc:`search-semantic`), vous n'avez normalement pas besoin de définir ce paramètre du tout.
- La fusion des résultats n'est effectuée que lorsque deux moteurs de recherche ou plus sont disponibles. Lorsqu'un seul moteur est disponible, aucune fusion n'est effectuée et les résultats de recherche normaux sont retournés. Avec ``rank.fusion.mode=keyword`` (valeur par défaut), seul le moteur ``default`` s'exécute.

.. warning::

   Si vous utilisiez auparavant le plugin ``fess-webapp-semantic-search`` de |Fess| 15.7 ou
   antérieur, il vous a peut-être été indiqué de définir ce paramètre sur
   ``-Drank.fusion.searchers=default,semantic``. Ce plugin enregistrait son moteur de recherche
   sous le nom ``semantic``, qui est un **moteur de recherche différent** du nom du moteur
   intégré au cœur, ``semantic_chunk``, introduit en 15.8. Si vous reportez ce réglage datant de
   la 15.7 tel quel dans la 15.11, la liste blanche n'inclut jamais ``semantic_chunk``, de sorte
   que la recherche sémantique intégrée au cœur (chunking de contenu + recherche vectorielle) **ne
   fonctionne pas du tout** — |Fess| continue de renvoyer silencieusement des résultats de
   recherche par mots-clés ordinaires (un avertissement est consigné au démarrage, mais
   l'exclusion par requête elle-même n'est consignée qu'au niveau DEBUG). Si votre configuration
   spécifie ``default,semantic``, supprimez ce réglage ou ajoutez-y ``semantic_chunk``. Voir
   « Migration depuis la version 15.7 ou antérieure » dans :doc:`search-semantic` pour plus de
   détails.

.. _rank-fusion-engine:

Rank Fusion dans le moteur de recherche
=======================================

Avec ``rank.fusion.mode=hybrid`` (recommandé), la fusion est confiée à OpenSearch plutôt qu'à |Fess|. Les
requêtes des moteurs sont combinées en une seule requête de recherche (une requête ``hybrid``),
et un pipeline de recherche OpenSearch normalise et combine les scores. La fusion ayant lieu en
une seule requête, le nombre total de résultats et le nombre de résultats des facettes portent
eux aussi sur l'ensemble de résultats fusionné.

Cette fonctionnalité nécessite le plugin neural-search d'OpenSearch. Il est inclus dans la
distribution standard d'OpenSearch et dans l'image ``ghcr.io/codelibs/fess-opensearch``, mais pas
dans la distribution minimale.

Les réglages se placent dans ``fess_config.properties`` (toute modification nécessite un
redémarrage de |Fess|) :

::

    rank.fusion.mode=hybrid
    rank.fusion.combination.technique=rrf
    rank.fusion.normalization.technique=min_max
    rank.fusion.combination.weights=
    rank.fusion.pagination_depth=1000

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Propriété
     - Défaut
     - Description
   * - ``rank.fusion.mode``
     - ``keyword``
     - ``hybrid`` (ou ``fusion``) confie la fusion au moteur de recherche (voir :ref:`rank-fusion-mode`).
   * - ``rank.fusion.combination.technique``
     - ``rrf``
     - Méthode de combinaison des scores : ``rrf``, ``arithmetic_mean``, ``geometric_mean`` ou ``harmonic_mean``. Avec ``rrf``, ``rank.fusion.rank_constant`` est utilisé comme constante ``k``, ce qui donne la même formule que lorsque |Fess| effectue la fusion.
   * - ``rank.fusion.normalization.technique``
     - ``min_max``
     - Méthode de normalisation des scores avant leur combinaison : ``min_max``, ``l2`` ou ``z_score``. Non utilisé par ``rrf``.
   * - ``rank.fusion.combination.weights``
     - (vide)
     - Poids de chaque moteur de recherche, sous forme de paires ``nom:poids`` séparées par des virgules (par exemple ``default:0.7,semantic_chunk:0.3``). Chaque poids doit être compris entre ``0.0`` et ``1.0``, la somme des poids doit valoir ``1.0``, et chaque moteur participant à la fusion doit être nommé. Si la valeur est vide, les moteurs ont tous le même poids. Une valeur qui ne respecte pas ces règles est signalée par un journal ERROR, et la recherche concernée est fusionnée par |Fess|.
   * - ``rank.fusion.pagination_depth``
     - ``1000``
     - Nombre de résultats que chaque moteur de recherche fournit à la fusion, par shard. Cette valeur borne la profondeur de pagination accessible à un client ainsi que l'ensemble des documents fusionnés : une recherche fusionnée côté moteur de recherche peut paginer au plus ce nombre de résultats. La valeur envoyée au moteur de recherche ne dépasse jamais ``indexer.max.result.window.size``. En mode ``fusion``, elle est en outre limitée à 1023.

.. note::

   La normalisation ``z_score`` ne peut être combinée qu'avec ``arithmetic_mean``. Il s'agit d'une
   restriction du plugin neural-search. Si elle est combinée avec ``geometric_mean`` ou
   ``harmonic_mean``, |Fess| refuse cette combinaison, consigne un journal ERROR qui nomme les deux
   paramètres et fusionne lui-même la recherche concernée.

Dans les cas suivants, la fusion n'est pas effectuée côté moteur de recherche, et c'est |Fess|
qui fusionne les résultats à la place.

- Une recherche comportant des paramètres de recherche avancée (``as.*``)
- Une recherche qui spécifie un critère de tri, une recherche par géolocalisation ou une recherche
  de documents similaires. Celles-ci ignorent entièrement la recherche sémantique, de sorte que
  les résultats proviennent uniquement de la recherche par mots-clés (voir :doc:`search-semantic`).
- Une valeur de ``rank.fusion.combination.weights`` qui ne respecte pas les règles ci-dessus
- La normalisation ``z_score`` combinée avec ``geometric_mean`` ou ``harmonic_mean`` (un journal
  ERROR nomme les deux paramètres)
- OpenSearch ne peut pas du tout exécuter de requêtes fusionnées : il ne connaît pas la requête
  ``hybrid`` ou le processeur du pipeline de recherche, par exemple parce que le plugin
  neural-search est absent ou trop ancien. Un journal WARN est consigné pour chacune de ces
  recherches, et la recherche suivante interroge de nouveau le moteur de recherche : la fusion par le
  moteur reprend d'elle-même, sans redémarrer |Fess|, dès que le plugin est installé ou mis à jour.

Tout autre échec d'une requête fusionnée (requête invalide, index fermé, défaillance d'un shard,
etc.) n'est signalé que pour la recherche concernée, comme sans fusion côté moteur de recherche, et
la recherche suivante est de nouveau fusionnée côté moteur de recherche.

Gardez les points suivants à l'esprit lorsque la fusion est effectuée côté moteur de recherche.

- ``rank.fusion.timeout`` s'applique au temps que mettent les moteurs de recherche autres que le
  moteur principal à construire leurs requêtes. Le moteur de recherche sémantique calcule
  l'embedding de la requête en la construisant : un fournisseur d'embedding lent ou qui ne répond
  pas ne retient donc la recherche que jusqu'à ``rank.fusion.timeout``. Un moteur qui n'a pas
  construit sa requête dans ce délai, ou qui n'a pas pu la construire, est écarté de cette
  recherche, et les résultats sont marqués comme partiels (et aussi comme délai dépassé lorsque le
  temps lui a manqué).
- ``rank.fusion.window_size`` n'est utilisé que lorsque |Fess| effectue la fusion. Lorsque la
  fusion est effectuée côté moteur de recherche, le pool de threads de ``rank.fusion.threads``
  sert à construire les requêtes des moteurs de recherche autres que le moteur principal.
- Une recherche fusionnée peut paginer au plus ``rank.fusion.pagination_depth`` résultats (au plus
  1023 en mode ``fusion``), car
  le moteur de recherche ne fusionne que les ``rank.fusion.pagination_depth`` premiers résultats de
  chaque moteur, par shard. Le nombre de pages, le lien vers la page suivante et les numéros de
  page s'arrêtent là, et une page dont la position de départ (``start``) atteint
  ou dépasse cette limite est refusée avec la même erreur qu'une page au-delà
  de ``index.max_result_window`` pour toute autre recherche (dans l'API de recherche v2, HTTP 400
  avec ``invalid_request``). Une page qui commence après le
  dernier résultat fusionné mais dans cette limite (par exemple depuis un lien périmé) est renvoyée
  vide. Les recherches qui ne sont pas fusionnées côté moteur de recherche peuvent toujours paginer
  jusqu'à ``index.max_result_window``.
- En mode ``hybrid``, le nombre total de résultats est exact tant qu'il reste inférieur à
  ``rank.fusion.pagination_depth``. À partir de cette valeur, le moteur de recherche peut compter
  moins de résultats qu'il n'y en a réellement : le nombre est donc signalé comme une borne
  inférieure (dans l'API de recherche, ``record_count_relation`` vaut
  ``GREATER_THAN_OR_EQUAL_TO``).
- Augmenter ``rank.fusion.pagination_depth`` permet de paginer plus loin, mais chaque recherche
  fusionnée collecte ce nombre de résultats par moteur et par shard : toutes les recherches sont
  donc ralenties, pas seulement les pages profondes.
  En mode ``fusion``, la limite reste à 1023 : une valeur supérieure n'a aucun effet.
- Le ``k`` de la requête knn du moteur de recherche sémantique (le nombre de voisins par shard)
  est ``content_chunker.search.knn.k``. Une recherche vectorielle renvoie des voisins même lorsque
  leur similarité est faible : sans ``content_chunker.search.min_score``, le nombre total de
  résultats inclut donc ces résultats vectoriels et, sur un petit index, il peut couvrir la plupart
  des documents visibles par l'utilisateur. Définissez ``content_chunker.search.min_score`` pour
  le restreindre (voir :doc:`search-semantic`).
- Le champ ``searcher`` est ajouté aux résultats comme d'habitude, mais pas ``rf_score``.

.. _rank-fusion-mode-fusion:

Mode fusion (Experimental)
--------------------------

.. note::

   Ce mode est expérimental. Il pourra changer de manière incompatible ou être supprimé dans une version future (voir :doc:`experimental-features`). Si vous remarquez un problème, signalez-le-nous, par exemple sur le forum.

Avec ``rank.fusion.mode=fusion``, les requêtes des moteurs sont combinées comme avec ``hybrid``, mais la
requête porte le bloc ``fusion`` de la requête ``hybrid`` au lieu d'un pipeline de recherche : le classement
diffère donc de celui de ``hybrid``. Ce mode nécessite OpenSearch 3.10 ou version ultérieure avec la fusion
hybride activée. Les réglages de combinaison, de normalisation et de pondération ci-dessus s'appliquent,
tout comme les cas dans lesquels |Fess| fusionne lui-même les résultats. Les différences avec ``hybrid``
sont les suivantes.

- La ``window_size`` du bloc est ``rank.fusion.pagination_depth``, limitée à 1023 (et sans dépasser
  ``indexer.max.result.window.size``) : une recherche peut donc paginer au plus 1023 résultats.
- La recherche compte toutes les correspondances : le nombre total de résultats n'est pas signalé comme une
  borne inférieure du seul fait qu'il atteint cette profondeur.
- Tant que les résultats de recherche sont réduits (``result.collapsed``), les recherches sont envoyées comme
  avec ``hybrid``, car un bloc ``fusion`` classe sa fenêtre avant que les résultats ne soient réduits.
- Lorsque le cluster refuse la requête (par exemple OpenSearch est antérieur à la version 3.10, tous les
  nœuds ne sont pas assez récents ou la fusion est désactivée), |Fess| écrit un journal WARN et fusionne
  lui-même cette recherche. La recherche suivante interroge de nouveau le moteur de recherche.
  Le moteur de recherche ajoute à la requête une clause pour chaque résultat classé. Lorsqu'une requête
  dépasse de ce fait sa limite de clauses, |Fess| fusionne aussi lui-même cette recherche, avec un
  journal WARN. Réduire ``rank.fusion.pagination_depth`` laisse de la place aux
  clauses de la requête.

Intégration avec la recherche hybride
=======================================

Le Rank Fusion est particulièrement efficace pour la recherche hybride, qui combine la
recherche par mots-clés et la recherche sémantique. Pour utiliser la recherche sémantique,
configurez la fonctionnalité de chunking de contenu, puis définissez
``rank.fusion.mode=hybrid``.

.. warning::

   Les réglages ``content_chunker.*``, tels que ``content_chunker.enabled``, sont des **propriétés
   système** et non des réglages de ``fess_config.properties``. Définissez-les dans
   ``conf/system.properties``, ou fournissez-les en tant qu'option JVM sous la forme
   ``-Dfess.system.content_chunker.enabled=true``. Les écrire dans ``fess_config.properties`` reste sans
   effet. ``rank.fusion.mode``, en revanche, est un réglage de ``fess_config.properties`` lu au
   démarrage : redémarrez |Fess| après l'avoir modifié.

Voir :doc:`search-semantic` pour plus de détails.

Vérification des résultats de fusion
======================================

Deux champs ajoutés aux résultats de recherche permettent de vérifier que le Rank Fusion est
réellement à l'œuvre.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Champ
     - Contenu
   * - ``searcher``
     - Tableau des noms des moteurs de recherche ayant récupéré le document (par exemple ``["default", "semantic_chunk"]``). Lorsque les deux y figurent, le document a été trouvé à la fois par la recherche par mots-clés et par la recherche sémantique.
   * - ``rf_score``
     - Score fusionné calculé par RRF. Le nom du champ peut être modifié via ``rank.fusion.score_field``.

Ces deux valeurs sont ajoutées dynamiquement au moment de la recherche et ne sont pas stockées
dans l'index. Elles ne figurent pas non plus par défaut dans la réponse de ``/api/v2/search`` :
pour les consulter, ajoutez la ligne suivante dans ``fess_config.properties``, puis redémarrez
|Fess| :

::

    query.additional.api.response.fields=rf_score,searcher

.. note::

   ``query.additional.api.response.fields`` ajoute des entrées à la liste blanche des champs
   autorisés dans la réponse de l'API de recherche v2. N'y ajoutez pas de champs de contrôle
   d'accès tels que ``role`` ou ``virtual_host`` : les informations de contrôle d'accès seraient
   alors exposées dans la réponse de l'API de recherche.

Impact sur le nombre de résultats
===================================

Lorsque |Fess| exécute le Rank Fusion, le nombre total de résultats retourné n'est pas celui du
moteur principal (le moteur ``default``, enregistré en tête de liste) tel quel : il est corrigé
comme suit :

::

    nombre total de résultats = nombre total de résultats du moteur principal + correction

La correction correspond au nombre de documents figurant parmi les ``window_size ÷ 2`` premiers
résultats fusionnés, mais absents des ``window_size`` premiers résultats du moteur principal.
Autrement dit, le nombre de résultats augmente du nombre de documents qui ne figurent pas parmi
les ``window_size`` premiers résultats du moteur principal et que la recherche sémantique a
placés en tête des résultats fusionnés. Pour une même requête, le nombre de résultats peut donc
varier selon que la recherche hybride est activée ou non.

À noter : lorsque le nombre total de résultats du moteur principal est retourné sous forme de
valeur approchée (borne inférieure), cette correction n'est pas appliquée.
Les nombres de résultats des facettes (étiquettes, etc.) sont eux aussi repris tels quels des
résultats du moteur principal.

Lorsque la fusion est effectuée côté moteur de recherche (voir :ref:`rank-fusion-engine`), le
nombre total de résultats et les nombres de résultats des facettes portent sur l'union des
résultats de la recherche par mots-clés et de la recherche sémantique. Chaque moteur apporte au
plus ``rank.fusion.pagination_depth`` résultats par shard, et le moteur sémantique est en outre
limité par ``content_chunker.search.knn.k``. Pour une même requête, le nombre total de résultats
et ceux des facettes diffèrent donc selon ``rank.fusion.mode`` ; sur un petit index, ils
tendent à être plus élevés lorsque la fusion est effectuée côté moteur de recherche, car la
recherche sémantique apporte ses résultats.

.. _rank-fusion-collapse:

Réduction des résultats et Rank Fusion
======================================

« Réduire les résultats en double » (``result.collapsed``, ``minhash`` ou ``host`` ; voir :doc:`../admin/general-guide`) s'applique uniquement à la requête du moteur principal. Le moteur sémantique ne réduit pas ses résultats. Cela a les effets suivants lorsque la recherche hybride est utilisée.

Lorsque |Fess| effectue la fusion (``rank.fusion.mode=legacy``, ou une recherche que le moteur de recherche ne peut pas fusionner) :

- Un document trouvé uniquement par la recherche sémantique est ajouté aux résultats fusionnés même si son hôte ou son groupe de documents similaires figure déjà parmi les résultats. Une même réponse peut donc contenir plusieurs résultats du même hôte.
- ``record_count``, le nombre de pages et le nombre de résultats du journal de recherche correspondent au nombre du moteur principal plus la correction décrite dans `Impact sur le nombre de résultats`_. Avec ``host``, ce n'est donc pas le nombre d'hôtes.
- Un résultat trouvé uniquement par la recherche sémantique ne porte ni ``collapsed_docs_count`` ni ``collapsed_docs_group``.

Lorsque la fusion est effectuée côté moteur de recherche (voir :ref:`rank-fusion-engine`), la réduction est appliquée dans le moteur de recherche, et les résultats ainsi que ``record_count`` suivent les groupes. Gardez les points suivants à l'esprit.

- ``collapsed_docs_count`` d'un résultat compte aussi les documents de son groupe trouvés par la recherche sémantique. La liste de ``collapse_group`` est une recherche par mots-clés (le moteur sémantique n'est pas exécuté) ; elle peut donc contenir moins de documents que le résultat n'en annonçait, et aucun pour un résultat trouvé uniquement par la recherche sémantique.
- Une page qui commence après le dernier groupe (par exemple depuis un lien périmé) est l'exception à la page vide décrite plus haut : elle n'est pas renvoyée vide. |Fess| effectue lui-même la fusion de cette recherche, de sorte que la page n'est pas réduite.

Lorsqu'une réponse réduite doit contenir un résultat par groupe, laissez la recherche sémantique désactivée pour cet usage avec ``rank.fusion.mode=keyword`` (une recherche qui spécifie un ordre de tri est déjà limitée aux mots-clés), ou choisissez la fusion côté moteur de recherche et restez dans les pages de la réponse.

``minhash`` et documents découpés en chunks
-------------------------------------------

La tâche du planificateur **Content Chunk Vector Indexer** (voir :doc:`search-semantic`) stocke le texte d'un document dans ``content`` sous forme de plusieurs chunks, et chaque chunk reçoit sa propre signature de contenu similaire dans ``content_minhash_bits``. Un document dont les chunks diffèrent possède donc plusieurs valeurs dans ce champ, et une réduction par ``minhash`` ne peut pas regrouper selon un champ à plusieurs valeurs. Lorsqu'une recherche avec ``minhash`` trouve un tel document, le moteur de recherche refuse la réduction, avec ou sans recherche hybride :

- Lorsque |Fess| effectue la fusion, ou que la recherche est limitée aux mots-clés : avec un seul shard, ou lorsque chaque shard contient un document correspondant, la recherche échoue (``400`` ``invalid_request`` dans l'API de recherche v2) ; avec plusieurs shards, les shards qui contiennent un document correspondant échouent et la réponse est renvoyée avec ``partial`` à ``true``, sans les résultats de ces shards. L'erreur n'est consignée qu'au niveau DEBUG.
- Lorsque la fusion est effectuée côté moteur de recherche (voir :ref:`rank-fusion-engine`) : la réduction couvre aussi les voisins que trouve la recherche sémantique, de sorte que la plupart des recherches trouvent un tel document et échouent avec ``400`` ``invalid_request``, y compris avec plusieurs shards.

Une recherche qui ne trouve aucun document de ce type, un document découpé en un seul chunk ou dont les chunks contiennent le même texte, et ``host`` ne sont pas concernés. Choisissez ``host`` ou ``none`` lorsque l'index contient des documents découpés en chunks.

Exemples d'utilisation
=======================

Recherche hybride de base
--------------------------

1. Calculer le score BM25 avec la recherche par mots-clés
2. Calculer la similarité vectorielle avec la recherche sémantique
3. Fusionner les deux résultats avec RRF
4. Générer le classement final

Flux de recherche :

::

    User Query
        ↓
    ┌──────────────────┬──────────────────┐
    │  Keyword Search  │ Semantic Search  │
    │    (BM25)        │  (Vector)        │
    └────────┬─────────┴────────┬─────────┘
             ↓                  ↓
         Rank List 1        Rank List 2
             └────────┬─────────┘
                      ↓
              Rank Fusion (RRF)
                      ↓
              Final Ranking

Considérations de performance
==============================

Ce qui suit sur la mémoire et le temps de traitement concerne la fusion effectuée par |Fess|
(``rank.fusion.mode=legacy``, ou une recherche que le moteur de recherche ne peut pas fusionner).
Lorsque la fusion est effectuée côté moteur de recherche, |Fess| envoie une seule requête de
recherche et ``rank.fusion.window_size`` n'est pas utilisé (voir :ref:`rank-fusion-engine`).

Utilisation de la mémoire
--------------------------

- L'utilisation de la mémoire augmente car plusieurs résultats de recherche sont conservés.
- Utilisez ``rank.fusion.window_size`` pour limiter le nombre maximum de résultats à fusionner. Le moteur principal (le moteur ``default`` en tête de liste) récupère jusqu'à ``window_size`` résultats, tandis que chacun des autres moteurs récupère ``window_size ÷ nombre de moteurs`` résultats (le ``nombre de moteurs`` correspond au total, moteur principal inclus, et la division est tronquée).
- Par exemple, avec deux moteurs (``default`` et ``semantic_chunk``) et ``window_size=200``, le moteur principal récupère 200 résultats et le moteur sémantique 100 : au maximum 300 documents sont donc conservés.

::

    # Taille de la fenêtre pour la fusion
    rank.fusion.window_size=200

.. warning::

   ``rank.fusion.window_size`` ne peut pas descendre en dessous de
   ``paging.search.page.max.size × 2``. Lorsque ``paging.search.page.max.size`` conserve sa valeur
   par défaut ``100``, la borne inférieure vaut ``200``, soit exactement la valeur par défaut de
   ``rank.fusion.window_size``. Autrement dit, **dans la configuration par défaut, window_size ne
   peut pas être réduit en dessous de sa valeur par défaut**. Si une valeur plus petite est
   définie, un avertissement WARN est consigné au démarrage et la valeur est relevée à ``200``.
   Pour la réduire réellement, il faut d'abord abaisser ``paging.search.page.max.size``, ce qui
   réduit du même coup le nombre maximum de résultats qu'un client peut demander par page dans
   l'écran de recherche comme dans l'API.

Temps de traitement
--------------------

- Le temps de réponse augmente car plusieurs recherches sont exécutées.
- Utilisez ``rank.fusion.threads`` pour définir le nombre de threads pour l'exécution parallèle.

::

    # Nombre de threads pour l'exécution parallèle
    # (si 0 ou moins, availableProcessors × 3 ÷ 2 + 1)
    rank.fusion.threads=-1

.. note::

   Lorsque |Fess| effectue la fusion, les moteurs de recherche autres que le moteur principal
   sont attendus au plus ``rank.fusion.timeout`` millisecondes (par défaut ``10000``). Un moteur
   qui n'a pas répondu dans ce délai est écarté de cette recherche, et les résultats sont marqués
   comme partiels (délai dépassé). Le moteur principal est toujours attendu. Une valeur de ``0``
   ou moins attend sans limite. Lorsque la fusion est effectuée côté moteur de recherche, ce
   réglage s'applique au temps que mettent les moteurs de recherche autres que le moteur principal
   à construire leurs requêtes (voir :ref:`rank-fusion-engine`).

Comportement en cas d'échec d'un moteur de recherche
======================================================

Lorsqu'un moteur de recherche échoue sur une exception, ses résultats sont traités comme vides :
un avertissement WARN est consigné, puis la fusion se poursuit avec les seuls résultats des autres
moteurs. La requête de recherche elle-même n'échoue pas, mais les résultats sont marqués comme
partiels (``partial`` vaut ``true`` dans la réponse de l'API de recherche).

Font toutefois exception les erreurs de syntaxe de requête (``InvalidQueryException``) et les
dépassements de la limite de pagination (``ResultOffsetExceededException``) : celles-ci sont
retournées telles quelles en tant qu'erreurs. Par ailleurs, sur les pages profondes où la fusion
n'est pas effectuée (où ``start`` est supérieur ou égal à ``rank.fusion.window_size`` augmenté de
l'``offset`` de la requête), une exception levée par le moteur principal est retournée telle
quelle en tant qu'erreur de la requête de recherche.

Le moteur de recherche sémantique retourne des résultats vides lorsqu'il ne parvient pas à joindre
le fournisseur d'embedding ou que le calcul des embeddings échoue (et, lorsque |Fess| effectue la
fusion, également lorsque la requête de recherche vectorielle échoue). Là encore, aucune erreur
n'est levée : seuls les résultats de la recherche par mots-clés sont retournés, et les résultats
sont marqués comme partiels. Tant que le fournisseur d'embedding est jugé indisponible, le moteur
de recherche sémantique consigne à chaque recherche un avertissement WARN sans
trace de pile. Les recherches auxquelles la recherche sémantique ne s'applique pas d'emblée, par
exemple lorsque la recherche sémantique est désactivée ou qu'il n'y a rien à convertir en
embedding, ne sont pas marquées comme partielles.

Dépannage
=========

Les résultats de recherche diffèrent des attentes
--------------------------------------------------

**Symptôme** : Les résultats après Rank Fusion diffèrent des attentes

**Vérifications** :

1. Vérifier le champ ``searcher`` (voir « Vérification des résultats de fusion »). Si tous les
   documents ne contiennent que ``["default"]``, le moteur de recherche sémantique ne retourne
   aucun résultat. Vérifiez aussi que ``rank.fusion.mode`` n'est pas ``keyword`` (valeur par
   défaut).
2. Vérifier que la recherche sémantique n'est pas ignorée. Outre les requêtes contenant une
   syntaxe de recherche telle que des phrases, les recherches triées,
   la recherche par géolocalisation et la recherche de documents similaires font que le moteur de
   recherche sémantique ne retourne aucun résultat : seuls les résultats de la recherche par
   mots-clés sont alors renvoyés. Voir :doc:`search-semantic` pour le détail des conditions
   d'exclusion.
3. Vérifier les résultats de chaque type de recherche individuellement
4. Ajuster la valeur de ``rank.fusion.rank_constant``
5. Seuls les ``rank.fusion.window_size ÷ 2`` premiers résultats sont classés selon le score
   fusionné. Ensuite (à partir du 101e résultat avec les valeurs par défaut) viennent les
   résultats du moteur principal, dans son propre ordre. De plus, sur les pages où ``start`` est
   supérieur ou égal à ``rank.fusion.window_size`` augmenté de l'``offset`` de la requête (à partir
   du 201e résultat avec les valeurs par défaut et sans ``offset``), la fusion n'est pas effectuée
   et seul le moteur principal est utilisé. Pour que la fusion couvre davantage de résultats,
   augmentez ``rank.fusion.window_size``. Lorsque la fusion est effectuée côté moteur de
   recherche, ces limites n'existent pas : toutes les pages sont fusionnées, jusqu'à
   ``rank.fusion.pagination_depth`` résultats (1023 en mode ``fusion`` ; voir :ref:`rank-fusion-engine`).

La recherche est lente
-----------------------

**Symptôme** : La recherche devient lente lorsque le Rank Fusion est activé

**Solutions** :

1. Ajuster ``rank.fusion.threads`` :

   ::

       rank.fusion.threads=4

2. Réduire ``rank.fusion.window_size``. Cette valeur ne pouvant pas descendre en dessous de sa
   borne inférieure (``paging.search.page.max.size × 2``), les deux réglages suivants doivent être
   définis ensemble dans la configuration par défaut :

   ::

       paging.search.page.max.size=50
       rank.fusion.window_size=100

   Notez que le nombre maximum de résultats pouvant être demandés par page diminue lui aussi. Un
   redémarrage est nécessaire après ces modifications.

3. Lorsque la fusion est effectuée côté moteur de recherche, réduire
   ``rank.fusion.pagination_depth``. La profondeur de pagination des résultats fusionnés diminue
   elle aussi. Un redémarrage est nécessaire après cette modification.
   En mode ``fusion``, seule une valeur inférieure à 1023 a un effet.

Mémoire insuffisante
---------------------

**Symptôme** : Une erreur OutOfMemoryError se produit

**Solutions** :

1. Lorsque |Fess| effectue la fusion, réduire ``rank.fusion.window_size`` en suivant la même procédure que dans « La recherche est
   lente »
2. Augmenter la taille du tas JVM

Référence
=========

- :doc:`search-semantic` - Configuration de la recherche sémantique (chunking de contenu)
- :doc:`scripting-overview` - Aperçu du scripting
- :doc:`search-advanced` - Configuration avancée de la recherche
- :doc:`llm-overview` - Guide d'intégration LLM (Recherche sémantique)
