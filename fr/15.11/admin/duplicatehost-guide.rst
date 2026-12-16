==============
Hôte en double
==============

Présentation
============

Cette section explique la configuration des hôtes en double.
Les hôtes en double sont utilisés lors de l'exploration lorsque vous souhaitez traiter différents noms d'hôte comme identiques.
Par exemple, cela peut être utilisé lorsque vous souhaitez traiter www.example.com et example.com comme le même site.

Gestion
=======

Affichage
---------

Pour ouvrir la page de liste pour configurer les hôtes en double illustrée ci-dessous, cliquez sur [Robot d'exploration > Hôte en double] dans le menu de gauche.

|image0|

Cliquez sur le nom de la configuration pour la modifier.

Création de configuration
-------------------------

Cliquez sur le bouton Créer nouveau pour ouvrir la page de configuration des hôtes en double.

|image1|

Paramètres de configuration
---------------------------

Nom régulier
:::::::::::::

Spécifie le nom d'hôte régulier. Les noms d'hôte en double seront remplacés par le nom d'hôte régulier.

Nom en double
::::::::::::::

Spécifie le nom d'hôte en double. Spécifiez le nom d'hôte que vous souhaitez remplacer.

.. note::

   Une URL dont le nom d'hôte correspond à un nom en double est remplacée par l'URL du nom régulier avant l'exploration. Cela concerne les URL saisies dans « URL » (les URL de départ) de la configuration d'exploration ainsi que les URL des liens trouvés pendant l'exploration.
   Par conséquent, « URL incluses » et « URL exclues » de la configuration d'exploration sont évaluées sur l'URL après remplacement. Écrivez-les avec le nom d'hôte du nom régulier.

   Par exemple, si le nom régulier est ``example.com`` et le nom en double ``www.example.com``, saisir uniquement ``https://www.example.com/.*`` dans « URL incluses » exclut l'URL de départ après remplacement (``https://example.com/``).
   Dans ce cas, aucun document n'est enregistré dans l'index, et aucune erreur ni aucun message de journal n'est produit.

Suppression de configuration
----------------------------

Cliquez sur le nom de la configuration dans la page de liste, puis cliquez sur le bouton Supprimer pour afficher la boîte de dialogue de confirmation.
Appuyer sur le bouton Supprimer supprimera la configuration.

.. |image0| image:: ../../../resources/images/fr/15.11/admin/duplicatehost-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/duplicatehost-2.png
