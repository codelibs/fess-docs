==================================
Configuration du port et du réseau
==================================

Vue d'ensemble
==============

Cette section décrit les paramètres liés au réseau de |Fess|.
Elle couvre les paramètres relatifs aux connexions réseau, tels que la modification des numéros de port, la configuration du proxy et les paramètres de communication HTTP.

Configuration des ports utilisés
================================

Ports par défaut
----------------

|Fess| utilise les ports suivants par défaut.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Service
     - Numéro de port
   * - Application web |Fess|
     - 8080
   * - OpenSearch (HTTP)
     - 9200
   * - OpenSearch (Transport)
     - 9300

Modification du port de l'application web |Fess|
------------------------------------------------

Configuration sous Linux
~~~~~~~~~~~~~~~~~~~~~~~~

Pour modifier le numéro de port sous Linux / macOS, définissez ``FESS_PORT`` vers le début de ``bin/fess.in.sh``.

::

    FESS_PORT=8080

Par exemple, pour utiliser le port 80 :

::

    FESS_PORT=80

.. note::
   Pour utiliser un numéro de port inférieur ou égal à 1024, vous devez disposer des privilèges root ou d'une configuration de privilèges appropriée (CAP_NET_BIND_SERVICE).

Configuration par variable d'environnement
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vous pouvez également spécifier le numéro de port via une variable d'environnement.

::

    export FESS_PORT=8080

.. warning::
   La variable d'environnement ``FESS_PORT`` n'est disponible que sous Linux / macOS. Sous Windows, modifiez ``-Dfess.port`` directement dans ``bin\fess.in.bat``.

Pour les paquets RPM/DEB
~~~~~~~~~~~~~~~~~~~~~~~~~

Pour le paquet RPM, éditez ``/etc/sysconfig/fess``, et pour le paquet DEB, éditez ``/etc/default/fess``.

::

    FESS_PORT=8080

Configuration sous Windows
~~~~~~~~~~~~~~~~~~~~~~~~~~

Sous Windows, éditez ``bin\fess.in.bat``.

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.port=8080

Lors de l'enregistrement en tant que service Windows
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Lorsque vous utilisez un enregistrement en tant que service sous Windows, modifiez également les paramètres de port dans ``bin\service.bat``.
Consultez :doc:`setup-windows-service` pour plus de détails.

Configuration du chemin de contexte
-----------------------------------

Si vous publiez |Fess| dans un sous-répertoire, vous pouvez configurer le chemin de contexte.

Sous Linux :

::

    export FESS_CONTEXT_PATH=/search

Sous Windows, modifiez directement ``-Dfess.context.path`` dans ``bin\fess.in.bat``.

::

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dfess.context.path=/search

Avec cette configuration, vous pourrez accéder à ``http://localhost:8080/search/``.

.. warning::
   La variable d'environnement ``FESS_CONTEXT_PATH`` n'est disponible que sous Linux / macOS. Sous Windows, utilisez ``-Dfess.context.path`` dans ``bin\fess.in.bat``.
   Dans un service Windows enregistré avec ``service.bat``, ``-Dfess.context.path`` dans ``FESS_PARAMS`` est prioritaire ; modifiez donc aussi ``service.bat`` et enregistrez à nouveau le service.

.. warning::
   Si vous modifiez le chemin de contexte, vous devez également configurer correctement le chemin des fichiers statiques.

Configuration du proxy
======================

Vue d'ensemble
--------------

Lors de l'exploration de sites externes depuis un intranet ou de l'accès à des API externes,
les communications peuvent être bloquées par un pare-feu.
Dans de tels environnements, il est nécessaire de configurer la communication via un serveur proxy.

Configuration du proxy pour le robot d'exploration
--------------------------------------------------

Configuration de base
~~~~~~~~~~~~~~~~~~~~~

Dans l'interface d'administration, indiquez ce qui suit dans les « Paramètres de configuration » de la configuration d'exploration.

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080

Configuration d'un proxy avec authentification
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Si le serveur proxy nécessite une authentification, ajoutez ce qui suit.

::

    client.proxyHost=proxy.example.com
    client.proxyPort=8080
    client.proxyUsername=proxyuser
    client.proxyPassword=proxypass

Exclusion d'hôtes spécifiques du proxy
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Les paramètres de proxy du robot d'exploration ne prennent pas en charge nonProxyHosts.
Pour exclure des hôtes spécifiques du proxy, utilisez la variable d'environnement ``FESS_NON_PROXY_HOSTS``.
Ce paramètre est converti en propriété système Java ``http.nonProxyHosts`` et s'applique à toutes les communications HTTP de |Fess|.

