=============
Jeton d'accès
=============

Présentation
============

La page de configuration des jetons d'accès gère les jetons d'accès.

Gestion
=======

Affichage
---------

Pour ouvrir la page de liste de configuration des jetons d'accès illustrée ci-dessous, cliquez sur [Système > Jeton d'accès] dans le menu de gauche.

|image0|

Cliquez sur le nom de la configuration pour ouvrir sa page de détails, puis cliquez sur le bouton Modifier pour la modifier.

Création de configuration
-------------------------

Cliquez sur le bouton Créer nouveau pour ouvrir la page de configuration des jetons d'accès.

|image1|

Paramètres de configuration
---------------------------

Nom
::::

Spécifiez un nom pour décrire ce jeton d'accès.

Autorisations
:::::::::::::

Configurez la permission du jeton d'accès.
Saisissez-la au format ``{user|group|role}name``.
Par exemple, pour qu'un utilisateur appartenant au groupe developer affiche les résultats de recherche, configurez la permission « {group}developer ».

.. warning::

   Un jeton d'accès disposant de la permission ``{role}admin-api`` (stockée sous la forme ``Radmin-api``) peut utiliser tous les points de terminaison de l'API Admin ; voir :doc:`../api/admin/api-admin-overview`. Un utilisateur disposant du rôle ``admin-accesstoken`` peut émettre un tel jeton et afficher sa valeur ; traitez donc ce rôle comme équivalent au rôle administrateur et accordez-le uniquement à des opérateurs de confiance. Un utilisateur qui ne possède que ``admin-accesstoken-view`` peut ouvrir la liste et les détails des jetons d'accès, mais les valeurs des jetons ne lui sont pas affichées.

Nom du paramètre
::::::::::::::::

Spécifiez le nom du paramètre de requête à utiliser pour indiquer la permission dans une requête de recherche.

.. warning::

   La fonctionnalité de nom de paramètre est conçue uniquement pour une utilisation dans des environnements internes de confiance.
   Lorsque cette fonctionnalité est activée, des permissions supplémentaires peuvent être spécifiées via des paramètres d'URL.
   Cependant, dans des environnements accessibles de l'extérieur ou exposés comme API publique,
   des utilisateurs malveillants peuvent manipuler les paramètres d'URL pour obtenir des privilèges qu'ils ne devraient pas avoir.

   Veuillez noter les points suivants :

   * Utilisez cette fonctionnalité uniquement lorsque |Fess| est intégré dans une autre application ou service qui contrôle entièrement les requêtes entrantes.
   * Ne configurez pas de nom de paramètre lorsque |Fess| est exposé à des réseaux non fiables.
   * Assurez-vous que les paramètres d'URL ne peuvent pas être manipulés par des utilisateurs externes lors de l'utilisation de jetons d'accès.
   * Les permissions transmises par le paramètre servent non seulement à filtrer les résultats de recherche, mais aussi à vérifier le réglage « Autorisations du chat » du mode de recherche IA.

Expire
::::::

Spécifiez la date d'expiration du jeton d'accès.

Suppression de configuration
----------------------------

Cliquez sur le nom de la configuration dans la page de liste, puis cliquez sur le bouton Supprimer pour afficher la boîte de dialogue de confirmation.
Cliquez sur le bouton Supprimer dans la boîte de dialogue pour supprimer la configuration.



.. |image0| image:: ../../../resources/images/fr/15.11/admin/accesstoken-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/accesstoken-2.png
