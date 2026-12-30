===============
Connecteur JSON
===============

Aperçu
======

Le connecteur JSON fournit la fonctionnalité permettant de lire des données à partir de
fichiers JSON présents sur le système de fichiers local, ou de JSON récupéré via HTTP, et de
les enregistrer dans l'index |Fess|.

Cette fonctionnalité nécessite le plugin ``fess-ds-json``.

Il prend en charge les trois formats suivants ; par défaut, le format est déterminé
automatiquement à partir du contenu du fichier.

- Format JSON Lines (un objet JSON par ligne)
- Tableau d'objets JSON (mis en forme ou tenu sur une seule ligne, les deux étant possibles)
- Objet JSON unique

Comme les enregistrements sont lus un par un, même un tableau volumineux n'entraîne pas le
maintien de l'intégralité du fichier en mémoire.

.. note::

   La récupération via HTTP (paramètre ``urls``) et la définition des autorisations à partir
   des enregistrements sont disponibles avec ``fess-ds-json`` 15.11 et versions ultérieures.

Prérequis
=========

1. L'installation du plugin est requise
2. L'accès au fichier JSON ou à l'API est nécessaire
3. La structure du JSON doit être connue

Installation du plugin
----------------------

Méthode 1 : Installation depuis l'interface d'administration

1. Ouvrir « Système » → « Plugin »
2. Téléverser le fichier JAR
3. Redémarrer |Fess|

Méthode 2 : Placement direct du fichier JAR

::

    # Télécharger depuis le dépôt CodeLibs
    wget https://maven.codelibs.org/org/codelibs/fess/fess-ds-json/X.X.X/fess-ds-json-X.X.X.jar

    # Placement
    cp fess-ds-json-X.X.X.jar $FESS_HOME/app/WEB-INF/plugin/
    # ou
    cp fess-ds-json-X.X.X.jar /usr/share/fess/app/WEB-INF/plugin/

.. note::

   À partir de la version 15.8.0, les fichiers JAR sont distribués via le
   `dépôt CodeLibs <https://maven.codelibs.org/release/org/codelibs/fess/fess-ds-json/>`_.
   Pour les versions 15.7.0 et antérieures, ils se trouvent sur
   `Maven Central <https://repo1.maven.org/maven2/org/codelibs/fess/fess-ds-json/>`_.

Configuration
=============

Configurez depuis l'interface d'administration via « Robot d'exploration » → « Magasin de données » → « Créer nouveau ».

Configuration de base
---------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Élément
     - Exemple
   * - Nom
     - Products JSON
   * - Nom du gestionnaire
     - JsonDataStore
   * - Activé
     - Oui

Configuration des paramètres
----------------------------

Fichier local :

::

    files=/var/data/products.jsonl
    file_encoding=UTF-8

Fichiers multiples :

::

    files=/var/data/data1.json,/var/data/data2.json
    file_encoding=UTF-8

Spécification d'un répertoire :

::

    directories=/var/data/json_dir/
    file_encoding=UTF-8

Liste des paramètres
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 22 12 66

   * - Paramètre
     - Valeur par défaut
     - Description
   * - ``files``
     -
     - Chemins des fichiers JSON à traiter (plusieurs fichiers séparés par des virgules). Ils sont traités dans l'ordre indiqué.
   * - ``directories``
     -
     - Chemins des répertoires contenant des fichiers JSON (plusieurs répertoires séparés par des virgules).
   * - ``recursive``
     - ``false``
     - Indique si ``directories`` doit être parcouru y compris ses sous-répertoires.
   * - ``max_depth``
     - ``10``
     - Lorsque ``recursive=true``, nombre de niveaux de sous-répertoires à descendre pour chaque répertoire. La valeur ``0`` produit le même comportement que ``recursive=false``.
   * - ``include_pattern``
     -
     - Expression régulière à laquelle le chemin absolu du fichier doit correspondre entièrement.
   * - ``exclude_pattern``
     -
     - Expression régulière à laquelle le chemin absolu du fichier ne doit pas correspondre.
   * - ``file_suffixes``
     - ``.json,.jsonl``
     - Suffixes des fichiers ciblés (plusieurs suffixes séparés par des virgules). La casse n'est pas prise en compte.
   * - ``file_encoding``
     - ``UTF-8``
     - Encodage des caractères du fichier.
   * - ``format``
     - ``auto``
     - Format du document. L'une des valeurs suivantes : ``auto``, ``jsonl``, ``json``.
   * - ``root_path``
     -
     - JSON Pointer indiquant l'emplacement à partir duquel lire les enregistrements (exemple : ``/data/items``).