::

    FESS_NON_PROXY_HOSTS="localhost|*.local|192.168.*"

Configuration du proxy par défaut du robot d'exploration
--------------------------------------------------------

Pour définir un proxy par défaut lorsque ``client.proxyHost`` n'est pas spécifié dans les configurations d'exploration individuelles, configurez dans ``fess_config.properties``.
Ce paramètre s'applique au proxy par défaut du robot d'exploration, ainsi qu'à la communication HTTP de l'intégration LLM et aux téléchargements de plugins. En revanche, il ne s'applique pas à la communication de certaines bibliothèques Java telles que l'authentification SSO. Pour appliquer un proxy à l'ensemble de l'application |Fess| (y compris l'authentification SSO), utilisez les variables d'environnement décrites ci-dessous (``FESS_PROXY_HOST``, etc.).

::

    http.proxy.host=proxy.example.com
    http.proxy.port=8080
    http.proxy.username=proxyuser
    http.proxy.password=proxypass

.. warning::
   Les mots de passe sont stockés sans chiffrement. Configurez les permissions de fichier appropriées.

.. note::
   Les paramètres ``http.proxy.*`` ne s'appliquent pas à l'authentification SSO, etc. Pour utiliser un proxy pour l'ensemble de l'application |Fess|, y compris l'authentification SSO (communication HTTP à l'échelle de la JVM), définissez les variables d'environnement ``FESS_PROXY_HOST`` et ``FESS_PROXY_PORT``. Pour plus de détails, voir « Configuration du proxy via les variables d'environnement » ci-dessous.

Configuration du proxy via les variables d'environnement
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Lorsque les bibliothèques Java telles que l'authentification SSO doivent utiliser un proxy, vous devez le configurer via des variables d'environnement.
Ces variables d'environnement sont converties en propriétés système Java (``http.proxyHost``, ``https.proxyHost``, etc.).

::

    FESS_PROXY_HOST=proxy.example.com
    FESS_PROXY_PORT=8080
    FESS_NON_PROXY_HOSTS="localhost|*.local|192.168.*"

Pour les paquets RPM, configurez dans ``/etc/sysconfig/fess``. Pour les paquets DEB, configurez dans ``/etc/default/fess``.

Pour spécifier les hôtes à exclure du proxy avec le paquet ZIP sous Windows, ajoutez la ligne suivante à la fin de ``bin\fess.in.bat``. La valeur contient ``|`` ; placez-la donc entre guillemets.

.. code-block:: bat

    set FESS_JAVA_OPTS=%FESS_JAVA_OPTS% -Dhttp.nonProxyHosts="localhost|*.local|192.168.*"

Si vous exécutez |Fess| en tant que service Windows, enregistrez-le à nouveau après la modification avec ``bin\service.bat remove`` et ``bin\service.bat install``.

.. note::
   Les paramètres ``http.proxy.*`` de ``fess_config.properties`` sont utilisés pour le proxy par défaut du robot d'exploration, ainsi que pour l'intégration LLM et les téléchargements de plugins.
   Pour utiliser un proxy pour l'ensemble de l'application |Fess|, y compris l'authentification SSO (communication HTTP à l'échelle de la JVM), définissez les variables d'environnement ci-dessus.

Configuration de la communication HTTP
======================================

Limitation du téléversement de fichiers
----------------------------------------

Vous pouvez limiter la taille des fichiers téléversés depuis l'interface d'administration.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Élément de configuration
     - Description
   * - ``http.fileupload.max.size``
     - Taille maximale de téléversement de fichier (par défaut : 262144000 octets = 250 Mo)
   * - ``http.fileupload.threshold.size``
     - Taille de seuil pour la conservation en mémoire (par défaut : 262144 octets = 256 Ko)
   * - ``http.fileupload.max.file.count``
     - Nombre de fichiers pouvant être téléversés en une fois (par défaut : 10)

Exemple de configuration dans ``fess_config.properties`` :

::

    http.fileupload.max.size=524288000
    http.fileupload.threshold.size=524288
    http.fileupload.max.file.count=20

Paramètres de connexion OpenSearch
-----------------------------------

