==========================
Procédure de mise à niveau
==========================

Cette page décrit la procédure de mise à niveau de |Fess| d'une version antérieure vers la dernière version.

.. warning::

   **Notes importantes avant la mise à niveau**

   - Veuillez obligatoirement effectuer une sauvegarde avant la mise à niveau
   - Il est fortement recommandé de valider la mise à niveau dans un environnement de test au préalable
   - Le service s'arrêtera pendant la mise à niveau, veuillez donc définir une fenêtre de maintenance appropriée
   - Selon les versions, le format des fichiers de configuration peut avoir changé

Versions compatibles
====================

Cette procédure de mise à niveau est compatible avec les mises à niveau entre les versions suivantes :

- |Fess| 14.x → |Fess| 15.11
- |Fess| 15.x → |Fess| 15.11

.. important::

   |Fess| 14.x est compatible avec la série OpenSearch 2.x, tandis que |Fess| 15.11 est compatible
   avec OpenSearch 3.10.1. Les plugins OpenSearch pour |Fess| doivent correspondre exactement à la
   version d'OpenSearch ; une mise à niveau depuis la 14.x implique donc obligatoirement une mise
   à niveau majeure d'OpenSearch également. Voir :ref:`upgrade-opensearch`.

.. note::

   Pour une mise à niveau depuis des versions plus anciennes (13.x ou antérieures), une mise à niveau progressive peut être nécessaire.
   Veuillez consulter les notes de version pour plus de détails.

Préparation avant la mise à niveau
====================================

Vérification de la compatibilité des versions
----------------------------------------------

Vérifiez la compatibilité entre la version de destination et la version actuelle.

- `Notes de version <https://github.com/codelibs/fess/releases>`__
- :doc:`prerequisites` - Configuration requise pour |Fess| 15.11 (versions de Java et d'OpenSearch)

Planification du temps d'arrêt
-------------------------------

La mise à niveau nécessite l'arrêt du système. Planifiez le temps d'arrêt en tenant compte des éléments suivants :

- Temps de sauvegarde : 10 minutes à plusieurs heures (selon la quantité de données)
- Temps de mise à niveau : 10 à 30 minutes
- Temps de vérification du fonctionnement : 30 minutes à 1 heure
- Temps de réserve : 30 minutes

**Fenêtre de maintenance recommandée** : Total de 2 à 4 heures

Étape 1 : Sauvegarde des données
==================================

Avant la mise à niveau, sauvegardez toutes les données.

Sauvegarde des données de configuration
----------------------------------------

1. **Sauvegarde depuis l'écran d'administration**

   Connectez-vous à l'écran d'administration et cliquez sur « Informations système » → « Sauvegarde ».

   La page de sauvegarde affiche une liste des données de configuration suivantes, élément par élément.
   Cliquez sur chaque ligne pour télécharger (il ne s'agit pas d'un fichier ZIP unique, mais de
   fichiers individuels par élément. Il n'existe pas de fonction de téléchargement groupé ;
   téléchargez donc les éléments nécessaires un par un).

   - ``fess_basic_config.bulk`` - Index de configuration (paramètres d'exploration, planificateur,
     étiquettes, correspondances de clés, rôles, authentification Web/fichiers, etc. ; 19 index)
   - ``fess_config.bulk`` - En plus des 19 index ci-dessus, données d'exécution telles que les
     informations d'exploration, les URL d'échec, les journaux de tâches, la file d'attente des
     miniatures, etc. (25 index jusqu'à la 15.8 ; la 15.9 ajoute l'index ``tag_type`` qui contient
     les tags utilisateur, soit 26 ; la 15.10 ajoute l'index ``session``, soit 27 dans l'alias
     ``fess_config`` ; la 15.11 le crée hors de l'alias, soit 26 ; le fichier ne contient aucun enregistrement de session, voir :ref:`L'index fess_config.session pour les sessions <upgrade-1510-session-index>`)
   - ``fess_user.bulk`` - Utilisateurs, rôles, groupes
   - ``system.properties`` - Paramètres système, y compris les paramètres généraux
   - ``fess.json`` - Paramètres d'index (nombre de shards, ``index.knn``, etc.)
   - ``doc.json`` - Mappage des documents (définitions des champs)

   .. note::

      ``fess_config.bulk`` inclut ``fess_basic_config.bulk``. Pour la sauvegarde de configuration
      avant la mise à niveau, ``fess_basic_config.bulk``, ``fess_user.bulk`` et
      ``system.properties`` suffisent. Toutefois, si la source est en 15.9 ou ultérieure et que vous utilisez des tags utilisateur, téléchargez aussi ``fess_config.bulk`` : l'index ``tag_type``, qui contient les tags utilisateur, n'est pas inclus dans ``fess_basic_config.bulk`` (voir :doc:`../admin/tagtype-guide`).

   .. note::

      Les données de journaux tels que les journaux de recherche et les journaux de clics (``search_log.ndjson``, ``click_log.ndjson``,
      ``favorite_log.ndjson``, ``user_info.ndjson`` ; la 15.9 propose aussi ``chat_log.ndjson``)
      peuvent également être téléchargées depuis la même page.
      Elles ne sont pas nécessaires si vous ne sauvegardez que la configuration. Notez que ces
      fichiers ``*.ndjson`` ne peuvent pas être restaurés en les téléversant depuis la page de
      sauvegarde (voir « Procédure de retour arrière »).

2. **Sauvegarde des fichiers de configuration**

   Version ZIP :

   ::

       $ cp /path/to/fess/app/WEB-INF/conf/system.properties /backup/
       $ cp /path/to/fess/app/WEB-INF/classes/fess_config.properties /backup/
       $ cp /path/to/fess/bin/fess.in.sh /backup/

   Avec le paquet ZIP sous Windows, copiez ``app\WEB-INF\conf\system.properties``, ``app\WEB-INF\classes\fess_config.properties`` et ``bin\fess.in.bat`` (ainsi que ``bin\service.bat`` si vous l'avez modifié).

   Version RPM :

   ::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/sysconfig/fess /backup/

   Version DEB :

   ::

       $ sudo cp /etc/fess/system.properties /backup/
       $ sudo cp /etc/fess/fess_config.properties /backup/
       $ sudo cp /etc/default/fess /backup/

   .. note::

      ``/etc/sysconfig/fess`` (version RPM) et ``/etc/default/fess`` (version DEB) sont des
      fichiers de variables d'environnement qui définissent notamment ``FESS_PORT``,
      ``FESS_HEAP_SIZE``, ``SEARCH_ENGINE_HTTP_URL`` et ``FESS_DICTIONARY_PATH``.
      Pour la version ZIP, les réglages équivalents se trouvent dans ``bin/fess.in.sh`` (``bin\fess.in.bat`` sous Windows).

3. **Fichiers de configuration personnalisés**

   Si vous avez des fichiers de configuration personnalisés, sauvegardez-les également :

   ::

       $ cp /path/to/fess/app/WEB-INF/classes/log4j2.xml /backup/
       $ cp /path/to/fess/lib/classes/tomcat_config.properties /backup/

   .. note::

      ``app/WEB-INF/classes/log4j2.xml`` correspond à la configuration des journaux du processus
      principal (Web) de |Fess|. Les processus enfants tels que le robot d'exploration utilisent des fichiers
      distincts (par exemple ``app/WEB-INF/env/crawler/resources/log4j2.xml``, pour les quatre
      processus ``crawler``, ``suggest``, ``thumbnail`` et ``chunk``) ; si vous les avez
      personnalisés, pensez à les sauvegarder également.

   Version RPM/DEB :

   ::

       $ sudo cp /etc/fess/tomcat_config.properties /etc/fess/logging.properties /backup/
       $ sudo cp /usr/share/fess/app/WEB-INF/classes/log4j2.xml /backup/log4j2.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/crawler/resources/log4j2.xml /backup/log4j2-crawler.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/suggest/resources/log4j2.xml /backup/log4j2-suggest.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/thumbnail/resources/log4j2.xml /backup/log4j2-thumbnail.xml
       $ sudo cp /usr/share/fess/app/WEB-INF/env/chunk/resources/log4j2.xml /backup/log4j2-chunk.xml

   La mise à niveau du paquet remplace ces fichiers ``log4j2.xml`` sans en conserver de copie.

Sauvegarde des données d'index
-------------------------------

Sauvegardez les données d'index d'OpenSearch.

Méthode 1 : Utilisation de la fonction de snapshot (recommandé)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Sauvegardez l'index en utilisant la fonction de snapshot d'OpenSearch.

.. note::

   Pour enregistrer un dépôt de système de fichiers (``fs``), vous devez au préalable spécifier le répertoire de destination de sauvegarde dans
   ``path.repo`` du fichier ``opensearch.yml`` d'OpenSearch, puis redémarrer OpenSearch.

1. Configuration du dépôt :

   ::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup" -H 'Content-Type: application/json' -d'
       {
         "type": "fs",
         "settings": {
           "location": "/backup/opensearch/snapshots"
         }
       }'

2. Création du snapshot :

   ::

       $ curl -X PUT "http://localhost:9200/_snapshot/fess_backup/snapshot_1?wait_for_completion=true"

3. Vérification du snapshot :

   ::

       $ curl -X GET "http://localhost:9200/_snapshot/fess_backup/snapshot_1"

Avec la version RPM/DEB, sauvegardez aussi le répertoire des dictionnaires (``configsync.config_path``), nécessaire à une restauration : ``sudo cp -a /etc/opensearch/dictionary /backup/``. Si ``configsync.config_path`` désigne un autre répertoire, copiez celui-ci.

Méthode 2 : Sauvegarde du répertoire entier
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Après avoir arrêté OpenSearch, sauvegardez le répertoire de données.

Version RPM/DEB :

::

    $ sudo systemctl stop opensearch
    $ sudo tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz /var/lib/opensearch /etc/opensearch/dictionary
    $ sudo gzip -t /backup/opensearch-data-$(date +%Y%m%d).tar.gz && sudo tar tzf /backup/opensearch-data-$(date +%Y%m%d).tar.gz | grep -m 1 var/lib/opensearch/nodes/
    $ sudo systemctl start opensearch

La troisième commande vérifie l'archive : si elle n'affiche aucun chemin commençant par ``var/lib/opensearch/nodes/``, recréez l'archive.

Les paquets placent les données directement dans ``/var/lib/opensearch`` : une archive créée avec la commande que ce guide indiquait auparavant (``/var/lib/opensearch/data``) ne contient donc aucune donnée d'index. Utilisez vos propres chemins si ``path.data`` ou ``configsync.config_path`` diffèrent. Si ``/etc/opensearch/dictionary`` n'existe pas (par exemple pour une installation faite selon le guide de la version 15.7 ou antérieure), retirez-le de la commande.

Avec la version ZIP, sauvegardez ``data`` dans le répertoire d'OpenSearch (sous ``opensearch/`` de |Fess| si vous l'avez installé avec ``bin/fess-setup``) et le répertoire des dictionnaires (``configsync.config_path`` ; ``config/dictionary`` si vous l'avez installé avec ``bin/fess-setup``).

Version ZIP (Linux / macOS) :

::

    $ kill <opensearch_pid>
    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ tar czf /backup/opensearch-data-$(date +%Y%m%d).tar.gz -C /path/to/opensearch data config/dictionary
    $ /path/to/opensearch/bin/opensearch -d

Avec le paquet ZIP sous Windows, arrêtez OpenSearch et copiez-les comme suit :

::

    C:\> robocopy C:\path\to\opensearch\data C:\backup\opensearch-data-<YYYYMMDD> /E
    C:\> robocopy C:\path\to\opensearch\config\dictionary C:\backup\opensearch-dictionary-<YYYYMMDD> /E

Sauvegarde de la version Docker
--------------------------------

Les données d'OpenSearch sont stockées dans des volumes Docker. Dans ``compose-opensearch3.yaml``,
deux volumes sont définis : ``search01_data`` pour les données d'index, et ``search01_dictionary``
pour les fichiers de dictionnaire.

.. note::

   Le nom réel du volume est préfixé par le nom de projet Compose (par défaut, le nom du répertoire
   où le fichier Compose est placé). Vérifiez le nom exact avec la commande suivante :

   ::

       $ docker volume ls

Arrêtez les conteneurs, puis sauvegardez les volumes. Pour l'option ``-v`` de ``docker run``,
indiquez le nom réel du volume, préfixe inclus :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml stop
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-data-backup.tar.gz /data
    $ docker run --rm -v ${PROJECT}_search01_dictionary:/data -v $(pwd):/backup ubuntu tar czf /backup/search01-dictionary-backup.tar.gz /data
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml start

.. warning::

   Si vous indiquez ``search01_data`` sans préfixe pour ``-v``, Docker ne référence pas le volume
   existant : il en crée un nouveau, vide, portant le même nom. La commande ne renvoie aucune
   erreur mais produit une archive vide, ce qui peut donner l'illusion que la sauvegarde a réussi.

.. note::

   Le conteneur principal de |Fess| (``fess01``) n'a pas de volume dédié ; seuls les deux volumes
   ci-dessus doivent donc être sauvegardés. Notez toutefois que les paramètres généraux modifiés
   depuis l'écran d'administration, ainsi que les plugins installés depuis l'écran
   d'administration, ne sont stockés que dans le conteneur et seraient perdus si celui-ci était
   recréé. Pour les rendre persistants, spécifiez-les via ``FESS_JAVA_OPTS`` ou ``FESS_PLUGINS``
   dans le fichier Compose.

Étape 2 : Arrêt de la version actuelle
=========================================

.. _upgrade-dictionary-paths:

**Avant d'arrêter OpenSearch : fichiers de dictionnaire hors de son répertoire de configuration**

Ignorez cette partie, sauf si vous utilisez la version TAR.GZ/ZIP ou RPM/DEB et que ``configsync.config_path`` pointe hors du répertoire de configuration d'OpenSearch, comme le décrivaient les instructions d'installation jusqu'à la version 15.7 (``/var/lib/opensearch/data/config/``, ou ``data/config/`` d'OpenSearch). La version Docker conserve les fichiers de dictionnaire dans le répertoire de configuration.

Les paramètres d'un index existant contiennent le chemin de chaque fichier de dictionnaire. OpenSearch 3.8.0 et les versions ultérieures ne peuvent pas ouvrir un index dont les chemins sont hors du répertoire de configuration : l'index reste rouge avec ``Resource path must be inside config directory``. Modifiez les chemins sur l'ancien OpenSearch tant qu'il fonctionne, car le nouveau refuse de les modifier.

1. Arrêtez |Fess| avec les commandes ci-dessous et laissez OpenSearch en fonctionnement.

2. Copiez les fichiers de dictionnaire dans ``dictionary/`` sous le répertoire de configuration d'OpenSearch. Pour la version RPM/DEB::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   Pour la version ZIP::

       $ mkdir -p /path/to/opensearch/config/dictionary
       $ cp -a /path/to/opensearch/data/config/. /path/to/opensearch/config/dictionary/

3. Listez les index qui utilisent l'ancien répertoire. Donnez à ``OLD`` l'ancien répertoire : la valeur qu'avait ``FESS_DICTIONARY_PATH`` lors de la création des index, avec la barre oblique finale. Sous Windows, cette valeur se trouve à la ligne ``-Dfess.dictionary.path`` de ``bin\fess.in.bat``. ``NEW`` est relatif au répertoire de configuration d'OpenSearch. Les commandes nécessitent un shell bash ou zsh, ``curl`` et ``jq``::

       $ OLD=/var/lib/opensearch/data/config/
       $ NEW=dictionary/
       $ curl -s "http://localhost:9200/_all/_settings?flat_settings=true&expand_wildcards=all" \
           | jq -r --arg old "$OLD" 'to_entries[] | select(any(.value.settings[]; type == "string" and startswith($old))) | .key' > indices.txt
       $ cat indices.txt

4. Modifiez les chemins. Chaque index est fermé, mis à jour puis rouvert, et chaque requête répond ``"acknowledged":true``::

       $ while read -r index; do
           curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
             | jq -c --arg old "$OLD" --arg new "$NEW" \
               '.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old))' > paths.json
           curl -X POST "http://localhost:9200/$index/_close"
           curl -X PUT "http://localhost:9200/$index/_settings" -H "Content-Type: application/json" -d @paths.json
           curl -X POST "http://localhost:9200/$index/_open"
         done < indices.txt

   Exécutez de nouveau les commandes du point 3 : elles ne doivent rien afficher. Si une demande de modification des paramètres est refusée, l'index est rouvert avec ses anciens chemins : corrigez la cause et recommencez le point 4. Si ``GET /_cat/indices`` affiche un index comme ``close``, envoyez ``POST /<index>/_open``.

5. Arrêtez OpenSearch et poursuivez la mise à niveau. Ne modifiez pas les dictionnaires tant que le nouveau |Fess| ne fonctionne pas, car avec les anciens paramètres ils sont toujours écrits dans l'ancien répertoire, que ces index ne lisent plus. Avec la version ZIP, après avoir installé le nouvel OpenSearch, copiez ``config/dictionary/`` de l'ancien au même emplacement dans le nouveau. Si vous revenez à l'ancien OpenSearch sans restaurer les données, définissez ``configsync.config_path`` et ``FESS_DICTIONARY_PATH`` sur le nouveau répertoire, car les index lisent désormais les fichiers à cet endroit.

**Si OpenSearch 3.8.0 ou ultérieur fonctionne déjà et que ces index sont rouges**

Leurs chemins ne peuvent pas y être modifiés. Restaurez-les avec de nouveaux chemins à partir du snapshot créé à l'étape 1 (méthode 1). Laissez |Fess| arrêté et déplacez d'abord le répertoire des dictionnaires (point 3 de l'étape 4) : les fichiers doivent se trouver dans ``dictionary/`` sous le répertoire de configuration, ``configsync.config_path`` doit pointer vers lui et OpenSearch doit avoir été redémarré après ce changement. Le dépôt de snapshots ``fess_backup`` doit être enregistré. Exécutez les commandes du point 3 ci-dessus avec ``OLD`` toujours défini sur l'ancien répertoire, et non sur le nouveau, puis::

    $ while read -r index; do
        curl -s "http://localhost:9200/_snapshot/fess_backup/snapshot_1" \
          | jq -e --arg index "$index" '.snapshots[0] | .state == "SUCCESS" and ((.indices | index($index)) != null)' > /dev/null \
          || { echo "$index: not in the snapshot"; continue; }
        curl -s "http://localhost:9200/$index/_settings?flat_settings=true" \
          | jq -c --arg old "$OLD" --arg new "$NEW" --arg index "$index" \
            'select($old != "" and $new != "") | {indices: $index, include_global_state: false, index_settings: (.[].settings | with_entries(select(.value | type == "string" and startswith($old)) | .value |= $new + ltrimstr($old)))} | select(.index_settings != {})' > restore.tmp
        [ -s restore.tmp ] || { echo "$index: skipped"; continue; }
        mv restore.tmp "restore-$index.json"
        curl -X DELETE "http://localhost:9200/$index"
        curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-$index.json"
      done < indices.txt

Pour chaque index, les commandes enregistrent la demande dans ``restore-<index>.json``, suppriment l'index et le restaurent à partir du snapshot. Un index que le snapshot ne contient pas n'est pas supprimé. Les documents indexés après le snapshot ne sont pas restaurés : explorez-les de nouveau. Sans un tel snapshot, revenez à l'ancienne version avec la procédure de retour arrière de ce guide, puis suivez les étapes ci-dessus.

Chaque restauration doit répondre ``"failed":0``, et ``GET /_cluster/health`` ne doit pas être ``red`` ensuite. Sinon, corrigez la cause, par exemple un fichier de dictionnaire absent de ``dictionary/``, puis restaurez de nouveau cet index avec la demande enregistrée::

    $ curl -X DELETE "http://localhost:9200/<index>"
    $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" -H "Content-Type: application/json" -d @"restore-<index>.json"

**Arrêter la version actuelle**

Arrêtez |Fess| et OpenSearch.

La version ZIP ne fournit pas de script d'arrêt pour Linux / macOS. Si vous aviez démarré ``bin/fess`` avec
l'option ``-p``, arrêtez-le à l'aide du fichier PID :

::

    $ kill $(cat /path/to/fess/fess.pid)
    $ kill <opensearch_pid>

Si vous l'aviez démarré sans ``-p``, identifiez le PID du processus et exécutez ``kill``
manuellement (``-d`` seul ne crée pas de fichier PID).

Avec le paquet ZIP sous Windows, appuyez sur ``Ctrl+C`` dans la console qui exécute ``fess.bat``. Si |Fess| est enregistré en tant que service Windows, exécutez ``bin\service.bat stop``. Arrêtez également OpenSearch.

Version RPM/DEB (systemd) :

::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Version Docker :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down

.. warning::

   Assurez-vous que |Fess| est arrêté avant de commencer l'étape 3, et ne remplacez ni le paquet ni
   les fichiers d'un |Fess| encore en cours d'exécution. Après le remplacement du paquet DEB d'un
   |Fess| 15.8 en cours d'exécution par celui de la 15.9, l'écran de recherche a répondu ``404``
   jusqu'au redémarrage de |Fess|. Pour les installations par paquet, vérifiez avec
   ``systemctl status fess.service``.

Étape 3 : Installation de la nouvelle version
================================================

Les procédures diffèrent selon la méthode d'installation.

Version ZIP
------------------

1. Téléchargez et décompressez la nouvelle version :

   ::

       $ wget https://github.com/codelibs/fess/releases/download/fess-15.11.0/fess-15.11.0.zip
       $ unzip fess-15.11.0.zip

   .. note::

      La version archive de |Fess| n'est distribuée qu'au format ZIP (``fess-15.11.0.tar.gz``
      n'est pas fourni).

2. Copiez la configuration de l'ancienne version :

   ::

       $ cp /path/to/old-fess/app/WEB-INF/conf/system.properties /path/to/fess-15.11.0/app/WEB-INF/conf/
       $ cp /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/
       $ cp /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/

   .. warning::

      Copiés tels quels, ``fess_config.properties`` et ``fess.in.sh`` conservent leurs anciennes
      valeurs, y compris celles dont la valeur par défaut a changé en 15.9 : par exemple, les
      tâches créées ensuite utilisent Groovy par défaut. Avant d'exécuter les deux dernières
      commandes, comparez chaque fichier avec celui de ``fess-15.11.0`` et ne reportez que les
      valeurs que vous avez modifiées vous-même. Voir :ref:`upgrade-159-carried-over-config` (depuis 15.8), :ref:`upgrade-1510-carried-over-config` (depuis 15.9) et
      :ref:`upgrade-1511-carried-over-config` (depuis 15.10) pour
      les éléments à vérifier.

   Avec le paquet ZIP sous Windows, utilisez ``copy`` à la place de ``cp``. De plus, comparez ``bin\fess.in.bat`` (et non ``bin/fess.in.sh``) avec le nouveau fichier et ne reportez que les valeurs que vous avez modifiées vous-même (il en va de même si vous avez modifié ``service.bat``). Pour les répertoires du point 3, utilisez ``robocopy <source> <destination> /E``.

3. Si vous avez des personnalisations, copiez également ce qui suit :

   ::

       # Paramètres de Tomcat (le paramètre SAML tomcat.sameSiteCookies=none se trouve ici)
       $ cp /path/to/old-fess/lib/classes/tomcat_config.properties /path/to/fess-15.11.0/lib/classes/
       # Plugins installés
       $ cp -r /path/to/old-fess/app/WEB-INF/plugin/. /path/to/fess-15.11.0/app/WEB-INF/plugin/
       # Thèmes que vous avez téléversés vous-même (un répertoire par thème ; jamais bootstrap)
       $ cp -r /path/to/old-fess/app/themes/<your-theme> /path/to/fess-15.11.0/app/themes/

   .. warning::

      Sans le ``tomcat_config.properties`` de l'ancienne installation, ``tomcat.sameSiteCookies``
      revient silencieusement à la valeur par défaut ``lax`` et la connexion SAML cesse de
      fonctionner (voir :ref:`upgrade-159-saml`). Le fichier fourni avec 15.11 ne diffère
      de celui de 15.8.0 et 15.9.0 que par des lignes de commentaire, dont les lignes
      ``tomcat.sessionTimeout``, ``tomcat.sessionCookieName``, ``tomcat.sessionCookieSecure``,
      ``tomcat.sessionTrackingModes``, ``tomcat.compression`` et ``tomcat.compression.mime``
      mises en commentaire ; l'ancien fichier peut donc toujours être copié tel quel.

   .. warning::

      Ne copiez pas ``log4j2.xml`` par-dessus le fichier de la 15.11. Le fichier de la 15.11 maintient
      le logger ``RequestLoggingFilter`` au niveau ``warn``, et un fichier copié depuis la 15.8
      supprime ce réglage : avec le niveau de journalisation DEBUG, les en-têtes de requête (y
      compris ``Authorization``) et les paramètres de requête (y compris le mot de passe saisi dans
      le formulaire de connexion) sont alors écrits dans le journal. Comparez les deux fichiers avec
      ``diff`` et ne réappliquez au fichier de la 15.11 que les modifications que vous avez faites
      vous-même.

   .. warning::

      Ne copiez pas l'intégralité du répertoire ``app/themes/``. Il contient aussi ``bootstrap``,
      le thème fourni avec l'ancien |Fess| ; celui fourni avec la 15.11 est ``standard``. Copiez
      uniquement les répertoires des thèmes que vous avez créés vous-même, et renommez d'abord un
      thème nommé ``standard`` pour qu'il n'écrase pas le thème fourni (voir
      :ref:`upgrade-1511-bundled-theme-name`). Pour un thème publié par le projet |Fess|, installez
      plutôt la version construite pour la 15.11, avec ``bin/fess-setup install theme <name>``
      (voir :doc:`fess-setup`).

   .. warning::

      Ne copiez pas les JSP (``app/WEB-INF/view/``) modifiés depuis l'écran d'administration
      « Conception de la page ». L'écran de recherche de la 15.11 est un thème et n'utilise plus ces JSP ;
      voir :ref:`upgrade-159-static-theme` pour savoir où ces modifications doivent désormais être
      faites.

   .. note::

      Les plugins copiés depuis ``app/WEB-INF/plugin/`` ont été construits pour l'ancienne version.
      Après les avoir copiés, exécutez ``bin/fess-setup upgrade plugins`` dans ``fess-15.11.0`` pour
      remplacer chacun d'eux par la version construite pour la 15.11 ; voir
      :ref:`upgrade-plugin-versions`.

4. Vérifiez les différences de configuration et ajustez si nécessaire

5. Si vous avez enregistré un service Windows, enregistrez-le à nouveau avec la nouvelle version. Le service mémorise le répertoire depuis lequel il a été enregistré ; sans cette opération, l'ancienne version continue donc de démarrer.
   Exécutez ``bin\service.bat remove`` dans l'ancien répertoire. Enregistrez la nouvelle version à l'étape 5, une fois le répertoire des dictionnaires et les autres paramètres définis (le service conserve les paramètres avec lesquels il a été enregistré).

6. OpenSearch installé avec ``bin/fess-setup install opensearch`` se trouve dans ``opensearch/`` sous l'ancien répertoire, avec les données d'index. Ne supprimez pas l'ancien répertoire.
   Lors d'une mise à niveau depuis la 15.10, pour continuer à utiliser cet OpenSearch 3.10.1, définissez la variable d'environnement ``FESS_DICTIONARY_PATH=dictionary/`` (les scripts de démarrage du nouveau |Fess| ne recherchent ``opensearch/`` que dans leur propre répertoire). Sous Windows, retirez plutôt ``REM`` de la ligne ``-Dfess.dictionary.path`` du nouveau ``bin\fess.in.bat`` et donnez-lui la valeur ``dictionary/``. Depuis la 15.9 ou une version antérieure, mettez à niveau OpenSearch comme décrit à l'étape 4.

Version RPM/DEB
---------------

Installez le paquet de la nouvelle version :

::

    # RPM
    $ sudo rpm -Uvh fess-15.11.0.rpm

    # DEB
    $ sudo dpkg -i fess-15.11.0.deb

.. note::

   Dans la version RPM, les fichiers de configuration ``/etc/fess/*`` sont enregistrés en tant que
   ``%config(noreplace)`` et sont donc conservés lors de la mise à niveau (les nouveaux fichiers
   par défaut sont placés à côté avec l'extension ``.rpmnew``). Si de nouvelles options de
   configuration ont été ajoutées, un ajustement manuel peut être nécessaire. Un fichier
   ``/etc/fess/fess_config.properties`` que vous avez modifié conserve ses anciennes valeurs en
   15.11, comme un fichier copié dans la procédure ZIP ; voir :ref:`upgrade-159-carried-over-config`, :ref:`upgrade-1510-carried-over-config` et :ref:`upgrade-1511-carried-over-config`.

.. warning::

   Dans la version DEB, les fichiers situés sous ``/etc/fess`` (tels que ``fess_config.properties``
   et ``tomcat_config.properties``) sont enregistrés en tant que conffiles, comme
   ``/etc/default/fess``, ``/etc/init.d/fess`` et ``/usr/lib/systemd/system/fess.service``. Lors de
   la première mise à niveau depuis la 15.8, ``dpkg`` les traite comme suit :

   - Un fichier que vous n'avez jamais modifié est remplacé par celui de la 15.11 sans question.
   - Pour un fichier que vous avez modifié, ``dpkg`` pose la question. Si vous conservez votre
     fichier (réponse par défaut, ou ``--force-confold``), le fichier de la 15.11 est placé à côté
     sous le nom ``<nom du fichier>.dpkg-dist``. Si vous installez le nouveau fichier (``Y`` ou
     ``--force-confnew``), votre fichier est enregistré sous le nom ``<nom du fichier>.dpkg-old``.
   - ``dpkg -i`` et ``apt-get install -y`` s'arrêtent à la première question lorsque personne ne
     peut y répondre. Pour une mise à niveau sans surveillance, passez ``--force-confold``
     (``--force-confdef`` évite aussi les questions), par exemple
     ``sudo dpkg --force-confold -i fess-15.11.0.deb`` ou
     ``sudo apt-get install -y -o Dpkg::Options::=--force-confold ./fess-15.11.0.deb``.

   Sauvegardez dans tous les cas ``/etc/fess`` au préalable (étape 1). Un fichier que vous
   conservez a toujours ses valeurs de la 15.8 : comparez-le avec le fichier ``.dpkg-dist`` au lieu
   de l'utiliser tel quel (voir :ref:`upgrade-159-carried-over-config`). Notez que
   ``/etc/fess/system.properties`` n'est pas écrasé, car il s'agit d'un fichier généré à
   l'exécution qui n'est pas inclus dans le paquet.

Version Docker
--------------

1. Obtenez les fichiers Compose de la nouvelle version :

   ::

       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose.yaml
       $ wget https://raw.githubusercontent.com/codelibs/docker-fess/v15.11.0/compose/compose-opensearch3.yaml

2. Récupérez la nouvelle image :

   ::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml pull

.. _upgrade-opensearch:

Étape 4 : Mise à niveau d'OpenSearch
====================================

|Fess| 15.11 est compatible avec OpenSearch 3.10.1. Si l'OpenSearch auquel vous vous connectez est
antérieur à cette version, effectuez la mise à niveau en suivant la procédure ci-dessous.

.. note::

   Cette procédure s'applique aux cas où OpenSearch est géré manuellement avec les versions ZIP et RPM/DEB.
   Pour la version Docker, l'obtention des nouvelles images à l'étape 3 met également à jour OpenSearch et ses plugins
   simultanément ; cette étape n'est donc pas nécessaire, à condition que les fichiers Compose
   proviennent du tag 15.11 (``v15.11.0``, comme à l'étape 3). Avec des fichiers Compose restés sur un
   tag 15.9, les images restent en |Fess| 15.9.0 et OpenSearch 3.9.0 ; modifiez les deux tags d'image
   ensemble (ou utilisez les fichiers 15.11), car |Fess| et OpenSearch de versions différentes ne
   forment pas un couple pris en charge. Les noms des volumes ne changent pas : les volumes d'OpenSearch
   3.9.0 démarrent donc sous 3.10.1 sans aucune étape de migration. Le passage est à sens unique :
   voir « Procédure de retour arrière » pour revenir en arrière.

.. important::

   Que la recherche par vecteurs de chunks (recherche sémantique) soit utilisée ou non, |Fess|
   15.11 inclut toujours ``index.knn`` dans les réglages de l'index de recherche, ainsi que le
   champ ``content_chunk_vector`` (de type ``knn_vector``) dans le mapping. Le **plugin k-NN est
   donc obligatoire** sur l'OpenSearch auquel vous vous connectez.

   - Il est inclus dans la distribution standard d'OpenSearch et dans l'image de la version
     Docker.
   - **La distribution minimale ne l'inclut pas : la création d'un nouvel index échoue et**
     |Fess| **ne peut pas démarrer.**
   - Le réglage d'index ``knn.derived_source.enabled`` est également toujours envoyé. Sur un
     OpenSearch ancien qui ne le reconnaît pas, la création de l'index échoue, que le plugin
     k-NN soit présent ou non.

   Pour plus de détails, consultez la section « Prérequis » de :doc:`../config/search-semantic`.

.. warning::

   Procédez avec précaution lors d'une mise à niveau majeure d'OpenSearch.
   Des problèmes de compatibilité d'index peuvent survenir.
   |Fess| 14.x utilise la série OpenSearch 2.x ; une mise à niveau depuis la 14.x correspond donc
   toujours à ce cas de figure.

   Un snapshot pris avec OpenSearch 3.10.1 ne peut pas être restauré dans OpenSearch 3.9.x ou
   antérieur, et OpenSearch 3.9.x ne démarre pas sur un répertoire de données qu'un nœud 3.10.1 a
   ouvert. Conservez le snapshot pris avant la mise à niveau au cas où vous devriez revenir en
   arrière (voir « Procédure de retour arrière »).

   |Fess| 15.11 ne vérifie pas sur quelle version d'OpenSearch 3.x il s'exécute : il a été observé que la 15.10
   démarrait et recherchait sur un OpenSearch 3.9.0 inchangé, et ``bin/fess-setup check`` n'avertit
   que lorsque les nœuds d'un cluster exécutent des versions différentes. Cette combinaison n'est
   pas prise en charge. Les plugins OpenSearch de |Fess| doivent être compilés pour la version
   d'OpenSearch dans laquelle ils s'exécutent (3.10.1 pour |Fess| 15.11).

1. Installez la nouvelle version d'OpenSearch

   Pour la version ZIP, le répertoire racine d'OpenSearch doit se retrouver exactement au même chemin
   absolu que l'ancien ; voir :ref:`Version ZIP : conserver le répertoire racine d'OpenSearch à son ancien chemin <upgrade-opensearch-zip-path>`
   ci-dessous avant de déplacer des données. Les paquets RPM/DEB conservent le répertoire des
   dictionnaires à ``/etc/opensearch/dictionary``, qui est le même chemin avant et après la mise à
   niveau ; rien de particulier n'est donc nécessaire pour eux. La mise à niveau du paquet RPM/DEB
   d'OpenSearch ne nécessite pas ``OPENSEARCH_INITIAL_ADMIN_PASSWORD`` ; la variable n'est nécessaire
   que pour une nouvelle installation du paquet.

2. Réinstallez les plugins. Supprimez d'abord les quatre plugins de l'ancienne version si le
   répertoire d'OpenSearch les contient déjà (``bin/fess-setup install opensearch`` installe lui aussi
   les quatre plugins) :

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-fess
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove analysis-extension
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove minhash
       $ sudo /usr/share/opensearch/bin/opensearch-plugin remove configsync

   Installez ensuite les plugins de la nouvelle version :

   ::

       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-fess/3.10.1/opensearch-analysis-fess-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-analysis-extension/3.10.1/opensearch-analysis-extension-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-minhash/3.10.1/opensearch-minhash-3.10.1.zip
       $ sudo /usr/share/opensearch/bin/opensearch-plugin install https://maven.codelibs.org/release/org/codelibs/opensearch/opensearch-configsync/3.10.1/opensearch-configsync-3.10.1.zip

   .. note::

      La version de ces plugins doit correspondre à la version d'OpenSearch utilisée.
      |Fess| 15.11 est compatible avec OpenSearch 3.10.1. Si les versions ne correspondent pas,
      l'installation du plugin échouera.

      Les quatre plugins de |Fess| sont publiés sur maven.codelibs.org ; ils s'installent donc par
      leur URL. La forme ``groupId:artifactId:version`` de ``opensearch-plugin install`` ne cherche
      que dans Maven Central.

   .. warning::

      Si le répertoire d'un plugin existe déjà, ``opensearch-plugin install`` échoue avec ``plugin directory [...] already exists`` et laisse l'ancien plugin en place. OpenSearch 3.10.1 refuse alors de démarrer avec ``Plugin [...] was built for OpenSearch version 3.9.0 but version 3.10.1 is running``. ``bin/fess-setup install opensearch-plugins`` conserve un plugin déjà installé dans la version demandée ; pour un plugin d'une autre version, il affiche le nom du plugin, la version installée et la version demandée ainsi que la commande ``opensearch-plugin remove`` à exécuter, et se termine avec le code ``1``. Supprimez les anciens plugins comme indiqué ci-dessus avant d'installer les nouveaux.

      ``opensearch-plugin install`` demande une confirmation (``Continue with installation?``) pour un
      plugin qui réclame des permissions supplémentaires. Là où personne ne peut répondre, un tel plugin
      n'est pas installé : avec une entrée depuis ``/dev/null`` (ou ``sudo`` sans terminal), la commande
      se termine avec le code ``1`` au bout de quelques secondes avec
      ``IllegalStateException: unable to read from standard input``, et avec une entrée qui reste
      ouverte mais ne répond jamais, elle attend et ne se termine pas. Répondez ``y`` ou passez
      ``--batch`` (``-b``) pour ignorer la question.

3. Déplacez le répertoire des dictionnaires sous le répertoire de configuration d'OpenSearch

   À partir d'OpenSearch 3.8.0, la création d'un index est refusée si les fichiers de dictionnaire se trouvent en dehors du répertoire de configuration d'OpenSearch.
   Si, conformément à l'ancienne procédure, ``configsync.config_path`` pointe vers un emplacement situé en dehors du répertoire de configuration, comme ``/var/lib/opensearch/data/config/`` (``/path/to/opensearch/data/config/`` pour la version ZIP),
   |Fess| ne peut pas créer ses index et ne démarre pas.
   Pour les versions RPM/DEB, copiez les fichiers de dictionnaire vers ``/etc/opensearch/dictionary/`` comme suit :

   ::

       $ sudo install -d -o opensearch -g opensearch -m 0750 /etc/opensearch/dictionary
       $ sudo cp -a /var/lib/opensearch/data/config/. /etc/opensearch/dictionary/
       $ sudo chown -R opensearch:opensearch /etc/opensearch/dictionary

   Modifiez ensuite ``configsync.config_path`` dans ``/etc/opensearch/opensearch.yml`` et ``FESS_DICTIONARY_PATH`` de |Fess| (``/etc/sysconfig/fess`` pour la version RPM, ``/etc/default/fess`` pour la version DEB) pour qu'ils pointent tous deux vers ``/etc/opensearch/dictionary/``.
   Pour la version ZIP, utilisez le répertoire ``config/dictionary/`` d'OpenSearch. Pour plus de détails, consultez :doc:`install-linux`.

   Les index existants conservent les anciens chemins. Modifiez-les avant l'étape 2 : voir :ref:`les chemins de dictionnaire des index existants <upgrade-dictionary-paths>`.

4. Démarrez OpenSearch :

   ::

       $ sudo systemctl start opensearch.service

.. _upgrade-opensearch-zip-path:

**Version ZIP : conserver le répertoire racine d'OpenSearch à son ancien chemin**

.. warning::

   Les réglages d'analyseur d'un index existant (les réglages ``*_path``) contiennent le chemin absolu
   des fichiers de dictionnaire, par exemple ``/path/to/fess-15.9.0/opensearch/opensearch-3.9.0/config/dictionary/ja/mapping.txt``.
   OpenSearch n'ouvre un tel index que si ce chemin se trouve dans son propre répertoire de configuration.
   Si vous installez OpenSearch 3.10.1 dans un autre répertoire, comme le fait ``bin/fess-setup install opensearch``
   (il crée ``opensearch-3.10.1`` à côté de ``opensearch-3.9.0``), puis que vous y déplacez à la main ``data/`` et
   les fichiers de dictionnaire, l'index de documents et ``fess_suggest_analyzer``, qui conserve lui
   aussi les paramètres ``*_path`` absolus de 15.9.0, restent non assignés (``Resource path must
   be inside config directory`` dans l'explication d'allocation) et le cluster est rouge. Il en va de même
   lorsque vous copiez ``data/`` dans un répertoire racine déjà démarré une fois, et lorsqu'un snapshot
   pris en 15.9.0 est restauré dans une nouvelle installation 15.11 dont le répertoire racine d'OpenSearch
   se trouve à un autre chemin : l'index de documents restauré est rouge avec
   ``Resource path must be inside config directory``. Restaurez un tel snapshot dans un moteur situé à
   l'ancien chemin. La procédure
   ci-dessous place le nouveau moteur au chemin avec lequel les index ont été créés :

   1. OpenSearch étant arrêté (étape 2), installez OpenSearch 3.10.1 et ses plugins dans un autre
      répertoire (par exemple avec ``bin/fess-setup install opensearch`` dans ``fess-15.11.0``), sans
      le démarrer. Copiez-y ``data/`` et ``config/dictionary/`` de l'ancien répertoire racine :

      ::

          $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
          $ NEW=/path/to/fess-15.11.0/opensearch/opensearch-3.10.1
          $ mkdir -p $NEW/data $NEW/config/dictionary
          $ cp -a $OLD/data/. $NEW/data/
          $ cp -a $OLD/config/dictionary/. $NEW/config/dictionary/

   2. Écartez l'ancien répertoire racine, en dehors du répertoire ``opensearch/`` (conservez-le jusqu'à
      la fin de la mise à niveau ; deux répertoires OpenSearch sous ``opensearch/`` laissent
      ``FESS_DICTIONARY_PATH`` non défini dans ``bin/fess.in.sh``), et placez le nouveau répertoire racine
      à l'ancien chemin. Le nom du répertoire garde l'ancien numéro de version :

      ::

          $ mv $OLD /path/to/opensearch-3.9.0-orig
          $ mv $NEW $OLD

   3. Dans ``config/opensearch.yml`` du répertoire racine déplacé, remettez ``configsync.config_path`` à l'ancien
      chemin absolu (le chemin complet de ``$OLD/config/dictionary``, et non la variable). Pour |Fess|,
      définissez ``FESS_DICTIONARY_PATH=dictionary/`` (avec la barre oblique finale), relatif au répertoire
      de configuration d'OpenSearch, plutôt que l'ancien chemin absolu. Avec l'ancienne valeur absolue,
      chaque index que la « Réindexation » de l'étape 7 crée enregistre de nouveau des paramètres
      ``*_path`` absolus ; avec ``dictionary/``, les nouveaux index enregistrent des chemins relatifs et
      sont verts et interrogeables à côté des anciens index. Une nouvelle installation avec
      le ``bin/fess-setup install opensearch`` de la 15.11 définit aussi ``dictionary/``. Définissez-le explicitement (variable d'environnement ou
      ``bin/fess.in.sh``), car ``bin/fess.in.sh`` ne le définit de lui-même que pour un OpenSearch situé sous
      ``opensearch/`` dans le répertoire de |Fess| : avec le ``bin/fess.in.sh`` de 15.9.0 copié à
      l'étape 3 (Version ZIP, étape 2) et rien de défini, ``FESS_DICTIONARY_PATH`` n'est pas défini dans
      cette disposition, et la « Réindexation » de l'étape 7 journalise ``Failed to create index`` et ne
      crée rien.

      Sous Windows, retirez ``REM`` de la ligne ``-Dfess.dictionary.path`` du fichier ``bin\fess.in.bat`` du nouveau |Fess| et donnez-lui la valeur ``dictionary/``. Elle s'applique à ``fess.bat`` comme à un service Windows enregistré ensuite.

      La « Réindexation » de l'étape 7 ne recrée pas ``fess_suggest_analyzer`` ; il garde donc les
      paramètres ``*_path`` absolus de 15.9.0. Pour le recréer avec des chemins relatifs, arrêtez |Fess|,
      supprimez ``fess_suggest_analyzer`` et démarrez |Fess| avec ``FESS_DICTIONARY_PATH=dictionary/`` :
      |Fess| le recrée au démarrage avec des chemins relatifs, et les suggestions fonctionnent après la
      prochaine exécution de la tâche « Suggest Indexer ».

   4. Démarrez OpenSearch depuis ``$OLD``, demandez-lui de réessayer l'allocation des shards en échec (nécessaire
      lorsque le cluster est rouge parce qu'OpenSearch a été démarré auparavant à un autre chemin), et vérifiez
      l'état de santé :

      ::

          $ curl -X POST "http://localhost:9200/_cluster/reroute?retry_failed=true"
          $ curl "http://localhost:9200/_cluster/health"

