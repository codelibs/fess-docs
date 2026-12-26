=======================================
Exploration Web (recherche de site Web)
=======================================

Présentation
============

L'exploration Web permet de parcourir les sites Web publics ou les sites Web de l'intranet à l'aide du robot d'exploration Web, puis d'enregistrer les pages collectées dans l'index de |Fess| afin de les rendre disponibles pour une recherche en texte intégral (recherche de site Web). L'exploration de sites protégés par une authentification BASIC, DIGEST, NTLM ou par formulaire est également prise en charge.

La page de configuration d'exploration Web permet de définir les paramètres de l'exploration Web.

Gestion
=======

Affichage
---------

Pour ouvrir la page de liste de configuration d'exploration Web illustrée ci-dessous, cliquez sur [Robot d'exploration > Web] dans le menu de gauche.

|image0|

Cliquez sur le nom de la configuration pour la modifier.

Création de configuration
-------------------------

Cliquez sur le bouton Créer nouveau pour ouvrir la page de configuration d'exploration Web.
La page est divisée en quatre onglets : « Général », « Inclusions et exclusions », « Paramètres d’exploration » et « Accès et état ». Cliquez sur le nom d'un onglet pour changer d'onglet. Si une saisie comporte une erreur, l'onglet qui la contient s'ouvre automatiquement. Les champs de chaque onglet sont décrits ci-dessous.

Onglet Général
--------------

|image1|

Nom
::::

Nom de la configuration.

URL
::::

URL de départ de l'exploration. Spécifiez une URL par ligne.

Seules les URL dont le protocole figure dans ``crawler.web.protocols`` (par défaut ``http,https``) sont explorées. Il en va de même pour les liens découverts pendant une exploration (voir :doc:`../config/crawler-advanced`). Pour indexer des fichiers vers lesquels un site Web pointe avec un autre protocole, comme ``file:`` ou ``smb:``, créez pour eux une configuration d'exploration de fichiers.

Onglet Inclusions et exclusions
-------------------------------

|image2|

URL incluses
::::::::::::

Les URL correspondant à l'expression régulière (format Java) spécifiée dans cet élément seront ciblées par le robot d'exploration |Fess|.

URL exclues
:::::::::::

Les URL correspondant à l'expression régulière (format Java) spécifiée dans cet élément ne seront pas ciblées par le robot d'exploration |Fess|.

.. note::
   Dans le formulaire de création de l'interface d'administration, ce champ est prérempli avec ``(?i).*(css|js|jpeg|jpg|gif|png|bmp|wmv|xml|ico|exe)``.
   Le motif est comparé à l'URL entière et s'applique aussi aux URL de départ d'une exploration.
   La valeur par défaut correspond à toute URL qui se termine par un terme tel que ``css``, ``js`` ou ``xml`` (sans distinction de casse) ; une URL de départ comme ``sitemap.xml`` n'est donc pas récupérée et rien n'est exploré à partir d'elle.
   Pour explorer une telle URL, retirez le terme correspondant de la valeur par défaut.
   Lorsqu'une URL de départ correspond à un motif de ce champ, le nom de la configuration d'exploration, l'URL de départ et le motif correspondant sont journalisés en WARN dans ``fess-crawler.log``.

URL de documents incluses
:::::::::::::::::::::::::

Les URL correspondant à l'expression régulière (format Java) spécifiée dans cet élément seront ciblées pour la recherche.

URL de documents exclues
::::::::::::::::::::::::

Les URL correspondant à l'expression régulière (format Java) spécifiée dans cet élément ne seront pas ciblées pour la recherche.

.. note::
   Cette spécification ne s'applique qu'aux documents indexés lors des explorations suivantes (les documents correspondants ne sont pas indexés). Les documents déjà indexés ne sont pas supprimés lorsque vous ajoutez cette spécification et restent dans les résultats de recherche. Lorsque « Vérifier la dernière modification » est activé dans les paramètres généraux (valeur par défaut), la date d'expiration d'un document non modifié est prolongée à chaque exploration (voir « Vérifier la dernière modification » dans :doc:`general-guide`) ; un tel document ne disparaît donc pas forcément à l'échéance définie par « Supprimer les anciens documents ». Pour retirer à coup sûr un document des résultats de recherche, supprimez-le dans la liste de recherche (interface d'administration). Un document supprimé n'est plus indexé lors des explorations suivantes tant qu'il correspond à cette spécification.