.. note::

   Les noms de paramètres sont indiqués ici en snake_case, mais leur équivalent en camelCase
   (par exemple ``fileEncoding`` pour ``file_encoding``) peut être utilisé de la même manière.

.. note::

   Spécifiez au moins l'un des paramètres ``files``, ``directories`` ou ``urls``.
   S'ils sont tous vides, une erreur se produit.
   Ils ne sont pas exclusifs les uns des autres : si plusieurs sont spécifiés, ils sont tous
   traités.
   Si un même fichier est atteint à la fois par ``files`` et ``directories``, il n'est lu
   qu'une seule fois.

Ordre d'exploration des fichiers
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Les fichiers spécifiés via ``files`` sont traités dans l'ordre indiqué.
- Les fichiers trouvés sous ``directories`` sont traités par ordre croissant de date de
  dernière modification.
- Les fichiers spécifiés via ``files`` sont traités avant ceux trouvés sous ``directories``.

Le filtrage par ``file_suffixes`` s'applique également aux fichiers spécifiés directement via
``files``. Les fichiers dont le suffixe ne correspond pas sont ignorés, et la raison en est
indiquée dans le journal.

L'exploration échoue lorsque ``files`` ou ``directories`` ne peuvent pas être lus entièrement : un chemin
inexistant, un répertoire spécifié dans ``files``, un fichier spécifié dans ``directories``, un
répertoire impossible à lister, un fichier illisible, ou un fichier ou un enregistrement impossible à
analyser. Chaque cas est enregistré parmi les URL en échec et tout le reste est tout de même lu. Les
documents des explorations précédentes sont conservés. Un répertoire vide n'est pas un échec.

``format``
----------

``auto`` lit le début du document et détermine le format à partir de sa syntaxe. Pour chacun
des trois formats, cette méthode permet de le déterminer correctement dès lors que le
fichier est correctement écrit.

Il convient de spécifier explicitement ``format=jsonl`` lorsqu'il s'agit d'un fichier au format
JSON Lines dont les lignes situées près du début risquent d'être corrompues (ligne de bannière,
journal de progression, enregistrement interrompu en cours de transfert, etc.). En effet, la
détection automatique doit pouvoir ignorer de telles lignes pour effectuer son jugement.

Ce paramètre détermine également l'étendue de l'impact d'un enregistrement invalide.

- **Format JSON Lines** : chaque ligne est analysée indépendamment, de sorte que le coût d'une
  ligne invalide se limite à cette seule ligne. L'échec est enregistré dans les URL en échec
  sous la clé ``<chemin absolu du fichier>@<numéro de ligne>``, et le traitement se poursuit
  normalement à partir de la ligne suivante.
- **Autres formats** : comme la lecture se fait sous forme de flux de jetons, un seul échec
  peut entraîner celui des enregistrements suivants. Un document interrompu au milieu d'un
  objet ne peut pas être récupéré, et si un nombre défini d'échecs consécutifs se produit, le
  traitement du fichier est interrompu avec un avertissement.

``root_path``
-------------

Spécifier un JSON Pointer désignant un tableau imbriqué permet d'enregistrer chacun de ses
éléments comme un enregistrement.

::

    root_path=/data/items

.. code-block:: json

    { "meta": { "count": 2 }, "data": { "items": [ { "id": "1" }, { "id": "2" } ] } }

- Si le pointeur désigne un tableau, chacun de ses éléments constitue un enregistrement.
- Si le pointeur désigne un objet, cet objet constitue un unique enregistrement.
- Si aucune correspondance n'est trouvée, il n'y a pas d'erreur ; le nombre d'enregistrements
  est simplement de 0.