Étape 5 : Démarrage de la nouvelle version
============================================

Avec la version ZIP, si OpenSearch n'est pas en cours d'exécution, démarrez-le d'abord dans son répertoire avec ``bin/opensearch -d`` (``bin\opensearch.bat`` sous Windows).

Version ZIP :

::

    $ cd /path/to/fess-15.11.0
    $ ./bin/fess -d -p /path/to/fess-15.11.0/fess.pid

.. note::

   L'option ``-p`` crée un fichier PID, qui permet d'arrêter |Fess| lors du prochain arrêt avec
   ``kill $(cat /path/to/fess-15.11.0/fess.pid)``.

Version ZIP (Windows) :

::

    C:\> cd C:\fess-15.11.0
    C:\fess-15.11.0> bin\fess.bat

Pour exécuter |Fess| en tant que service Windows, définissez les variables d'environnement telles que ``FESS_START_TYPE``, puis exécutez plutôt ``bin\service.bat install`` et ``bin\service.bat start`` dans le nouveau répertoire.

Version RPM/DEB :

::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Version Docker :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

Étape 6 : Vérification du fonctionnement
==========================================

1. **Vérification des journaux**

   Vérifiez qu'il n'y a pas d'erreurs.

   Version ZIP :

   ::

       $ tail -f /path/to/fess/logs/fess.log

   Version RPM/DEB :

   ::

       $ sudo tail -f /var/log/fess/fess.log

   Version Docker :

   ::

       $ docker compose -f compose.yaml -f compose-opensearch3.yaml logs -f fess01

   .. note::

      Le même répertoire de journaux contient également ``fess-crawler.log`` pour le traitement
      d'exploration, ``audit.log`` pour l'authentification et les opérations d'administration, et
      ``searchlog.log`` pour les requêtes de recherche.

2. **Accès à l'interface Web**

   Accédez à http://localhost:8080/ via un navigateur.

3. **Connexion à l'écran d'administration**

   Accédez à http://localhost:8080/admin et connectez-vous avec le compte administrateur.

4. **Vérification de la version**

   Dans l'écran d'administration, cliquez sur « Informations système » → « Informations de configuration » et vérifiez que
   ``fess.version`` affiché dans « Propriétés système » correspond bien à la nouvelle version.

5. **Vérification du fonctionnement de la recherche**

   Effectuez une recherche sur l'écran de recherche et vérifiez que les résultats sont retournés normalement.

Étape 7 : Recréation de l'index (recommandé)
==============================================

En cas de mise à niveau majeure, il est recommandé de recréer l'index.

.. note::

   Les étapes ci-dessous relancent l'exploration ; elles ne mettent pas à jour le mapping de l'index
   (définitions des champs). Si vous avez besoin d'une réindexation qui met à jour le mapping —
   par exemple pour activer nouvellement la recherche par vecteurs de chunks (recherche
   sémantique) —, exécutez séparément la « Réindexation » sous « Informations système » →
   « Maintenance » dans l'interface d'administration. Voir :ref:`semantic-search-migration`
   (:doc:`../config/search-semantic`) pour plus de détails.

   Si vous conservez un index de documents créé avec la 15.8 ou antérieure, consultez aussi
   :ref:`upgrade-reindex-new-fields`.

.. warning::

   OpenSearch 3.9.0 et les versions ultérieures, dont le 3.10.1 qu'utilise la 15.11, refusent des
   entrées de dictionnaire que la 15.8 acceptait, comme la même entrée ``mapping`` enregistrée deux
   fois ou un jeton ``kuromoji`` qui contient une espace. Avec une telle entrée, la « Réindexation »
   ne crée pas le nouvel index de documents : ``fess.log`` indique seulement ``Failed to create
   index`` et l'ancien index continue de servir les recherches.
   Téléchargez le dictionnaire sous « Système » → « Dictionnaire », supprimez les lignes en double
   ou invalides, téléversez-le de nouveau, puis relancez la « Réindexation ». Voir
   :ref:`upgrade-159-api-requests` pour les entrées que la 15.11 n'enregistre plus.

1. Vérifiez la planification d'exploration existante
2. Exécutez « Default Crawler » depuis « Système » → « Planificateur »
3. Attendez la fin de l'exploration
4. Vérifiez les résultats de recherche

.. warning::

   La réindexation recrée l'index avec le nouveau mapping ; elle échoue donc sur un OpenSearch
   dépourvu du plugin k-NN. Consultez les remarques de l'étape 4.

Mise à niveau de la 15.10 vers la 15.11
=======================================

Les changements de cette section concernent toute mise à niveau vers la 15.11. Si vous partez de la 15.9 ou d'une version antérieure, lisez aussi les sections suivantes.

.. _upgrade-1511-plugins:

Mettre à niveau les plugins en même temps que |Fess|
----------------------------------------------------

Les distributions ZIP, RPM et DEB de |Fess| ne contiennent aucun JAR de plugin : leur mise à niveau ne remplace donc pas les JAR de ``app/WEB-INF/plugin``. Avec le JAR 15.10 de ``fess-webapp-v1-api`` (``/api/v1``), de ``fess-webapp-classic-api`` (``/json``) ou de ``fess-webapp-mcp`` (l'outil ``search`` de ``/mcp``), |Fess| 15.11 démarre, mais leurs recherches échouent avec ``AbstractMethodError``. ``/api/v1`` et ``/json`` répondent ``500``, et l'erreur est écrite dans ``logs/server_0.log``. Avec le JAR 15.10 de ``fess-ds-git``, la tâche d'exploration réussit, mais les fichiers ajoutés ou modifiés ne sont pas indexés (``NoSuchMethodError``), les fichiers renommés sont supprimés de l'index et l'ID de commit enregistré avance malgré tout ; remplacez donc ce plugin avant l'exploration suivante. La première exploration avec le JAR 15.11 réindexe tous les fichiers, y compris ceux qui manquaient. Avec le JAR 15.10 de ``fess-storage-gcs``, les explorations ``gcs://`` qui définissent un ``endpoint`` n'indexent rien et consignent ``NoSuchMethodError`` comme URL en échec, alors que la tâche se termine avec succès.

Exécutez ``bin/fess-setup upgrade plugins`` après la mise à niveau (avec Docker, modifiez les versions indiquées dans ``FESS_PLUGINS`` ; voir :ref:`upgrade-plugin-versions`). Recompilez vos propres plugins qui étendent ``SearchRequestParams``. ``bin/fess-setup check`` signale chaque JAR compilé pour une autre version.

.. _upgrade-1511-rank-fusion-mode:

Définir ``rank.fusion.mode`` pour continuer à chercher avec des vecteurs
------------------------------------------------------------------------

La 15.11 supprime ``content_chunker.search.enabled`` (propriété système) et ``rank.fusion.engine.enabled``
(``fess_config.properties``) ; les deux sont ignorés. Un seul réglage de ``fess_config.properties``,
``rank.fusion.mode``, les remplace. Sa valeur par défaut est ``keyword`` : **une installation dans laquelle la
recherche sémantique était activée ne cherche plus que par mots-clés tant que le mode n'est pas défini**. Un
redémarrage est nécessaire. Avec Docker, ajoutez ``-Dfess.config.rank.fusion.mode=hybrid`` à
``FESS_JAVA_OPTS``.

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - 15.10 ``content_chunker.search.enabled``
     - 15.10 ``rank.fusion.engine.enabled``
     - 15.11 ``rank.fusion.mode``
   * - ``false`` (par défaut)
     - indifférent
     - ``keyword`` (par défaut)
   * - ``true``
     - ``false`` (par défaut)
     - ``hybrid`` (recommandé), ou ``legacy`` pour conserver le même classement
   * - ``true``
     - ``true``
     - ``hybrid``

Au démarrage, |Fess| écrit un avertissement pour un réglage supprimé qui vaut encore ``true``, ainsi que pour
``rank.fusion.mode=legacy``, qui est obsolète. Voir :ref:`rank-fusion-mode` pour les valeurs.

.. _upgrade-1511-bundled-theme-name:

Le thème de recherche fourni s'appelle désormais ``standard``
-------------------------------------------------------------

Le thème de recherche fourni, ``bootstrap`` jusqu'à la 15.10, s'appelle désormais ``standard``. Il se trouve dans ``app/themes/standard/``, et ``GET /api/v2/ui/config`` renvoie ``standard`` comme ``theme.name``, et ``Fess Standard`` comme ``theme.display_name`` et ``site_name``. ``theme.default=bootstrap``, une clé d'hôte virtuel ``bootstrap`` et les URL sous ``/themes/bootstrap/`` continuent de fonctionner : ils sélectionnent le thème ``standard``. Le nom ``bootstrap`` est réservé : un thème de ce nom ne peut donc être ni téléversé ni installé. Un répertoire ``themes/bootstrap/`` resté dans l'installation n'est pas chargé tant qu'un thème ``standard`` existe, et vous pouvez le supprimer (``fess.log`` émet un avertissement à son sujet s'il contient encore son ``theme.yml``). Vérifiez les points suivants avant la mise à niveau.

- Si vous avez modifié sur place des fichiers du thème fourni, ou monté dans un conteneur un répertoire ou un fichier personnel par-dessus ``themes/bootstrap/``, la modification n'est plus utilisée. Copiez le thème sous un nom à vous, ou appliquez la modification à ``themes/standard/``. Une mise à niveau RPM ou DEB supprime les fichiers livrés avec le paquet, modifiés ou non : copiez-les donc avant la mise à niveau.
- Si vous avez un thème personnel nommé ``standard``, sauvegardez-le et renommez-le d'abord : le thème fourni occupe ce répertoire, et une mise à niveau RPM ou DEB écrase les fichiers de même nom.
- Si vous utilisez ``standard`` comme clé d'hôte virtuel, cet hôte affiche le thème fourni même lorsque ``theme.default`` désigne un autre thème. La clé détermine aussi ce que l'hôte recherche et affiche : si vous la renommez, modifiez-la dans les configurations d'exploration, les étiquettes, les tags, les correspondances de clé, les contenus associés et les requêtes associées qui la définissent, puis relancez l'exploration.
- Si ``app/themes`` est un volume qui conserve les fichiers de la version précédente, il ne contient pas de thème ``standard`` et le thème ``bootstrap`` de la 15.10 reste utilisé. Copiez dans le volume le répertoire ``themes/standard/`` de la distribution 15.11.
- Tant que des nœuds 15.10 et 15.11 fonctionnent derrière un même répartiteur de charge, une page servie par un nœud 15.11 reste vide lorsque ses fichiers sont demandés à un nœud 15.10, qui n'a pas ``/themes/standard/``. Maintenez chaque client sur un même nœud (sessions persistantes), ou mettez à niveau tous les nœuds en même temps.

.. _upgrade-1511-themes:

Réinstaller les thèmes
----------------------

La mise à niveau de |Fess| ne met pas à jour un thème que vous avez installé, par exemple l'un de ceux de `fess-themes <https://github.com/codelibs/fess-themes>`__ ; seul le thème livré ``standard`` est fourni avec la distribution. Installez la version pour 15.11 de chacun de ces thèmes (``bin/fess-setup install theme <name>``, ou « Système » → « Thème » → « Installer » avec la version la plus récente de la liste). Un thème 15.10 laissé en place se comporte comme suit.

- Lorsque la réduction des résultats est activée, le lien vers le reste d'un groupe est absent. Tant que ``query.collapse.inner.hits.name`` vaut encore ``similar_docs``, le lien est affiché mais ne restreint pas la recherche (:ref:`upgrade-1511-result-collapsing`).
- Il ne gère pas une session dont le mot de passe doit être changé : après la fermeture de l'étape du nouveau mot de passe ou le rechargement de la page, les recherches échouent alors que la page semble toujours connectée (:ref:`upgrade-1511-password-change`).
- Lorsque le défi anti-bot est activé, la première recherche depuis la page d'accueil se termine par une erreur (:doc:`../config/bot-challenge`).

.. _upgrade-1511-theme-yml:

``theme.yml`` accepte une seule valeur par champ
------------------------------------------------

Un thème dont le ``theme.yml`` donne une liste ou un mappage à un champ tel que ``author``, ou réutilise une liste ou un mappage au moyen d'un alias YAML, n'est plus chargé. ``fess.log`` affiche ``Skipping malformed theme``, et le thème ``standard`` est utilisé si le thème ignoré était le thème par défaut. Une archive ZIP dont le ``theme.yml`` est de cette forme n'est pas installée dans l'écran « Thème ». Remplacez la valeur du champ par une valeur unique. Seul ``supportedLocales`` est une liste.

.. _upgrade-1511-plugin-catalog:

Un catalogue de plugins ne peut pas désigner des fichiers locaux
----------------------------------------------------------------

Dans un catalogue de plugins YAML (une entrée de ``plugin.repositories`` qui se termine par ``.yaml``), l'``url`` de chaque artefact doit commencer par ``http://`` ou ``https://``. Jusqu'à la 15.10, toute autre valeur était lue comme le chemin d'un fichier sur le serveur |Fess|. La 15.11 refuse une telle URL, mais l'écran des plugins et ``POST /api/admin/plugin`` annoncent toujours une réussite ; le seul signe est un avertissement ``Failed to install`` dans ``fess.log``. ``bin/fess-setup`` n'utilise pas ces catalogues, et ``--repository`` avec une URL ``file:`` fonctionne comme auparavant.

Publiez les fichiers JAR en HTTP ou HTTPS, ou téléversez un fichier JAR dans « Fichier Jar » de l'onglet « Local » de la page d'installation des plugins, ce qui fonctionne comme auparavant (supprimez l'ancienne version du plugin dans la liste des plugins installés).

.. _upgrade-1511-crawl-protocols:

Une exploration ne suit que les protocoles de son type de configuration
-----------------------------------------------------------------------

Jusqu'à la 15.10, ``crawler.web.protocols`` (par défaut ``http,https``) et ``crawler.file.protocols`` (par défaut ``file,smb,smb1,ftp``) ne s'appliquaient qu'aux URL et chemins de départ ; une exploration Web pouvait donc aussi suivre un lien ou une redirection vers ``file:``, ``smb:``, ``smb1:`` ou ``ftp:``. En 15.11, une exploration Web ne suit que les protocoles de ``crawler.web.protocols``, et une exploration de fichiers que ceux de ``crawler.file.protocols`` ; dans les deux cas, les protocoles ajoutés par des plugins sont inclus. Les liens d'autres protocoles sont ignorés, ce qui n'est journalisé qu'au niveau DEBUG. Les explorations de magasins de données ne sont pas concernées. Vérifiez les points suivants.

- Si vous indexiez des fichiers à travers les liens d'un site Web, créez pour eux une configuration d'exploration de fichiers.
- L'ajout d'un protocole à ``crawler.web.protocols`` permet aussi aux configurations d'exploration Web de l'utiliser dans leurs URL de départ.
- Si vous avez retiré ``file`` de ``crawler.file.protocols``, les chemins locaux, explorés comme des URL ``file:``, sont désormais ignorés.

.. _upgrade-1511-playwright-auth:

Le robot Playwright n'envoie l'authentification Web qu'aux serveurs configurés
------------------------------------------------------------------------------

Jusqu'à la 15.10, le robot d'exploration Playwright transmettait le nom d'utilisateur et le mot de passe de la première
authentification Web BASIC, DIGEST ou NTLM à tout serveur qui les demandait. Avec le plugin ``fess-crawler-playwright``
15.11, chaque authentification Web n'est transmise qu'au serveur désigné par son nom d'hôte et son port, et toutes
s'appliquent. Si une exploration doit aussi se connecter à un autre hôte ou port, ajoutez une authentification Web pour
celui-ci. Consultez :doc:`../admin/webauth-guide`.

.. _upgrade-1511-ftps:

FTPS vérifie le certificat du serveur et transfère les données par TLS
----------------------------------------------------------------------

Sont concernées les explorations de fichiers de chemins ``ftp://`` qui définissent ``client.isImplicit`` ; le FTP simple ne
change pas. Jusqu'à la 15.10, par défaut, seule la période de validité du certificat était vérifiée, et les listes et fichiers
étaient transférés en clair. La 15.11 vérifie la chaîne de certificats avec le
magasin de confiance de la JVM, exige que le certificat nomme l'hôte du chemin et protège la connexion de données
(``PROT P``). Un serveur qui ne satisfait pas ces contrôles, par exemple avec un certificat auto-signé, ou qui exige la
reprise de session TLS sur les connexions de données, ne peut plus être exploré sans modifier les réglages. Voir
« Paramètres de configuration » dans :doc:`../admin/fileconfig-guide`.

.. _upgrade-1511-playwright-headers:

Le robot Playwright n'envoie les en-têtes de requête qu'au site exploré
-----------------------------------------------------------------------

Avec Chromium (par défaut) et le plugin ``fess-crawler-playwright`` 15.11, les en-têtes de requête d'une exploration Web
(:doc:`../admin/reqheader-guide`) ne sont ajoutés qu'aux requêtes dont le schéma, l'hôte et le port sont ceux de l'URL en
cours d'exploration et, pour une URL ``http`` sur le port 80, aussi à ``https`` sur le port 443 de cet hôte. Jusqu'à la
15.10, le navigateur les envoyait avec toutes les requêtes, y compris celles des images, scripts et cadres d'autres
serveurs.

- Une redirection vers un autre hôte, sous-domaine compris, ne les reçoit plus. Si ``example.com`` redirige vers
  ``www.example.com``, explorez l'URL en ``www``.
- Le robots.txt d'une cible de redirection hors du site exploré est récupéré sans eux, et une réponse
  401 ou 403 y autorise toutes les URLs de cette origine pour le reste de l'exploration.
- Les fenêtres ouvertes par la page et les connexions WebSocket ne les reçoivent pas, et les service workers sont
  contournés tant que des en-têtes sont configurés.

Chaque URL que le robot récupère lui-même les reçoit toujours, quel que soit son hôte. Firefox et WebKit les envoient
toujours avec toutes les requêtes et consignent désormais un avertissement.

.. _upgrade-1511-crawl-limits:

Les fichiers volumineux et les bombes zip suspectées sont indexés
-----------------------------------------------------------------

La 15.10 enregistrait comme URL d'échec, sans les indexer, un fichier ou une page qui dépassait la longueur maximale du contenu, et un document que l'extracteur Tika prenait pour une bombe zip. La 15.11 les indexe avec leurs autorisations : un fichier ou une page qui dépasse la longueur sans son contenu, de sorte qu'il reste trouvable par son nom, et une bombe zip suspectée avec les 1 000 000 premiers caractères de son texte, ou sans contenu lorsqu'ils ne contiennent aucun texte. Elle écrit un avertissement dans le journal du robot (``The content is over the maximum length`` dans le premier cas ; ``The extracted text is truncated because of a suspected zip bomb`` dans le second, ou ``Could not extract a text`` lorsqu'aucun texte n'est conservé). Un sitemap qui dépasse la limite reste un échec. Le changement de la limite de taille ne concerne pas les explorations de magasins de données. Le contrôle plus strict des bombes zip décrit ci-dessous s'applique aussi à elles, et une exploration de magasin de données conserve le début du texte de la même façon. Avec ``crawler.ignore.zip.bomb.exception=false`` ou ``crawler.ignore.content.exception=false``, elle traite une suspicion de bombe zip comme son plugin traite un échec d'extraction.

- Pour les enregistrer de nouveau comme URL d'échec dans les explorations Web et de fichiers, définissez ``crawler.ignore.max.content.length.exception=false`` ou ``crawler.ignore.zip.bomb.exception=false`` dans ``fess_config.properties``.
- Le contrôle des bombes zip est plus strict. La 15.10 ne prenait un texte de plus de 10 000 000 de caractères pour une bombe zip que s'il faisait aussi plus de 100 fois la taille du fichier ; la 15.11 le fait dès qu'il fait plus de 2 fois cette taille, de sorte qu'une archive ou un document Office ordinaire de grande taille peut être indexé avec seulement le début de son texte. Définissez ``crawler.document.tika.max.compression.ratio=100`` pour reprendre tout son texte comme la 15.10 (cela demande davantage de heap pour le robot).
- Les limites peuvent désormais se définir dans ``fess_config.properties`` (voir :doc:`../config/crawler-basic`). Si vous conservez votre propre copie de ``crawler/contentlength.xml``, ``crawler_opensearch+dataService.xml`` ou ``crawler/extractor+tikaExtractor.xml`` dans ``app/WEB-INF/classes``, prenez le fichier de la 15.11 et définissez vos valeurs avec ces clés : une copie faite pour la 15.10 ne les lit pas.
- Une URL qui a atteint le « Seuil de nombre d'échecs » de l'écran « Général » est toujours ignorée. Supprimez les URL d'échec de ces fichiers pour les explorer de nouveau.
- Un document indexé n'est relu que lorsque le fichier change. Après avoir modifié une limite, lancez une exploration une fois avec « Vérifier la dernière modification » de l'écran « Général » désactivé.

.. _upgrade-1511-password-change:

Une connexion avec le mot de passe initial ne permet que de le changer
----------------------------------------------------------------------

Jusqu'à la 15.10, une connexion avec un mot de passe figurant dans ``password.invalid.admin.passwords`` (par défaut ``admin`` pour l'utilisateur ``admin``) demandait un nouveau mot de passe, mais la connexion était déjà établie et l'interface d'administration comme ``/api/v2`` restaient utilisables sans le changer. En 15.11, une session qu'un utilisateur local ouvre avec un tel mot de passe, sur la page de connexion ou par ``POST /api/v2/auth/login``, ne peut que changer le mot de passe tant qu'il n'a pas été changé. L'interface d'administration et les autres pages sont redirigées vers l'écran de changement de mot de passe, et ``/api/v2`` répond ``403 password_change_required`` (voir :ref:`api-password-change-required` pour les points de terminaison qui restent disponibles). Les API web fournies par des plugins (comme ``/api/v1``, ``/json``, ``/suggest`` et ``/mcp``) répondent elles aussi ``403 password_change_required`` à une telle session. Les requêtes sans session, par exemple les appels à l'API d'administration et les autres requêtes qui n'utilisent qu'un jeton d'accès, ne sont pas concernées. Les utilisateurs LDAP et SSO ne sont pas concernés. Un ``password.invalid.admin.passwords`` vide désactive la vérification.

Si un script utilise une session ouverte avec le mot de passe initial, changez d'abord le mot de passe. Pour une nouvelle installation, vous pouvez aussi exécuter ``bin/fess-setup init`` ou définir ``index.user.initial_password`` (également possible avec la variable d'environnement ``FESS_CONFIG_INDEX_USER_INITIAL_PASSWORD``) avant le premier démarrage, qui crée l'utilisateur ``admin``.

Tant que l'utilisateur ``admin`` a encore un mot de passe de la liste, |Fess| écrit un avertissement dans ``fess.log`` au démarrage. Connectez-vous en tant que ``admin`` et définissez un nouveau mot de passe, ou changez-le depuis l'écran « Utilisateur » avec un autre compte administrateur.

Une session ouverte avant la mise à niveau n'est pas restreinte, même si elle a été ouverte avec un tel mot de passe. Tant que des nœuds 15.10 et 15.11 fonctionnent ensemble, un nœud 15.10 n'applique pas la restriction, et une session enregistrée par un nœud 15.10 n'est plus restreinte. Changez le mot de passe de ces comptes après la mise à niveau.

.. _upgrade-1511-classic-login:

Le plugin classic API respecte login.required
---------------------------------------------

Tant que ``login.required`` est activé, ``/json`` et ``/suggest`` du plugin classic API (``fess-webapp-classic-api``) répondent ``401`` à un appelant non connecté, comme ``/api/v1`` et ``/api/v2`` ; le ping reste servi. Un jeton d'accès valide permet toujours la recherche, le scroll, les étiquettes, les mots populaires et les suggestions, et les favoris exigent un utilisateur connecté. Mettez le plugin à jour vers sa version 15.11 pour obtenir ce comportement.

.. _upgrade-1511-result-collapsing:

Réduction des résultats : hôte et nouveaux noms
--------------------------------------------------------

« Réduire les résultats en double » de l'écran Général (``result.collapsed``) n'est plus un interrupteur marche/arrêt, mais prend l'une des valeurs ``none``, ``minhash`` (contenu similaire, l'ancien « activé ») et ``host``. Une valeur ``true`` ou ``on`` enregistrée est lue comme ``minhash`` et ``false`` comme ``none`` : rien n'est à modifier. ``host`` ne nécessite aucun plugin et peut donc aussi être choisi lorsque ``search_engine.type`` vaut ``vanilla`` ou ``aws`` (``minhash`` n'y est pas utilisable). Avec ``host``, ``record_count``, le nombre de pages et le nombre de résultats du journal de recherche comptent les hôtes, et non les documents. L'API d'administration (``result_collapsed`` de ``/api/admin/general``) renvoie le nom du type au lieu de ``true`` / ``false`` (les deux formes sont acceptées en entrée).

