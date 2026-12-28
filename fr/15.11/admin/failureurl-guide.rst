============
URL en échec
============

Présentation
============

Cette section explique les URL en échec.
Les URL qui n'ont pas pu être obtenues lors de l'exploration sont enregistrées et peuvent être vérifiées comme URL en échec.

Les URL en échec constituent un historique. Même si vous corrigez la cause et que l'exploration de cette URL réussit, l'enregistrement n'est pas supprimé automatiquement.
Supprimez les enregistrements devenus inutiles depuis l'interface d'administration (bouton Supprimer de la page de détails, ou bouton Tout supprimer de la liste) ou avec l'API d'administration.

Gestion
=======

Affichage
---------

Pour ouvrir la page de liste pour vérifier les URL en échec, cliquez sur [Informations système > URL d'échec] dans le menu de gauche.

|image0|

Restreignez la liste avec le formulaire de recherche (URL, Nombre d'erreurs et Type) et le bouton Rechercher ; le bouton Réinitialiser efface les conditions.
Cliquez sur une ligne de la liste pour afficher les détails.
Cliquez sur le bouton Tout supprimer sous la liste pour supprimer toutes les URL en échec. Une boîte de dialogue de confirmation s'affiche.

Éléments de la liste
--------------------

La liste affiche l'URL, le type, le type MIME, le statut HTTP, la taille (octets) et l'heure du dernier accès.

Le type MIME, le statut HTTP et la taille ne sont enregistrés que si le robot d'exploration les connaissait ; sinon ils restent vides.

- Enregistrés lorsque : le traitement a échoué après la récupération du document, ou le serveur a renvoyé un statut HTTP figurant dans ``crawler.failure.url.status.codes``. Lorsqu'un fichier ou une page qui dépasse la taille maximale est refusé avant d'être récupéré (avec ``crawler.ignore.max.content.length.exception=false``), seule la taille est enregistrée.
- Non enregistrés lorsque : aucune réponse n'a été obtenue (délai d'attente dépassé, erreur de connexion, etc.), et pour les échecs des explorations de magasins de données. Un échec de l'extraction du texte (par exemple un PDF illisible) n'est pas non plus enregistré avec la valeur par défaut ``crawler.ignore.content.exception=true`` : le document est indexé sans corps. Il n'est enregistré que lorsque cette clé vaut ``false``. Une suspicion de bombe zip n'est pas enregistrée non plus tant que ``crawler.ignore.zip.bomb.exception`` vaut aussi ``true`` (valeur par défaut) : le document est indexé avec les 1 000 000 premiers caractères de son texte, ou sans corps lorsqu'ils ne contiennent aucun texte. Lorsque cette clé vaut ``false``, le document est enregistré comme URL en échec et n'est pas indexé. Un fichier ou une page qui dépasse la taille maximale est indexé sans son contenu et n'est pas enregistré tant que ``crawler.ignore.max.content.length.exception`` vaut ``true`` (valeur par défaut).
- Le statut HTTP n'est enregistré que pour les URL ``http`` / ``https``. Il reste vide pour les fichiers, SMB et les autres protocoles.
- Pour une URL en échec enregistrée avant |Fess| 15.10, ces éléments restent vides jusqu'à ce que l'URL échoue à nouveau.
- ``5xx`` dans ``crawler.failure.url.status.codes`` ne peut être lu que par |Fess| 15.10 et les versions suivantes. Les versions 15.9 et antérieures ne peuvent pas le lire et enregistrent toutes les pages comme URL en échec ; supprimez donc l'entrée avant un retour en arrière (voir :ref:`Procédure de retour arrière <upgrade-1510-rollback-5xx>`).

Téléchargement CSV
------------------

Le bouton [Télécharger le CSV] de la liste télécharge au format CSV les URL en échec correspondant aux conditions saisies dans le formulaire de recherche (URL, nombre d'erreurs et type). Le nom du fichier est ``failureurl_yyyyMMddHHmmss.csv``.

- La première ligne contient les noms de colonnes, dans cet ordre : ``url``, ``errorName``, ``errorCount``, ``lastAccessTime``, ``httpStatusCode``, ``mimeType`` et ``contentLength``. Le journal (trace de pile) n'est pas inclus.
- Toutes les lignes correspondantes sont écrites, la plus récente d'abord selon le dernier accès. La pagination ne s'applique pas et le nombre de lignes n'est pas limité.
- ``lastAccessTime`` est au format ISO 8601 en UTC (par exemple ``2026-01-01T00:00:00.000Z``).
- L'encodage des caractères suit « Encodage du fichier CSV » dans [Système > Général] ; un fichier UTF-8 commence par une marque d'ordre des octets.
- Pour qu'un tableur n'exécute pas une valeur comme une formule, une valeur qui commence par ``=``, ``+``, ``-``, ``@``, une tabulation ou un retour chariot est précédée d'un ``'``.

Détails de l'URL en échec
=========================

Les détails de l'URL en échec enregistrent les exceptions survenues lors de l'exploration.

|image1|

Contenu des détails
-------------------

ID
::::

ID de l'URL en échec.

URL
::::

URL où l'exception s'est produite.

Nom du thread
:::::::::::::

Nom du thread qui exécutait l'exploration.
Peut être utilisé lors de la vérification des fichiers journaux.

Type
::::

Type d'exception.

Statut HTTP
:::::::::::

Statut HTTP de la réponse pour le document. Enregistré uniquement pour les URL ``http`` / ``https``, et seulement si le robot d'exploration le connaissait.

Type MIME
:::::::::

Type MIME du document. Enregistré uniquement si le robot d'exploration le connaissait.

Taille (octets)
:::::::::::::::

Taille du document. Enregistrée uniquement si le robot d'exploration la connaissait.

Journal
:::::::

Contenu de l'exception.

Nombre d'erreurs
::::::::::::::::

Nombre de fois où cette exception s'est produite.

Heure du dernier accès
::::::::::::::::::::::

Heure à laquelle cette exception s'est produite.

Cliquez sur le bouton Supprimer de la page de détails pour supprimer l'URL en échec. Une boîte de dialogue de confirmation s'affiche.


.. |image0| image:: ../../../resources/images/fr/15.11/admin/failureurl-1.png
.. |image1| image:: ../../../resources/images/fr/15.11/admin/failureurl-2.png