- Les séquences d'échappement du JSON Pointer sont prises en charge (``~1`` pour ``/``, ``~0``
  pour ``~``).

``root_path`` est prioritaire sur ``format``. En effet, un document atteint via un JSON Pointer
n'est pas lu ligne par ligne ; si ``root_path`` est spécifié en même temps que
``format=jsonl``, un avertissement à ce sujet est consigné dans le journal.

.. warning::

   ``root_path`` doit commencer par ``/``. Si le ``/`` initial est omis, comme dans
   ``data/items``, la valeur ne peut pas être interprétée comme un JSON Pointer et l'ensemble
   de la configuration de magasin de données échoue.
   Dans ce cas, l'URL en échec est enregistrée non pas sous le nom du paramètre mais sous celui
   de la configuration de magasin de données ; déterminez quel paramètre en est la cause à partir du
   message ``JSON Pointer expression must start with '/'`` figurant dans le journal.

.. note::

   Si vous lisez, sans spécifier ``root_path``, un document mis en forme sur plusieurs lignes
   dont les enregistrements font partie d'une structure englobante (dite « wrapper »,
   contenant par exemple des métadonnées ainsi qu'un tableau), l'analyse ligne par ligne est
   tentée, ce qui empêche d'obtenir les enregistrements attendus et provoque l'enregistrement
   d'échecs.
   Pour ce type de document, spécifiez ``root_path``.

Récupération depuis des URL (``urls``)
--------------------------------------

Si vous spécifiez une URL qui renvoie du JSON, comme une API REST, la réponse est lue et
enregistrée.

::

    urls=https://api.example.com/v1/articles
    auth_type=bearer
    bearer.token=xxxxxxxx
    paging.type=cursor
    paging.next_pointer=/meta/next_cursor
    root_path=/data