Vous pouvez configurer l'URL de connexion à OpenSearch et l'intervalle de vérification de santé (heartbeat).

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Élément de configuration
     - Description
   * - ``search_engine.http.url``
     - URL d'OpenSearch (par défaut : http://localhost:9200). La variable d'environnement ``SEARCH_ENGINE_HTTP_URL`` est prioritaire (voir ci-dessous).
   * - ``search_engine.heartbeat_interval``
     - Intervalle de vérification de santé (millisecondes, par défaut : 10000)

Modification de la destination de connexion OpenSearch
------------------------------------------------------

L'URL à laquelle |Fess| se connecte se définit avec la variable
d'environnement ``SEARCH_ENGINE_HTTP_URL``. Elle est prioritaire sur
``search_engine.http.url`` dans ``fess_config.properties``. Le
``bin/fess.in.sh`` du paquet ZIP et le fichier d'environnement des paquets
RPM/DEB définissent cette variable à ``http://localhost:9200`` par défaut ;
modifier ``search_engine.http.url`` ne change donc pas la destination de la
connexion. Le paquet ZIP sous Windows ne lit pas cette variable.

L'endroit où la définir dépend du mode d'installation :

- Paquet ZIP : modifiez la ligne ``SEARCH_ENGINE_HTTP_URL`` de
  ``bin/fess.in.sh``, ou exportez ``SEARCH_ENGINE_HTTP_URL`` dans
  l'environnement qui démarre |Fess| (voir :doc:`../install/install-linux`).
- Paquet RPM/DEB : ``SEARCH_ENGINE_HTTP_URL`` dans ``/etc/sysconfig/fess``
  (RPM) ou ``/etc/default/fess`` (DEB).
- Docker : la variable d'environnement du conteneur ``SEARCH_ENGINE_HTTP_URL``
  (voir :doc:`../install/install-docker`).
- Paquet ZIP sous Windows : la ligne ``-Dfess.search_engine.http_address`` de
  ``bin\fess.in.bat`` (voir :doc:`../install/install-windows`).

::

    SEARCH_ENGINE_HTTP_URL=http://opensearch-cluster.example.com:9200

Connexion à plusieurs nœuds
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Pour se connecter à plusieurs nœuds OpenSearch, séparez les URL par des
virgules. Si certains nœuds sont arrêtés, |Fess| se connecte aux nœuds
restants.

::

    SEARCH_ENGINE_HTTP_URL=http://node1:9200,http://node2:9200,http://node3:9200

Configuration de la connexion SSL/TLS
-------------------------------------

Pour se connecter à OpenSearch via HTTPS, indiquez une URL ``https://`` de la
même manière que ci-dessus :

::

    SEARCH_ENGINE_HTTP_URL=https://opensearch.example.com:9200

Définissez le certificat de l'autorité de certification et les identifiants
dans ``fess_config.properties`` :

::

    search_engine.http.ssl.certificate_authorities=/path/to/ca.crt
    search_engine.username=admin
    search_engine.password=admin_password

.. note::
   Pour effectuer la vérification du certificat, spécifiez le chemin du certificat CA dans ``certificate_authorities``.

Configuration de l'hôte virtuel
===============================

Vue d'ensemble
--------------

Vous pouvez différencier les résultats de recherche en fonction du nom d'hôte utilisé pour accéder à |Fess|.
Consultez :doc:`security-virtual-host` pour plus de détails.

Configuration de base
---------------------

Configurez les hôtes virtuels depuis l'interface d'administration « Système > Général » (``virtual.host.headers``). Spécifiez un hôte virtuel par ligne au format ``Host:nomHote[:port]=nomHoteVirtuel``. La valeur par défaut est vide (non définie) et la fonction d'hôte virtuel est désactivée.

::

    Host:search1.example.com=site1
    Host:search2.example.com=site2

.. note::
   La valeur de ``virtual.host.headers`` n'est PAS une liste de noms d'en-tête tels que ``X-Forwarded-Host,Host``. Chaque ligne décrit une correspondance au format ``NomEnTete:ValeurEnTete=nomHoteVirtuel``. Pour le format détaillé et les contraintes, voir :doc:`security-virtual-host`.

Intégration avec un reverse proxy
=================================

Exemple de configuration Nginx
------------------------------

::

    server {
        listen 80;
        server_name search.example.com;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_set_header X-Forwarded-Host $host;
        }
    }

Exemple de configuration Apache
-------------------------------

::

    <VirtualHost *:80>
        ServerName search.example.com

        ProxyPreserveHost On
        ProxyPass / http://localhost:8080/
        ProxyPassReverse / http://localhost:8080/

        RequestHeader set X-Forwarded-Proto "http"
        RequestHeader set X-Forwarded-Host "search.example.com"
    </VirtualHost>