Onglet Paramètres d’exploration
-------------------------------

|image3|

Paramètres de configuration
:::::::::::::::::::::::::::

Vous pouvez spécifier les informations de configuration de l'exploration.

Profondeur
::::::::::

Vous pouvez spécifier la profondeur lors du suivi des liens contenus dans les documents explorés.

Nombre d'accès maximum
::::::::::::::::::::::

Nombre d'URL à indexer.

Agent utilisateur
:::::::::::::::::

Nom du robot d'exploration |Fess|.

Nombre de threads
:::::::::::::::::

Nombre de threads pour explorer dans cette configuration.

Intervalle
::::::::::

Intervalle de temps pour chaque thread lors de l'exploration d'URL, en millisecondes.

Boost
:::::

Poids des documents indexés dans cette configuration.

Onglet Accès et état
--------------------

|image4|

Autorisations
:::::::::::::

Spécifie la permission pour cette configuration.
Pour la méthode de spécification de permission, par exemple, pour afficher les résultats de recherche aux utilisateurs appartenant au groupe developer, spécifiez {group}developer.
La spécification par utilisateur est {user}nom_utilisateur, par rôle {role}nom_rôle, par groupe {group}nom_groupe.
Faites précéder une entrée de ``(deny)``, par exemple ``(deny){role}nom_rôle``, pour refuser l'accès. Depuis la version 15.10, les entrées suivantes sont rejetées avec une erreur lors de l'enregistrement : une espace (y compris une espace pleine chasse ou une espace insécable) juste après ``(allow)`` / ``(deny)``, ou en début de ligne avant ``{user}``, ``{group}`` ou ``{role}`` ; ``(deny)``, ``{role}`` et similaires saisis en caractères pleine chasse ; et un caractère invisible (par exemple une espace de largeur nulle ou une marque d'ordre des octets) au début d'une entrée ou juste après ``(allow)`` / ``(deny)``. Si une valeur enregistrée par une version antérieure a l'une de ces formes, saisissez-la de nouveau. Voir :doc:`../config/security-role` pour plus de détails.

Hôtes virtuels
::::::::::::::

Spécifie les noms d'hôte des hôtes virtuels, un par ligne.
Pour plus de détails, consultez :doc:`../config/security-virtual-host`.

Statut
::::::

Si activé, la tâche planifiée du robot d'exploration par défaut inclura cette configuration.

Description
:::::::::::

Vous pouvez saisir une description.

Suppression de configuration
----------------------------

Cliquez sur le nom de la configuration dans la page de liste, puis cliquez sur le bouton Supprimer pour afficher la boîte de dialogue de confirmation. Appuyer sur le bouton Supprimer supprimera la configuration.

.. note::

   La suppression d'une configuration ne supprime pas les documents qu'elle a déjà enregistrés dans l'index. Ils restent consultables jusqu'à leur expiration. Un document expire après le nombre de jours indiqué par « Supprimer les anciens documents » dans :doc:`general-guide` (``day.for.cleanup``, ``3`` par défaut), compté à partir du début de la dernière exploration qui l'a enregistré ou mis à jour ; la tâche Doc Purger le supprime alors de l'index. Avec ``-1``, les documents enregistrés sans expiration ne sont jamais supprimés de cette façon.

   Pour supprimer les documents immédiatement, supprimez-les vous-même de l'index. Dans l'écran Recherche (:doc:`searchlist-guide`), recherchez les documents de la configuration (par exemple avec ``url:`` ou ``host:``), vérifiez les résultats, puis cliquez sur le bouton « Tout supprimer par cette requête ». Vous pouvez faire de même avec ``DELETE /api/admin/searchlist/query`` (voir :doc:`../api/admin/api-admin-searchlist`).

   Il en va autrement lorsque vous modifiez les autorisations d'une configuration et relancez l'exploration : l'ID du document dépend des autorisations, et lorsque le robot d'exploration enregistre un document, il supprime les documents de même URL et d'ID différent que la même configuration avait enregistrés auparavant.

Exemples
========

Explorer fess.codelibs.org
--------------------------

Pour créer une configuration d'exploration Web qui explore les pages sous https://fess.codelibs.org/, les valeurs de configuration seraient les suivantes.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Élément de configuration
     - Valeur de configuration
   * - Nom
     - |Fess|
   * - URL
     - https://fess.codelibs.org/
   * - URL incluses
     - ``https://fess.codelibs.org/.*``

Les autres valeurs de configuration utilisent les valeurs par défaut.

Exploration Web de site avec authentification Web
-------------------------------------------------

|Fess| prend en charge l'exploration pour l'authentification BASIC, DIGEST et NTLM.
Pour plus de détails sur l'authentification Web, consultez la page d'authentification Web.

Redmine
:::::::

Pour créer une configuration d'exploration Web qui explore les pages de Redmine protégées par mot de passe (ex. https://<serveur>/), les valeurs de configuration seraient les suivantes.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Élément de configuration
     - Valeur de configuration
   * - Nom
     - Redmine
   * - URL
     - https://<serveur>/my/page
   * - URL incluses
     - https://<serveur>/.\*
   * - Paramètres de configuration
     - client.robotsTxtEnabled=false (Optionnel)

Ensuite, créez la configuration d'authentification Web avec les valeurs suivantes.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Élément de configuration
     - Valeur de configuration
   * - Schéma
     - Form
   * - Nom d'utilisateur
     - (Compte pour l'exploration)
   * - Mot de passe
     - (Mot de passe du compte)
   * - Paramètres
     - | encoding=UTF-8
       | token_method=GET
       | token_url=https://<serveur>/login
       | token_pattern=name="authenticity_token"[^>]+value="([^"]+)"
       | token_name=authenticity_token
       | login_method=POST
       | login_url=https://<serveur>/login
       | login_parameters=username=${username}&password=${password}
   * - Configuration Web
     - Redmine