Chaque URL est récupérée avec ``GET``. Séparez plusieurs URL par des virgules (une virgule
située dans la requête n'agit pas comme séparateur). ``format``, ``root_path`` et
``file_encoding`` s'appliquent également à la réponse.

.. list-table::
   :header-rows: 1
   :widths: 30 12 58

   * - Paramètre
     - Valeur par défaut
     - Description
   * - ``urls``
     -
     - URL en ``http`` / ``https`` (plusieurs URL séparées par des virgules). Aucun nom d'utilisateur ne peut être spécifié dans l'URL.
   * - ``auth_type``
     - ``none``
     - L'une des valeurs suivantes : ``none``, ``bearer``, ``basic`` ou ``api_key``.
   * - ``bearer.token``
     -
     - Le jeton pour ``bearer``.
   * - ``basic.username``, ``basic.password``
     -
     - Le nom d'utilisateur et le mot de passe pour ``basic``.
   * - ``api_key.header``, ``api_key.token``
     -
     - Le nom de l'en-tête de requête et la clé envoyée dans celui-ci pour ``api_key``.
   * - ``header.<nom>``
     -
     - En-tête de requête à ajouter.
   * - ``paging.type``
     - ``none``
     - L'une des valeurs suivantes : ``none``, ``page``, ``offset``, ``cursor``, ``link``.
   * - ``paging.page_param``, ``paging.start``
     - ``page``, ``1``
     - Nom du paramètre de requête et numéro de la première page pour la méthode ``page``.
   * - ``paging.offset_param``, ``paging.limit_param``, ``paging.limit``
     - ``offset``, ``limit``, ``100``
     - Noms des paramètres de requête et nombre d'éléments par page pour la méthode ``offset``.
   * - ``paging.cursor_param``
     - ``cursor``
     - Nom du paramètre de requête servant à transmettre le curseur avec la méthode ``cursor``.
   * - ``paging.next_pointer``
     -
     - JSON Pointer désignant le curseur suivant (obligatoire avec la méthode ``cursor``) ou l'URL suivante (méthode ``link``). S'il est omis avec la méthode ``link``, l'en-tête ``Link`` avec ``rel="next"`` est utilisé.
   * - ``paging.max_pages``
     - ``10000``
     - L'exploration échoue si le nombre de pages dépasse cette valeur.
   * - ``max_retry_count``
     - ``3``
     - Nombre de nouvelles tentatives en cas de réponse ``429`` ou ``5xx``. Le connecteur attend conformément à ``Retry-After`` (60 secondes au maximum).
   * - ``connection_timeout``, ``read_timeout``
     - ``10000``, ``30000``
     - Délais d'attente (en millisecondes).

- ``page`` et ``offset`` se terminent sur une réponse sans enregistrement.
- ``cursor`` et ``link`` se terminent lorsqu'il n'y a plus de valeur suivante.
- Une URL de page suivante dont le schéma, l'hôte ou le port diffère n'est pas demandée.
  Les redirections ne sont pas suivies non plus.
- Les mêmes informations d'authentification et les mêmes ``header.*`` sont envoyés à toutes les URL de ``urls``.
  Ne spécifiez que des serveurs auxquels ils peuvent être envoyés.
- Spécifiez les identifiants dans ``bearer.token``, ``basic.password`` ou
  ``api_key.token``. |Fess| chiffre les paramètres portant ces noms. ``urls``,
  ``header.*``, ``auth_type``, ``basic.*``, ``bearer.*`` et ``api_key.*`` ne peuvent pas être
  référencés depuis les scripts.
- La récupération incrémentielle, OAuth et ``POST`` ne sont pas pris en charge. Il n'existe
  pas non plus de configuration de proxy.

En cas d'échec de la récupération
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Dans les cas suivants, l'exploration de la configuration de magasin de données concernée
échoue.

- Le statut de la réponse n'est pas ``2xx``
- La réponse est vide ou ne peut pas être analysée
- ``root_path`` ne correspond à rien
- ``paging.max_pages`` a été dépassé

La raison est enregistrée dans l'URL en échec, la requête étant retirée de l'URL. La lecture
des autres URL se poursuit. Avec |Fess| 15.11 et versions ultérieures, les documents
enregistrés lors des explorations précédentes sont conservés. Avec les versions antérieures,
les documents qui n'ont pas été lus cette fois-ci sont supprimés.

.. note::

   Avec la méthode ``page`` ou ``offset``, l'exploration échoue pour cette raison avec les
   API qui renvoient ``404`` après la dernière page, ou avec celles qui cessent de renvoyer
   la clé de ``root_path`` elle-même.

Utiliser les autorisations des enregistrements
----------------------------------------------

Si les enregistrements contiennent des noms d'utilisateurs ou de groupes, vous pouvez les
utiliser comme autorisations des documents. Cela fonctionne aussi bien avec les fichiers
qu'avec les URL.

::

    role.user_pointer=/acl/users
    role.group_pointer=/acl/groups
    default_permissions={role}admin

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Paramètre
     - Description
   * - ``role.user_pointer``, ``role.group_pointer``
     - JSON Pointer désignant, dans chaque enregistrement (sous ``root_path``), un nom ou un tableau de noms.
   * - ``default_permissions``
     - Autorisations telles que ``{role}admin`` (séparées par des virgules). Elles sont ajoutées à ``json.roles``. Utilisé uniquement lorsque l'un des paramètres ci-dessus est spécifié.

Le plugin n'attribue pas lui-même les autorisations. Il les propose au script sous le nom
``json.roles``, et elles sont appliquées lorsque le script contient la ligne suivante.

::

    role=json.roles

``json.roles`` contient les éléments suivants :

- les noms d'utilisateurs et de groupes de l'enregistrement désignés par les Pointer
- ``default_permissions``
- le champ **Autorisations** de la configuration de magasin de données

.. warning::

   Supprimez ``{role}guest`` du champ **Autorisations**. Une nouvelle configuration de
   magasin de données le contient par défaut, et il est ajouté à ``json.roles`` comme les
   autres valeurs du champ : tant que vous ne le supprimez pas, tous les documents peuvent
   être recherchés sans se connecter.

Si aucune valeur du script ne fait référence à ``json.roles``, un document n'a que le champ
**Autorisations**, et les Pointer et ``default_permissions`` sont sans effet.

Les noms doivent correspondre à ceux par lesquels |Fess| identifie les utilisateurs et les
groupes. Les objets et les noms contenant une barre oblique inverse sont ignorés avec un
avertissement. Un enregistrement sans nom ne reçoit que ``default_permissions`` et le champ
**Autorisations** et, si les deux sont vides, le document n'apparaît pas dans les résultats
de recherche. Si vous spécifiez ``{role}guest`` dans ``default_permissions``, tous les
documents peuvent être recherchés sans se connecter.

.. warning::

   Même si les autorisations changent, la version précédente d'un document n'est pas
   forcément supprimée immédiatement. Comme les autorisations font partie de l'ID du
   document, un enregistrement modifié est enregistré comme un nouveau document, et
   l'ancien document reste consultable par la recherche avec les anciennes autorisations
   jusqu'à son expiration (la période de nettoyage, 3 jours par défaut). Il en va de même
   pour les documents enregistrés avant la première utilisation de ``json.roles`` (ils
   possèdent généralement ``{role}guest``).

   Si le script utilise ``json.roles`` et que la configuration de magasin de données ne lit
   que des ``urls``, ``keep_expires_docs=false`` est défini, sauf si la configuration le
   spécifie. Une exploration qui se termine normalement supprime alors les documents
   qu'elle n'a pas enregistrés de nouveau, y compris ceux des enregistrements qui ont
   échoué dans le script.

   Avec ``files`` ou ``directories``, il n'est pas défini. Si vous spécifiez vous-même
   ``keep_expires_docs=false``, il a le même effet.

Configuration du script
-----------------------

Les valeurs de chaque champ sont construites en référençant les valeurs des champs de l'objet
JSON. Les champs de premier niveau de l'objet JSON sont accessibles directement dans le script
en tant que **variables sans préfixe** (sans préfixe ``data.`` ni autre).

Objet JSON simple :

::

    url="https://shop.example.com/product/" + id
    title=name
    content=description
    digest=description
    host="shop.example.com"
    site="shop.example.com"

Les objets imbriqués sont accessibles comme des maps, et les tableaux imbriqués comme des
listes :

::

    url="https://example.com/product/" + id
    title=product.name
    content=product.description
    price=product.pricing.amount
    first_tag=tags[0]

Champs disponibles
~~~~~~~~~~~~~~~~~~

- ``<nom_du_champ>`` — Référence directe par le nom d'un champ de premier niveau de l'objet
  JSON
- ``<parent>.<enfant>`` — Champ d'un objet imbriqué
- ``<tableau>[<index>]`` — Élément d'un tableau
- ``<tableau>.<méthode>`` — Méthodes du ``java.util.List`` transmis, par exemple ``size()``.
  Les méthodes de tableau JavaScript telles que ``join()`` et ``map()`` n'y sont **pas**
  disponibles (voir « Jointure de tableaux »)

.. note::

   Si la valeur d'un champ vaut ``null``, ce champ n'est pas enregistré dans le document.

.. note::

   Dans |Fess| 15.9, le moteur de script intégré est devenu JavaScript.
   Groovy est fourni sous forme de plugin ``fess-script-groovy``.
   Le moteur à utiliser est indiqué via le paramètre de la configuration de magasin de données
   ``script_type`` (par exemple ``script_type=javascript``). Si ce paramètre est omis,
   ``groovy`` est utilisé.
   Les références simples et les concaténations de chaînes telles que dans les exemples
   ci-dessus fonctionnent de la même manière avec les deux moteurs, mais les autres notations
   diffèrent selon le moteur.

Remarques
=========

Un paramètre dont le nom correspond à ``app.encrypt.property.pattern`` (par défaut, les
paramètres se terminant par ``password``, ``passphrase``, ``key``, ``token`` ou ``secret``, sans tenir compte de la casse) est référencé
depuis le script comme valant ``null``. Cela permet d'éviter que des identifiants inscrits dans
les paramètres de la configuration de magasin de données ne soient copiés dans un champ de l'index.

Si un champ de même nom existe côté enregistrement, la valeur de l'enregistrement est
prioritaire, comme pour les autres paramètres.

.. note::

   La correspondance porte sur une égalité exacte, sensible à la casse, avec le nom du
   paramètre. ``access_token`` est concerné, mais pas son équivalent en camelCase
   ``accessToken``. Si vous inscrivez des identifiants dans un paramètre, utilisez le
   snake_case.

Paramètres incorrects et erreurs
================================

Si une valeur non valide est spécifiée pour ``format``, ``include_pattern`` ou
``exclude_pattern``, ou si la configuration de ``urls``, de l'authentification, ``paging.*``, ``role.*``
ou ``default_permissions`` est erronée, l'exploration échoue avant même la lecture des
données, et une URL en échec (exemple : ``JsonDataStore:format``) est enregistrée. Les erreurs
concernant ``urls``, l'authentification et ``paging.*`` sont enregistrées sous ``JsonDataStore:urls``,
et celles concernant ``role.*`` et ``default_permissions`` sous ``JsonDataStore:role``.

Si une valeur non numérique est spécifiée pour ``max_depth``, cela est consigné dans le journal et
la valeur par défaut est utilisée.

.. note::

   L'exploration d'un magasin de données se termine normalement en tant que tâche, même si aucun élément
   n'a pu être récupéré. Si le nombre d'éléments récupérés diffère de ce qui était attendu,
   vérifiez le nombre de documents dans l'index, les URL en échec, ainsi que le fichier
   ``fess-crawler.log``.

Exemples d'utilisation
======================

Catalogue de produits
---------------------

Paramètres :

::

    files=/var/data/products.jsonl
    file_encoding=UTF-8

Script :

::

    url="https://shop.example.com/product/" + product_id
    title=name
    content=description
    digest=category
    host="shop.example.com"
    site="shop.example.com"

Fichier contenant une réponse d'API enregistrée
-----------------------------------------------

Paramètres :

::

    files=/var/data/response.json
    root_path=/data/items

Script :

::

    url="https://example.com/item/" + id
    title=title
    content=body
    host="example.com"
    site="example.com"

Traitement récursif d'un répertoire
-----------------------------------

Paramètres :

::

    directories=/var/data/exports
    recursive=true
    max_depth=3
    include_pattern=.*\.jsonl
    file_encoding=UTF-8

Utilisation avancée des scripts
================================

Traitement conditionnel
------------------------

Chaque champ est évalué comme une expression indépendante. Pour les valeurs conditionnelles,
utilisez l'opérateur ternaire :

::

    url=status == "published" ? "https://example.com/product/" + id : null
    title=status == "published" ? name : null
    content=status == "published" ? description : null
    price=status == "published" ? price : null

Jointure de tableaux
---------------------

::

    url="https://example.com/article/" + id
    title=title
    content=content
    tags=tags != null ? java.lang.String.join(", ", tags) : ""
    categories=categories != null ? Java.from(categories).map(c => c.name).join(", ") : ""

.. note::

   Un tableau JSON est transmis au script sous la forme d'un ``java.util.List`` et un objet
   JSON imbriqué sous la forme d'un ``java.util.Map``, et non sous la forme d'un tableau ou
   d'un objet JavaScript. Les méthodes de tableau JavaScript n'existent donc pas sur eux :
   ``tags.join(", ")`` échoue avec ``TypeError: tags.join is not a function`` et le champ est
   abandonné. Utilisez ``java.lang.String.join()`` pour joindre une liste de chaînes, ou
   convertissez la liste en tableau JavaScript avec ``Java.from()`` lorsque vous avez besoin de
   ``map()`` et des autres méthodes de tableau. L'accès par indice (``categories[0]``) et
   l'accès aux propriétés d'un objet imbriqué (``.name``) sont fournis par
   l'interopérabilité Java et fonctionnent tels quels.

Configuration des valeurs par défaut
--------------------------------------

::

    url="https://example.com/item/" + id
    title=title || "Sans titre"
    content=description || summary || "Sans description"
    price=price || 0

Formatage des dates
--------------------

::

    url="https://example.com/post/" + id
    title=title
    content=body
    created=created_at
    last_modified=updated_at

Traitement des nombres
-----------------------

::

    url="https://example.com/product/" + id
    title=name
    content=description
    price=parseFloat(price)
    stock=parseInt(stock_quantity, 10)

``parseFloat`` et ``parseInt`` renvoient tous deux un nombre à virgule flottante, à partir duquel
OpenSearch crée un champ ``float``. Définissez ``price`` (``double``) et ``stock`` (``long``) dans
le mapping de l'index avant la première exploration, comme décrit dans
:ref:`search-custom-field-facet-sort-range`.

Dépannage
=========

Fichier introuvable
-------------------

**Symptôme** : le journal affiche ``... does not exist.``, ``... is not a file.`` ou
``... is skipped because its suffix is not one of ...``

**Points à vérifier** :

1. Vérifier que le chemin du fichier est correct
2. Vérifier que le fichier existe
3. Vérifier que le suffixe du fichier correspond à ``file_suffixes`` (par défaut ``.json`` ou
   ``.jsonl``)
4. Vérifier que l'utilisateur exécutant |Fess| dispose des droits de lecture

Erreur d'analyse JSON
---------------------

**Symptôme** : le journal affiche ``Failed to parse ...`` ou ``Failed to read ...``, ou une URL en
échec est enregistrée

**Points à vérifier** :

1. Vérifier que le fichier est un JSON valide

   ::

       # Pour un fichier au format JSON Lines, vérifier que chaque ligne est un objet JSON valide
       cat data.jsonl | jq -c .

       # Pour un tableau ou un objet unique
       jq . data.json

2. Vérifier que l'encodage des caractères est correct
3. Vérifier que le fichier n'est pas interrompu en cours de route
4. Vérifier qu'il ne contient pas de commentaires (les commentaires ne sont pas autorisés par
   le standard JSON)