Si vous avez votre propre client ou thème, modifiez les noms suivants. Les anciens noms ne sont plus lus. Le thème fourni utilise les nouveaux noms.

.. list-table::
   :header-rows: 1

   * - Jusqu'à la 15.10
     - 15.11
   * - ``similar_docs_count`` dans la réponse
     - ``collapsed_docs_count``
   * - ``similar_docs_hash`` dans la réponse
     - ``collapsed_docs_group``
   * - Paramètre de recherche ``sdh``
     - ``collapse_group``

La valeur par défaut de ``query.collapse.inner.hits.name``, le préfixe de ces clés de réponse, est passée de ``similar_docs`` à ``collapsed_docs``. Une valeur définie dans ``fess_config.properties`` est conservée, et les clés gardent ce préfixe. Le thème fourni ne lit que ``collapsed_docs_*`` : si ``query.collapse.inner.hits.name=similar_docs`` y figure encore, remplacez-le par ``collapsed_docs``.

Lorsque vous modifiez ce réglage en 15.11, il est enregistré sous un nom de type tel que ``minhash``. La 15.10 lit ces noms comme désactivé ; la réduction est donc désactivée si vous revenez à la 15.10.

.. _upgrade-1511-long-address:

Une adresse de recherche trop longue reçoit un 414
--------------------------------------------------

Avec le Tomcat fourni par la 15.11, une ligne de requête plus longue que ``tomcat.maxHttpHeaderSize`` (8 Ko par défaut) reçoit ``414 URI Too Long`` ; la 15.10 répondait ``400 Bad Request``. Adaptez une supervision ou un client qui attend ``400``. Un en-tête de requête trop long reçoit toujours ``400``.

.. _upgrade-1511-carried-over-config:

Configuration reprise de la 15.10
---------------------------------