Terminaison SSL/TLS
-------------------

Exemple de configuration pour la terminaison SSL/TLS sur le reverse proxy (Nginx) :

::

    server {
        listen 443 ssl http2;
        server_name search.example.com;

        ssl_certificate /path/to/cert.pem;
        ssl_certificate_key /path/to/key.pem;

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto https;
            proxy_set_header X-Forwarded-Host $host;
        }
    }

.. note::
   Transmettre l'en-tête ``X-Forwarded-Proto`` ne change pas le schéma que |Fess| utilise pour construire les URL absolues (par exemple, dans le document de description OpenSearch et la destination SAML). Le schéma est déterminé par la configuration du connecteur. Définissez ``tomcat.secure=true``, ``tomcat.scheme=https`` et ``tomcat.proxyPort=443`` dans ``tomcat_config.properties`` (ils sont commentés par défaut), faites transmettre l'en-tête ``Host`` d'origine sans modification par le reverse proxy, puis redémarrez |Fess|.

Configuration du pare-feu
=========================

Ouverture des ports nécessaires
-------------------------------

Pour rendre |Fess| accessible depuis l'extérieur, ouvrez les ports suivants.

**Exemple de configuration iptables :**

::

    # Application web Fess
    iptables -A INPUT -p tcp --dport 8080 -j ACCEPT

    # Pour accès HTTPS (via reverse proxy)
    iptables -A INPUT -p tcp --dport 443 -j ACCEPT

**Exemple de configuration firewalld :**

::

    # Application web Fess
    firewall-cmd --permanent --add-port=8080/tcp
    firewall-cmd --reload

Configuration du groupe de sécurité (environnements cloud)
----------------------------------------------------------

Dans les environnements cloud comme AWS, GCP ou Azure, ouvrez les ports appropriés
avec les groupes de sécurité ou les ACL réseau.

Configuration recommandée :

- Entrant : ports 80/443 (via reverse proxy HTTP)
- Restreindre l'accès au port 8080 uniquement depuis le réseau interne
- Restreindre l'accès aux ports 9200/9300 d'OpenSearch uniquement depuis le réseau interne

Dépannage
======================

Impossible d'accéder après modification du port
-----------------------------------------------

1. Vérifiez si vous avez redémarré |Fess|.
2. Vérifiez si le port correspondant est ouvert dans le pare-feu.
3. Vérifiez les erreurs dans le fichier journal (``fess.log``).

Impossible d'explorer via le proxy
-----------------------------------

1. Vérifiez si le nom d'hôte et le port du serveur proxy sont corrects.
2. Si le serveur proxy nécessite une authentification, configurez le nom d'utilisateur et le mot de passe.
3. Vérifiez si les tentatives de connexion sont enregistrées dans les journaux du serveur proxy.
4. Vérifiez si la configuration de ``nonProxyHosts`` est appropriée.

Impossible de se connecter à OpenSearch
---------------------------------------

1. Vérifiez si OpenSearch est démarré.
2. Vérifiez si la configuration de ``search_engine.http.url`` est correcte.
3. Vérifiez la connexion réseau : ``curl http://localhost:9200``
4. Vérifiez les erreurs dans les journaux d'OpenSearch.

Fonctionnement anormal lors de l'accès via reverse proxy
--------------------------------------------------------

1. Vérifiez si l'en-tête ``X-Forwarded-Host`` est correctement configuré.
2. Vérifiez si l'en-tête ``X-Forwarded-Proto`` est correctement configuré. Cet en-tête seul ne change pas le schéma des URL absolues construites par |Fess| ; ``tomcat.secure``, ``tomcat.scheme`` et ``tomcat.proxyPort`` sont également nécessaires (voir la note de la section sur la terminaison SSL/TLS ci-dessus).
3. Vérifiez si le chemin de contexte est correctement configuré.
4. Vérifiez les erreurs dans les journaux du reverse proxy.

Informations de référence
=========================

- :doc:`setup-memory` - Configuration de la mémoire
- :doc:`setup-windows-service` - Configuration du service Windows
- :doc:`security-virtual-host` - Configuration de l'hôte virtuel
- :doc:`crawler-advanced` - Configuration avancée du robot d'exploration
- `OpenSearch Configuration <https://opensearch.org/docs/latest/install-and-configure/configuration/>`_