XWiki
:::::

Pour créer une configuration d'exploration Web qui explore les pages de XWiki (ex. https://<serveur>/xwiki/), les valeurs de configuration seraient les suivantes.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Élément de configuration
     - Valeur de configuration
   * - Nom
     - XWiki
   * - URL
     - https://<serveur>/xwiki/bin/view/Main/
   * - URL incluses
     - https://<serveur>/.\*
   * - Paramètres de configuration
     - client.robotsTxtEnabled=false (Optionnel)

Ensuite, créez la configuration d'authentification Web avec les valeurs suivantes.

.. tabularcolumns:: |p{4cm}|p{8cm}|
.. list-table::
   :header-rows: 1

   * - Élément de configuration
     - Valeur de configuration
   * - Schéma
     - Form
   * - Nom d'utilisateur
     - (Compte pour l'exploration)
   * - Mot de passe
     - (Mot de passe du compte)
   * - Paramètres
     - | encoding=UTF-8
       | token_method=GET
       | token_url=http://<serveur>/xwiki/bin/login/XWiki/XWikiLogin
       | token_pattern=name="form_token" +value="([^"]+)"
       | token_name=form_token
       | login_method=POST
       | login_url=http://<serveur>/xwiki/bin/loginsubmit/XWiki/XWikiLogin
       | login_parameters=j_username=${username}&j_password=${password}
   * - Configuration Web
     - XWiki

Pages associées
===============

- :doc:`../config/crawler-basic`
- :doc:`webauth-guide`
- :doc:`fileconfig-guide`
- :doc:`../config/search-basic`


.. |image0| image:: ../../../resources/images/fr/15.11/admin/webconfig-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/webconfig-2.png
.. |image2| image:: ../../../resources/images/fr/15.11/admin/webconfig-3.png
.. |image3| image:: ../../../resources/images/fr/15.11/admin/webconfig-4.png
.. |image4| image:: ../../../resources/images/fr/15.11/admin/webconfig-5.png
.. pdf            :height: 940 px