Un ``fess_config.properties`` repris de la 15.10 (copié lors de la procédure ZIP, ou un ``/etc/fess/fess_config.properties`` modifié qu'une mise à niveau RPM ou DEB conserve) ne contient pas les clés suivantes, ajoutées par la 15.11.

- ``api.summary.rate.limit.per.user.per.minute``, ``api.summary.stream.keepalive.interval.ms``
- ``api.suggest.max.languages``, ``api.suggest.max.terms``
- ``crawler.data.max.bytes``, ``crawler.document.max.content.length``, ``crawler.document.max.content.length.mimetypes``, ``crawler.document.tika.max.compression.ratio``, ``crawler.document.tika.max.text.bytes``, ``crawler.document.tika.max.uncompression.size``, ``crawler.ignore.max.content.length.exception``, ``crawler.ignore.zip.bomb.exception`` (voir :ref:`upgrade-1511-crawl-limits`)
- ``bot.challenge.enabled``, ``bot.challenge.exempt.ips``, ``bot.challenge.exempt.user.agents``, ``bot.challenge.paths``, ``bot.challenge.pow.difficulty.bits``, ``bot.challenge.secret``, ``bot.challenge.ttl.seconds`` (voir :doc:`../config/bot-challenge`)
- ``rag.summary.cache.max.entries``, ``rag.summary.cache.ttl.seconds``, ``rag.summary.circuit.breaker.seconds``, ``rag.summary.context.max.chars``, ``rag.summary.context.max.documents``, ``rag.summary.enabled``, ``rag.summary.log.enabled``, ``rag.summary.max.tokens``, ``rag.summary.rate.limit.notice.enabled`` (voir :ref:`rag-summary`)
- ``theme.api.login.rate.limit.idle.window.seconds``, ``theme.api.login.rate.limit.sweep.interval.seconds``
- ``rank.fusion.mode`` (voir :ref:`upgrade-1511-rank-fusion-mode`)
- ``rate.limit.ipv6.prefix.length``
- ``search_engine.http.connection_timeout``, ``search_engine.http.socket_timeout``
- ``thumbnail.html.image.max.pixels`` (voir :doc:`../config/crawler-thumbnail`)

La 15.11 utilise pour chacune la valeur qu'elle livre et écrit un avertissement à la première lecture de la clé, une fois par clé. L'avertissement va dans le journal du processus qui lit la clé : ``fess.log`` pour l'application Web et, par exemple, ``fess-crawler.log`` pour une exploration. Rien n'est cassé ; pour faire cesser les avertissements, ajoutez les clés du fichier de la 15.11.

La valeur livrée de ``query.collapse.inner.hits.name`` a également changé. Un fichier repris conserve ``similar_docs`` ; remplacez-la par ``collapsed_docs`` (voir :ref:`upgrade-1511-result-collapsing`).

La valeur livrée de ``index.export.exclude.fields`` a également changé. Avec un fichier repris, la tâche Index Export écrit les vecteurs des fragments dans ses fichiers ; ajoutez ``content_chunk_vector`` à la valeur.

La valeur livrée de ``app.encrypt.property.pattern`` a également changé : elle commence désormais par ``(?i)``, de sorte qu'elle correspond aux noms de paramètre sans tenir compte de la casse. Un fichier repris conserve l'ancienne valeur, et des paramètres tels que ``client.proxyPassword`` et ``client.secretKey`` sont alors toujours enregistrés en clair. Définissez ``app.encrypt.property.pattern=(?i).*password|.*passphrase|.*key|.*token|.*secret``, redémarrez |Fess|, puis enregistrez de nouveau chaque configuration d'exploration ou d'authentification qui possède un tel paramètre pour chiffrer les valeurs enregistrées par la 15.10.

.. _upgrade-1511-ai-summary:

Résumé IA (expérimental)
------------------------

Le résumé IA est une nouvelle fonctionnalité expérimentale de la 15.11, désactivée par défaut. ``POST /api/v2/search/summary`` renvoie un court résumé des premiers résultats d'une recherche. Seul un thème qui le prend en charge peut afficher le résumé : le thème ``standard`` fourni ne le prend pas en charge, le thème ``helpdesk`` du dépôt `fess-themes <https://github.com/codelibs/fess-themes>`__ (15.11.6 ou ultérieur) oui. Il nécessite ``rag.summary.enabled=true`` et un plugin LLM (``rag.llm.name``), mais pas ``rag.chat.enabled``. Tant qu'il est désactivé, le point de terminaison répond ``400`` ``invalid_request`` et ``features.ai_summary_enabled`` de ``GET /api/v2/ui/config`` vaut ``false``. Tant qu'il est activé, un avertissement est écrit dans ``fess.log`` au démarrage. Voir :ref:`rag-summary` et :doc:`../api/api-summary`.

Le résumé IA est une fonctionnalité distincte du mode de recherche IA (le chat) : ses appels au LLM utilisent les paramètres du type de prompt ``searchsummary`` du plugin LLM (``rag.llm.<name>.searchsummary.*``), et non le type de prompt ``summary`` du chat ; utilisez donc les plugins LLM de la version 15.11, qui lui donnent ses valeurs par défaut. ``rag.chat.permissions`` et ``rag.chat.labels`` ne s'y appliquent pas. Son utilisation est enregistrée sauf si ``rag.summary.log.enabled=false``, et s'affiche dans l'onglet « Résumé IA » de l'écran du journal de recherche.

Lorsque le résumé IA est limité en débit, par le LLM ou par ``api.summary.rate.limit.per.user.per.minute``, ``features.ai_summary_rate_limit_notice`` de ``GET /api/v2/ui/config`` demande au thème d'indiquer que le résumé est indisponible au lieu de simplement le masquer. Le thème ``helpdesk`` le fait. Définissez ``rag.summary.rate.limit.notice.enabled=false`` pour que le résumé reste masqué. Voir :doc:`../api/api-uiconfig`.

.. _upgrade-1511-deny-labels:

``(deny)`` masque les étiquettes et les tags
--------------------------------------------

Jusqu'à la 15.10, la liste des étiquettes et les tags utilisateur ignoraient les entrées ``(deny)`` de leurs permissions. En 15.11, un utilisateur, un groupe ou un rôle refusé n'obtient plus l'étiquette, ni un tag qui appartient à un autre utilisateur (le propriétaire le voit toujours). Refuser le rôle de partage (``{role}guest`` par défaut) masque un tag à tous, sauf à son propriétaire. Tant que les groupes d'un utilisateur de l'annuaire ne sont pas résolus, une étiquette ou un tag qui comporte une entrée ``(deny)`` n'est pas affiché. Supprimez l'entrée ``(deny)`` des permissions de l'étiquette ou du tag s'il doit rester affiché.

.. _upgrade-1511-chat-errors:

Statut des erreurs du LLM dans l'API de chat
--------------------------------------------

``POST /api/v2/chat`` répond à un échec du LLM avec un statut dédié. Jusqu'à la 15.10, tous ces échecs donnaient ``500`` ``internal_error``. La 15.11 répond ``503`` ``service_unavailable`` lorsque le LLM limite le débit, est injoignable ou trop lent, refuse les identifiants, n'a pas le modèle ou n'est pas disponible, et ``error.details.error_code`` contient le code d'erreur du LLM. Un client qui ne traitait que l'échec ``500`` doit aussi traiter ``503``. Voir :doc:`../api/api-chat`.

.. _upgrade-1511-too-long-search-parameters:

Un ``collapse_group`` ou un ``track_total_hits`` trop long est une requête non valide
-------------------------------------------------------------------------------------

``GET /api/v2/search`` répond ``400`` ``invalid_request`` à un ``collapse_group`` plus long que ``api.param.max.length`` et à un ``track_total_hits`` de plus de 100 caractères. Voir :doc:`../api/api-search`.

.. _upgrade-1511-badword-length:

Les mots interdits sont limités à 120 caractères
------------------------------------------------

L'écran des mots interdits et l'API d'administration refusent un mot plus long, et un téléversement CSV l'ignore en écrivant un avertissement.

Mise à niveau de 15.9 vers 15.11
================================

Les modifications de cette section concernent les mises à niveau vers 15.11 depuis la version 15.9 ou une version antérieure. Si vous venez de la version 15.8 ou d'une version antérieure, lisez aussi la section « Mise à niveau de 15.8 vers 15.11 » qui suit.

.. _upgrade-1510-client-ip:

Adresse IP du client enregistrée dans les journaux
--------------------------------------------------

Jusqu'à la 15.9, le champ ``ip`` du journal d'audit et le champ ``clientIp`` du journal de recherche enregistraient telle quelle la valeur de l'en-tête ``X-Forwarded-For`` de la requête, quelle que soit l'origine de celle-ci. Si l'en-tête contenait plusieurs adresses, toutes étaient enregistrées, et un client pouvait envoyer n'importe quelle valeur.
La 15.11 détermine l'adresse selon les mêmes règles que la limitation de débit (:doc:`../config/rate-limiting`). ``X-Forwarded-For`` (toutes les lignes, s'il est réparti sur plusieurs lignes d'en-tête) et ``X-Real-IP`` ne sont utilisés que si la source de la requête figure dans ``rate.limit.trusted.proxies`` (valeur par défaut ``127.0.0.1,::1``). ``X-Forwarded-For`` est lu à partir de la droite, et la première adresse qui n'est pas celle d'un proxy de confiance est enregistrée. Sinon, l'adresse de la source est enregistrée. Ces règles s'appliquent même si ``rate.limit.enabled`` vaut ``false``.

Derrière un proxy inverse absent de ``rate.limit.trusted.proxies``, toutes les requêtes sont enregistrées avec l'adresse du proxy. Pour enregistrer l'adresse du client d'origine, ajoutez l'adresse du proxy à ``rate.limit.trusted.proxies``.

Si une requête provenant d'une adresse absente de ``rate.limit.trusted.proxies`` contient ``X-Forwarded-For`` ou ``X-Real-IP``, la 15.11 écrit dans ``fess.log`` un avertissement qui indique l'adresse de la source et ``rate.limit.trusted.proxies``. L'avertissement n'est écrit qu'une fois après le démarrage, et non pour chaque requête ; il n'indique donc que la première adresse concernée, et il ne contient pas la valeur de l'en-tête. L'en-tête est toujours ignoré : seul le journal change. Comme le formulaire de connexion utilise les mêmes limites (voir « Limite de tentatives du formulaire de connexion » plus bas), tous les clients derrière un tel proxy sont comptés comme une seule adresse, et dès que les échecs de connexion atteignent la limite, les connexions de tous sont refusées. Si vous voyez cet avertissement, ajoutez l'adresse du proxy à ``rate.limit.trusted.proxies``.

.. _upgrade-1510-cipher-key:

Vérification de ``app.cipher.key``
----------------------------------

Si ``app.cipher.key`` est vide, la 15.11 interrompt le démarrage et écrit dans ``fess.log`` une erreur qui nomme la clé ``app.cipher.key``. Définissez une clé de 16, 24 ou 32 caractères, ou exécutez ``bin/fess-setup init`` avant le premier démarrage.
Si elle conserve la valeur fournie dans ``fess_config.properties`` (``___change__me___``), le démarrage se poursuit et la 15.11 écrit un avertissement dans ``fess.log``. Les processus de tâches tels que le robot d'exploration n'en écrivent pas.
Cette clé chiffre des valeurs telles que les mots de passe enregistrés dans les configurations d'exploration et de magasin de données, et la valeur fournie est publique. |Fess| ne modifie pas la clé automatiquement. Après modification, les valeurs chiffrées avec l'ancienne clé ne peuvent plus être déchiffrées ; définissez-la donc avant la mise en exploitation.

La 15.11 interrompt aussi le démarrage lorsque la clé n'a pas la bonne longueur. Avec ``app.cipher.algorithm=aes`` (la valeur fournie ; toute valeur autre que ``blowfish``, ``des`` et ``rsa`` sélectionne également AES), la clé doit faire 16, 24 ou 32 octets. L'erreur nomme ``app.cipher.key`` et sa longueur en octets. Jusqu'à la 15.9, |Fess| démarrait avec une telle clé, puis le chiffrement et le déchiffrement échouaient avec des erreurs telles que ``Invalid AES key length``. Si |Fess| ne démarre pas pour cette raison :

- Si vous aviez modifié la clé à partir d'une clé de longueur valide, redéfinissez cette clé. Les valeurs enregistrées qui commencent par ``{cipher}`` redeviennent lisibles.
- S'il n'existe pas de telle clé (elle est perdue, ou |Fess| n'a jamais fonctionné avec une clé de longueur valide), définissez une nouvelle clé de 16, 24 ou 32 caractères ASCII et saisissez à nouveau les valeurs chiffrées (voir la description de ``app.cipher.key`` dans :ref:`upgrade-159-carried-over-config`).
- Ne tronquez pas et ne complétez pas l'ancienne valeur pour obtenir une longueur valide. C'est une autre clé, qui ne peut pas lire ce qu'une clé précédente a enregistré.

.. _upgrade-1510-carried-over-config:

Configuration reprise de 15.9
-----------------------------

La procédure ZIP de l'étape 3 copie ``fess_config.properties`` depuis l'ancienne installation, et une mise à niveau RPM ou DEB conserve un ``/etc/fess/fess_config.properties`` que vous avez modifié. La version 15.11 fonctionne alors avec les valeurs de 15.9, y compris pour les clés dont la valeur livrée a changé dans 15.11. Les clés suivantes de ``fess_config.properties`` ont dans 15.11 une valeur différente de celle de 15.9.0.

.. list-table::
   :header-rows: 1

   * - Clé
     - 15.9.0
     - 15.11
     - Effet de la conservation de la valeur de 15.9
   * - ``crawler.failure.url.status.codes``
     - ``404,403,410,401``
     - ``404,403,410,401,5xx``
     - Une page qui répond avec un statut HTTP 5xx, comme 500, n'est pas enregistrée comme URL d'échec (voir « URL d'échec : HTTP 5xx et bombes zip suspectées » plus bas). Ajoutez ``5xx``. Un fichier de 15.8.0 contient ``404,403,410``.
   * - ``crawler.metadata.content.excludes``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,X-FESS.*``
     - ``resourceName,X-Parsed-By,Content-Encoding.*,Content-Type.*,X-TIKA.*,tk:.*,X-FESS.*,Content-Length``
     - Aucun. La version 15.11 supprime les noms qui commencent par ``tk:``, ``X-TIKA:`` ou ``zip:`` et n'ajoute pas ``Content-Length`` au contenu, que la liste les mentionne ou non (voir « Noms de métadonnées » et « ``Content-Length`` n'est plus ajouté au contenu » plus bas).
   * - ``crawler.document.html.pruned.tags``
     - ``noscript,script,style,header,footer,aside,nav,a[rel=nofollow]``
     - ``noscript,script,style,template,header,footer,aside,nav,a[rel=nofollow]``
     - Avec la valeur de 15.11, le contenu d'un élément ``<template>`` ne fait plus partie du texte indexé d'une page HTML. Avec la valeur de 15.9 conservée, il est indexé comme avant. Ajoutez ``template`` pour adopter le nouveau comportement ; les documents déjà indexés ne changent que lorsqu'ils sont explorés de nouveau.
   * - ``query.collapse.inner.hits.name``
     - ``similar_docs``
     - ``collapsed_docs``
     - Les clés de réponse restent ``similar_docs_*``. Le thème fourni ne lit que ``collapsed_docs_*`` : le nombre de documents réduits n'est donc pas affiché. Remplacez la valeur par ``collapsed_docs``.
   * - ``online.help.name.sereq``
     - ``sereq``
     - ``esreq``
     - L'icône d'aide de l'écran « Requête à OpenSearch » (``/admin/sereq/``) ouvre ``sereq-guide.html``, qui n'existe pas. Utilisez ``esreq``, le nom du guide de cet écran.
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*passphrase|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - Un paramètre tel que ``client.proxyPassword`` ou ``client.secretKey`` est enregistré en clair. Définissez la valeur de la 15.11 et enregistrez de nouveau le réglage qui contient le paramètre.
   * - ``index.export.exclude.fields``
     - ``cache,tag``
     - ``cache,tag,content_chunk_vector``
     - Les fichiers qu'écrit la tâche Index Export contiennent les vecteurs des fragments (``content_chunk_vector``). Ajoutez ``content_chunk_vector`` à la valeur.

Des clés ont aussi été ajoutées à ``fess_config.properties`` après la 15.9. La 15.10 a ajouté ``api.search.similar``, ``api.search.similar.rate.limit.per.minute``, ``authentication.local.username.policy``, ``crawler.document.ocr.pdf.max.size``, ``crawler.metadata.content.image.includes``, ``crawler.progress.interval``, ``job.stop.processes.on.shutdown``, ``passkey.enabled``, ``passkey.origins``, ``passkey.rp.id``, ``passkey.rp.name``, ``password.changed.check.interval``, ``query.boost.fuzzy.cjk.enabled``, ``query.boost.fuzzy.digit.enabled``, ``search.result.link.schemes`` et ``thumbnail.fetch.other.host.enabled``. Les clés ajoutées par la 15.11 sont énumérées dans :ref:`upgrade-1511-carried-over-config`. Un fichier repris de 15.9 n'en contient aucune ; 15.11 utilise donc la valeur qu'elle livre pour chacune d'elles et écrit un avertissement à la première lecture de la clé, une fois par clé. L'avertissement va dans le journal du processus qui lit la clé : ``fess.log`` pour l'application Web et, par exemple, ``fess-crawler.log`` pour une exploration. Une clé dont rien ne se sert dans votre configuration (par exemple ``passkey.rp.id``, ``passkey.origins`` et ``passkey.rp.name`` tant que les clés d'accès sont désactivées) ne provoque pas d'avertissement. Rien ne casse ; ajoutez les clés du fichier de 15.11 pour supprimer les avertissements.

.. _upgrade-1510-failure-url:

URL d'échec : HTTP 5xx et bombes zip suspectées
------------------------------------------------

Jusqu'à 15.9, une page qui répondait avec HTTP 500 n'était ni indexée ni enregistrée comme URL d'échec, car la valeur par défaut de ``crawler.failure.url.status.codes`` était ``404,403,410,401``. La version 15.10 ajoute ``5xx``, qui représente tous les statuts de 500 à 599 ; une telle URL apparaît donc sous « Informations système » → « URL d'échec » (voir :doc:`../admin/failureurl-guide` et :doc:`../config/crawler-advanced`). Un 503 est enregistré une fois que le robot d'exploration a renoncé à le réessayer.

Un ``fess_config.properties`` repris de 15.9 contient encore l'ancienne liste, et une page qui répond avec HTTP 500 n'est alors toujours pas enregistrée. Ajoutez ``5xx`` à la liste, ou comparez le fichier avec celui de 15.11, puis redémarrez |Fess|. Une liste que vous avez définie vous-même n'est pas modifiée par la mise à niveau ; ajoutez-y aussi ``5xx`` si vous voulez que ces pages soient enregistrées. Les versions 15.9 et antérieures lisent chaque entrée de la liste comme un nombre et ne peuvent pas lire ``5xx`` ; supprimez donc l'entrée avant un retour en arrière (voir l'avertissement de :ref:`Procédure de retour arrière <upgrade-1510-rollback-5xx>`).

La 15.10 faisait aussi d'un document que l'extracteur Tika rejetait comme une bombe zip suspectée une URL d'échec non indexée. Ce n'est plus le cas en 15.11 : avec les réglages par défaut, un tel document est indexé avec les 1 000 000 premiers caractères de son texte, ou sans contenu lorsqu'ils ne contiennent aucun texte, aucune URL d'échec n'est enregistrée et un avertissement est écrit dans le journal du robot. Avec ``crawler.ignore.zip.bomb.exception=false``, ou avec ``crawler.ignore.content.exception=false``, il est enregistré comme URL d'échec et n'est pas indexé. L'extracteur prend un document pour une bombe zip lorsque son texte extrait dépasse ``crawler.document.tika.max.uncompression.size`` (10 000 000 de caractères) et est en outre plus de ``crawler.document.tika.max.compression.ratio`` (2) fois plus long que la taille du fichier en octets. Les deux limites sont désormais des clés de ``fess_config.properties``, et non des propriétés de ``crawler/extractor+tikaExtractor.xml`` ; voir :ref:`upgrade-1511-crawl-limits`.

.. _upgrade-1510-robots-txt:

Request-rate et Visit-time dans robots.txt
------------------------------------------

Jusqu'à la version 15.9, les lignes ``Request-rate`` et ``Visit-time`` d'un robots.txt étaient ignorées. La version 15.11 les respecte tant que le traitement de robots.txt est activé (``crawler.ignore.robots.txt`` vaut ``false``, la valeur par défaut). Un site qui déclare ``Request-rate`` est désormais cadencé : |Fess| attend l'intervalle que le débit implique (60 secondes au plus) avant l'URL suivante de cette origine, si bien que l'exploration de ce site peut durer plus longtemps. Un site qui déclare ``Visit-time`` n'est exploré que pendant cette plage horaire (UTC) : une URL de cette origine retirée de la file en dehors de la plage est ignorée, n'est pas réessayée dans la même exploration et n'est pas enregistrée comme URL d'échec. Une tâche d'exploration qui ne s'exécute jamais dans la plage n'actualise pas les documents de ce site, et avec le réglage par défaut « Supprimer les anciens documents » (``day.for.cleanup``, 3 jours) ils expirent environ 3 jours après la dernière exploration qui les a atteints. Planifiez la tâche d'exploration dans la plage. Aucun réglage ne désactive ``Request-rate`` ou ``Visit-time`` seul ; ``crawler.ignore.robots.txt=true`` désactive tout le traitement de robots.txt. Pour les détails, voir :doc:`../config/rate-limiting`.

.. _upgrade-1510-removed-pages-robots:

Pages supprimées et directives robots
-------------------------------------

- Une page qui répond ``410 Gone`` lors d'une nouvelle exploration est retirée de l'index, comme une page qui répond ``404``. Jusqu'à 15.9, son document restait dans l'index jusqu'à son expiration (« Supprimer les anciens documents ») et l'URL était enregistrée comme URL d'échec.
- Un document sans date de dernière modification (le site n'envoie pas d'en-tête ``Last-Modified``) est retiré de l'index lorsque sa page répond ``404`` ou ``410`` lors d'une nouvelle exploration. Jusqu'à 15.9, un tel document restait trouvable jusqu'à son expiration. Il en va désormais de même lorsque la requête HEAD ne permet pas de décider, par exemple quand le serveur y répond ``405``.
- Une réponse ``404`` ou ``410`` qui retire un document n'est pas enregistrée comme URL d'échec. Une réponse ``404`` ou ``410`` pour une URL qui n'a pas de document dans l'index l'est toujours.

Ces trois changements s'appliquent aux URL HTTP/HTTPS tant que « Vérifier la dernière modification » est activé (par défaut ; voir :doc:`../admin/general-guide`).

- Un document qui n'est pas du HTML, comme un PDF ou un fichier Office, n'est pas indexé lorsque son en-tête de réponse ``X-Robots-Tag`` indique ``noindex`` ou ``none``. Jusqu'à 15.9, seules les pages HTML étaient vérifiées. L'exploration ne supprime pas une copie indexée auparavant ; supprimez-la dans la liste de recherche (interface d'administration).
- La balise meta robots et l'en-tête ``X-Robots-Tag`` sont lus directive par directive. Jusqu'à 15.9, on cherchait le texte ``none``, ``noindex`` et ``nofollow`` dans la valeur : une page avec ``max-image-preview:none`` n'était pas indexée et ses liens n'étaient pas suivis, et une règle pour un autre robot comme ``googlebot: noindex`` s'appliquait à |Fess|. Les deux sont désormais ignorées.

``crawler.ignore.robots.tags=true``, ou ``config.ignore.robots.tags=true`` dans les « Paramètres de configuration » d'une configuration d'exploration, désactive les deux changements liés aux robots, comme pour le HTML. Pour la lecture de la valeur, voir :doc:`../config/crawler-basic`.

.. _upgrade-1510-user-agent:

Agent utilisateur enregistré par l'écran Général
------------------------------------------------

L'agent utilisateur par défaut du robot d'exploration contient la version de |Fess| (``Mozilla/5.0 (compatible; Fess/<version>; +http://fess.codelibs.org/bot.html)``). Si vous avez enregistré « Système » → « Général » dans l'interface d'administration en 15.8 ou 15.9, la chaîne affichée dans le champ « User Agent » a été enregistrée comme ``crawling.user.agent`` dans ``system.properties``, et une valeur enregistrée l'emporte sur la valeur par défaut. Après la mise à niveau, le robot d'exploration continue donc de s'annoncer avec la version enregistrée, et non avec 15.11.

Pour utiliser la nouvelle valeur par défaut, supprimez la ligne ``crawling.user.agent`` de ``system.properties`` (``app/WEB-INF/conf/`` du paquet ZIP, ``/etc/fess/`` du paquet RPM/DEB), ou videz le champ « User Agent » de l'écran Général et enregistrez-le (un champ vide supprime la clé). Si vous enregistrez l'écran sans vider le champ, l'ancienne valeur est réécrite. Cela vaut partout où ``system.properties`` est repris dans 15.11, par exemple dans les procédures ZIP, RPM/DEB et Docker si vous conservez le fichier.

.. _upgrade-1510-link-schemes:

Schémas des liens des résultats de recherche
--------------------------------------------

La 15.11 détermine les schémas qu'un lien de résultat de recherche et une redirection ``/go/`` peuvent utiliser avec ``search.result.link.schemes`` dans ``fess_config.properties``. La valeur par défaut est identique aux schémas que l'écran de recherche fourni (le thème ``bootstrap``) autorisait dans une liste fixe jusqu'à la 15.9.

::

    search.result.link.schemes=http,https,ftp,ftps,file,smb,smb1,storage,s3,gcs

Un résultat de recherche dont l'URL a un schéma absent de la liste ne devient pas un lien. ``/go/`` répond ``404`` pour un document dont l'URL, après les mappages de chemin « Affichage », a un schéma absent de la liste (un avertissement est écrit dans ``fess.log``). Jusqu'à la 15.9, ``/go/`` redirigeait vers un schéma qui vous est propre (comme ``hammerspoon://``) produit par un mappage de chemin « Affichage ». Si vous utilisez un tel schéma, ajoutez-le à ``search.result.link.schemes`` sans les deux-points. N'ajoutez pas ``javascript``, ``data`` ni ``vbscript``. Une valeur vide n'autorise aucun schéma. Pour le format et le comportement, voir :ref:`search-result-link-schemes`.

.. _upgrade-1510-session-index:

L'index ``fess_config.session`` pour les sessions
-------------------------------------------------

La 15.10 ajoute un magasin optionnel qui conserve les sessions HTTP dans le moteur de recherche, afin que plusieurs nœuds |Fess| puissent les partager. Il n'est actif que si la variable d'environnement ``FESS_SESSION_STORE`` vaut ``opensearch`` sur le nœud ; sans elle, chaque nœud conserve ses sessions en mémoire comme avant (voir :doc:`../config/session-store`).

Même lorsque le magasin est désactivé, |Fess| crée au démarrage l'index ``fess_config.session`` s'il n'existe pas. La 15.11 le crée hors de l'alias ``fess_config``, qui compte donc 26 index, comme dans la 15.9. Un index créé par la 15.10 reste dans l'alias, qui en compte alors 27. Dans les deux cas, l'index est exclu de l'export de sauvegarde ; ``fess_config.bulk`` ne contient donc aucun enregistrement de session, même lorsque des sessions sont stockées.

.. _upgrade-1510-passkey:

L'index ``fess_user.passkey`` pour les clés d'accès
---------------------------------------------------

La 15.10 ajoute la connexion d'un utilisateur local avec une clé d'accès (WebAuthn). Elle est désactivée par défaut ; voir :doc:`../config/security-passkey` pour les paramètres.

Même lorsque la fonctionnalité est désactivée, |Fess| crée au démarrage le nouvel index ``fess_user.passkey``, car la suppression, la création et le renommage d'un utilisateur ainsi que la page de détails de l'utilisateur de l'écran d'administration l'utilisent. Si |Fess| n'est pas autorisé à créer des index, créez ``fess_user.passkey`` avant la mise à niveau à partir de ``fess_indices/fess_user.passkey.json`` et ``fess_indices/fess_user.passkey/passkey.json`` (le préfixe est ``index.user.index``, ``fess_user`` par défaut). L'index ne rejoint pas l'alias ``fess_user`` ; les clés d'accès ne figurent donc pas dans la sauvegarde ``fess_user.bulk``. Après une restauration, les utilisateurs réenregistrent leurs clés d'accès.

.. _upgrade-1510-libraries:

Bibliothèques de l'écran d'administration et des thèmes
-------------------------------------------------------

L'écran d'administration de la 15.11 n'embarque plus Bootstrap, AdminLTE, jQuery, Popper, moment.js, les sélecteurs de date et d'heure ni le validateur de formulaires. Il utilise ses propres ``css/admin/admin.css`` et ``js/admin/admin.js`` (JavaScript pur) ainsi que Font Awesome 7 Free, et suit le réglage sombre ou clair du système d'exploitation. Rien ne change dans les données ni dans les paramètres. Si vous avez ajouté une page d'administration, un ajustement de thème ou un script qui s'appuie sur une bibliothèque supprimée, modifiez-le : ``$``, ``jQuery``, ``moment``, ``.modal()``, ``.tooltip()``, ``.daterangepicker()`` et ``.timepicker()`` ne sont pas définis dans les pages d'administration. Les attributs Bootstrap ``data-toggle`` (``modal``, ``collapse``, ``tab``), ``data-target`` et ``data-dismiss="modal"`` continuent de fonctionner, une infobulle est le texte ``title`` du navigateur, et une classe Bootstrap que ``admin.css`` ne définit pas n'a aucun effet. L'écran « Journal de recherche » prend sa période dans deux champs date-heure du navigateur ; la valeur envoyée au serveur est inchangée.

Un thème de recherche ne reçoit plus Bootstrap, Popper ni Font Awesome de la racine de l'application web. ``css/bootstrap.min.css``, ``css/font-awesome.min.css``, ``css/fonts/``, ``js/bootstrap.min.js`` et ``js/popper.min.js`` sont supprimés et répondent ``404``. Le thème fourni ``standard`` embarque ses propres copies sous ``themes/standard/assets/vendor/`` (Bootstrap 5.3.9, Popper 2.11.8, Font Awesome Free 7.3.1), de même que les thèmes du dépôt ``fess-themes`` qui affichent des icônes. Font Awesome 7 conserve les noms d'icônes des versions 5 et 6 et, avec ``v4-shims.min.css``, les anciens noms en ``-o`` (``fa fa-star-o``) ; seules les polices ``woff2`` sont fournies.

Un thème qui référence encore un fichier supprimé perd ses styles, ses scripts ou ses icônes. C'est le cas aussi d'un thème que vous avez créé ou téléversé vous-même en 15.9 et que vous copiez vers 15.11 comme le décrit la procédure de mise à niveau (voir :doc:`../dev/theme-development`) :

- Pour un thème publié par le projet |Fess|, installez une version pour 15.11 qui embarque Font Awesome 7 (``bin/fess-setup install theme <name>``, ou « Système » → « Thème » → « Installer » avec la version la plus récente de la liste).
- Pour un thème de votre cru, copiez les bibliothèques dans le thème (par exemple sous ``assets/vendor/``) et référencez-les depuis ``index.html`` sous la forme ``{{themePath}}/assets/vendor/...``.

.. _upgrade-1510-suggest-candidates:

Candidats de suggestion issus des documents
-------------------------------------------

La 15.10 ajoute aux candidats de suggestion une suite de noms adjacents d'un document japonais (un mot composé comme ``新型コロナ`` ou ``健康診断``) et ne fait plus un candidat d'un fragment dénué de sens : un mot formé uniquement du petit tsu et de la marque de voyelle longue, un mot sans lettre ni chiffre, une forme fléchie d'adjectif comme ``なかっ`` et, dans un document dont la langue est ``ja`` ou n'est pas définie, une seule lettre ou un seul chiffre ASCII ou un seul caractère hiragana ou katakana. Voir :doc:`../admin/suggest-guide` pour les détails.

Rien n'est à faire lors de la mise à niveau. L'index de suggestions créé par la 15.9 est utilisé tel quel jusqu'à la prochaine exécution de la tâche « Suggest Indexer » (tous les jours à 12:00 par défaut ; elle peut aussi être démarrée immédiatement depuis [Système > Planificateur]). La tâche construit un nouvel index avec les nouveaux candidats et bascule vers celui-ci. Les mots interdits et les mots à élever sont enregistrés dans le nouvel index à partir de leur configuration, comme auparavant, et sont donc conservés. Il n'est pas nécessaire de purger les données de suggestion.

Pour retrouver les candidats de la 15.9, ajoutez les trois options suivantes à ``FESS_JAVA_OPTS``, redémarrez |Fess| et exécutez la tâche « Suggest Indexer ».

::

    -Dfess.suggest.compound.enabled=false -Dfess.suggest.fragment.filter.enabled=false -Dfess.suggest.fragment.inflection.enabled=false

``fess.suggest.fragment.inflection.enabled`` ne dépend pas de ``fess.suggest.fragment.filter.enabled`` : les formes fléchies restent donc exclues si elle n'est pas définie elle aussi. Les options sont utilisées par l'application web, qui ajoute les candidats issus des journaux de recherche, et par le processus de la tâche « Suggest Indexer » ; |Fess| transmet à ce processus les options ``-Dfess.suggest.*`` de l'application web.

Autres changements de comportement
----------------------------------

- « Tout supprimer » dans les écrans « Rechercher » et « Informations sur l'exploration » de l'interface d'administration requiert le rôle d'édition (``admin-searchlist``, ``admin-crawlinginfo``). Jusqu'à la 15.9, seul le bouton était masqué : les requêtes d'un utilisateur ne possédant qu'un rôle de consultation (un rôle portant le suffixe ``-view``) étaient tout de même acceptées.
- Le texte converti (``output``) d'une entrée du dictionnaire de mappage est obligatoire. Jusqu'à la 15.9, l'interface d'administration et l'API d'administration acceptaient une entrée sans ce champ et n'enregistraient rien.
- Dans une recherche, un mot unique entre guillemets doubles (tel que ``"less"``) ne correspond qu'à ce mot. Jusqu'à la 15.9, un mot d'au moins ``query.boost.fuzzy.min.length`` (valeur par défaut ``4``) caractères recevait aussi des conditions de correspondance floue, de sorte que les documents contenant ``fess`` correspondaient aussi à ``"less"``. Les mots sans guillemets et les mots dont le champ est précisé (tels que ``content:"less"``) ne changent pas.
- Dans une recherche, la valeur d'un paramètre ``fields.<name>`` (par exemple ``fields.label=a"b``) est insérée dans la requête comme une seule valeur : |Fess| y échappe ``\`` et ``"``. Un client qui avait déjà échappé le guillemet (``fields.label=a\"b``) récupérait, jusqu'à la 15.9, le guillemet, car l'analyseur de requêtes supprimait la barre oblique inverse ; en 15.11 la barre oblique inverse est conservée comme caractère de la valeur, envoyez donc la valeur brute. Une valeur comme ``x" OR label:"other`` est une seule valeur et ne peut pas ajouter de condition. Un ``"`` sans pendant dans la requête de recherche ``q`` (par exemple ``5" pipe``) ne mène plus à la page d'erreur : la recherche est relancée avec les guillemets échappés. ``ex_q`` est de la syntaxe de requête et n'est pas échappé.
- Un utilisateur connecté est identifié par la session, et non par un paramètre ``userCode`` ou un cookie que porte la requête (par exemple pour l'API des favoris). Une requête anonyme continue d'utiliser le paramètre ``userCode`` ou le cookie qu'elle porte, mais un code qui est celui d'un utilisateur connecté est ignoré et le client reçoit un identifiant qui lui est propre.
- ``suggest.popular.word.cache.expire`` est lu en secondes, comme le décrivent ``fess_config.properties`` et :doc:`../config/properties`. Jusqu'à la 15.9, la valeur était utilisée en minutes : avec la valeur par défaut ``60``, les mots populaires restaient en cache 60 minutes ; dans la 15.11, ils y restent 60 secondes. Pour conserver un cache plus long, définissez une valeur plus grande en secondes (``3600`` pour 60 minutes). Le cache est aussi vidé après chaque exécution de la tâche de suggestion.
- La recherche d'un document par son identifiant applique désormais le filtre de l'hôte virtuel, comme une recherche. Jusqu'à la 15.9, ``/api/v2/cache/{docId}``, la redirection ``/go/``, les miniatures, les points de terminaison des favoris et les autres recherches par identifiant de document n'appliquaient que le filtre de rôles et répondaient donc, lorsque les rôles correspondaient, pour un document d'un autre hôte virtuel. Dans la 15.11, un tel document est traité comme introuvable. Comme dans une recherche, un document sans valeur d'hôte virtuel n'est pas renvoyé lorsqu'un hôte virtuel est déterminé pour la requête. Rien ne change pour une requête sans hôte virtuel déterminé (hôte par défaut).
- La tâche de suggestion ne prend plus de mots dans les documents que la recherche masque. Un document sans valeur ``role`` et un document avec une entrée refusée (une valeur qui commence par ``role.search.denied.prefix`` (valeur par défaut ``D``) suivi du préfixe d'un utilisateur, d'un groupe ou d'un rôle, soit par défaut ``D1``, ``D2`` ou ``DR``) sont ignorés. Jusqu'à la 15.9, les mots de ces documents étaient suggérés à tout le monde. Un document qui a à la fois des entrées autorisées et refusées est ignoré en entier, car une requête de suggestion ne peut pas exprimer un refus pour un seul utilisateur. Les entrées de suggestion déjà créées à partir de tels documents expirent lors de la purge habituelle des anciennes données de suggestion.
- La limite de tentatives de connexion ne distingue plus les majuscules des minuscules dans le nom d'utilisateur. Jusqu'à 15.9, ``Admin`` et ``admin`` étaient comptés comme deux noms d'utilisateur différents ; des échecs répartis sur plusieurs graphies n'atteignaient donc jamais la limite par compte (5 échecs). 15.11 compte les graphies comme un même compte, aussi bien pour le formulaire de connexion (``/login/``) que pour ``/api/v2/auth/login``.
- L'appel de ``POST /login/changePassword`` sans l'ancien mot de passe renvoyait HTTP 500 jusqu'à 15.9. 15.11 renvoie une erreur de validation et le mot de passe n'est pas modifié.
- Un POST vers un formulaire de l'écran d'administration qui ne contient pas ``crudMode`` (par exemple depuis un script) renvoyait HTTP 500 en 15.9 (15.8 et les versions antérieures ne renvoient pas 500). 15.11 renvoie une erreur de validation.
- La suppression d'un plugin ne concerne que les fichiers situés directement dans le répertoire des plugins. Un nom ou une version contenant ``../`` ne supprime plus de fichier en dehors du répertoire ; un avertissement est écrit dans ``fess.log``. Jusqu'à 15.9, un tel nom pouvait supprimer des fichiers en dehors du répertoire. La suppression s'exécute en arrière-plan : ``DELETE /api/admin/plugin`` renvoie donc ``status`` ``0`` que la suppression réussisse ou non. Vérifiez le résultat dans ``fess.log``.
- Lorsque le mot de passe d'un utilisateur local est modifié, lorsque les rôles ou les groupes de l'utilisateur sont modifiés, ou lorsque l'utilisateur est supprimé, les autres sessions de connexion de cet utilisateur prennent fin à leur prochaine vérification (voir ci-dessous). Jusqu'à la 15.9, les autres sessions restaient ouvertes et seule la session qui avait effectué la modification prenait fin (et uniquement pour une modification de mot de passe via ``/api/v2``) ; une modification de rôles ou de groupes et une suppression ne mettaient fin à aucune session. Cela s'applique à une modification faite par l'utilisateur comme à une modification faite par un administrateur (écran de gestion des utilisateurs et API REST d'administration). Chaque session lit la modification dans l'index des utilisateurs au plus une fois toutes les ``password.changed.check.interval`` secondes (``60`` par défaut ; voir :doc:`security`), de sorte que les autres sessions prennent fin dans ce délai. Les utilisateurs LDAP et SSO ne sont pas vérifiés. Une session ouverte avant la mise à niveau (seulement si les sessions sont persistées ou répliquées ; la configuration par défaut ne conserve pas les sessions après un redémarrage) prend fin si le mot de passe est modifié après la création de sa session HTTP ; un mot de passe modifié avant la mise à niveau n'a pas d'heure enregistrée, donc une telle session reste ouverte. Le champ ``password_changed_at`` est ajouté à l'index des utilisateurs au démarrage, aucune réindexation n'est donc nécessaire.
- La connexion LDAP supprime les espaces avant et après le nom d'utilisateur saisi avant de l'utiliser. Jusqu'à la 15.9, le nom était utilisé tel quel (par exemple avec une espace devant) pour l'ID utilisateur de la session, le journal d'audit et la limitation des tentatives de connexion, et comptait donc comme une seconde graphie du même compte. De même, jusqu'à la 15.9, la troncature de ``ldap.max.username.length`` ne s'appliquait qu'au bind, tandis que le nom d'utilisateur, la recherche de rôles, les noms de permission et la session conservaient le nom non tronqué. La 15.11 utilise le nom tronqué pour tous (voir :doc:`../config/ldap-integration`).
- Un mot de passe de plus de 72 octets en UTF-8 est refusé lorsqu'on le définit ou le modifie (écran de gestion des utilisateurs, changement de mot de passe forcé du formulaire de connexion, ``/api/v2/auth/password`` et API d'administration), quelle que soit la valeur que ``password.max.length`` (``100`` par défaut) autorise. BCrypt ne lit que les 72 premiers octets ; jusqu'à 15.9, un mot de passe plus long était donc accepté puis vérifié uniquement sur ses 72 premiers octets : n'importe quelle fin permettait de se connecter. Les caractères non ASCII occupent plus d'un octet (3 octets pour la plupart des caractères japonais, chinois et coréens). Le refus indique « Le mot de passe ne doit pas dépasser 72 octets. » (``errors.password_too_long``), et ``/api/v2/auth/password`` renvoie cette clé comme ``reason``, accompagnée de ``max_bytes``. Les comptes existants ne sont pas touchés : la connexion ne vérifie pas la longueur, si bien qu'un mot de passe de plus de 72 octets défini avant la mise à niveau permet toujours de se connecter. Il n'est toutefois vérifié que sur ses 72 premiers octets ; modifiez-le donc.
- Les enregistrements de ``audit.log`` de la version 15.11 diffèrent de ceux de 15.9 de trois façons (voir :doc:`security`). Les enregistrements ``ACCESS`` ont les nouveaux champs ``method`` (méthode HTTP) et ``id`` (le paramètre de requête ``id``, lorsqu'il y en a un). Une nouvelle action ``UPDATE_PASSWORD`` enregistre un changement de mot de passe avec l'utilisateur qui l'effectue (``user``) et l'utilisateur dont le mot de passe a été changé (``target``). Les requêtes vers l'API REST d'administration que refuse la vérification du jeton d'accès sont désormais enregistrées comme ``ACCESS_DENIED``. Si un programme analyse ``audit.log``, vérifiez qu'il gère ces changements.
- Un lien vers ``/logout/`` placé sur un autre site ne met plus fin à la session. Un navigateur qui suit un tel lien l'indique dans l'en-tête ``Sec-Fetch-Site`` (``cross-site``, ou ``same-site`` pour un autre nom d'hôte du même site), et |Fess| répond par la redirection vers la page de connexion sans mettre fin à la session ni écrire d'enregistrement de déconnexion. Une adresse saisie, un favori, un lien à l'intérieur de |Fess| et la déconnexion de l'écran de recherche et de l'écran d'administration sont inchangés. Un lien de déconnexion qu'un portail maison propose pour |Fess| cesse donc de fonctionner ; les utilisateurs se déconnectent depuis |Fess| lui-même. Les navigateurs n'envoient l'en-tête qu'aux adresses HTTPS et à ``localhost`` ; un |Fess| servi en HTTP simple depuis un autre hôte est donc inchangé.
- Une modification obsolète d'un utilisateur est refusée. Le formulaire de modification de l'écran de gestion des utilisateurs porte la version de l'utilisateur stocké, tout comme ``version_no`` dans le corps de ``PUT /api/admin/user/setting``. Si l'utilisateur a été modifié après avoir été lu (par un autre administrateur, par l'utilisateur lui-même ou par la suppression d'un rôle ou d'un groupe qu'il avait), rien n'est écrit : l'écran affiche « L'utilisateur a été modifié par quelqu'un d'autre. Rechargez-le et réessayez. » et l'API d'administration répond HTTP 400 avec ``status`` ``1`` et le même message. Jusqu'à 15.9, le formulaire et n'importe quel ``version_no`` de l'API étaient enregistrés par-dessus la modification. La liste des utilisateurs renvoie le ``version_no`` réel de chaque utilisateur ; une valeur lue avec ``GET /api/admin/user/settings`` ou ``GET /api/admin/user/setting/{id}`` peut donc être renvoyée telle quelle. Après un refus, relisez l'utilisateur. La version change aussi lorsque |Fess| écrit lui-même l'utilisateur (une connexion qui recalcule le hachage du mot de passe, la fin des autres sessions de l'utilisateur lors de la suppression d'une clé d'accès, un changement de mot de passe) ; un client qui lit un utilisateur puis attend au-delà d'une telle écriture est donc lui aussi refusé (:doc:`../api/admin/api-admin-user`).
- Deux requêtes ``POST /api/v2/auth/password`` du même utilisateur local portant le même ``current_password`` et arrivant au même instant ne réussissent plus toutes les deux. Le mot de passe n'est écrit que tant que celui qui est stocké est encore le ``current_password`` vérifié ; la requête suivante répond donc ``409`` (``conflict``) et ne modifie rien ; le client doit confirmer le mot de passe actuel et réessayer. Jusqu'à 15.9, les deux répondaient ``200`` et la dernière écriture l'emportait (:doc:`../api/api-auth`). Cela ne vaut que pour les utilisateurs locaux : le mot de passe d'un utilisateur qui se connecte via l'annuaire (LDAP) est modifié dans l'annuaire, le mot de passe actuel n'est pas comparé à un hachage local, et des requêtes simultanées peuvent donc réussir toutes les deux.
- L'algorithme de hachage des mots de passe est désormais un composant. L'id d'une valeur stockée ``{id}hash`` et celui de ``app.password.algorithm`` sont résolus comme le composant DI ``<id>PasswordEncoder`` (|Fess| enregistre ``bcryptPasswordEncoder``) ; un plugin peut donc fournir un autre algorithme avec sa propre limite de longueur (voir :ref:`webapp-plugin-password-encoder`). Rien ne change tant que ``app.password.algorithm`` vaut ``bcrypt``. S'il désigne un id sans composant (par exemple après la suppression du jar du plugin), |Fess| démarre quand même et les utilisateurs dont le hachage porte un autre id se connectent toujours, mais les utilisateurs dont le hachage porte cet id ne peuvent pas se connecter, et la définition d'un mot de passe échoue avec une erreur qui nomme ``app.password.algorithm``. Une nouvelle installation dont ``index.user.initial_password`` dépasse ce que l'algorithme accepte (72 octets pour BCrypt) ne démarre pas : elle s'arrête avant de créer l'index des utilisateurs, avec un message qui nomme la propriété. Une installation dont l'utilisateur ``admin`` existe déjà se contente de consigner un avertissement.
- Nouveau paramètre ``authentication.local.username.policy`` (``preserved`` par défaut). |Fess| compare toujours les noms des utilisateurs locaux exactement tels qu'ils sont saisis, comme en 15.9 ; ``Alice`` et ``alice`` sont donc deux utilisateurs. Avec ``mapped``, la création ou le renommage d'un utilisateur local sur l'écran de gestion des utilisateurs ou avec l'API d'administration est refusé lorsque le nom, sans tenir compte de la largeur des caractères, de la casse ni de la composition Unicode, est identique au nom d'un autre utilisateur ou est une autre graphie d'une entrée de ``authentication.admin.users``. La connexion, les ID d'utilisateur, les noms stockés, les permissions et les documents indexés ne changent pas. Pour les détails et les limites, voir :ref:`local-username-policy`.
- Les scripts, les feuilles de style et les fichiers SVG de 1 Ko ou plus sont envoyés compressés avec gzip par défaut ; la 15.9 ne compressait rien. Les pages et le JSON ne sont pas compressés. ``tomcat.compression`` (``on`` ou ``off``) et ``tomcat.compression.mime`` (types ajoutés à la liste, séparés par des virgules) dans ``tomcat_config.properties`` le contrôlent. Un ``tomcat_config.properties`` repris de la 15.9 n'a aucune de ces clés ; la compression est donc active. Définissez ``tomcat.compression=off`` lorsqu'un proxy inverse placé devant |Fess| compresse lui-même les réponses.
- Les fichiers du thème ``standard`` fourni sont envoyés avec ``Cache-Control: no-cache`` et un ``ETag`` ; un navigateur les redemande avec ``If-None-Match`` et obtient ``304`` tant que le fichier est inchangé. Jusqu'à la 15.9, ils portaient ``max-age=86400`` : un navigateur conservait donc un fichier mis à jour jusqu'à 24 heures.
- Un paramètre peut être fourni par une variable d'environnement au lieu d'une option ``-D`` : ``FESS_CONFIG_<KEY>`` pour une clé de ``fess_config.properties`` et ``FESS_SYSTEM_<KEY>`` pour une clé de ``system.properties`` (la clé en majuscules, chaque caractère autre qu'une lettre ou un chiffre remplacé par ``_`` ; ``search_engine.password`` devient ``FESS_CONFIG_SEARCH_ENGINE_PASSWORD``). Une option ``-D`` avec une valeur l'emporte sur la variable, et la variable l'emporte sur ``fess_config.properties`` ; une clé que ``system.properties`` possède déjà n'est pas remplacée. Une variable, contrairement à une option ``-D``, n'est pas affichée par ``ps`` ni ``docker top``, et Informations système masque sa valeur. En 15.9.0, l'enregistrement de l'écran Général écrivait dans ``system.properties`` les paramètres de Général, y compris les valeurs restées à leur valeur par défaut, et une clé enregistrée là l'emporte sur ``FESS_SYSTEM_<KEY>`` ; après la mise à niveau, une variable ``FESS_SYSTEM_*`` reste donc sans effet pour une clé qu'un enregistrement de l'écran Général en 15.9.0 a stockée, jusqu'à ce que cette ligne soit supprimée de ``system.properties``. Lors de l'enregistrement de l'écran Général, 15.11 n'écrit pas un champ laissé à la valeur qui provient de ``-Dfess.system.<key>`` ou de ``FESS_SYSTEM_<KEY>`` pour une clé que ``system.properties`` ne contient pas encore ; une valeur modifiée à l'écran est enregistrée et l'emporte dès lors.
- Lorsqu'un secret (un mot de passe, une clé d'API ou une clé secrète) est fourni par une option ``-Dfess.config.<key>`` ou ``-Dfess.system.<key>``, la 15.11 écrit au démarrage un avertissement dans ``fess.log`` qui nomme la clé et la variable à utiliser à la place, jamais la valeur.
- La variable d'environnement ``FESS_SESSION_STORE=opensearch`` conserve les sessions HTTP dans le moteur de recherche afin que plusieurs nœuds les partagent. Elle est désactivée par défaut (voir :ref:`L'index fess_config.session pour les sessions <upgrade-1510-session-index>` et :doc:`../config/session-store`).
- ``PUT /api/admin/<name>/setting`` de 19 autres API d'administration (par exemple ``webconfig``, ``fileconfig``, ``dataconfig``, ``role``, ``group``, ``labeltype``, ``pathmap`` et ``scheduler`` ; pas ``tagtype``, ``general``, ``theme`` ni ``dict``) refuse un ``version_no`` obsolète comme l'API des utilisateurs ci-dessus, avec HTTP 400 et ``status`` ``1``. Jusqu'à la 15.9, la valeur n'était jamais comparée et les listes renvoyaient ``-1`` ; un script qui envoie un ``version_no`` constant échoue donc maintenant : envoyez la valeur lue avec ``GET /api/admin/<name>/setting/{id}`` et relisez le paramètre après un refus. Les mises à jour simultanées d'un même paramètre sont également refusées : sur 5 requêtes ``PUT`` envoyées en même temps avec le même ``version_no``, 1 est appliquée et les 4 autres reçoivent HTTP 400 avec ``status`` ``1``. Renvoyez la mise à jour avec le ``version_no`` actuel.
- ``POST /api/admin/webconfig/setting``, ``/api/admin/fileconfig/setting`` et ``/api/admin/dataconfig/setting`` sans ``permissions`` stockent ``{role}guest``. Jusqu'à la 15.9, ils ne stockaient aucune permission. ``PUT`` sans ``permissions`` conserve la valeur stockée ; en 15.9, il laissait le champ vide.
- Le formulaire de connexion, le formulaire de changement de mot de passe et les champs de mot de passe de l'écran de gestion des utilisateurs ne suppriment plus les espaces au début et à la fin d'un mot de passe. Jusqu'à la 15.9, ils le faisaient, alors que ``/api/v2/auth/login`` et l'API d'administration ne le faisaient pas ; un mot de passe avec des espaces autour défini par l'API ne pouvait donc pas se connecter par le formulaire. Désormais chaque point d'entrée prend le mot de passe tel que saisi. Un utilisateur dont les espaces ont été supprimés lors de l'enregistrement du mot de passe en 15.9 doit le saisir sans eux.
- Une expression régulière qui ne compile pas est refusée à l'enregistrement : les motifs d'inclusion et d'exclusion des configurations d'exploration Web et de fichiers, les chemins d'un type d'étiquette et l'expression régulière d'un mappage de chemin. Une valeur enregistrée auparavant reste telle quelle et ne peut pas être enregistrée de nouveau inchangée tant qu'elle n'est pas corrigée. En 15.9, un mappage de chemin enregistré avec une expression régulière invalide fait que chaque recherche ne renvoie aucun résultat (``fess.log`` montre ``PatternSyntaxException`` de ``PathMapping``). 15.11 ignore un tel mappage : les recherches renvoient des résultats, les autres mappages de chemin s'appliquent toujours et ``fess.log`` reçoit une seule fois un avertissement tel que ``The regex of the path mapping "(" is not valid, so the mapping is skipped``. Corrigez ou supprimez le mappage.
- Le menu des étiquettes de l'écran de recherche, les choix d'étiquette des formulaires d'administration et l'étiquetage des documents explorés utilisent tous les types d'étiquette. Jusqu'à la 15.9, seuls les ``page.labeltype.max.fetch.size`` (1 000) premiers types d'étiquette étaient lus ; un type d'étiquette au-delà manquait donc dans le menu et les formulaires, et les documents qu'il devait étiqueter ne l'étaient pas. Le paramètre ne fixe plus que la taille des pages de la liste des types d'étiquette dans l'écran d'administration. Au-delà de 1 000 types d'étiquette, ``/api/v2/ui/config`` est plus volumineux (environ 45 octets par type d'étiquette).
- Une entrée de permission écrite en caractères pleine chasse, comme ``（deny）{user}name`` ou ``(deny)｛user｝name`` (telle qu'un clavier japonais la saisit), est refusée dans les champs de permission des écrans d'administration et par l'API d'administration, avec un message qui demande l'écriture en demi-chasse, comme ``(deny){user}name``. Jusqu'à la 15.9, elle était stockée comme une valeur qui ne correspond à personne, ou supprimée ; un deny destiné à masquer un document restait donc sans effet. Le nom qui suit le marqueur n'est pas modifié ; un rôle nommé en japonais ou avec des lettres pleine chasse reste donc accepté.
- Une entrée de permission qui comporte un caractère invisible (une espace de largeur nulle, une marque d'ordre des octets ou un caractère de contrôle) à l'endroit où commence le préfixe ``(allow)`` / ``(deny)`` ou le nom, comme ``(deny)<U+200B>{user}name``, est refusée avec un message qui demande de supprimer ce caractère. Un tel caractère arrive le plus souvent avec un texte collé. Jusqu'à la 15.9, l'entrée était stockée comme une valeur qui ne correspond à personne, ou supprimée. Un caractère de ce type à l'intérieur d'un nom, ou à sa fin, n'est pas refusé. Une espace insécable (U+00A0), une espace tabulaire (U+2007) ou une espace fine insécable (U+202F) compte comme une espace : elle est supprimée au début et à la fin d'une entrée (jusqu'à la 15.9, elle était enregistrée avec l'entrée, qui ne correspondait alors à personne), une entrée qui en contient une juste après le préfixe ``(allow)`` / ``(deny)`` ou au début du nom, comme ``(deny)<U+00A0>{user}name``, est refusée comme avec une espace ASCII, et une valeur enregistrée sous cette forme par la 15.9 reste telle quelle jusqu'à ce qu'elle soit corrigée. Un ``POST`` d'une configuration d'exploration via l'API d'administration dont ``permissions`` ne contient que de telles espaces reçoit ``{role}guest``, comme une valeur vide.
- Un utilisateur déjà connecté qui ouvre ``/login/`` est redirigé vers la page à laquelle mènerait une connexion : le tableau de bord pour un administrateur, le premier écran d'administration que ses rôles autorisent pour un utilisateur doté d'un rôle d'administration, et l'écran de recherche pour tous les autres. Un visiteur anonyme obtient toujours le formulaire de connexion. Pour vous connecter avec un autre compte, déconnectez-vous d'abord. Un lien vers ``/logout/`` placé sur un autre site (voir ci-dessus) conserve la session et aboutit donc lui aussi sur cette page.
- Un hachage ``{bcrypt}`` stocké avec le préfixe ``$2b$`` (bcrypt de Python et de nombreux autres systèmes) ou le préfixe ``$2y$`` (PHP, ``htpasswd -B``) est désormais vérifié comme un hachage ``$2a$``. Jusqu'à la 15.9, la connexion d'un tel utilisateur échouait toujours. Les nouveaux hachages sont toujours écrits en ``$2a$``.
- Tant que le moteur de recherche est injoignable, l'interface d'administration répond ``503`` (500 jusqu'à la 15.9), et le formulaire de connexion affiche un avis indiquant que le moteur de recherche n'est pas disponible au lieu d'une page d'erreur. ``/go/`` (le lien d'un résultat de recherche) répond aussi ``503`` tant que le moteur de recherche n'est pas disponible (``404`` jusqu'à la 15.9). Ces réponses ``503`` portent ``Retry-After: 5``. Une connexion réinitialisée par le moteur de recherche est elle aussi traitée comme une indisponibilité ; la réponse est donc ``503`` au lieu de ``500``.
- ``engine.status`` de ``GET /api/v2/health`` vaut ``YELLOW`` tant qu'un index |Fess| refuse les écritures (il a un blocage d'écriture) et valait ``GREEN`` jusqu'à la 15.9. Un blocage d'écriture sur un index qui n'appartient pas à |Fess| est ignoré.
- Le plugin SAML (``fess-sso-saml``) de la 15.11 utilise saml4j au lieu de java-saml. Une propriété ``saml.*`` que l'ancienne bibliothèque avait et que la nouvelle n'utilise pas, comme ``saml.security.digest_algorithm`` ou ``saml.sp.contact``, est ignorée ; un avertissement qui les nomme est écrit une seule fois dans ``fess.log``. Le plugin OpenID Connect (``fess-sso-oidc``) de la 15.11 utilise PKCE (S256) par défaut. Définissez ``oic.pkce=false`` dans ``system.properties`` pour un fournisseur OpenID qui le refuse (voir :doc:`../config/sso-oidc`).
- Avec ``entraid.use.ds=true`` (valeur par défaut), le plugin Entra ID (``fess-sso-entraid``) de la 15.11 n'ajoute la partie locale du nom de l'utilisateur connecté (``name`` de ``name@domain``) comme permission au niveau utilisateur que pour un compte membre du locataire (``userType`` vaut ``Member`` dans Microsoft Graph). Jusqu'à la 15.9, elle était aussi ajoutée pour les comptes invités. Un document qu'un invité ne pouvait trouver que par cette permission n'apparaît plus pour lui ; le nom d'utilisateur complet et l'ID d'objet restent des permissions. Juste après la connexion, tant que Microsoft Graph n'a pas répondu, un membre n'a pas encore cette permission non plus. Quelle que soit la valeur de ``entraid.use.ds``, si la requête qui détermine si le compte est membre échoue avant d'avoir obtenu une réponse, l'écran de recherche indique à l'utilisateur que ses autorisations de groupe et de rôle n'ont pas pu être entièrement chargées (voir :doc:`../config/sso-entraid`).
- Le plugin Entra ID (``fess-sso-entraid``) de la 15.11 met fin à la session de connexion à la requête suivante lorsqu'Entra ID refuse de renouveler les jetons de l'utilisateur : le jeton d'actualisation a été révoqué, le compte a été désactivé, son mot de passe a été réinitialisé, sa connexion a été bloquée, ou Entra ID exige une nouvelle connexion pour une raison de stratégie, comme l'accès conditionnel ou une stratégie de fréquence de connexion. Cela vaut aussi bien pour l'écran de recherche que pour ``/api/v2`` et les écrans d'administration, et l'utilisateur se reconnecte via Entra ID. Jusqu'à la 15.9, la session continuait avec les groupes qu'elle avait à la connexion. Le renouvellement est tenté lorsque le jeton d'accès est sur le point d'expirer. Avec ``FESS_SESSION_STORE=opensearch``, une session utilisée sur un autre nœud que celui qui a traité la connexion n'est pas terminée sur ce nœud (voir :doc:`../config/sso-entraid`).
- Le plugin OpenID Connect (``fess-sso-oidc``) et le plugin SAML (``fess-sso-saml``) de la 15.11 lisent une clé ``oic.*`` ou ``saml.*`` absente de ``system.properties`` dans l'option ``-Dfess.system.<key>`` et dans la variable d'environnement ``FESS_SYSTEM_<KEY>``. Jusqu'à la 15.9, les plugins ignoraient une telle valeur pour la plupart de ces clés. Avant la mise à niveau, vérifiez dans les options de la JVM et l'environnement du serveur l'absence de valeurs ``oic.*`` et ``saml.*`` que vous ne souhaitez pas utiliser, en particulier ``oic.pkce``, ``oic.jwks.uri``, ``saml.idp.x509cert*`` et ``saml.security.*``. Une option qui ne désigne aucune clé ``saml.*`` fait désormais échouer toutes les connexions SAML, et une option vide telle que ``-Dfess.system.oic.token.server.url=`` remplace la valeur par défaut par une valeur vide si la variable n'est pas définie. Une valeur enregistrée dans ``system.properties`` reste prioritaire. Pour plus de détails, consultez :doc:`../config/sso-oidc` et :doc:`../config/sso-saml`.
- Le plugin SPNEGO (``fess-sso-spnego``) de la 15.11 lit une clé ``spnego.*`` absente de ``system.properties`` dans l'option ``-Dfess.system.<key>`` et dans la variable d'environnement ``FESS_SYSTEM_<KEY>``. Jusqu'à la 15.9, le plugin ignorait une telle valeur. Avant la mise à niveau, vérifiez que les options de la JVM et l'environnement du serveur ne contiennent pas de valeurs ``spnego.*`` que vous ne souhaitez pas utiliser, en particulier ``spnego.allow.localhost`` et ``spnego.allow.unsecure.basic``. Une valeur enregistrée dans ``system.properties`` reste prioritaire. Pour plus de détails, consultez :doc:`../config/sso-spnego`.
- Avec le plugin SPNEGO (``fess-sso-spnego``) de la 15.11, une connexion Basic nécessite aussi un ticket de service pour le principal du serveur. Dans Active Directory, le compte du principal du serveur doit posséder un nom de principal de service, et un utilisateur d'un autre domaine Kerberos a besoin d'une relation d'approbation menant au domaine du serveur. Une connexion refusée pour cette raison reçoit une réponse 401, comme pour un mot de passe erroné ; la raison est consignée dans ``logs/server_0.log`` (distribution ZIP) sous la forme ``Basic Auth refused: ...``. Pour plus de détails, consultez :doc:`../config/sso-spnego`.
- Un appel de l'API d'administration ne crée plus de session HTTP : aucun cookie ``JSESSIONID`` n'est défini pour un appel avec un jeton d'accès valide ou invalide, y compris un appel refusé avec HTTP 401. Jusqu'à la 15.9, chacun de ces appels créait une session. Une connexion via ``/api/v2/auth/login`` crée toujours sa session.
- Lorsqu'une requête n'a pas d'en-tête ``Accept-Language``, le message d'un refus de l'API est en anglais, même si la locale par défaut du serveur est une autre langue ; le code d'erreur ne change pas. Jusqu'à la 15.9, le message suivait la locale par défaut du serveur. Envoyez ``Accept-Language`` pour obtenir le message dans une autre langue.
- Une requête dont l'``Accept-Language`` est ``zh-Hans`` obtient le chinois simplifié, et une requête dont l'``Accept-Language`` est ``zh-Hant``, ``zh-HK`` ou ``zh-MO`` obtient le chinois traditionnel. Jusqu'à la 15.9, elles retombaient sur l'anglais.
- Une page HTML qui déclare ISO-8859-1 est décodée en ``windows-1252`` ; les caractères de la plage 0x80-0x9F, comme les guillemets typographiques et le symbole de l'euro, sont donc indexés au lieu d'être supprimés. Un document exploré avant la mise à niveau garde son ancien texte jusqu'à ce qu'il soit exploré de nouveau.
- Les écrans d'authentification Web et d'authentification de fichiers n'affichent jamais le mot de passe enregistré : le champ est vide, et l'enregistrer vide conserve le mot de passe enregistré. Un ``PUT`` de l'API d'administration ``webauth`` ou ``fileauth`` sans mot de passe est refusé avec HTTP 400 lorsque le mot de passe enregistré ne peut pas être déchiffré.
- Les choix de rôle du formulaire utilisateur de l'écran de gestion des utilisateurs listent tous les rôles. Jusqu'à la 15.9, seuls les 1 000 premiers rôles étaient proposés.
- Les écrans d'administration d'un jeton d'accès affichent le jeton sous la forme d'un masque de longueur fixe au lieu de sa valeur. Copiez la valeur depuis la page au lieu de la lire.
- L'arrêt de |Fess| arrête désormais aussi les processus des tâches en cours (le robot d'exploration, le Suggest Indexer, le générateur de miniatures, l'indexeur de vecteurs de chunks et les tâches Python). Jusqu'à la 15.9, ils n'étaient pas arrêtés : après un ``SIGTERM`` envoyé au processus |Fess|, par exemple, un robot d'exploration en cours continuait à explorer. Une tâche interrompue de cette façon ne se termine pas ; relancez-la. Pour laisser les processus s'exécuter, définissez ``job.stop.processes.on.shutdown=false`` dans ``fess_config.properties``. Ce paramètre ne peut pas les maintenir en cours d'exécution lorsque ce qui arrête |Fess| les termine aussi, comme l'unité systemd des paquets DEB/RPM ou l'arrêt d'un conteneur.

.. _upgrade-1510-experimental:

Fonctionnalités expérimentales
--------------------------------

À partir de la 15.10, certaines fonctionnalités sont signalées comme expérimentales (voir :doc:`../config/experimental-features`) : la connexion par clé d'accès (WebAuthn), le stockage des sessions dans OpenSearch, l'API des documents similaires, les tags utilisateur, le Rank Fusion dans le moteur de recherche, la recherche sémantique, le chunking de contenu et le mode de recherche IA.

Les tags utilisateur, le Rank Fusion dans le moteur de recherche, la recherche sémantique, le chunking de contenu et le mode de recherche IA existaient dans des versions antérieures ; cette désignation ne modifie en elle-même ni leur comportement ni leurs paramètres. |Fess| écrit au démarrage un avertissement dans ``fess.log`` pour chaque fonctionnalité expérimentale activée.

Depuis la 15.11, le Rank Fusion dans le moteur de recherche n'est plus expérimental, et le réglage de la recherche sémantique a changé (voir :ref:`upgrade-1511-rank-fusion-mode`).

.. _upgrade-1510-new-api:

API ajoutées dans 15.10
-----------------------

15.10 ajoute les API suivantes. Les modifications d'OpenAPI sont uniquement des ajouts : les clients existants continuent de fonctionner sans changement.

- ``GET /api/v2/documents/{docId}/similar`` : liste les documents au contenu identique (:doc:`../api/api-similar`). Les appels sont limités par ``api.search.similar.rate.limit.per.minute`` (par défaut ``30``). Elle est disponible avec ``api.search.similar=true`` (désactivée par défaut) ; ``features.similar_documents`` de ``GET /api/v2/ui/config`` l'indique.
- ``theme_settings`` dans ``GET /api/v2/ui/config`` : le contenu de « Paramètres du thème » sous « Système » → « Général » dans l'écran d'administration (:doc:`../api/api-uiconfig`).
- ``GET /api/admin/crawlinginfo/progress`` : la progression de chaque configuration d'exploration en cours (:doc:`../api/admin/api-admin-crawlinginfo`).
- ``mime_type``, ``http_status_code`` et ``content_length`` dans ``/api/admin/failureurl`` : informations sur la réponse de l'URL d'échec (:doc:`../api/admin/api-admin-failureurl`).
- ``/api/v2/auth/passkey`` : connexion avec une clé d'accès (WebAuthn) et enregistrement, liste et suppression des clés d'accès. Désactivé par défaut ; tous les points de terminaison répondent ``404`` tant qu'il est désactivé (:doc:`../config/security-passkey`).
- ``result_link_schemes`` et ``features.passkey_enabled`` dans ``GET /api/v2/ui/config`` : les schémas vers lesquels un résultat de recherche peut pointer, et la disponibilité des clés d'accès (:doc:`../api/api-uiconfig`).

.. _upgrade-1510-implicit-fuzzy:

La recherche floue implicite utilise le terme analysé
-----------------------------------------------------

Pour un terme simple sans ``~``, |Fess| ajoute une condition floue implicite à faible poids lorsque le terme compte au moins ``query.boost.fuzzy.min.length`` caractères (valeur par défaut ``4`` ; voir la note de :doc:`../user/search-fuzzy`). Jusqu'à la 15.9, cette condition comparait le texte saisi tel quel aux termes de l'index, qui sont stockés sous forme analysée (en minuscules, entre autres). Un terme comportant une majuscule ou un mot réduit à sa racine était donc mesuré comme plus éloigné du terme indexé qu'il ne l'était réellement, et correspondait rarement.

La 15.11 analyse le texte saisi avec l'analyseur de recherche avant la comparaison. Une différence d'orthographe qui ne donnait pas de résultat jusqu'à la 15.9 en donne désormais. En revanche, un terme contenant un chiffre, tel qu'un numéro de commande, un numéro de modèle ou un identifiant de ticket (par exemple ``ZQFZ15`` ou ``zqfz15``), ne reçoit plus aucune condition floue implicite. Un terme contenant un chiffre est généralement un identifiant, et une correspondance floue atteindrait aussi un identifiant à l'orthographe proche (tel que ``ZQFZ14``). C'est un changement par rapport à la 15.9, où un identifiant saisi uniquement en minuscules et en chiffres (tel que ``zqfz15``) correspondait à des identifiants proches ; dans la 15.11, il ne correspond plus qu'à lui-même. Un identifiant composé uniquement de lettres (tel que ``ABCE`` pour ``ABCD``) peut toujours correspondre à un identifiant à l'orthographe proche. Un document contenant le terme saisi lui-même est généralement mieux classé, mais un document qui ne contient que l'identifiant proche s'ajoute aux résultats.

Pour l'éviter avec un identifiant composé uniquement de lettres, procédez de l'une des manières suivantes.

- Placez le terme entre guillemets doubles (``"ABCD"``). Un mot unique entre guillemets est traité comme une expression exacte et ne correspond qu'à ce mot (voir « Autres changements de comportement » plus haut).
- Pour retirer la condition floue implicite de toutes les recherches, définissez ``query.boost.fuzzy.min.length=-1`` dans ``fess_config.properties`` et redémarrez |Fess|.

Pour appliquer la condition floue implicite aussi aux termes contenant un chiffre (un identifiant correspond alors de nouveau à des identifiants à l'orthographe proche), définissez ``query.boost.fuzzy.digit.enabled`` sur ``true`` (valeur par défaut ``false``). Les mesures ci-dessus s'appliquent alors aussi à ces identifiants.

Un texte contenant des caractères Han, hiragana, katakana ou hangul ne reçoit par défaut aucune condition floue implicite : le ``standard_analyzer`` fourni le découpe en jetons de deux caractères, pour lesquels le flou ``AUTO`` n'autorise aucune modification. La condition de la 15.9 ne correspondait pas non plus à une faute de frappe dans un tel texte, de sorte que les résultats ne changent normalement pas. Si vous utilisez pour ``title`` et ``content`` un analyseur qui ne produit pas de tels jetons (par exemple un analyseur morphologique), définissez ``query.boost.fuzzy.cjk.enabled`` sur ``true`` (valeur par défaut ``false``) pour appliquer la condition à ce texte également.

.. _upgrade-1510-tika:

Apache Tika 4 et ``tika.xml``
-----------------------------

La version 15.9.0 utilisait Apache Tika 3.3.2 ; la version 15.11 utilise Apache Tika 4.3.0.
Tika 4 n'a pas de fichier de configuration XML : |Fess| 15.11 construit donc l'analyseur Tika dans le code et ne lit plus ``tika.xml``.
Les paquets ZIP et RPM/DEB ainsi que les images Docker de la version 15.11 ne contiennent pas ce fichier.

Les paramètres que vous aviez saisis dans ``tika.xml``, tels que ``parser-exclude``, ne sont plus appliqués : un analyseur que vous y aviez exclu s'exécute de nouveau.
Si un fichier ``tika.xml`` d'une version antérieure se trouve dans le répertoire de configuration, |Fess| l'ignore et écrit un avertissement dans ``fess.log`` au démarrage. Supprimez ce fichier s'il est toujours là après la mise à niveau.

- Paquet ZIP : dans le ZIP de la version 15.9 et des versions antérieures, le fichier se trouve dans ``app/WEB-INF/classes/tika.xml``. L'avertissement au démarrage de la version 15.11 vérifie à la fois ``app/WEB-INF/classes`` et ``app/WEB-INF/conf``. Supprimez le fichier à la main.
- Paquet RPM/DEB : le fichier est ``/etc/fess/tika.xml`` et la mise à niveau le supprime si vous ne l'avez pas modifié. Si vous l'avez modifié, la mise à niveau conserve votre copie sous le nom ``/etc/fess/tika.xml.rpmsave`` (RPM) ou ``/etc/fess/tika.xml.dpkg-bak`` (DEB). |Fess| ne lit pas ces copies et n'émet pas d'avertissement à leur sujet. Supprimez-les quand vous n'en avez plus besoin. Si vous revenez à l'ancien paquet, l'ancien ``tika.xml`` est de nouveau installé.

.. _upgrade-1510-tika-metadata:

Noms de métadonnées
-------------------

Tika 4 a renommé de nombreux noms de métadonnées. Par exemple, ``pdf:charsPerPage`` devient ``pdf:chars-per-page``, ``access_permission:*`` devient ``access-permission:*`` et ``Message:*`` devient ``message:*``.
|Fess| rétablit les noms de Tika 3 pour les noms que le ``LegacyKeyMigrationFilter`` de Tika connaît ; une entrée de ``crawler.metadata.name.mapping`` qui utilise l'un de ces noms continue donc de fonctionner.
Un nom que le filtre ne convertit pas est transmis sous son nom Tika 4. Par exemple, ``protected`` d'un fichier Excel devient ``msoffice:excel:protected-worksheet``. Si une entrée de ``crawler.metadata.name.mapping`` utilise un tel nom, remplacez-le par le nom de Tika 4.

Les métadonnées que Tika 4 ajoute sont traitées comme les autres : elles sont ajoutées au contenu, sauf si ``crawler.metadata.content.excludes`` correspond à leur nom.

L'exception concerne les noms qui commencent par ``tk:``, ``X-TIKA:`` ou ``zip:``, que Tika utilise pour sa gestion interne (``X-TIKA:Parsed-By`` de Tika 3 devient ``tk:parsed-by``). |Fess| les supprime avant qu'ils n'atteignent le document. Ils ne sont pas rétablis sous les noms de Tika 3 et ne sont pas ajoutés au contenu, qu'ils figurent ou non dans ``crawler.metadata.content.excludes``. Si vous associez des noms ``X-TIKA:*`` ou ``tk:*`` dans ``crawler.metadata.name.mapping`` ou les utilisez dans un script, vous n'obtenez plus ces valeurs.

Métadonnées des images dans le contenu
--------------------------------------

Jusqu'à la version 15.9, toutes les métadonnées d'un fichier image (PNG, JPEG, TIFF, GIF, BMP, etc.) étaient ajoutées au contenu ; le contenu d'une image était donc une liste de valeurs sur ses pixels, son profil colorimétrique et les réglages de l'appareil photo.
Dans la version 15.11, seules les métadonnées dont le nom correspond à ``crawler.metadata.content.image.includes`` sont ajoutées au contenu d'un document dont le type MIME est ``image/*``. Par défaut, ce sont le titre, la description, le créateur, les mots-clés, les commentaires, le copyright et les noms de lieux d'EXIF, XMP et IPTC, les propriétés de l'Explorateur Windows et les segments de texte d'un PNG.
Les autres métadonnées sont toujours extraites ; elles peuvent donc être utilisées dans ``crawler.metadata.name.mapping`` et dans les scripts. ``crawler.metadata.content.excludes`` s'applique aussi aux noms que la liste retient.

Le contenu d'une image indexée avant la mise à niveau ne change qu'à la prochaine exploration de cette image. Lorsque « Vérifier la dernière modification » (:doc:`../admin/general-guide`) est activé, ce qui est la valeur par défaut, une nouvelle exploration ignore une image inchangée ; son contenu reste donc tel quel. Pour l'actualiser, désactivez « Vérifier la dernière modification » le temps d'une exploration, ou supprimez les documents de l'index puis relancez l'exploration.

Fichiers de propriétés Tesseract et PDF d'une configuration d'exploration
-------------------------------------------------------------------------

Si une configuration d'exploration définit ``config.tika.tesseract.config`` ou ``config.tika.pdf.config``, vérifiez les fichiers de propriétés, car Tika 4 a renommé ou supprimé certaines propriétés.
Pour chaque clé qu'il ne peut pas appliquer, |Fess| écrit un avertissement dans ``fess-crawler.log`` et ignore la clé.

- ``timeoutSeconds`` du fichier Tesseract devient ``timeoutMillis``. |Fess| convertit ``timeoutSeconds`` en ``timeoutMillis`` (valeur multipliée par 1000), mais écrivez désormais ``timeoutMillis`` en millisecondes. ``crawler.document.ocr.timeout`` reste exprimé en secondes.
- Des propriétés du fichier PDF, telles que ``ocrStrategy``, ``ocrDPI``, ``ocrImageType``, ``ocrImageFormatName``, ``ocrImageQuality``, ``ocrRenderingStrategy``, ``accessChecker`` et ``renderer``, ont été supprimées de ``PDFParserConfig`` de Tika 4. |Fess| les ignore et écrit un avertissement dans ``fess-crawler.log``. L'OCR des PDF suit alors le comportement par défaut de Tika 4 : automatique, c'est-à-dire que les pages contenant peu de texte passent par l'OCR lorsque ``tesseract`` est disponible et que l'OCR est activé dans |Fess|.
- L'emplacement de ``tesseract`` ne peut plus être défini dans ``tika.xml``, et ``tesseractPath``, ``tessdataPath`` et ``imageMagickPath`` n'ont aucun effet dans le fichier Tesseract. La commande ``tesseract`` (et ImageMagick, si vous l'utilisez) doit être trouvée dans le ``PATH`` du processus du robot d'exploration.

Détection de l'encodage des caractères
--------------------------------------

Les noms d'encodage des caractères que Tika 4 indique pour les fichiers texte peuvent différer de ceux de la version 15.9. Par exemple, Shift_JIS est indiqué comme ``windows-31j``, ISO-8859-1 comme ``windows-1252`` et EUC-JP comme ``x-eucJP-Open``.

``Content-Length`` n'est plus ajouté au contenu
-----------------------------------------------

Les versions 15.8.0 et 15.9.0 ajoutaient la valeur de la métadonnée ``Content-Length`` au contenu d'un document. Pour un fichier texte brut, la valeur était ``0`` : le contenu indexé se terminait donc par une espace et ``0``.
La version 15.11 n'ajoute pas ``Content-Length`` au contenu, que ``crawler.metadata.content.excludes`` le mentionne ou non. La valeur est toujours extraite et reste donc utilisable dans ``crawler.metadata.name.mapping`` et dans les scripts.
Le contenu d'un document indexé avant la mise à niveau ne change qu'à la prochaine exploration de ce document. Comme pour les images (voir « Métadonnées des images dans le contenu » plus haut), une nouvelle exploration ignore un document inchangé ; désactivez donc « Vérifier la dernière modification » le temps d'une exploration, ou supprimez les documents puis relancez l'exploration.

Limite de tentatives du formulaire de connexion
-----------------------------------------------

Dans la version 15.9, les limites de ``theme.api.login.rate.limit.*`` ne s'appliquaient qu'à ``/api/v2/auth/login`` et non au formulaire de connexion de la page de connexion (``/login/``).
Dans la version 15.11, le formulaire utilise les mêmes limites et les mêmes compteurs. Lorsque les connexions échouées depuis la même adresse IP atteignent 10 par minute, ou que le mot de passe du même nom d'utilisateur est refusé 5 fois depuis la même adresse IP, les connexions depuis cette adresse IP, ou depuis cette combinaison d'adresse IP et de nom d'utilisateur, sont refusées pendant ``theme.api.login.lockout.seconds`` (900 secondes par défaut).
Lors du comptage des connexions, les noms d'utilisateur sont comparés sans tenir compte de la casse : ``alice`` et ``Alice`` depuis la même adresse IP partagent donc un seul compteur. Le nom d'utilisateur utilisé pour l'authentification et écrit dans les journaux reste celui qui a été saisi.
Pendant le blocage, même le bon mot de passe ne permet pas de se connecter, et la page affiche le même message que pour un mot de passe erroné. Une connexion réussie rend la place que la tentative a utilisée.
Tenez compte de cette limite pour les scripts susceptibles d'envoyer un mot de passe erroné et pour les sites où de nombreux utilisateurs partagent une même adresse IP.

Lorsqu'un proxy inverse ajoute ``X-Forwarded-For`` comme ligne d'en-tête distincte (par exemple ``option forwardfor`` de HAProxy), la version 15.11 lit toutes les lignes et utilise comme IP du client la première adresse, en partant de la droite, qui n'est pas un proxy de confiance (voir :doc:`../config/rate-limiting`). Jusqu'à la version 15.9, seule la première ligne, celle envoyée par le client, était lue ; un client pouvait donc choisir l'adresse utilisée par la limite.

(deny) dans le champ des permissions d'une configuration d'exploration
----------------------------------------------------------------------

Si vous écrivez ``(deny)`` suivi d'une espace dans le champ des permissions d'une configuration d'exploration ou d'un paramètre similaire, par exemple ``(deny) {user}name``, la version 15.9 ne l'enregistrait pas comme un refus : elle enregistrait le texte avec l'espace tel quel. Ouvrir cette configuration dans l'écran d'administration puis l'enregistrer la transformait en autorisation (``{user}name``).
La version 15.11 ne convertit pas une telle entrée. L'écran d'administration et l'API d'administration refusent une entrée de permission comportant une espace après ``(deny)`` ou ``(allow)``, ou une espace avant ``{user}``, ``{group}`` ou ``{role}``, et signalent une erreur sur le champ des permissions. Écrivez l'entrée sans espace, sous la forme ``(deny){user}name`` ou ``(allow){user}name``. Une ligne ``(deny)`` qui ne contient ni ``{user}``, ni ``{group}``, ni ``{role}`` n'est pas enregistrée.

Un paramètre enregistré dans la version 15.9 ou une version antérieure n'est pas réparé automatiquement, et l'écran d'administration affiche l'entrée telle qu'elle a été enregistrée, avec une espace au début. Enregistrée sans modification, elle est refusée avec l'erreur ci-dessus. Vérifiez le champ des permissions de chaque configuration d'exploration qui utilise ``(deny)``, saisissez de nouveau chacune de ces lignes sous la forme ``(deny){user}name`` (ou ``(allow){user}name``), enregistrez-la, puis relancez l'exploration.

Caractères de contrôle dans audit.log
-------------------------------------

Au format LTSV, tout caractère de contrôle d'un champ, ainsi que les séparateurs de ligne Unicode NEL, LS et PS, est remplacé par une espace (une tabulation par un trait de soulignement), de sorte qu'un nom d'utilisateur saisi ne puisse pas commencer un second enregistrement. La version 15.9 ne remplaçait que CR et LF.

Rôles des fichiers lus à partir des ACL
---------------------------------------

Lors de l'exploration d'un système de fichiers local (URL ``file:``) dont les fichiers ont des ACL (NTFS, par exemple), avec ``file.role.from.file`` à sa valeur par défaut ``true``, la 15.9 transformait chaque entrée d'ACL d'un fichier en un rôle autorisé à lire le document, quels que soient le type et les permissions de l'entrée. Un utilisateur auquel la lecture était refusée, ou qui n'avait reçu que l'accès en écriture, devenait donc lecteur du document indexé.

La 15.11 examine le type et les permissions de chaque entrée :

- Une entrée ALLOW qui inclut la lecture des données (``READ_DATA``) donne le rôle à l'utilisateur ou au groupe, comme avant.
- Une entrée DENY qui inclut ``READ_DATA`` donne un rôle refusé : le rôle précédé de ``role.search.denied.prefix`` (valeur par défaut ``D``), le même préfixe que celui des explorations SMB. La recherche masque le document pour cet utilisateur ou ce groupe.
- Les entrées AUDIT et ALARM, ainsi que les entrées sans ``READ_DATA``, sont ignorées.

Sur un système de fichiers à permissions POSIX, jusqu'à la 15.10, le propriétaire et le groupe d'un fichier obtenaient un rôle, qu'ils puissent le lire ou non. La 15.11 ne donne un rôle au propriétaire qu'avec la permission de lecture du propriétaire, et au groupe qu'avec la permission de lecture du groupe. La permission des autres ne donne aucun rôle, comme auparavant.

Un document conserve les rôles avec lesquels il a été indexé jusqu'à ce qu'il soit de nouveau exploré. Pour appliquer les nouvelles règles aux documents existants, relancez l'exploration de fichiers. Une exploration différentielle récupère de nouveau chaque fichier dont les rôles changent ; « Vérifier la dernière modification » peut donc rester activé.

LDAP : unités d'organisation des rôles et groupes imbriqués
-----------------------------------------------------------

Lorsque |Fess| détermine les permissions d'un utilisateur LDAP / Active Directory (voir :doc:`../config/ldap-integration`), le DN d'une entrée de groupe décide s'il s'agit d'un rôle (préfixe de permission ``role.search.role.prefix``, valeur par défaut ``R``) ou d'un groupe (``role.search.group.prefix``, valeur par défaut ``2``). Jusqu'à la 15.9, une entrée était un rôle dès que son DN contenait le texte ``ou=role`` n'importe où ; une entrée sous ``OU=Roles-Requests`` ou ``OU=RoleOwners`` était donc, elle aussi, un rôle.

La 15.11 analyse le DN et ne traite une entrée comme un rôle que si l'un de ses composants ``ou`` est exactement ``Role`` ou ``Roles`` (sans distinction de casse). Toute autre entrée est un groupe, de même qu'une entrée dont le DN ne peut pas être analysé.

Les entrées sous une OU telle que ``OU=Roles-Requests`` reçoivent donc le nom de permission d'un groupe au lieu de celui d'un rôle (``2name`` au lieu de ``Rname``), et les documents dont les permissions contiennent l'ancien nom ne correspondent plus aux utilisateurs de ces groupes. Si vous vous appuyiez sur une telle OU, déplacez les entrées dans ``OU=Role`` ou ``OU=Roles``, ou mettez à jour les paramètres de permission qui utilisent les anciens noms, puis relancez une exploration (ou une réindexation).

Lorsque ``ldap.group.filter`` est défini (il est vide par défaut), |Fess| l'utilise pour rechercher les groupes qui contiennent les groupes de l'utilisateur (groupes imbriqués). Jusqu'à la 15.9, les DN des groupes de l'utilisateur étaient insérés dans ce filtre sans être échappés. Un DN contenant un caractère échappé, comme la virgule de ``CN=Sales\, EMEA,...``, ne correspondait pas : les groupes imbriqués d'un tel groupe manquaient donc sans aucune erreur, et un DN contenant des caractères spéciaux des filtres LDAP modifiait le filtre. La 15.11 échappe les DN (RFC 4515). Les groupes imbriqués de ces groupes sont désormais trouvés, et les utilisateurs concernés obtiennent aussi les permissions de ces groupes.

Rôles transmis dans une requête sans chiffreur (cipher)
-------------------------------------------------------

|Fess| peut lire les rôles d'un utilisateur dans un paramètre de requête, un en-tête ou un cookie lorsque le composant ``roleQueryHelper`` de ``fess.xml`` définit ``parameterKey``, ``headerKey`` ou ``cookieKey``. Chaque valeur est supposée chiffrée, sauf si ``encryptedParameterValue``, ``encryptedHeaderValue`` ou ``encryptedCookieValue`` vaut ``false`` (les trois valent ``true`` par défaut).

Jusqu'à la 15.9, une valeur censée être chiffrée était lue en clair lorsqu'aucun ``cipher`` n'était défini ; n'importe quel client pouvait donc envoyer une liste de rôles. La 15.11 ignore une telle valeur et écrit un avertissement dans ``fess.log``, une seule fois après le démarrage. Une valeur dont l'indicateur vaut ``false`` est toujours lue telle quelle, et une valeur est toujours déchiffrée lorsqu'un ``cipher`` est défini.

Si votre ``roleQueryHelper`` définit l'une des clés sans ``cipher``, définissez un ``cipher`` et envoyez des valeurs chiffrées, ou mettez l'indicateur à ``false`` pour les valeurs envoyées sans chiffrement. Dans le ``fess.xml`` fourni, ces paramètres sont commentés : une installation par défaut n'est donc pas concernée.

Modifications pour les développeurs de plugins
----------------------------------------------

Les modifications suivantes concernent les plugins qui utilisent des classes de ``fess-crawler``. Recompilez un tel plugin pour la version 15.11 (voir :ref:`upgrade-plugin-versions`).

- ``ExtractData`` n'implémente plus les interfaces de Tika (``TikaCoreProperties``, ``HttpHeaders``, etc.). Les constantes de type chaîne ``CONTENT_TYPE`` et ``CONTENT_ENCODING`` sont déclarées par ``ExtractData`` lui-même. ``RESOURCE_NAME_KEY`` vaut toujours ``"resourceName"``.
- ``TikaExtractor.setTikaConfig`` et le composant ``tikaConfig`` de ``fess.xml`` ont été supprimés.
- Au niveau de journalisation ``debug``, ``CrawlJob`` ne transmet plus ``-Dorg.apache.tika.service.error.warn=true`` au robot d'exploration, car Tika 4 ne lit plus cette propriété.

Le ``WEB-INF/lib`` de la version 15.11 ne contient plus non plus les bibliothèques suivantes, que la version 15.9 fournissait. Les modules Tika 3 les apportaient ; les modules Tika 4 utilisés par la version 15.11 n'en dépendent pas. Aucune classe du WAR de la version 15.11 n'y fait référence.

- Les bibliothèques retirées sont JAXB (``jakarta.xml.bind-api``, ``jaxb-core``, ``jaxb-runtime``, ``txw2`` et ``istack-commons-runtime``), ``jempbox``, ``xmpbox`` et ``juniversalchardet``. ``jakarta.activation-api`` et ``angus-activation`` sont toujours incluses.
- Si votre plugin utilise des classes de ces bibliothèques, incluez-les dans le JAR du plugin (par exemple avec le Maven Shade Plugin). Un plugin peut s'appuyer sur les classes fournies par le WAR, mais pas sur celles d'un autre plugin, et le WAR de la version 15.11 ne fournit plus celles-ci. Les classes de ``WEB-INF/lib`` sont résolues avant celles de ``WEB-INF/plugin`` : inclure une bibliothèque que le WAR ne contient pas ne crée donc aucun doublon.
- Pour savoir si un plugin est concerné, vérifiez si les classes dont il a besoin figurent dans les JAR du ``WEB-INF/lib`` de la version 15.11. Un traitement qui utilise une classe retirée échoue à l'exécution, par exemple avec ``NoClassDefFoundError`` ; les traitements qui n'utilisent pas ces classes ne sont pas concernés.

Un plugin ou une personnalisation qui étend ``PasswordHashHelper`` doit être adapté. Les constantes publiques ``BCRYPT_PREFIX`` et ``BCRYPT_MAX_PASSWORD_BYTES`` ainsi que les membres protégés ``getEncoders``, ``ID_BCRYPT``, ``parseBcryptCost``, ``resolveBcryptCost`` et ``getDummyBcryptHash`` ont été supprimés. Les éléments propres à BCrypt sont passés dans ``BcryptPasswordEncoder`` (qui possède ``MAX_PASSWORD_BYTES``), et l'interface interne ``PasswordEncoder`` est désormais l'interface publique ``org.codelibs.fess.crypto.password.PasswordEncoder`` (voir :ref:`webapp-plugin-password-encoder`).

Plugins construits pour la version 15.9
---------------------------------------

Des plugins construits pour la version 15.9.0 ont pu être installés, démarrés et utilisés pour explorer sur le war de la version 15.10 sans être reconstruits. Il s'agit du résultat d'une vérification et non d'une garantie de compatibilité, et un plugin qui utilise des classes de ``fess-crawler`` doit toujours être reconstruit, comme indiqué dans « Modifications pour les développeurs de plugins ».

Remplacez malgré tout les plugins par les versions de la 15.11 (voir :ref:`upgrade-plugin-versions`). ``bin/fess-setup check`` signale le jar d'un plugin de la 15.9.0 comme FAIL (« construit pour une autre version ») et renvoie à ``upgrade plugins``.

En particulier, ne conservez pas les jar de la 15.9.0 de ``fess-storage-s3`` et ``fess-storage-gcs``. Ces plugins de la 15.9.0 ne renvoient pas d'erreur lorsque la liste du stockage échoue. Lorsque le stockage est injoignable, que les identifiants sont erronés ou que le bucket n'existe pas, ``/api/admin/storage/list`` de l'API d'administration répond donc quand même par une liste vide réussie, ``{"items":[],"status":0}``. Les plugins de la 15.11 lèvent l'échec sous forme d'exception, et la 15.11 en fait une réponse d'erreur. Si les anciens jar restent en place, cette amélioration de la 15.11 n'a aucun effet.

Mise à niveau de 15.8 vers 15.11
================================

Si vous effectuez une mise à niveau depuis la 15.8, les changements suivants ne sont pas
rétrocompatibles. Si vous effectuez une mise à niveau depuis la 15.7 ou antérieure, ils s'appliquent
aussi à vous : lisez toutes les sections de « Suppression de l'OpenSearch intégré » à « Appliquer
les nouveaux champs et la normalisation des kana à un index de documents existant » (l'OpenSearch
intégré, le moteur de script, les plugins S3 et SSO, la tâche Index Exporter, etc.), puis
« Migrations selon les fonctionnalités » à la fin de cette page.

Suppression de l'OpenSearch intégré
-----------------------------------

Jusqu'à la 15.8, démarrer ``bin/fess`` sans définir ``SEARCH_ENGINE_HTTP_URL`` amenait |Fess| à
exécuter un nœud OpenSearch dans sa propre JVM. Cette configuration disparaît en 15.11 : le moteur
de recherche est toujours un serveur distinct.

``bin/fess.in.sh`` définit désormais ``SEARCH_ENGINE_HTTP_URL=http://localhost:9200`` par défaut.
|Fess| refuse de démarrer si aucun OpenSearch n'est joignable. ``bin/fess-setup install
opensearch`` en installe un (Linux et Windows uniquement ; OpenSearch ne publie pas de version
macOS, utilisez donc Homebrew ou Docker).

|Fess| a également besoin que ``FESS_DICTIONARY_PATH`` corresponde à ``configsync.config_path``
dans le fichier ``opensearch.yml`` de cet OpenSearch ; sans cela, |Fess| ne peut pas créer ses
index. Le ``bin/fess.in.sh`` de la 15.11 (``bin\fess.in.bat`` sous Windows) le définit par lui-même
lorsque ``opensearch/`` dans le répertoire de |Fess| contient exactement un OpenSearch installé par
``bin/fess-setup install opensearch``. Pour tout autre OpenSearch, définissez-le comme décrit dans
:doc:`install-linux` ou :doc:`install-windows`.

Sont également supprimés :

- le répertoire ``es/`` (``es/modules``, ``es/plugins`` et ``es/data``)
- ``-Dfess.es.dir`` et ``SEARCH_ENGINE_HOME``
- ``bin/module.xml`` et ``bin/plugin.xml``
- les valeurs de repli des anciennes clés de configuration ``elasticsearch.*``

Un moteur antérieur à OpenSearch 3 interrompt désormais le démarrage, alors que la 15.8 se
contentait de journaliser une erreur et de poursuivre. Ces versions n'implémentent pas le tri
``_shard_doc`` dont dépendent toutes les opérations parcourant l'ensemble des résultats, et via
HTTP une telle requête reste bloquée au lieu d'échouer.

.. warning::

   Les données d'index d'une installation intégrée ne peuvent pas être reprises. Mettez en place
   un nouveau serveur OpenSearch externe, transférez les paramètres via « Sauvegarde » dans
   l'écran d'administration, puis relancez une exploration. La sauvegarde couvre les paramètres
   d'exploration, les utilisateurs et les journaux ; elle ne contient **pas** les documents
   explorés.

.. note::

   Deux points à connaître lorsque vous restaurez une sauvegarde de la 15.8 sur le nouveau serveur
   15.11 :

   - Les tâches ne sont restaurées que si elles sont plus récentes que celles du serveur. Les tâches
     fournies que vous n'avez jamais modifiées sous 15.8 gardent donc leur version JavaScript de la
     15.11. Une tâche que vous avez modifiée ou créée sous 15.8 revient avec le moteur de script avec
     lequel elle a été enregistrée, soit ``groovy`` pour une tâche fournie, et sans le plugin
     ``fess-script-groovy`` elle échoue avec ``groovy is not found``. Installez le plugin ou faites
     passer ces tâches à JavaScript ; les deux sont décrits dans :ref:`upgrade-159-script-engine`.
   - Les mots de passe et secrets enregistrés dans les paramètres de l'authentification Web, des
     configurations d'exploration et des configurations de magasin de données sont chiffrés avec
     ``app.cipher.key``. Définissez la valeur de l'ancienne installation dans le
     ``fess_config.properties`` du nouveau serveur, comme décrit dans
     :ref:`upgrade-159-carried-over-config` ; sinon ils ne peuvent pas être déchiffrés.

Le robot Playwright passe dans un plugin
----------------------------------------

Le robot Playwright, ainsi que les exécutables Node.js qu'il utilise, ne font plus partie de la
distribution. Dans ``fess-15.8.0.zip`` (457,1 Mio), le paquet de pilotes Playwright qui contenait
les exécutables Node.js occupait 204,3 Mio.

Si une configuration d'exploration désigne le client Playwright, par exemple avec
``client.crawlerClients=playwright:http://.*`` dans ses paramètres, installez à la fois le
plugin et Node.js. Le plugin s'installe également depuis la page « Système » → « Plugin » de l'écran
d'administration. ``bin/fess.in.sh`` détecte Node.js et définit ``PLAYWRIGHT_NODEJS_PATH``.

::

    $ bin/fess-setup install plugin fess-crawler-playwright
    $ bin/fess-setup install nodejs

Sans le plugin, une telle configuration est toujours explorée, mais avec le client HTTP ordinaire :
le texte produit uniquement par JavaScript n'est donc pas indexé. La tâche d'exploration se termine
malgré tout avec succès et aucune URL d'échec n'est enregistrée. À chaque exploration,
``fess-crawler.log`` consigne un avertissement par configuration d'exploration, qui nomme le plugin
et les deux commandes ci-dessus.

Le plugin ``fess-thumbnail-playwright``, qui génère avec Playwright les miniatures des pages HTML,
s'exécute lui aussi sur Node.js. Si vous l'utilisez, installez Node.js avec
``bin/fess-setup install nodejs`` ; la même installation sert aux deux plugins.

Rien à faire si vous n'utilisez ni le robot Playwright ni le plugin ``fess-thumbnail-playwright``.

Google Cloud Storage passe dans un plugin
-----------------------------------------

Le SDK Google Cloud Storage ne fait plus partie de la distribution : l'exploration ``gcs://``
et le type de stockage ``gcs`` proviennent désormais du plugin ``fess-storage-gcs``.
Installez-le depuis la page « Système » → « Plugin » de l'écran d'administration ou avec la
commande ci-dessous.

::

    $ bin/fess-setup install plugin fess-storage-gcs

``gcs`` a également quitté la valeur fournie de ``crawler.file.protocols``, qui est
maintenant ``file,smb,smb1,ftp`` ; le plugin la rétablit lors de son installation.
Jusque-là, une configuration d'exploration de fichiers dont le chemin commence par ``gcs:``
est signalée par un avertissement et ne récupère rien. Une installation mise à niveau conserve
son propre ``crawler.file.protocols``, le chemin est donc toujours accepté mais aucun client
d'exploration ne le prend en charge ; dans une nouvelle installation, ``gcs:`` n'est pas un
protocole configuré, l'écran d'administration refuse donc d'enregistrer le chemin et un chemin
enregistré auparavant est lu comme un chemin de fichier local. La page de stockage journalise
elle aussi un avertissement et affiche l'échec comme une erreur nommant le plugin à installer,
là où elle n'affichait auparavant qu'une liste de fichiers vide.

Rien à faire si vous n'utilisez pas Google Cloud Storage. Amazon S3 et les stockages
compatibles S3 sont passés dans un plugin de la même manière ; voir la section
suivante.

Amazon S3 passe dans un plugin
------------------------------

Le SDK AWS ne fait plus partie de la distribution : l'exploration ``s3://`` et les types de
stockage ``s3`` et ``s3_compat`` proviennent désormais du plugin ``fess-storage-s3``.
Installez-le depuis la page « Système » → « Plugin » de l'écran d'administration ou avec la
commande ci-dessous.

::

    $ bin/fess-setup install plugin fess-storage-s3

``s3`` a également quitté la valeur fournie de ``crawler.file.protocols``, qui est maintenant
``file,smb,smb1,ftp`` ; le plugin la rétablit lors de son installation. ``storage.type`` vaut
toujours ``auto`` par défaut, ce qui se résout en S3 lorsque aucun point de terminaison n'est
défini : la page de stockage de l'écran d'administration ne fonctionne donc qu'après
l'installation du plugin, même si vous n'avez jamais indiqué ``s3`` vous-même. Vos valeurs
``storage.*`` sont conservées, car elles se trouvent dans ``WEB-INF/conf/system.properties``,
et un ``crawler.file.protocols`` existant n'est pas non plus remplacé par la mise à niveau.

Rien à faire si vous n'utilisez pas Amazon S3 ni un stockage compatible S3.

L'authentification SSO passe dans des plugins
---------------------------------------------

Aucun des quatre authentificateurs SSO ne fait plus partie de la distribution : chaque valeur
de ``sso.type`` provient désormais de son propre plugin, qui embarque la bibliothèque
d'identité dont il a besoin : ``saml`` de ``fess-sso-saml``, ``spnego`` de
``fess-sso-spnego``, ``entraid`` (et l'ancien ``aad``) de ``fess-sso-entraid`` et ``oic`` de
``fess-sso-oidc``. Notez la dernière paire : le plugin s'appelle ``fess-sso-oidc`` alors que la
valeur de ``sso.type`` reste ``oic`` ; c'est le seul endroit où les deux diffèrent. Installez
celui que vous utilisez depuis la page « Système » → « Plugin » de l'écran d'administration ou avec
la commande ci-dessous.

::

    $ bin/fess-setup install plugin fess-sso-saml

Vos paramètres sont conservés, car ``sso.type`` et les clés ``saml.*``, ``spnego.*``,
``entraid.*``, ``aad.*`` et ``oic.*`` se trouvent dans ``WEB-INF/conf/system.properties``. De
plus, « Système » → « Général » de l'écran d'administration propose toujours les quatre types
et affiche toujours leurs paramètres, car un plugin ne peut pas fournir de JSP : rien sur cet
écran ne signale donc un plugin manquant.

Jusqu'à l'installation du plugin, une requête vers ``/sso/`` est redirigée vers la page de
connexion, qui signale l'échec de la connexion SSO, et personne ne peut se connecter via le
SSO. La 15.11 journalise dans ``fess.log`` un avertissement nommant le composant recherché et le
plugin qui le fournit, là où jusqu'à la 15.8 rien n'était journalisé à aucun niveau.

Le plugin ``oic`` est plus strict que l'authentificateur de la 15.8. ``oic.token.server.url`` doit
être en HTTPS (``http`` uniquement pour ``localhost``, ``127.x.x.x`` et ``::1``), les claims
``aud`` et ``exp`` de l'ID Token sont vérifiés, et ``iss`` est vérifié lorsque la nouvelle clé
``oic.issuer`` est définie. Pour plus de détails, consultez :doc:`../config/sso-oidc`.

En 15.8, ``oic.token.server.url`` pouvait être une URL ``http`` vers n'importe quel hôte. En 15.11, ``http`` vers un nom de service Docker Compose (par exemple ``http://keycloak:8080/...``) ou un nom d'hôte interne est refusé, même s'il désigne la même machine. La connexion échoue alors et ``fess.log`` contient un avertissement commençant par ``Failed to process the OpenID Connect callback: oic.token.server.url must be https``. Remplacez le point de terminaison de jeton par une URL HTTPS avant la mise à niveau.

Il est aussi recommandé de définir ``oic.issuer`` avec la valeur ``issuer`` du document Discovery de l'OP. Sans cette valeur, ``iss`` n'est pas vérifié et un avertissement est journalisé lors de la première connexion après le démarrage. Définir ``oic.issuer`` n'assouplit pas la règle HTTPS.

15.11 vérifie aussi le ``nonce`` de l'ID Token. Un ``nonce`` est envoyé avec chaque requête d'autorisation, et la connexion est refusée si l'ID Token ne contient pas de claim ``nonce`` de même valeur. OpenID Connect Core exige que l'OP renvoie le ``nonce``, mais un OP qui ne le fait pas ne permet plus de se connecter, et aucun paramètre ne permet de désactiver cette vérification. Avant la mise à jour, vérifiez que l'OP utilisé renvoie le claim ``nonce``. Une connexion commencée avant la mise à jour du plugin échoue une fois ; recommencez-la.

Rien à faire si vous n'utilisez pas le SSO, c'est-à-dire si ``sso.type`` vaut ``none`` ou n'est
pas défini.

.. _upgrade-159-script-engine:

Le moteur de script intégré passe de Groovy à JavaScript
--------------------------------------------------------

Jusqu'à la 15.8, le moteur de script intégré était Groovy et ``job.default.script`` avait pour
valeur par défaut ``groovy``. En 15.11, le moteur intégré est JavaScript et la valeur par défaut
est ``javascript``. Groovy n'est plus intégré : il est fourni par le plugin
``fess-script-groovy``, qui doit être installé pour qu'un ``scriptType`` valant ``groovy`` puisse
être résolu.

Une mise à niveau ne modifie pas le moteur enregistré avec un paramètre, et un paramètre enregistré
avant la 15.9 sans moteur compte comme ``groovy``. Sans le plugin, les éléments suivants cessent de
fonctionner :

- Les tâches planifiées enregistrées en ``groovy``. **Cela concerne aussi les tâches que la 15.8 a
  créées elle-même :** Default Crawler, Suggest Indexer, Config Reloader, Log Aggregator, Doc
  Purger et les autres tâches fournies sont toutes enregistrées en ``groovy``, et au démarrage la
  15.11 n'ajoute que les tâches fournies qui n'existent pas encore : elle ne les modifie donc pas.
  Chacune d'elles échoue à chaque déclenchement planifié, si bien que Default Crawler n'explore
  plus rien. La plupart des tâches fournies ont « Journalisation » désactivée : leurs échecs
  n'apparaissent pas dans le journal des tâches, seulement sous la forme d'avertissements
  ``Failed to execute job`` dans ``fess.log``.
- Les configurations d'exploration Web et de fichiers dont les « Paramètres de configuration »
  contiennent des scripts de champ (``field.script.<nom du champ>``). Chaque document d'une telle
  configuration échoue avec une ``ScriptEngineException`` et est enregistré comme URL d'échec,
  alors que la tâche d'exploration elle-même se termine avec succès.
- Les configurations de magasin de données dotées d'un « Script ». Les valeurs qui ne sont pas un simple nom de
  paramètre ne peuvent pas être évaluées ; voir :doc:`../config/datastore/ds-overview`.
- Les règles de boost de document. Une telle règle ne booste rien.
- Les mappages de chemin dont le « Remplacement » commence par ``groovy:``. Un tel mappage n'est
  pas appliqué et les URL restent inchangées.

Après le premier démarrage, recherchez dans ``fess.log`` un avertissement commençant par
``Settings use the script engine groovy, which is not registered``. |Fess| vérifie une fois au
démarrage les paramètres ci-dessus et indique, pour chaque type, combien utilisent un moteur
qu'aucun plugin ne fournit. Il mentionne aussi ``job.default.script`` lorsqu'un
``fess_config.properties`` repris de la 15.8 indique encore ``groovy`` ; dans ce cas, les tâches
créées après la mise à niveau utilisent elles aussi Groovy (voir
:ref:`upgrade-159-carried-over-config`). Deux solutions sont possibles :

- Installez le plugin et redémarrez |Fess|. Les scripts Groovy enregistrés s'exécutent alors sans
  modification et l'avertissement n'est plus journalisé. Le plugin peut aussi être installé depuis
  « Système » → « Plugin » dans l'écran d'administration.

  ::

      $ bin/fess-setup install plugin fess-script-groovy

- Passez chaque paramètre à JavaScript. Réécrivez d'abord toute syntaxe que seul Groovy accepte,
  puis sélectionnez JavaScript :

  - Tâches planifiées : sous « Système » → « Planificateur », réglez « Méthode d'exécution » sur
    ``javascript``. Les scripts des tâches fournies sont du JavaScript valide tels quels, à deux
    exceptions près : Thumbnail Purger utilise le littéral ``long`` Groovy ``1000L``, que
    JavaScript refuse (écrivez ``1000``), et Index Exporter nécessite la modification décrite dans
    :ref:`upgrade-159-index-exporter`. Un littéral de tableau JavaScript est converti
    automatiquement en ``String[]`` Java, ce qui rend inutiles les conversions ``as String[]`` de
    la forme Groovy :

    ::

        return container.getComponent("crawlJob").logLevel("info").webConfigIds(["1", "2"]).fileConfigIds(["1"]).dataConfigIds([]).execute(executor);

  - Configurations d'exploration Web et de fichiers : ajoutez ``config.script.type=javascript``
    aux « Paramètres de configuration ».
  - Configurations de magasin de données : ajoutez ``script_type=javascript`` aux « Paramètres ».
  - Règles de boost de document : réglez « Type de Script » sur ``javascript``.
  - Mappages de chemin : commencez le « Remplacement » par ``javascript:`` au lieu de
    ``groovy:``.
  - ``job.default.script`` : définissez-le sur ``javascript`` dans un ``fess_config.properties``
    repris de la 15.8.

``crawler.default.script`` a été supprimé
-----------------------------------------

``crawler.default.script`` n'existe plus dans ``fess_config.properties``. Supprimez-le de votre
configuration ; une valeur laissée sous ce nom n'a aucun effet.

Le protocole d'exploration ``storage`` a été supprimé
-----------------------------------------------------

``storage`` n'est plus accepté dans ``crawler.file.protocols`` ; la valeur fournie est
``file,smb,smb1,ftp``. Utilisez ``s3`` à la place et remplacez par un chemin ``s3:`` toute
configuration d'exploration de fichiers dont le chemin commence par ``storage:``. ``s3`` nécessite
le plugin ``fess-storage-s3``.

.. _upgrade-159-index-exporter:

La tâche Index Exporter désigne un paquet supprimé
--------------------------------------------------

La 15.11 ne contient plus les classes ``org.opensearch`` ; les constructeurs de requêtes utilisés
par les scripts de tâche se trouvent désormais sous ``org.codelibs.fesen.opensearch``. Le script
que la 15.8 a enregistré pour la tâche Index Exporter désigne
``org.opensearch.index.query.QueryBuilders`` et la mise à niveau ne le remplace pas : la tâche
échoue donc même avec ``fess-script-groovy`` installé. Elle est fournie désactivée et sans
planification, cela ne vous concerne donc que si vous l'exécutez. Ouvrez-la sous « Système » →
« Planificateur » et remplacez le paquet dans son script par celui de la 15.11 :

::

    return new org.codelibs.fess.job.IndexExportJob().query(org.codelibs.fesen.opensearch.index.query.QueryBuilders.matchAllQuery()).execute()

Modifiez de la même manière tout script de votre cru qui désigne ``org.opensearch.index.query``.
Voir :doc:`../config/admin-index-export` pour d'autres exemples de requêtes.

.. _upgrade-159-carried-over-config:

Fichiers de configuration repris de la 15.8
-------------------------------------------

La procédure ZIP de l'étape 3 copie ``fess_config.properties`` et ``bin/fess.in.sh`` depuis
l'ancienne installation, et une mise à niveau RPM conserve un ``/etc/fess/fess_config.properties``
que vous avez modifié (le fichier de la 15.11 est placé à côté sous le nom
``fess_config.properties.rpmnew``). Une mise à niveau DEB fait de même lorsque vous conservez votre
version à la question (le fichier de la 15.11 est placé à côté sous le nom
``fess_config.properties.dpkg-dist``). Dans tous les cas, la 15.11 fonctionne ensuite avec les
valeurs de la 15.8, y compris celles dont la valeur fournie a changé en 15.11. Vérifiez au moins les
clés suivantes.

.. list-table::
   :header-rows: 1

   * - Clé
     - 15.8.0
     - 15.11
     - Effet si la valeur de la 15.8 est conservée
   * - ``job.default.script``
     - ``groovy``
     - ``javascript``
     - Les tâches créées sous « Système » → « Planificateur » utilisent ``groovy`` par défaut et
       échouent sans le plugin ``fess-script-groovy``.
   * - ``job.template.script``
     - Forme Groovy avec ``as String[]``
     - Forme JavaScript
     - Une tâche créée depuis une configuration d'exploration reçoit un script Groovy.
   * - ``crawler.file.protocols``
     - ``file,smb,smb1,ftp,storage,s3,gcs``
     - ``file,smb,smb1,ftp``
     - Un chemin commençant par ``s3:`` ou ``gcs:`` est toujours accepté sans son plugin, puis
       ignoré avec un avertissement lors de l'exploration. ``storage`` n'est plus pris en charge.
   * - ``search_engine.http.url``
     - ``http://localhost:9201``
     - ``http://localhost:9200``
     - Utilisée lorsque ``SEARCH_ENGINE_HTTP_URL`` n'est pas défini, comme dans un
       ``bin/fess.in.sh`` copié de la 15.8 où vous ne l'avez pas défini. |Fess| cherche alors
       OpenSearch sur le port 9201, celui de l'OpenSearch intégré supprimé en 15.11.
   * - ``jvm.crawler.options``, ``jvm.thumbnail.options``
     - ``-Djcifs.smb.client.*``, ``-Djcifs.smb1.smb.client.*``
     - ``-Djcifs.client.*``
     - Les délais d'attente SMB restent aux valeurs par défaut de jcifs ; voir
       :ref:`upgrade-159-jcifs`.
   * - ``response.headers``
     - Contient la ligne ``text/html=Content-Security-Policy: reflected-xss block``
     - Ligne supprimée
     - La page de connexion, l'interface d'administration et les autres pages que |Fess| génère
       lui-même sont envoyées avec un en-tête ``Content-Security-Policy: reflected-xss block``
       qu'aucun navigateur ne reconnaît, et la console du navigateur consigne
       ``Unrecognized Content-Security-Policy directive 'reflected-xss'``. L'en-tête ne restreint
       rien. Supprimez la ligne, comme décrit ci-dessous.
   * - ``app.encrypt.property.pattern``
     - ``.*password|.*key|.*token|.*secret``
     - ``(?i).*password|.*passphrase|.*key|.*token|.*secret``
     - Un paramètre dont le nom se termine par ``passphrase`` (par exemple ``ssh.passphrase`` d'une
       configuration de magasin de données) est enregistré en clair. Il en va de même pour un paramètre tel que ``client.proxyPassword`` ou ``client.secretKey``, car l'ancien motif est sensible à la casse. Une valeur enregistrée auparavant reste en
       clair jusqu'à ce que le paramètre soit de nouveau enregistré avec le motif de la 15.11.
   * - ``index.backup.log.targets``
     - ``click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - ``chat_log.ndjson,click_log.ndjson,favorite_log.ndjson,search_log.ndjson,user_info.ndjson``
     - La page « Informations système » → « Sauvegarde » ne propose pas ``chat_log.ndjson``.
   * - ``index.export.exclude.fields``
     - ``cache``
     - ``cache,tag,content_chunk_vector``
     - Le champ ``tag``, qui contient les tags des utilisateurs, et le champ ``content_chunk_vector``, qui contient
       les vecteurs des fragments, ne sont pas exclus des fichiers qu'écrit la tâche Index Export.
   * - ``crawler.default.script``, ``theme.allowed.archive.extensions``,
       ``theme.assets.cache.max.age``, ``theme.assets.precompressed``,
       ``rag.chat.message.max.length``, ``supported.uploaded.js.extentions``,
       ``supported.uploaded.css.extentions``, ``supported.uploaded.media.extentions``,
       ``supported.uploaded.files``, ``online.help.name.design``
     - Présentes
     - Supprimées
     - Aucun effet ; supprimez-les.

La valeur fournie de ``response.headers`` contient, de la 15.0 à la 15.8, la ligne
``text/html=Content-Security-Policy: reflected-xss block``. ``reflected-xss`` était une directive d'un
des premiers brouillons de Content-Security-Policy que les navigateurs ne reconnaissent plus ;
l'en-tête ne restreint donc rien et n'ajoute qu'une erreur dans la console. La 15.11 ne fournit plus
cette ligne (les lignes ``X-XSS-Protection`` et ``X-Frame-Options`` ne changent pas), mais un
``response.headers`` repris de la 15.8 la conserve. Supprimez uniquement cette ligne de
``response.headers`` dans ``fess_config.properties``. Le ``\n\`` à la fin de chaque ligne poursuit la
valeur sur la ligne suivante ; si vous supprimez la ligne entière, les autres restent intactes :

::

    text/html=Content-Security-Policy: reflected-xss block\n\

Si vous définissez ``response.headers`` avec ``-Dfess.config.response.headers``, supprimez la même
entrée de cette valeur.

Un ``bin/fess.in.sh`` copié de la 15.8 ne contient pas non plus deux éléments présents dans le
fichier de la 15.11. Il laisse ``SEARCH_ENGINE_HTTP_URL`` non défini, sauf si vous l'avez défini
vous-même, alors que la 15.11 définit ``http://localhost:9200``, et il ne recherche pas le Node.js
installé par ``bin/fess-setup install nodejs`` : les plugins Playwright ne trouvent donc Node.js que si
vous définissez ``PLAYWRIGHT_NODEJS_PATH``.

Plutôt que de copier l'un ou l'autre fichier en entier, partez du fichier fourni avec la 15.11 et
réappliquez les valeurs que vous avez modifiées. ``diff`` les affiche :

::

    $ diff /path/to/old-fess/app/WEB-INF/classes/fess_config.properties /path/to/fess-15.11.0/app/WEB-INF/classes/fess_config.properties
    $ diff /path/to/old-fess/bin/fess.in.sh /path/to/fess-15.11.0/bin/fess.in.sh

Pour une mise à niveau RPM, comparez de la même manière ``/etc/fess/fess_config.properties`` avec
``/etc/fess/fess_config.properties.rpmnew``, et pour une mise à niveau DEB avec
``/etc/fess/fess_config.properties.dpkg-dist``. Un ``fess_config.properties`` que vous n'avez jamais
modifié est remplacé par le fichier de la 15.11 lors d'une mise à niveau DEB (voir l'étape 3) : il
part donc des valeurs de la 15.11.

``app.cipher.key`` est une valeur à reprendre impérativement, même si la 15.11 ne l'a pas modifiée. C'est la
clé qui chiffre les mots de passe et secrets enregistrés dans les paramètres de l'authentification
Web, des configurations d'exploration et des configurations de magasin de données. L'installation que vous mettez
à niveau ou dans laquelle vous restaurez doit utiliser la même ``app.cipher.key`` que l'installation
qui a enregistré les données : reprenez la clé avec la sauvegarde.

Si l'installation fonctionne avec une clé différente, par exemple parce que vous avez pris le
``fess_config.properties`` fourni ou restauré une sauvegarde sur un serveur qui utilise une autre clé,
les valeurs enregistrées ne peuvent pas être déchiffrées : ``fess-crawler.log`` consigne une
``CipherFailureException`` et une telle configuration n'est pas explorée.

Seules les configurations contenant une valeur qui ne peut pas être déchiffrée sont ignorées ; les autres configurations de la même exploration sont indexées. Lorsqu'une configuration d'exploration Web ou de fichiers est ignorée, la tâche d'exploration échoue après l'exploration des autres. Une configuration de magasin de données ignorée ne fait pas échouer la tâche. Dans les deux cas, le journal des tâches indique les noms et les ID des configurations ignorées. Le message de la ``CipherFailureException`` indique le type, le nom et l'ID de cette configuration ainsi que la clé du paramètre qui n'a pas pu être déchiffré, et précise que ``app.cipher.key`` peut différer de la clé utilisée lors de l'enregistrement (ni la valeur chiffrée ni la clé elle-même ne sont affichées). Rétablissez la valeur d'origine de ``app.cipher.key``.

Pour changer ``app.cipher.key`` délibérément, saisissez de nouveau les secrets enregistrés après le
changement. Ouvrez depuis son écran de modification chaque configuration d'exploration Web ou de
fichiers, authentification Web ou de fichiers et configuration de magasin de données qui contient des valeurs
chiffrées, et remplacez chaque valeur de paramètre qui commence par ``{cipher}`` par sa valeur en clair.
Tant qu'il en reste une, l'enregistrement échoue avec « Échec de la mise à jour des données. » et
``Failed to decrypt a parameter: key=...``, qui nomme la clé. Pour une authentification Web ou de
fichiers, saisissez aussi de nouveau le mot de passe : l'écran affiche le champ vide avec « Le mot de
passe enregistré n'a pas pu être déchiffré avec le app.cipher.key actuel. Saisissez à nouveau le mot de
passe. » Saisissez aussi de nouveau le mot de passe de l'administrateur LDAP (mot de passe du DN de
liaison) de l'écran Général : il est enregistré chiffré, sous la forme d'une valeur ``{cipher}``, dans
``system.properties``. Après un enregistrement qui a échoué, rouvrez l'écran de modification au lieu de soumettre de
nouveau la page d'erreur. |Fess| chiffre les valeurs avec la nouvelle clé à l'enregistrement, et
l'exploration suivante les déchiffre. Le code utilisateur d'un utilisateur connecté est son ID
utilisateur chiffré avec ``app.cipher.key`` ; après le changement, les utilisateurs connectés reçoivent
donc de nouveaux codes utilisateur, et les données enregistrées sous les anciens codes, comme les favoris
et les journaux de recherche, ne sont pas liées aux nouveaux.

Modifiez les configurations sur place plutôt que de les supprimer et de les recréer. Une configuration
d'exploration recréée reçoit un nouvel ID, alors que ses authentifications Web ou de fichiers et ses
en-têtes de requête, les tâches planifiées qui nomment l'ID et les documents indexés (leur
``config_id``) font référence à l'ancien ID. Supprimer une configuration d'exploration Web supprime
aussi ses authentifications et ses en-têtes de requête.

.. note::

   |Fess| 15.9 enregistre aussi le ``password`` de l'authentification Web et de fichiers, chiffré avec ``app.cipher.key`` ;
   ``fess_basic_config.bulk`` et ``fess_config.bulk`` d'une sauvegarde contiennent donc les valeurs chiffrées. Restaurez
   une telle sauvegarde dans une installation qui utilise la même ``app.cipher.key`` ; avec une clé différente, les
   explorations qui utilisent ces identifiants échouent avec une erreur jusqu'à ce que la clé d'origine soit définie.
   Une sauvegarde créée avant la 15.9 les contient en clair et continue de fonctionner (voir :doc:`../admin/backup-guide`).

.. _upgrade-159-jcifs:

Les délais d'attente SMB utilisent les noms de propriétés de jcifs 3
--------------------------------------------------------------------

jcifs, la bibliothèque qu'utilise |Fess| pour explorer les serveurs de fichiers SMB, a renommé ses
propriétés dans sa version 3 : ``jcifs.smb.client.*`` est devenu ``jcifs.client.*``, et les noms
distincts ``jcifs.smb1.smb.client.*`` pour SMB1 ont été regroupés dans ces mêmes propriétés.
Jusqu'à la 15.8, ``jvm.crawler.options`` et ``jvm.thumbnail.options`` transmettaient encore les
anciens noms, que jcifs ignore : les explorations SMB fonctionnaient donc avec les valeurs par
défaut de jcifs. La 15.11 transmet les nouveaux noms :

::

    -Djcifs.client.responseTimeout=30000
    -Djcifs.client.soTimeout=35000
    -Djcifs.client.connTimeout=60000
    -Djcifs.client.sessionTimeout=60000

Les délais de connexion et de session prennent donc effet pour la première fois et passent de la
valeur par défaut de jcifs, 35 secondes, à 60 secondes : une exploration attend désormais jusqu'à
60 secondes un serveur SMB qui ne répond pas. Les délais de réponse et de socket sont égaux aux
valeurs par défaut de jcifs et ne changent donc pas.

Si vous avez modifié ces délais, renommez-les dans les deux options. Sous les anciens noms, ils
n'avaient pas non plus d'effet en 15.8. Un ``fess_config.properties`` repris de la 15.8 conserve
les anciens noms, et avec eux les valeurs par défaut de jcifs.

Quatre propriétés sans effet ont été supprimées
-----------------------------------------------

Les clés suivantes n'existent plus dans ``fess_config.properties``. |Fess| ne les a jamais lues
dans ce fichier : une valeur laissée sous ces noms reste donc sans effet, comme auparavant.

- ``theme.allowed.archive.extensions``
- ``theme.assets.cache.max.age``
- ``theme.assets.precompressed``
- ``rag.chat.message.max.length``

La limite définie par ``rag.chat.message.max.length`` fonctionne toujours, mais elle est lue comme
propriété système : définissez-la dans ``app/WEB-INF/conf/system.properties`` ou avec
``-Dfess.system.rag.chat.message.max.length``, comme décrit dans :doc:`../config/rag-chat`.

.. _upgrade-159-static-theme:

L'écran de recherche est désormais un thème
----------------------------------------------------

L'écran de recherche est servi par le thème ``standard``, fourni avec |Fess|, sauf si un
autre thème est sélectionné. Cela s'applique à ``/``, ``/search``, ``/advance``, ``/help``,
``/profile``, ``/cache``, ``/chat`` et aux pages d'erreur. Jusqu'à la 15.8, ces pages étaient des
JSP, sauf si un thème par défaut était défini.

Le basculement a également lieu lors de la mise à niveau. Une installation 15.8 qui n'a jamais
défini de thème par défaut n'a pas de ``theme.default`` dans ``system.properties`` : après la mise
à niveau, elle affiche donc le thème ; rien n'est écrit dans la configuration et rien
n'est journalisé. Aucun paramètre ne permet de revenir à l'écran de recherche JSP. Si vous aviez
défini un thème par défaut en 15.8, ce paramètre est conservé ; installez la version 15.11 du thème
(``bin/fess-setup install theme <name>``), car un thème par défaut qui désigne un thème non
installé se rabat sur ``standard``, avec un avertissement dans ``fess.log``.

Si vous avez modifié les JSP, le CSS ou les images de l'écran de recherche, via « Conception de la
page » dans l'écran d'administration ou dans un plugin de thème JAR, ces modifications ne
s'affichent plus. Reportez-les dans un thème : copiez le thème fourni et modifiez la
copie, comme décrit dans :ref:`theme-customize-bundled`, ou installez un thème publié depuis
« Système » → « Thème » dans l'écran d'administration ou avec
``bin/fess-setup install theme <name>``. Une apparence propre à un hôte virtuel est désormais un thème portant le nom de
cet hôte virtuel ; voir :doc:`../config/security-virtual-host`.

Ces deux fonctionnalités ont également disparu :

- L'écran de connexion par hôte virtuel. Jusqu'en 15.8, l'enregistrement de « Système » → « Général »
  copiait les JSP, y compris l'écran de connexion, dans ``WEB-INF/view/<nom de l'hôte virtuel>/``, et
  on pouvait les modifier par hôte virtuel. 15.11 ne crée plus ces copies. L'écran de connexion
  (``/login/``) reste une JSP, mais tous les hôtes virtuels affichent la même, celle de
  ``WEB-INF/view/admin/login/``. Les JSP copiées auparavant ne sont pas utilisées.
- Les plugins de thème JAR (``fess-theme-*``). S'il est installé, un tel plugin est seulement placé
  comme un JAR générique de type ``jar`` et ne modifie aucun écran. Les JAR restants peuvent être
  supprimés depuis la page « Système » → « Plugin » ou avec ``bin/fess-setup remove plugin <name>``
  (voir :doc:`../dev/theme-development`).

Si, en 15.8, vous affichiez vos propres champs dans les résultats de recherche JSP, ajoutez les mêmes
champs à ``query.additional.api.response.fields`` en plus de ``query.additional.response.fields``.
Le thème obtient les résultats de recherche depuis ``/api/v2/search``.
``query.additional.response.fields`` ajoute seulement les champs récupérés depuis le moteur de
recherche, et cette API n'inclut dans sa réponse que les champs listés dans
``query.additional.api.response.fields`` (voir :doc:`../config/search-advanced`). Modifiez aussi le
thème pour qu'il affiche ces champs.

Ce que voient les clients
~~~~~~~~~~~~~~~~~~~~~~~~~

Les erreurs sont désormais rendues sur place, à l'URL demandée et avec le véritable statut HTTP.
Un navigateur (une requête dont l'en-tête ``Accept`` contient ``text/html``) reçoit la page
d'erreur du thème ; tout autre client reçoit un corps ``text/plain`` d'une ligne (par exemple
``Not Found.`` pour ``404``). Jusqu'à la 15.8, la plupart des erreurs répondaient par une
redirection ``302`` vers une page ``/error/...`` qui renvoyait elle-même ``200``. Vérifiez la
supervision, les contrôles de santé et les clients qui suivent les en-têtes ``Location`` ou
attendent des URL ``/error/``.

.. list-table::
   :header-rows: 1

   * - Requête
     - Jusqu'à la 15.8
     - 15.11
   * - ``/go/`` avec un paramètre manquant, ou pour un document qui n'existe pas
     - ``200``, ou ``302`` vers ``/error/``
     - ``400`` ou ``404``
   * - ``/thumbnail/`` avec un paramètre manquant, pour un document inconnu, ou sans miniature
     - ``200`` ou ``302``
     - ``400`` ou ``404``
   * - ``/sso/metadata`` et ``/sso/logout`` lorsque le type SSO configuré ne les prend pas en charge
     - ``302`` vers ``/error/badrequest/``
     - ``400``
   * - ``/api/v1/*``, ``/json`` et toute URL inconnue
     - ``302`` vers ``/error/notfound/``
     - ``404``
   * - Une exception non interceptée, y compris dans l'API d'administration
     - ``302`` vers ``/error/systemerror/``
     - ``500`` avec le corps ``System Error.`` (pas du JSON)
   * - ``/error/notfound/``, ``/error/badrequest/``, ``/error/systemerror/`` eux-mêmes
     - ``200``
     - ``404``, ``400``, ``500``

Avec ``login.required=true``, les pages de recherche ne redirigent plus un utilisateur anonyme.
Elles renvoient ``200`` avec le thème, qui demande à l'utilisateur de se connecter, et ce sont les
données sous-jacentes qui sont refusées : tous les points de terminaison ``/api/v2/`` autres que
``/health``, ``/auth/*`` et ``/ui/config``, y compris ``/api/v2/search``, répondent ``401`` tant
que l'utilisateur ne s'est pas connecté. ``/go/``, ``/thumbnail/`` et ``/osdd`` redirigent toujours
vers la connexion. Un contrôle qui attend une redirection pour une requête anonyme vers ``/`` doit
plutôt vérifier que ``/api/v2/search`` renvoie ``401``.

L'écran de recherche effectue aussi ses recherches via ``/api/v2/search`` : une recherche est donc
journalisée lorsque cette API est appelée, et non lorsque ``/search`` est demandé. Un client qui
n'exécute pas JavaScript reçoit la page sans résultats.

Le HTML de l'écran de recherche porte ``X-Frame-Options: DENY`` et un ``Content-Security-Policy`` avec
``frame-ancestors 'none'`` : aucune autre page ne peut l'afficher dans un cadre. L'écran de recherche JSP de
la 15.8 envoyait ``X-Frame-Options: SAMEORIGIN`` (valeur par défaut de ``response.headers``) et pouvait
s'afficher dans un ``iframe`` d'une page de la même origine. Si vous intégriez l'écran de recherche dans un
``iframe`` de la même origine, réglez ``theme.index.frame.ancestors`` dans ``fess_config.properties`` (par
défaut ``'none'``) sur ``'self'``. Pour l'intégrer depuis une autre origine, indiquez cette origine (voir
:doc:`../dev/theme-development`).

L'éditeur de conception de page a été supprimé
----------------------------------------------

[Système > Conception de la page] ne fait plus partie de l'écran d'administration : les fichiers
JSP, CSS et images de l'écran de recherche ne peuvent plus y être modifiés. Pour changer
l'apparence de l'écran de recherche, utilisez un thème (voir :ref:`theme-customize-bundled`).

Les clés suivantes ont également été supprimées de ``fess_config.properties``. Une valeur laissée
sous ces noms n'est pas utilisée.

- ``supported.uploaded.js.extentions``
- ``supported.uploaded.css.extentions``
- ``supported.uploaded.media.extentions``
- ``supported.uploaded.files``
- ``online.help.name.design``

Les rôles ``admin-design`` et ``admin-design-view`` n'accordent plus aucun droit. Un utilisateur qui
n'a que ces rôles arrive sur l'écran de recherche, et non sur l'écran d'administration, après
s'être connecté.

``api.access.token.required`` a été supprimé
--------------------------------------------

``api.access.token.required`` n'existe plus dans ``fess_config.properties``. Une valeur laissée sous
ce nom n'a aucun effet, y compris dans un ``fess_config.properties`` repris de la 15.8. Avec
``true``, ce paramètre refusait toute requête API d'un utilisateur non connecté. Comme l'écran de
recherche effectue désormais ses recherches via ``/api/v2/search``, il aurait en outre présenté aux
utilisateurs anonymes un écran de recherche sans résultats.

Une installation qui l'avait réglé sur ``true`` répond désormais aux requêtes API des utilisateurs
anonymes avec les rôles invités, comme pour l'écran de recherche. Pour empêcher les utilisateurs
anonymes de rechercher, définissez ``login.required=true``. Les jetons d'accès fonctionnent comme
avant : une requête munie d'un jeton d'accès enregistré reçoit les permissions de ce jeton, et une
requête munie d'un jeton non enregistré ou expiré est refusée.

.. _upgrade-159-api-requests:

Requêtes que l'API refuse désormais
-----------------------------------

La 15.11 refuse les requêtes suivantes, que la 15.8 acceptait. Vérifiez les clients et les scripts que vous
avez écrits pour la 15.8. L'API d'administration répond à un refus par HTTP ``400`` et ``status`` ``1`` dans
le corps.

.. list-table::
   :header-rows: 1

   * - Requête
     - Jusqu'à la 15.8
     - 15.11
   * - ``/api/v2/search`` avec ``facet.field`` ou ``facet.query`` et un ``facet.size`` inférieur ou égal à ``0``, ou un ``facet.size`` ou ``facet.minDocCount`` qui n'est pas un entier
     - ``200``, mais un résultat vide : ``record_count`` vaut ``0`` et ``partial`` vaut ``true``
     - ``400`` (``invalid_request``). ``facet.size`` doit valoir ``1`` ou plus
   * - ``track_total_hits=false``. Si ``query.track.total.hits`` vaut ``false``, toutes les recherches sont concernées
     - ``200``, mais sans résultat
     - La recherche est refusée (``/api/v2/search`` répond ``400`` avec ``invalid_request``). ``true`` et les entiers positifs fonctionnent comme avant
   * - Une entrée des dictionnaires ``mapping`` ou ``kuromoji`` qui répète une entrée existante, créée ou modifiée via l'API d'administration
     - Enregistrée. Le chargement du dictionnaire échoue ensuite, ce qui peut rendre la recherche indisponible
     - ``400``
   * - Une entrée du dictionnaire ``kuromoji`` dont le ``token`` contient une espace, ou dont ``segmentation`` et ``reading`` n'ont pas le même nombre d'éléments séparés par des espaces, créée ou modifiée via l'API d'administration
     - Enregistrée. Le chargement du dictionnaire échoue de la même façon
     - ``400``
   * - ``DELETE /api/admin/searchlist/doc/{doc_id}`` qui ne supprime rien : un ``doc_id`` qui n'existe pas, ou une valeur qui n'est pas un ``doc_id``, comme le ``_id`` de la liste des documents
     - ``200`` (``status`` ``0``) ; le document n'est pas supprimé
     - ``400``
   * - Un nom de rôle ou de groupe dans ``roles`` ou ``groups`` d'un utilisateur de l'API d'administration
     - Enregistré, mais le nom n'agit pas comme un rôle. Pour certains noms, la lecture de l'utilisateur échoue
     - ``400``. Indiquez l'ID du rôle ou du groupe (le ``id`` renvoyé par ``GET /api/admin/role/settings`` et ``GET /api/admin/group/settings``)
   * - Un utilisateur de l'API d'administration dont le mot de passe enfreint la politique de mot de passe (par exemple ``password.min.length``, ``8`` par défaut) ; une création sans mot de passe ; un ``confirm_password`` différent de ``password``
     - Enregistré ; l'utilisateur peut se connecter avec ce mot de passe
     - ``400``
   * - ``GET /api/admin/log/file/{id}`` avec un nom non autorisé pour un fichier journal (par exemple ne se terminant pas par ``.log`` ou ``.log.gz``), ou avec un fichier qui ne se trouve pas dans le répertoire des journaux
     - Nom non autorisé : ``200`` avec une réponse vide
     - ``400``
   * - Une entrée du dictionnaire ``mapping`` sans ``output``, ajoutée ou mise à jour via l'API d'administration
     - ``200`` (``id`` vaut ``0``) ; rien n'est enregistré
     - ``400``
   * - ``GET /api/admin/storage/list`` lorsque le stockage est inaccessible, y compris lorsqu'aucun plugin de client de stockage n'est installé
     - ``200`` (``status`` ``0``) avec une liste vide
     - ``400``. ``message`` indique la cause et, si le plugin est absent, le plugin à installer
   * - Connexions échouées répétées sur le formulaire de connexion (``POST /login/login``) en peu de temps, depuis une même adresse IP ou pour un même utilisateur depuis une même adresse IP
     - Aucune limite
     - Au-delà de la limite par adresse ou par utilisateur (``theme.api.login.rate.limit.per.ip.per.minute``, ``theme.api.login.rate.limit.per.user.per.minute``), les connexions suivantes depuis cette adresse (pour la limite par utilisateur : de cet utilisateur depuis cette adresse) sont refusées pendant ``theme.api.login.lockout.seconds`` secondes, même avec des identifiants corrects. La réponse est la même erreur de connexion qu'avec des identifiants erronés. Les limites et le verrouillage sont partagés avec ``/api/v2/auth/login`` (voir :doc:`../api/api-auth`). Derrière un proxy inverse dont l'adresse ne figure pas dans ``rate.limit.trusted.proxies``, tous les clients sont comptés comme une seule adresse, de sorte que des échecs répétés peuvent verrouiller tous les utilisateurs. Ajoutez l'adresse du proxy à ``rate.limit.trusted.proxies`` (un avertissement est consigné une seule fois dans ``fess.log`` lorsque ``X-Forwarded-For`` provient d'un pair non approuvé).

Les lignes de ``/api/v2/documents/all`` ne portent plus ``score``. Jusqu'à la 15.8, chaque document avait
son score de recherche ; la 15.11 parcourt tout le résultat avec un point in time et ``search_after``, ce qui
ne produit pas de score. ``/json?type=scroll`` et ``/api/v1/documents/all`` des plugins des anciennes API se
comportent de la même façon. Un script qui lit ``score`` doit tolérer son absence.

Les téléversements de fichiers de l'API d'administration (les six dictionnaires, ``badword``, ``elevateword`` et
``storage``) sont acceptés par ``POST``. La documentation de la 15.8 indiquait ``PUT``, mais un ``PUT`` en
``multipart/form-data`` ne transmet jamais le fichier : en 15.8 comme en 15.11, il échoue avec l'erreur de
validation indiquant que le fichier est obligatoire. Les points de terminaison ``PUT`` subsistent ; utilisez
``POST`` pour les téléversements.

Les modifications suivantes ne sont pas des refus, mais peuvent affecter les scripts et les clients de l'API et de l'écran d'administration.

- Les requêtes ``GET`` des API d'administration ``webauth`` et ``fileauth`` (``/api/admin/webauth/settings``, ``/api/admin/webauth/setting/{id}`` et les mêmes points de terminaison sous ``fileauth``) ne renvoient plus le mot de passe enregistré. Un ``PUT`` qui omet le mot de passe ou l'envoie vide conserve le mot de passe enregistré ; un mot de passe non vide le remplace.
- Un utilisateur connecté est identifié par la session, et non par un paramètre ``userCode`` ou un cookie que porte la requête (par exemple pour l'API des favoris). Une requête anonyme continue d'utiliser le paramètre ``userCode`` ou le cookie qu'elle porte, mais un code qui est celui d'un utilisateur connecté est ignoré et le client reçoit un identifiant qui lui est propre.
- « Tout supprimer » sur les écrans « Rechercher » et « Informations sur l'exploration » de l'écran d'administration exige le rôle d'édition (``admin-searchlist``, ``admin-crawlinginfo``). La requête d'un utilisateur qui n'a que le rôle de consultation (le rôle portant le suffixe ``-view``) est refusée.
- Si vous avez activé ``parameterKey``, ``headerKey`` ou ``cookieKey`` dans le composant ``roleQueryHelper`` de ``fess.xml`` sans définir de ``cipher``, et que l'indicateur de chiffrement (``encryptedParameterValue``, ``encryptedHeaderValue`` ou ``encryptedCookieValue``) est resté à ``true``, sa valeur par défaut, la 15.8 lisait la valeur comme une information de rôle non chiffrée. La 15.11 ignore la valeur et écrit un avertissement une seule fois dans le journal. Définissez un ``cipher`` si les valeurs sont chiffrées, ou mettez l'indicateur à ``false`` si elles doivent arriver non chiffrées.
- Une requête dont le ``Content-Type`` indique un jeu de caractères inconnu de la JVM (par exemple ``charset=nope``) est traitée comme une requête sans jeu de caractères. Auparavant, ``/api/v2/search`` répondait ``500`` (``internal_error``).
- Lorsqu'un téléversement ou un téléchargement via l'API d'administration échoue pour le dictionnaire ``kuromoji``, ``mapping``, ``stemmeroverride`` ou ``synonym``, le message nomme désormais ce dictionnaire. En 15.8, il indiquait « protwords file » pour chacun d'eux.

``search_engine.type=cloud`` est obsolète
-----------------------------------------

La version 15.9 ajoute la valeur ``vanilla`` à ``search_engine.type`` pour un OpenSearch standard sans les plugins CodeLibs (voir :doc:`../config/search-engine-type`). ``cloud`` devient un alias obsolète de ``vanilla`` : il continue de fonctionner, mais |Fess| consigne un avertissement au démarrage. Remplacez-le par ``vanilla`` dès que l'installation fonctionne en 15.11. ``aws`` continue de fonctionner comme avant.

* ``vanilla`` est disponible à partir de la 15.9. |Fess| 15.8 et les versions antérieures ne connaissent pas cette valeur ; conservez donc ``cloud`` tant que vous pouvez encore revenir à la 15.8.
* Les définitions d'index de ``aws`` et de ``cloud`` sont désormais lues dans ``fess_indices/_vanilla/``. Les répertoires ``fess_indices/_aws/`` et ``fess_indices/_cloud/`` fournis n'existent plus, et un répertoire ``fess_indices/_aws/`` ou ``fess_indices/_cloud/`` que vous avez ajouté n'est plus lu. Reportez vos modifications dans ``fess_indices/_vanilla/``. Les index déjà existants ne sont pas modifiés.
* Les paramètres de suggestion que la 15.8 a enregistrés dans le moteur de recherche sont migrés automatiquement ; vous n'avez rien à faire.

Le magasin de données CSV analyse les champs entre guillemets
-------------------------------------------------------------

Le plugin ``fess-ds-csv`` de la 15.11 interprète les guillemets par défaut. Un champ tel que
``"Yamada, Taro"`` forme une seule colonne, alors que le plugin de la 15.8.0 le coupait à la
virgule. Après ``bin/fess-setup upgrade plugins``, vérifiez les configurations de magasin de données qui lisent
des fichiers CSV contenant des champs entre guillemets. Pour conserver le comportement de la 15.8,
ajoutez ``quote_disabled=true`` aux « Paramètres » ; voir :doc:`../config/datastore/ds-csv`, qui
décrit aussi ce que fait un guillemet sans correspondance.

.. _upgrade-reindex-new-fields:

Appliquer les nouveaux champs et la normalisation des kana à un index de documents existant
-------------------------------------------------------------------------------------------

Au démarrage, la 15.11 ajoute de nouveaux champs aux index de configuration, de journaux et
d'utilisateurs. Dans l'index de documents, elle n'ajoute que le champ ``tag`` (``keyword``), qui
contient les tags des utilisateurs ; le reste du mapping et les paramètres d'analyse ne sont pas
modifiés. Si vous conservez un index de documents créé avec la 15.8 ou antérieure, les changements
suivants de la 15.11 ne prennent pas effet.

- **Propriétaire et dernier modificateur d'un fichier** (``owner``, ``last_modifier``) : nouveaux
  champs indexés par les explorations du système de fichiers, SMB et FTP. L'index de documents existant ne
  les définit pas ; la première valeur explorée les mappe donc dynamiquement en ``text``, et les
  recherches comme ``owner:alice`` ou ``facet.field=owner`` ne fonctionnent pas comme prévu.
- **ETag** (``etag``) : le champ dans lequel le robot d'exploration stocke l'ETag d'une page explorée, que la
  15.11 renvoie sous la forme ``If-None-Match`` afin qu'une page inchangée ne soit pas récupérée de
  nouveau. L'index de documents existant ne le définit pas non plus ; il est donc mappé
  dynamiquement en ``text`` au lieu du ``keyword`` non indexé fourni. Les requêtes conditionnelles
  fonctionnent quand même avec ce mapping.
- **Normalisation des variantes de kana et des tirets écrits à la place de la marque de voyelle
  longue** (par exemple, ``サ―バ－`` est traité comme le même mot que ``サーバー``) : les règles se
  trouvent dans les paramètres d'analyse de l'index de documents et dans le dictionnaire
  ``mapping.txt`` ; un index existant ne les reçoit donc pas.

Pour appliquer les deux, activez « Remplacer les alias » et « Réinitialiser les dictionnaires » sous
« Informations système » → « Maintenance » dans l'interface d'administration, puis lancez la
« Réindexation ». La réindexation copie les documents existants dans un nouvel index ; il n'est pas
nécessaire de relancer l'exploration.

.. warning::

   « Réinitialiser les dictionnaires » écrase les dictionnaires côté OpenSearch avec les fichiers de
   dictionnaire fournis. Si vous avez modifié des synonymes ou d'autres dictionnaires sous
   « Dictionnaire » dans l'interface d'administration, téléchargez-les d'abord et réappliquez-les
   après la réindexation : supprimez les entrées en double ou invalides des fichiers téléchargés
   (voir l'étape 7), téléversez-les, puis cliquez sur « Recharger » sous « Recharger l'index des
   documents » dans « Informations système » → « Maintenance ». Tant que vous ne le faites pas, les
   analyseurs de l'index de documents continuent d'utiliser les dictionnaires fournis et un synonyme
   restauré ne correspond pas, quelle que soit la durée de l'attente. Un dictionnaire qui s'applique
   à l'indexation exige aussi que les documents soient explorés de nouveau ; voir
   :ref:`dict-apply-changes`.

.. note::

   Les fichiers indexés avec la 15.8 ou antérieure n'ont pas de valeur de propriétaire ni de dernier
   modificateur. L'exploration incrémentale ne récupère pas à nouveau les fichiers inchangés ; pour ajouter
   les valeurs, désactivez temporairement « Vérifier la dernière modification » sous « Système » →
   « Général » et lancez une exploration.


Migrations selon les fonctionnalités
====================================

Si vous effectuez une mise à niveau depuis la version 15.7 ou antérieure vers la 15.11, les
actions suivantes sont nécessaires selon les fonctionnalités que vous utilisez.

Si vous utilisiez la recherche sémantique
-----------------------------------------

Le plugin ``fess-webapp-semantic-search``, qui fournissait la recherche sémantique dans les
versions 15.7 et antérieures, n'est plus nécessaire (obsolète) car cette fonctionnalité a été
intégrée au cœur du produit en 15.8. Vous devez supprimer le plugin, retirer
``-Dfess.semantic_search.*`` ainsi que ``-Drank.fusion.searchers=default,semantic``, et détacher
l'ancien pipeline d'ingestion. Pour la procédure, consultez :ref:`semantic-search-migration`
(:doc:`../config/search-semantic`).

Si vous utilisiez le mode de recherche IA (chat RAG)
----------------------------------------------------

À partir de la 15.6, la fonctionnalité du mode de recherche IA (chat RAG) a été séparée en
plugins tels que ``fess-llm-ollama``, ``fess-llm-openai`` et ``fess-llm-gemini``. Installez le
plugin correspondant au fournisseur que vous utilisez depuis « Système » → « Plugin » dans
l'écran d'administration. La 15.9 ajoute également ``fess-llm-bedrock`` pour Amazon Bedrock.

Si vous utilisiez SPNEGO (authentification intégrée Windows)
------------------------------------------------------------

À partir de la 15.8, une connexion SPNEGO est refusée lorsque le domaine Kerberos du principal
client diffère de celui du serveur. Si vos utilisateurs se connectent depuis un domaine enfant
d'une arborescence de domaines AD ou depuis une forêt approuvée, indiquez ces domaines, séparés
par des virgules, dans ``spnego.allowed.realms`` depuis « Système » → « Général » dans
l'écran d'administration ou dans ``app/WEB-INF/conf/system.properties``. Sinon, les utilisateurs
qui pouvaient se connecter jusqu'à la version 15.7 sont refusés avec
``Kerberos realm is not allowed``. Pour plus de détails, consultez
:doc:`../config/sso-spnego`.

Par ailleurs, en 15.8, les valeurs par défaut codées de ``spnego.allow.unsecure.basic`` et
``spnego.allow.localhost`` sont passées de ``true`` à ``false``. Une installation dans laquelle
ces clés sont absentes de ``app/WEB-INF/conf/system.properties`` adopte le comportement plus
strict lors de la mise à niveau. En particulier, avec ``spnego.allow.unsecure.basic=false``, la
bibliothèque SPNEGO ne propose l'authentification Basic que pour les requêtes dont
``HttpServletRequest#isSecure()`` renvoie ``true`` : derrière un proxy inverse qui termine TLS et
transmet la requête en HTTP, les clients qui basculaient jusqu'ici vers l'authentification Basic
ne peuvent plus se connecter. Dans ce cas, définissez ``tomcat.secure=true`` dans
``tomcat_config.properties`` ; pour plus de détails, consultez :doc:`../config/sso-spnego`.

.. warning::

   Une valeur par défaut codée ne s'applique que tant que la clé est absente, et
   « Système » → « Général » de l'écran d'administration écrit toutes les clés ``spnego.*`` à
   chaque enregistrement. Une installation sur laquelle « Mettre à jour » a été cliqué au moins
   une fois depuis cet écran en 15.7 conserve donc ``spnego.allow.unsecure.basic=true`` et
   ``spnego.allow.localhost=true``, et la mise à niveau vers la 15.11 ne la durcit pas : elle
   conserve silencieusement le comportement permissif, et la 15.11 se contente de consigner un
   avertissement dans ``fess.log`` lors de l'initialisation de SPNEGO. Ouvrez
   « Système » → « Général » (ou modifiez ``system.properties``) et désactivez délibérément les
   deux options. ``spnego.allow.localhost=true`` est la plus dangereuse des deux : la bibliothèque
   SPNEGO authentifie alors les requêtes provenant du même hôte en tant qu'utilisateur du système
   d'exploitation du serveur, sans aucune vérification Kerberos, ce qui n'est pas sûr derrière un
   proxy inverse situé sur le même hôte.

.. _upgrade-159-saml:

Si vous utilisiez l'authentification SAML (SSO)
-----------------------------------------------

À partir de la 15.8, |Fess| associe chaque réponse SAML à l'identifiant de l'AuthnRequest qu'il
a émise, si bien que le SSO initié par l'IdP (non sollicité) ne fonctionne plus. Une connexion
démarrée depuis une vignette |Fess| dans un portail IdP, tel que le tableau de bord Okta ou le
portail « Mes applications » de Microsoft Entra ID, n'a aucune AuthnRequest correspondante et est
rejetée. Cela fonctionnait jusqu'à la 15.7 parce que |Fess| renvoyait à l'IdP la réponse qu'il ne
pouvait pas associer et que l'IdP retournait immédiatement une assertion sollicitée. Si vous
placez une vignette côté IdP, faites-la pointer vers le point de terminaison ``/sso/`` de |Fess| afin que
la connexion soit initiée par le SP.

Par ailleurs, l'IdP renvoie l'assertion via un POST intersites : ``tomcat.sameSiteCookies`` doit
donc être défini sur ``none`` dans ``tomcat_config.properties``. Avec la valeur par défaut livrée
``lax``, le cookie de session n'est pas envoyé sur cette requête et la connexion SAML ne peut pas
aboutir. Ce fichier se trouve dans ``lib/classes/`` pour le paquet ZIP et dans ``/etc/fess/`` pour
les paquets DEB/RPM, et |Fess| doit être redémarré après la modification. Les navigateurs
n'acceptent ``none`` que sur un cookie portant également l'attribut ``Secure`` : |Fess| doit donc
être servi en HTTPS. Jusqu'à la 15.7, la même erreur de configuration ne provoquait pas d'échec
net mais une boucle de redirections sans fin vers l'IdP ; vérifiez donc le paramètre même sur un
site qui semblait fonctionner. En 15.11, la connexion échoue une seule fois au lieu de boucler.
Pour plus de détails, consultez :doc:`../config/sso-saml`.

Si vous utilisiez Microsoft Entra ID (Azure AD)
-----------------------------------------------

À partir de la 15.8, le mode de réponse demandé au point de terminaison d'autorisation vaut
``query`` par défaut au lieu de ``form_post``. Jusqu'à la 15.7, le callback était renvoyé par un
POST intersite, et la valeur par défaut de |Fess| ``tomcat.sameSiteCookies = lax`` n'envoie pas
le cookie de session avec une telle requête ; ``tomcat.sameSiteCookies = none`` était donc
nécessaire. Si vous aviez défini ``none`` uniquement pour cette raison, vous pouvez revenir à la
valeur par défaut. Pour conserver le comportement précédent, définissez
``entraid.response.mode=form_post`` et laissez ``tomcat.sameSiteCookies = none`` en place. Les
navigateurs n'acceptent ``none`` que sur un cookie portant également l'attribut ``Secure`` : cette
voie impose donc elle aussi de servir |Fess| en HTTPS.

À partir de la 15.8, |Fess| résout également l'appartenance aux groupes et rôles de l'utilisateur
en arrière-plan une fois la connexion terminée, au lieu de bloquer la connexion en attendant
Microsoft Graph. Tant que la résolution n'est pas terminée — ou si elle n'aboutit pas
entièrement —, l'utilisateur ne dispose que de sa propre autorisation au niveau utilisateur et de
ce qu'apportent ``entraid.default.groups`` et ``entraid.default.roles``. Si aucun des deux n'est
défini — la valeur livrée par défaut —, une recherche effectuée pendant cette fenêtre ne renvoie
aucun document, car une configuration d'exploration créée avec les valeurs livrées par défaut
accorde ``{role}guest``, rôle que ne possède pas un utilisateur connecté. Pendant que la
résolution est en cours, l'écran de recherche l'indique, et il affiche un autre message si elle
n'a pas entièrement abouti : la résolution n'est considérée comme réussie que si la requête des
appartenances directes et le parcours des groupes imbriqués ont tous deux abouti. La résolution
est relancée à chaque renouvellement du jeton d'accès, et une réussite ultérieure fait disparaître
le message : un échec n'est donc pas définitif pour une session qui dure plus longtemps que le
jeton. Pour réessayer immédiatement, déconnectez-vous puis reconnectez-vous. Pour plus de détails,
consultez :doc:`../config/sso-entraid`.

Conséquence de cette résolution en arrière-plan : tant qu'elle n'a pas abouti, les rôles résolus
de l'utilisateur ne sont pas encore connus. Un administrateur est donc redirigé vers l'écran de
recherche au lieu du tableau de bord de l'administration, et l'ouverture d'une page de l'écran
d'administration pendant cette fenêtre le ramène à l'écran de recherche. La fenêtre dure jusqu'à
environ une seconde de délai de planification, plus les appels à Microsoft Graph eux-mêmes — un
pour les appartenances directes, puis un de plus pour chacun de ces groupes afin de parcourir les
groupes imbriqués, émis les uns après les autres avec un cache froid — : elle croît donc avec le
nombre de groupes auxquels appartient l'utilisateur. Dans cette fenêtre, l'accès n'est jamais
accordé, seulement refusé, et aucun paramétrage n'est nécessaire pour la franchir : l'autorisation
est réévaluée à chaque requête de la même session, si bien qu'une fois la résolution terminée les
écrans d'administration s'ouvrent normalement, sans avoir à se reconnecter.

.. warning::

   Ne raccourcissez pas cette fenêtre en plaçant le rôle d'administrateur |Fess| dans
   ``entraid.default.roles``. Cette propriété est une valeur globale unique que |Fess| applique à
   tous les utilisateurs Entra ID lors de la connexion et réapplique à chaque résolution
   ultérieure : elle donnerait à tous les utilisateurs du locataire des droits d'administrateur
   |Fess| permanents.

Si vous utilisiez LDAP / Active Directory
-----------------------------------------

À partir de 15.8, le nom de permission d'un groupe ou d'un rôle correspond à la valeur du RDN de
l'entrée et non plus à une portion du texte du DN. Un groupe dont le CN contient un caractère
échappé dans le DN -- la virgule est le cas courant -- obtient donc un nom de permission différent
de celui de 15.7.

.. list-table::
   :header-rows: 1

   * - DN de l'entrée du groupe
     - Nom de permission jusqu'à 15.7
     - Nom de permission en 15.11
   * - ``CN=Sales\, EMEA,CN=Users,...``
     - ``2Sales``
     - ``2Sales, EMEA``
   * - ``CN=Sales\, APAC,CN=Users,...``
     - ``2Sales``
     - ``2Sales, APAC``

Jusqu'à 15.7, plusieurs groupes identiques jusqu'à la virgule se réduisaient à un même nom de
permission : les membres de ``Sales, EMEA`` et de ``Sales, APAC`` pouvaient donc lire les documents
de l'autre groupe ainsi que ceux du groupe ``Sales``. En 15.11, chacun obtient son propre nom de
permission et cet accès inter-groupes ne se produit plus.

En contrepartie, **les documents indexés sous l'ancien nom de permission ne sont plus visibles par
les membres de ce groupe**. Si le paramètre de permission d'une configuration d'exploration contient
un ancien nom de permission, remplacez-le par le nouveau puis relancez l'exploration (ou la
réindexation). Si vous n'utilisez aucun groupe dont le CN contient une virgule ou un autre caractère
échappé, aucun nom de permission ne change.

Modification de ``ldap.role.search.user.enabled``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Jusqu'à 15.7, la permission dérivée du nom d'utilisateur (``role.search.user.prefix`` suivi du nom
d'utilisateur) était accordée même avec ``ldap.role.search.user.enabled=false``. À partir de 15.8,
le paramètre prend effet et la permission n'est plus accordée lorsqu'il est désactivé.

Dans une installation où il vaut ``false``, les utilisateurs perdent après la mise à niveau la
permission portant leur propre nom : les documents attribués à un utilisateur donné ne remontent
plus pour cet utilisateur. Pour conserver le comportement précédent, rétablissez la valeur par
défaut ``true``.

Si vous aviez modifié les clés de configuration /api/v2
-------------------------------------------------------

En 15.8.0, quatre clés de configuration ont perdu leur préfixe ``api.v2.``. Leurs valeurs, leurs
valeurs par défaut et leur comportement sont inchangés, mais **aucun alias rétrocompatible n'est
conservé** : un paramètre laissé sous son ancien nom est ignoré sans avertissement et la valeur
par défaut fournie s'applique.

.. list-table::
   :header-rows: 1

   * - Jusqu'à 15.7
     - 15.8.0 et versions ultérieures
     - Valeur par défaut
   * - ``api.v2.chat.stream.keepalive.interval.ms``
     - ``api.chat.stream.keepalive.interval.ms``
     - ``15000``
   * - ``api.v2.param.max.length``
     - ``api.param.max.length``
     - ``1000``
   * - ``api.v2.param.max.array.size``
     - ``api.param.max.array.size``
     - ``100``
   * - ``api.v2.click.max.rt``
     - ``api.click.max.timestamp``
     - ``9999999999999``

Si vous avez défini l'une de ces clés dans ``fess_config.properties`` ou via l'argument JVM
``-Dfess.config.<clé>``, renommez-la. Seuls les paramètres explicites sont concernés ; une
installation qui ne les a jamais modifiés n'a rien à faire.

La première clé détermine la fréquence d'envoi d'une trame keep-alive pendant que
``POST /api/v2/chat/stream`` attend le modèle : c'est donc dans le mode de recherche IA qu'un
paramètre perdu se remarque. La dernière clé a également été renommée par souci d'exactitude :
elle borne la valeur ``rt`` que peut porter un journal de clic, qui est un horodatage et non un
temps de réponse.


.. _upgrade-plugin-versions:

Mise à jour de la version des plugins
-------------------------------------

Les plugins installés dans ``app/WEB-INF/plugin/`` doivent être remplacés par ceux correspondant
à la version de |Fess|. ``bin/fess-setup upgrade plugins`` le fait pour tous les plugins
installés : il installe la version construite pour ce |Fess| et supprime l'ancienne. Redémarrez
ensuite |Fess|. ``bin/fess-setup check`` indique alors l'état d'OpenSearch, de ses plugins et des
plugins |Fess| installés, et se termine avec le code 1 en cas de problème. Il ne lit pas
``bin/fess.in.sh``, ``/etc/sysconfig/fess`` ni ``/etc/default/fess`` : lorsque OpenSearch ne se
trouve pas à ``http://localhost:9200``, passez ``--url`` ou définissez ``SEARCH_ENGINE_HTTP_URL``
dans le shell qui l'exécute ; sinon il signale le moteur comme injoignable.

::

    $ bin/fess-setup upgrade plugins
    $ bin/fess-setup check

``upgrade plugins`` ne traite que les plugins déjà installés. Installez avec
``bin/fess-setup install plugin``, comme indiqué dans les sections précédentes, les plugins qui
remplacent des éléments retirés de la distribution en 15.9, comme ``fess-script-groovy``.

Si vous spécifiez ``FESS_PLUGINS`` pour la version Docker, mettez à jour la partie version, par
exemple ``fess-ds-wikipedia:15.11.0``.

Procédure de retour arrière
============================

En cas d'échec de la mise à niveau, vous pouvez revenir en arrière avec les procédures suivantes.

Étape 1 : Arrêt de la nouvelle version
---------------------------------------

Version RPM/DEB :

::

    $ sudo systemctl stop fess.service
    $ sudo systemctl stop opensearch.service

Version ZIP (Linux / macOS) :

::

    $ kill <fess_pid>
    $ kill <opensearch_pid>

Avec le paquet ZIP sous Windows, appuyez sur ``Ctrl+C`` dans les consoles qui exécutent ``fess.bat`` et OpenSearch. Si vous avez enregistré la nouvelle version en tant que service Windows, exécutez ``bin\service.bat stop`` et ``bin\service.bat remove`` dans le nouveau répertoire.

Étape 2 : Restauration de l'ancienne version
---------------------------------------------

Restaurez les fichiers de configuration et les données depuis la sauvegarde.

Avec la version ZIP, utilisez tel quel le répertoire d'avant la mise à niveau. Les fichiers de configuration ont seulement été copiés dans le nouveau répertoire ; ceux de l'ancien répertoire restent donc utilisables (pour OpenSearch, voir l'étape 3).
Si vous avez supprimé l'ancien répertoire, décompressez à nouveau le ZIP de l'ancienne version au même chemin et remettez en place les fichiers de configuration sauvegardés à l'étape 1. Si vous aviez ajouté des plugins ou des thèmes, réinstallez les versions correspondant à l'ancienne version.
Si vous utilisez un service Windows, enregistrez-le à nouveau en exécutant ``bin\service.bat install`` dans l'ancien répertoire.

Version RPM/DEB :

::

    $ sudo rpm -Uvh --oldpackage --nodeps fess-<old-version>.rpm

Ou :

::

    $ sudo dpkg -i fess-<old-version>.deb

.. note::

   ``--nodeps`` est nécessaire pour le RPM. Le paquet 15.8.0 exige les utilisateurs et groupes
   ``fess`` et ``opensearch`` ; sans cette option, ``rpm`` refuse le retour à la version antérieure
   avec ``Failed dependencies: group(fess) is needed by fess-15.8.0``.

.. warning::

   Le paquet DEB 15.8.0 n'enregistre pas ``/etc/fess/*`` en tant que conffiles ; ``dpkg -i`` écrase
   donc les fichiers que vous avez modifiés, tels que ``/etc/fess/fess_config.properties``, sans en
   conserver de copie. Restaurez-les depuis la sauvegarde effectuée à l'étape 1.

Avec la version RPM/DEB, la réinstallation de l'ancien paquet laisse les JAR de plugins 15.11 dans ``/usr/share/fess/app/WEB-INF/plugin``, et l'ancien |Fess| ne fonctionne pas avec eux (``/api/v1``, par exemple, répond ``500``). Pour la 15.9 ou la 15.10, exécutez ``sudo /usr/share/fess/bin/fess-setup upgrade plugins`` avant de démarrer |Fess|, ce qui remet les versions de cette release. La commande s'arrête sur un plugin qui n'a aucune release pour l'ancienne version et laisse les suivants en 15.11 : supprimez d'abord les JAR de ces plugins. Les versions plus anciennes n'ont pas ``fess-setup`` : supprimez les JAR 15.11 et réinstallez les plugins.

.. _upgrade-1510-rollback-5xx:

.. warning::

   **Retirez 5xx de la liste des statuts des URL d'échec avant de démarrer l'ancienne version.**
   La version 15.11 fournit ``crawler.failure.url.status.codes`` avec la valeur ``404,403,410,401,5xx``. Les
   versions |Fess| 15.9.0 et antérieures lisent chaque entrée de cette liste comme un nombre ; avec un
   ``fess_config.properties`` qui contient ``5xx``, elles lèvent une ``NumberFormatException`` pour chaque page
   explorée, et toutes les pages, y compris celles qui ont été récupérées correctement, sont enregistrées comme
   URL d'échec (le journal affiche la ``NumberFormatException``). Ouvrez le ``fess_config.properties`` qu'utilise
   l'ancienne version (``/etc/fess/fess_config.properties`` pour RPM/DEB, ``app/WEB-INF/classes/fess_config.properties``
   pour ZIP), retirez ``5xx`` pour que la ligne soit ``crawler.failure.url.status.codes=404,403,410,401`` (la
   valeur de 15.9), et retirez-le aussi de l'argument JVM ``-Dfess.config.crawler.failure.url.status.codes`` si
   vous en avez défini un. Faites-le avant de démarrer |Fess| ; une modification ne prend effet qu'après un
   redémarrage. Un fichier que vous restaurez depuis la sauvegarde faite avant la mise à niveau contient la
   valeur de 15.9 et n'a pas besoin d'être modifié.

.. _upgrade-1510-rollback-opensearch:

Étape 3 : Restauration des données
------------------------------------

.. warning::

   **Si le répertoire des dictionnaires se trouvait hors du répertoire de configuration d'OpenSearch avant la mise à niveau, revenez à la version d'OpenSearch utilisée auparavant, et non à la 3.8.0 ou ultérieure.** Les guides des versions 15.7 et antérieures plaçaient ``configsync.config_path`` sous le répertoire de données : les installations faites en les suivant sont donc concernées, et cette consigne prime alors sur toute autre version d'OpenSearch indiquée dans cette procédure. OpenSearch 3.8.0 et ultérieur refuse les fichiers situés hors de son répertoire de configuration : les index qui utilisent les dictionnaires restent donc en rouge après une restauration sur ces versions (``Resource path must be inside config directory``).

   Si vous avez conservé tel quel l'ancien OpenSearch avec son répertoire de données, redémarrez-le : aucune restauration n'est nécessaire. Sinon, donnez à l'ancien OpenSearch, avec les plugins de sa version, un répertoire de données vide et remettez ``configsync.config_path`` à son ancienne valeur. Vider le répertoire de données supprime les fichiers de dictionnaire, et un index restauré sans eux reste en rouge : avant de restaurer, recopiez-les depuis l'emplacement où la mise à niveau les a déplacés. Si vous avez modifié des dictionnaires après la mise à niveau, reprenez plutôt les fichiers d'une sauvegarde faite avant celle-ci. Pour la version RPM/DEB::

       $ sudo mkdir -p /var/lib/opensearch/data/config
       $ sudo cp -a /etc/opensearch/dictionary/. /var/lib/opensearch/data/config/
       $ sudo chown -R opensearch:opensearch /var/lib/opensearch/data

   Pour la version ZIP, copiez ``config/dictionary/`` du nouvel OpenSearch. Restaurez ensuite comme décrit ci-dessous.

.. warning::

   **Après une mise à niveau depuis la 15.10.x, conservez OpenSearch 3.10.1**, que la 15.10 utilise aussi :
   laissez-le en place et restaurez la sauvegarde faite avant la mise à niveau comme décrit ci-dessous.

   **Après une mise à niveau depuis la 15.9 ou une version antérieure, revenez aussi à OpenSearch 3.9.x ; les données d'OpenSearch 3.10.1 ne peuvent pas être reprises en arrière.**
   OpenSearch 3.9.0 ne démarre pas sur un répertoire de données qu'un nœud 3.10.1 a ouvert (il se
   termine avec ``IndexFormatTooNewException``), et un snapshot pris sur 3.10.1 ne peut pas être
   restauré dans 3.9.x (``the snapshot was created with OpenSearch version [3.10.1] which is higher than the version of
   this node``). Revenez à l'état antérieur à la mise à niveau ainsi :

   1. Arrêtez OpenSearch 3.10.1.
   2. Installez OpenSearch 3.9.x, la version qu'utilisait votre ancien |Fess| (3.9.0 pour la 15.9.0), et ses
      quatre plugins compilés pour la même version (les URL de :ref:`Étape 4 : Mise à niveau d'OpenSearch <upgrade-opensearch>` avec ``3.9.0`` à la
      place de ``3.10.1`` ; supprimez d'abord les plugins d'une autre version), avec un **répertoire de
      données vide**. Ne copiez pas les données de 3.10.1. Conservez le répertoire des dictionnaires et
      ``configsync.config_path`` tels qu'ils étaient, au même chemin absolu.
   3. Démarrez OpenSearch 3.9.x et restaurez le snapshot pris avant la mise à niveau (voir
      « Étape 1 : Sauvegarde des données ») comme décrit ci-dessous, y compris la suppression des index que le plugin
      a créés au démarrage (``configsync``).

   Il a été observé que |Fess| 15.9.0 démarre et recherche sur un OpenSearch 3.10.1 laissé en place
   une fois le snapshot restauré dessus, mais ce n'est pas une combinaison prise en charge.

   Pour la version Docker, la même règle s'applique après une mise à niveau depuis la 15.9 ou une version antérieure : les volumes qu'OpenSearch 3.10.1 a écrits ne
   peuvent pas être réutilisés par 3.9.0. Démarrez un nouveau nœud 3.9.0 sur des volumes vides et
   restaurez le snapshot, ou restaurez l'archive des volumes prise avant la mise à niveau, comme indiqué ci-dessous.

.. note::

   Avec la version ZIP, si vous avez écarté l'ancien répertoire racine d'OpenSearch avec la procédure « Version ZIP : conserver le répertoire racine d'OpenSearch à son ancien chemin » de l'étape 4, le remettre à son chemin d'origine vous ramène à l'OpenSearch et aux données d'avant la mise à niveau (aucune restauration de snapshot n'est alors nécessaire).
   Arrêtez OpenSearch 3.10.1, puis exécutez :

   ::

       $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
       $ OLD=/path/to/fess-15.9.0/opensearch/opensearch-3.9.0
       $ mv $OLD /path/to/opensearch-3.10.1
       $ mv /path/to/opensearch-3.9.0-orig $OLD

Restauration depuis le snapshot. OpenSearch doit être en cours d'exécution et |Fess| arrêté :

1. Démarrez OpenSearch :

   ::

       $ sudo systemctl start opensearch.service

   Avec la version ZIP, démarrez-le avec ``bin/opensearch -d`` dans le répertoire d'OpenSearch (``bin\opensearch.bat`` sous Windows).

   Avant toute suppression, vérifiez que le snapshot est présent et que son ``state`` vaut ``SUCCESS``. Sur un OpenSearch où le dépôt n'est pas enregistré (par exemple avec un répertoire de données vide), enregistrez-le d'abord (voir « Étape 1 : Sauvegarde des données »)::

       $ curl "http://localhost:9200/_snapshot/fess_backup/snapshot_1?pretty"

2. Un snapshot ne peut pas être restauré par-dessus un index existant ; supprimez donc d'abord tous
   les index |Fess|, y compris ceux créés après la mise à niveau (par exemple par une
   réindexation), ainsi que l'index ``configsync`` que crée le plugin OpenSearch. Si vous ne
   supprimez que les index présents dans le snapshot, un index créé par la réindexation subsiste,
   ``fess.search`` pointe sur deux index et la 15.8.0 ne démarre pas :

   ::

       $ curl "http://localhost:9200/_cat/indices/fess*,configsync?h=index"
       $ curl -X DELETE "http://localhost:9200/<index name>"

   Exécutez la seconde commande pour chaque index que la première liste.

3. Restaurez le snapshot en indiquant les index à restaurer :

   ::

       $ curl -X POST "http://localhost:9200/_snapshot/fess_backup/snapshot_1/_restore?wait_for_completion=true" \
           -H 'Content-Type: application/json' \
           -d '{"indices":"fess*,.fess*,configsync,.configsync*","include_global_state":false}'

   Un snapshot pris comme à l'étape 1 contient tous les index du cluster, y compris des index système de plugins d'OpenSearch comme ``.plugins-ml-config`` ou ``.opensearch-sap-log-types-config``. Un tel index est ouvert sur le cluster en cours d'exécution ; une restauration sans le paramètre ``indices`` est donc refusée avec ``cannot restore index [<index>] because an open index with same name already exists``. Avec ce paramètre, seuls les index de |Fess| et l'index ``configsync`` sont restaurés.

.. note::

   Le répertoire des dictionnaires doit exister comme auparavant (``configsync.config_path``, avec
   les fichiers de dictionnaire). Sur une machine qui l'a perdu, la restauration se termine mais les
   index qui utilisent les dictionnaires restent en rouge.

Ou restauration du répertoire depuis la sauvegarde (utilisez le nom de l'archive que vous avez créée à l'étape 1). Vérifiez d'abord l'archive et ne continuez que si cette commande affiche un chemin commençant par ``var/lib/opensearch/nodes/`` (utilisez vos propres chemins s'ils diffèrent) :

::

    $ sudo gzip -t /backup/opensearch-data-<YYYYMMDD>.tar.gz && sudo tar tzf /backup/opensearch-data-<YYYYMMDD>.tar.gz | grep -m 1 var/lib/opensearch/nodes/

Restaurez-la ensuite :

::

    $ sudo systemctl stop opensearch
    $ sudo find /var/lib/opensearch -mindepth 1 -delete
    $ sudo tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /
    $ sudo systemctl start opensearch

``old-opensearch`` désigne ci-dessous l'OpenSearch de la version sur laquelle la sauvegarde a été faite. Si vous avez mis de côté l'ancien répertoire racine d'OpenSearch, suivez plutôt la note ci-dessus et ne faites pas cette restauration des répertoires.

Avec la version ZIP (Linux / macOS), arrêtez OpenSearch et restaurez comme suit :

::

    $ while kill -0 <opensearch_pid> 2>/dev/null; do sleep 1; done
    $ rm -rf /path/to/old-opensearch/data /path/to/old-opensearch/config/dictionary
    $ tar xzf /backup/opensearch-data-<YYYYMMDD>.tar.gz -C /path/to/old-opensearch

Avec le paquet ZIP sous Windows, arrêtez OpenSearch et restaurez comme suit :

::

    C:\> robocopy C:\backup\opensearch-data-<YYYYMMDD> C:\path\to\old-opensearch\data /MIR
    C:\> robocopy C:\backup\opensearch-dictionary-<YYYYMMDD> C:\path\to\old-opensearch\config\dictionary /MIR

Pour la version Docker, revenez au fichier Compose de l'ancienne version, puis restaurez le
contenu du volume :

::

    $ docker compose -f compose.yaml -f compose-opensearch3.yaml down
    $ PROJECT=$(basename "$(pwd)")
    $ docker run --rm -v ${PROJECT}_search01_data:/data -v $(pwd):/backup ubuntu \
        sh -c "rm -rf /data/* && tar xzf /backup/search01-data-backup.tar.gz -C /"
    $ docker compose -f compose.yaml -f compose-opensearch3.yaml up -d

.. note::

   Les données de configuration téléchargées depuis l'écran d'administration peuvent être
   restaurées en les réimportant via la fonction de téléversement de la page « Informations
   système » → « Sauvegarde », une fois |Fess| démarré. Seuls les fichiers suivants peuvent être
   téléversés, un fichier par opération : ``*.bulk``, les ``*.properties`` commençant par
   ``system``, les ``*.xml`` commençant par ``gsa``, les ``*.json`` commençant par ``fess`` et les
   ``*.json`` commençant par ``doc``. Les fichiers ``*.ndjson`` tels que les journaux de recherche
   ne sont pas acceptés et provoquent une erreur.

.. warning::

   Le téléversement de ``fess.json`` et de ``doc.json`` écrase directement les fichiers de
   définition d'index fournis avec |Fess|. Si vous téléversez après la mise à niveau un
   ``fess.json`` ou un ``doc.json`` d'une ancienne version, les réglages et le mapping d'index de
   la nouvelle version seront perdus. Ne les téléversez pas en dehors d'un retour arrière.

.. note::

   Le fichier ``system.properties`` téléversé n'est chargé qu'en mémoire et n'est jamais écrit sur
   disque : son contenu est donc perdu au redémarrage de |Fess|. Pour une restauration fiable,
   placez directement le fichier de sauvegarde à l'emplacement approprié (``app/WEB-INF/conf/``
   pour la version ZIP, ``/etc/fess/`` pour la version RPM/DEB) avant de démarrer |Fess|.

.. note::

   L'importation s'exécute de façon asynchrone ; l'écran indique seulement qu'elle a démarré.
   Vérifiez ``fess.log`` pour savoir si elle a réellement réussi.

.. warning::

   15.11 écrit un champ numérique ``password_changed_at`` (l'heure du changement de mot de passe) dans le document utilisateur (index ``fess_user``) lorsqu'un utilisateur est créé et lorsque son mot de passe est modifié. Les versions 15.9 et antérieures, y compris la 15.9.0 publiée, ne peuvent pas lire ce champ. Si vous les démarrez sur un index qui contient encore un utilisateur créé ou dont le mot de passe a été modifié en 15.11, la connexion de cet utilisateur et la liste des utilisateurs de l'API d'administration échouent avec HTTP 500 (``ClassCastException``). Un snapshot pris avant la mise à niveau et restauré à l'étape 3 ne contient pas ces utilisateurs. Sinon, supprimez les utilisateurs créés ou modifiés en 15.11 et recréez-les, ou retirez ``password_changed_at`` de l'index des utilisateurs avant le retour arrière.

Étape 4 : Démarrage et vérification du service
-----------------------------------------------

Version RPM/DEB :

::

    $ sudo systemctl start opensearch.service
    $ sudo systemctl start fess.service

Avec la version ZIP (Linux / macOS), démarrez OpenSearch, puis |Fess| depuis l'ancien répertoire :

::

    $ /path/to/old-opensearch/bin/opensearch -d
    $ /path/to/old-fess/bin/fess -d

Avec le paquet ZIP sous Windows, exécutez ``bin\opensearch.bat`` d'OpenSearch, puis ``bin\fess.bat`` dans l'ancien répertoire (``bin\service.bat start`` pour un service Windows).

Vérifiez le fonctionnement et confirmez le retour à la normale.

Questions fréquemment posées
==============================

Q : Peut-on effectuer une mise à niveau sans temps d'arrêt ?
--------------------------------------------------------------

R : La mise à niveau de |Fess| nécessite l'arrêt du service. Pour minimiser le temps d'arrêt, envisagez ce qui suit :

- Vérifier les procédures dans un environnement de test au préalable
- Effectuer la sauvegarde à l'avance
- Assurer suffisamment de temps pour la fenêtre de maintenance

Q : Est-il nécessaire de mettre à niveau OpenSearch également ?
----------------------------------------------------------------

R : Chaque version de |Fess| est publiée pour une version précise d'OpenSearch.
|Fess| 15.11 prend en charge OpenSearch 3.10.1. Il ne vérifie pas sur quelle version d'OpenSearch 3.x
il s'exécute au démarrage, mais toute autre version, 3.9.0 par exemple, n'est pas prise en charge.
Les plugins OpenSearch pour |Fess| tels que ``opensearch-analysis-fess`` doivent correspondre exactement à la version d'OpenSearch ;
si vous mettez à niveau OpenSearch, mettez également à jour les plugins vers la version correspondante (3.10.1).

Notez par ailleurs que |Fess| 15.11 rend le plugin k-NN obligatoire et envoie toujours
``knn.derived_source.enabled`` dans les réglages de l'index. Avec un OpenSearch ancien, la
création d'un nouvel index échoue : la mise à niveau d'OpenSearch est donc requise dans la
pratique. Voir l'étape 4 pour plus de détails.

Q : Est-il nécessaire de recréer l'index ?
-------------------------------------------

R : Pour une mise à niveau mineure de |Fess| (15.x → 15.11) sans utilisation de la recherche par
vecteurs de chunks, ce n'est en général pas nécessaire. L'index existant peut continuer d'être
utilisé tel quel, et comme ``content_chunker.enabled`` (entre autres) est désactivé par défaut,
le comportement ne change pas.

Une recréation et une réindexation sont nécessaires dans les cas suivants :

- **Activation nouvelle de la recherche par vecteurs de chunks (recherche sémantique)** : l'index
  existant n'adopte pas le nouveau mapping, une réindexation est donc obligatoire. Voir
  :ref:`semantic-search-migration` (:doc:`../config/search-semantic`) pour plus de détails.
- **Mise à niveau depuis la 14.x** : OpenSearch passant de la série 2.x à la série 3.x (mise à
  niveau majeure), la recréation de l'index est recommandée.
- **Recherche par propriétaire ou normalisation des kana avec un index de documents créé avec la 15.8
  ou antérieure** : une réindexation est nécessaire. Voir :ref:`upgrade-reindex-new-fields`.

.. warning::

   Les opérations créant un nouvel index (y compris la réindexation) échouent sur un OpenSearch
   dépourvu du plugin k-NN. Consultez les remarques de l'étape 4.

Q : Les résultats de recherche ne s'affichent pas après la mise à niveau
--------------------------------------------------------------------------

R : Vérifiez les points suivants :

1. Vérifiez qu'OpenSearch est démarré
2. Vérifiez que l'index existe (``curl http://localhost:9200/_cat/indices``)
3. Réexécutez l'exploration

Étapes suivantes
================

Une fois la mise à niveau terminée :

- :doc:`run` - Vérification du démarrage et de la configuration initiale
- :doc:`security` - Révision de la configuration de sécurité
- :doc:`../config/search-semantic` - Configuration et étapes de migration de la recherche par
  vecteurs de chunks (recherche sémantique)
- Vérifiez les nouvelles fonctionnalités dans les notes de version