Impossible de récupérer les données
-----------------------------------

**Symptôme** : l'exploration réussit mais aucun élément n'est récupéré

**Points à vérifier** :

1. Si ``root_path`` est spécifié, vérifier que ce JSON Pointer correspond à la structure du
   document (si ce n'est pas le cas, il n'y a pas d'erreur, mais aucun élément n'est récupéré)
2. Vérifier que ``include_pattern``, ``exclude_pattern`` et ``file_suffixes`` n'excluent pas la
   totalité des fichiers ciblés. Dans ce cas, le journal affiche ``No sources to process``
3. Vérifier que la configuration du script est correcte (les références de champs doivent être
   sans préfixe ``data.``)
4. Vérifier que les noms de champs sont corrects (y compris la casse)
5. Vérifier que ``url`` est bien construit. Si ``url`` est vide, chaque enregistrement concerné
   est comptabilisé comme un échec

Caractères illisibles
---------------------

**Symptôme** : les caractères du document enregistré sont corrompus

Si vous spécifiez pour ``file_encoding`` un encodage qui existe réellement mais qui est
incorrect, il n'y a pas d'erreur : le document est enregistré tel quel, avec des caractères
corrompus. Vérifiez l'encodage réel du fichier. Si vous spécifiez un nom d'encodage qui
n'existe pas, une URL en échec est enregistrée pour chaque fichier concerné.

Fichiers JSON volumineux
------------------------

**Symptôme** : mémoire insuffisante ou dépassement du délai d'attente

Comme les enregistrements sont lus un par un, la taille totale du fichier n'a pas d'impact
direct sur la consommation de mémoire. Cependant, un problème peut survenir si un enregistrement
est extrêmement volumineux, ou si la charge liée à l'indexation est élevée.

**Solution** :

1. Diviser le fichier JSON en plusieurs fichiers
2. Augmenter la taille du tas de |Fess|

Informations de référence
=========================

- :doc:`ds-overview` - Aperçu des connecteurs de magasin de données
- :doc:`ds-csv` - Connecteur CSV
- :doc:`ds-database` - Connecteur de base de données
- :doc:`../../admin/dataconfig-guide` - Guide de configuration de magasin de données
- `JSON (JavaScript Object Notation) <https://www.json.org/>`_
- `JSON Lines <https://jsonlines.org/>`_
- `JSON Pointer (RFC 6901) <https://datatracker.ietf.org/doc/html/rfc6901>`_
- `jq - JSON processor <https://stedolan.github.io/jq/>`_
