==================================
Conector Git
==================================

Descripción general
===================

El conector Git proporciona la funcionalidad para obtener archivos de repositorios Git
y registrarlos en el índice de |Fess|.

Esta funcionalidad requiere el plugin ``fess-ds-git``.

Repositorios compatibles
========================

- GitHub (público/privado)
- GitLab (público/privado)
- Bitbucket (público/privado)
- Repositorios Git locales
- Otros servicios de alojamiento Git

Requisitos previos
==================

1. Es necesario instalar el plugin
2. Para repositorios privados, se requieren credenciales de autenticación
3. Se necesita acceso de lectura al repositorio

Instalación del plugin
----------------------

Instale desde la pantalla de administración en "Sistema" -> "Plugin".

O consulte :doc:`../../admin/plugin-guide` para más detalles.

Configuración
=============

Configure desde la pantalla de administración en "Rastreador" -> "Almacén de datos" -> "Crear nuevo".

Configuración básica
--------------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Elemento
     - Ejemplo
   * - Nombre
     - Project Git Repository
   * - Nombre del manejador
     - GitDataStore
   * - Habilitado
     - Activado

Configuración de parámetros
---------------------------

Ejemplo de repositorio público:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,
    prev_commit_id=

Ejemplo de repositorio privado (con autenticación):

::

    uri=https://github.com/company/private-repo.git
    username=your_username
    password=YOUR_PERSONAL_ACCESS_TOKEN
    base_url=https://github.com/company/private-repo/blob/master/
    extractors=text/.*:textExtractor,application/xml:textExtractor,
    prev_commit_id=

Lista de parámetros
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Parámetro
     - Requerido
     - Descripción
   * - ``uri``
     - Sí
     - URI del repositorio Git (para clonar). No incluya credenciales (nombre de usuario, contraseña, token) en la URI; indíquelas con ``username`` y ``password``. ``uri`` no se cifra
   * - ``base_url``
     - No
     - URL base para visualización de archivos. Si no se configura, las URL estarán vacías y la eliminación automática de archivos borrados estará desactivada
   * - ``username``
     - No
     - Nombre de usuario para autenticación Git. Se usa con ``password``
   * - ``password``
     - No
     - Contraseña o token para autenticación Git. Se usa con ``username``. Se almacena cifrado
   * - ``extractors``
     - No
     - Configuración de extractores por tipo MIME. No limita qué archivos se indexan
   * - ``default_extractor``
     - No
     - Extractor de respaldo cuando ningún patrón MIME coincide (predeterminado: ``tikaExtractor``)
   * - ``prev_commit_id``
     - No
     - ID del commit anterior (para rastreo diferencial). Se actualiza automáticamente después de un rastreo exitoso
   * - ``commit_id``
     - No
     - ID de commit objetivo (predeterminado: HEAD). Se puede especificar rama o etiqueta (para una etiqueta, consulte también «Especificación de rama» más abajo)
   * - ``ref_specs``
     - No
     - Git ref specs (predeterminado: ``+refs/heads/*:refs/heads/*``). Para obtener las etiquetas, especifique ``+refs/tags/*:refs/tags/*`` (consulte «Especificación de rama» más abajo)
   * - ``repository_path``
     - No
     - Ruta del repositorio local. Si no se configura, se crea un directorio temporal que se elimina después del rastreo
   * - ``include_pattern``
     - No
     - Filtro de inclusión de rutas de archivo (regex)
   * - ``exclude_pattern``
     - No
     - Filtro de exclusión de rutas de archivo (regex)
   * - ``max_size``
     - No
     - Tamaño máximo de archivo para indexar en bytes (predeterminado: ``10000000``)
   * - ``cache_threshold``
     - No
     - Umbral en bytes para cambiar entre el almacenamiento en memoria y en disco (predeterminado: ``1000000``)
   * - ``readInterval``
     - No
     - Tiempo de espera en milisegundos después de un archivo cuyo procesamiento falló con un error inesperado. No hay espera entre los archivos procesados con normalidad (predeterminado: ``0``)

Configuración de scripts
------------------------

::

    url=url
    host="github.com"
    site="github.com/codelibs/fess/" + path
    title=name
    content=content
    cache=""
    digest=author.toExternalString()
    anchor=
    content_length=contentLength
    last_modified=timestamp
    mimetype=mimetype

Campos disponibles
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Campo
     - Descripción
   * - ``url``
     - URL del archivo
   * - ``path``
     - Ruta del archivo en el repositorio
   * - ``name``
     - Nombre del archivo
   * - ``content``
     - Contenido de texto del archivo
   * - ``contentLength``
     - Longitud del contenido
   * - ``timestamp``
     - Fecha y hora de última modificación
   * - ``mimetype``
     - Tipo MIME del archivo
   * - ``author``
     - Información del último autor del commit (PersonIdent)
   * - ``committer``
     - Información del committer (PersonIdent). Puede diferir del autor
   * - ``uri``
     - URI del repositorio Git

Autenticación en repositorios Git
=================================

GitHub Personal Access Token
----------------------------

1. Generar Personal Access Token en GitHub
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Acceda a https://github.com/settings/tokens:

1. Haga clic en "Generate new token" -> "Generate new token (classic)"
2. Ingrese el nombre del token (ej: |Fess| Crawler)
3. Marque "repo" en los ámbitos (scopes)
4. Haga clic en "Generate token"
5. Copie el token generado

2. Indicar el token como contraseña
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_GITHUB_TOKEN

GitLab Private Token
--------------------

1. Generar Access Token en GitLab
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

En GitLab User Settings -> Access Tokens:

1. Ingrese el nombre del token
2. Marque "read_repository" en los ámbitos (scopes)
3. Haga clic en "Create personal access token"
4. Copie el token generado

2. Indicar el token como contraseña
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

    uri=https://gitlab.com/company/repo.git
    username=your_username
    password=YOUR_GITLAB_TOKEN

Autenticación con nombre de usuario y contraseña
-------------------------------------------------

Indique las credenciales con los parámetros ``username`` y ``password`` en lugar de incluirlas en ``uri``:

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_PERSONAL_ACCESS_TOKEN

Las credenciales se usan solo cuando tanto ``username`` como ``password`` están especificados.

.. warning::
   No incluya credenciales en ``uri`` (por ejemplo ``https://<token>@github.com/...``). ``uri`` no se cifra y se muestra tal cual en la configuración del almacén de datos de la pantalla de administración y en la API de administración. ``password`` se cifra al guardarse. Una configuración con credenciales incluidas en la URI sigue funcionando, pero sepárelas en ``username`` y ``password``.

.. note::
   El conector Git admite únicamente autenticación HTTP/HTTPS (nombre de usuario y contraseña, o un token de acceso). La autenticación con clave SSH (URI con formato ``git@...``) no está soportada. Utilice una URI con formato HTTPS.

Configuración de extractores
============================

Extractores por tipo MIME
-------------------------

Especifique extractores por tipo de archivo con el parámetro ``extractors``:

::

    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,application/json:textExtractor,

Formato: ``<regex_tipo_MIME>:<nombre_extractor>,``

Extractores predeterminados
~~~~~~~~~~~~~~~~~~~~~~~~~~~

- ``textExtractor`` - Para archivos de texto
- ``tikaExtractor`` - Para archivos binarios (PDF, Word, etc.)

Solo archivos de texto
~~~~~~~~~~~~~~~~~~~~~~

Para rastrear solo archivos de texto, filtre por extensión con ``include_pattern`` (expresión regular que debe coincidir con la ruta completa del archivo):

::

    include_pattern=.*\.(txt|md|rst|csv|html?|xml|json|ya?ml)

Todos los archivos
~~~~~~~~~~~~~~~~~~

De forma predeterminada se rastrean todos los archivos. La siguiente configuración no cambia qué archivos se rastrean; solo hace que todos se extraigan con Tika:

::

    extractors=.*:tikaExtractor,

Solo tipos de archivo específicos
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Para rastrear solo ciertos tipos de archivo, filtre por extensión con ``include_pattern``:

::

    # Solo Markdown, YAML, JSON
    include_pattern=.*\.(md|ya?ml|json)

Rastreo diferencial
===================

Rastreo solo de los cambios desde el último commit
--------------------------------------------------

Después del primer rastreo, configure ``prev_commit_id`` con el ID del commit anterior:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    prev_commit_id=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0

.. note::
   ``prev_commit_id`` se actualiza automáticamente al último ID de commit después de un rastreo exitoso.
   Déjelo vacío para el rastreo inicial para procesar todos los archivos; los rastreos posteriores solo procesarán los cambios.

Procesamiento de archivos eliminados
------------------------------------

Cuando ``base_url`` está configurado, los archivos detectados como eliminados a través de Git DiffEntry (``ChangeType.DELETE``) se eliminan automáticamente del índice.

Cuando un archivo es renombrado (``ChangeType.RENAME``), el documento en la ruta antigua se elimina del índice y el archivo en la nueva ruta se vuelve a indexar.

.. note::
   La eliminación automática de archivos eliminados solo es efectiva cuando ``base_url`` está configurado. Si ``base_url`` no está configurado, la URL del documento estará vacía y la eliminación no se realizará.

Si no se puede eliminar el documento de un archivo eliminado o renombrado, se registra una URL fallida y no se actualiza ``prev_commit_id``, de modo que la siguiente ejecución vuelve a procesar la misma diferencia.

Ejemplos de uso
===============

Repositorio público de GitHub
-----------------------------

Parámetros:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,

Script:

::

    url=url
    host="github.com"
    site="github.com/codelibs/fess/" + path
    title=name
    content=content
    last_modified=timestamp
    mimetype=mimetype

Repositorio privado de GitHub
-----------------------------

Parámetros:

::

    uri=https://github.com/company/repo.git
    username=your_username
    password=YOUR_GITHUB_TOKEN
    base_url=https://github.com/company/repo/blob/main/
    extractors=text/.*:textExtractor,application/xml:textExtractor,application/javascript:textExtractor,

Script:

::

    url=url
    title=name
    content=content
    digest=author.toExternalString()
    content_length=contentLength
    last_modified=timestamp
    mimetype=mimetype

GitLab (autoalojado)
--------------------

Parámetros:

::

    uri=https://gitlab.company.com/team/project.git
    username=your_username
    password=glpat-abc123
    base_url=https://gitlab.company.com/team/project/-/blob/main/
    extractors=text/.*:textExtractor,
    prev_commit_id=

Script:

::

    url=url
    host="gitlab.company.com"
    site="gitlab.company.com/team/project/" + path
    title=name
    content=content
    last_modified=timestamp

Solo documentos (archivos Markdown)
-----------------------------------

Parámetros:

::

    uri=https://github.com/codelibs/fess.git
    base_url=https://github.com/codelibs/fess/blob/main/
    extractors=text/markdown:textExtractor,text/plain:textExtractor,
    include_pattern=.*\.(md|txt)

Script:

::

    url=url
    title=name
    content=content
    last_modified=timestamp

Solo directorios específicos
----------------------------

Filtre con ``include_pattern`` (expresión regular que debe coincidir con la ruta completa del archivo):

::

    include_pattern=docs/.*|README.*

Solución de problemas
=====================

Error de autenticación
----------------------

**Síntoma**: ``Authentication failed`` o ``Not authorized``

**Verificaciones**:

1. Verificar que el Personal Access Token sea correcto
2. Confirmar que el token tenga los permisos apropiados (ámbito ``repo``)
3. Verificar que el formato de la URI sea correcto:

   ::

       # Correcto
       uri=https://github.com/company/repo.git
       username=your_username
       password=YOUR_TOKEN

       # Incorrecto
       uri=https://github.com/company/repo.git?token=...

4. Verificar la fecha de expiración del token

Repositorio no encontrado
-------------------------

**Síntoma**: ``Repository not found``

**Verificaciones**:

1. Verificar que la URL del repositorio sea correcta
2. Confirmar que el repositorio existe y no ha sido eliminado
3. Verificar que las credenciales sean correctas
4. Confirmar que tiene acceso al repositorio

No se pueden obtener archivos
-----------------------------

**Síntoma**: El rastreo tiene éxito pero hay 0 archivos

**Verificaciones**:

1. Verificar que ``include_pattern`` / ``exclude_pattern`` no excluyan los archivos
2. Confirmar que existen archivos en el repositorio
3. Verificar que la configuración del script sea correcta
4. Confirmar que existen archivos en la rama objetivo
5. En un rastreo diferencial se procesan 0 archivos si no hay cambios desde ``prev_commit_id``

Ciertos archivos no se procesan
-------------------------------

**Síntoma**: Ciertos archivos no se procesan

**Solución**:

``extractors`` no limita qué archivos se indexan, por lo que añadir tipos MIME no añade archivos. Verifique lo siguiente:

- La ruta del archivo coincide con ``include_pattern`` (si está configurado) y no coincide con ``exclude_pattern``. Cada uno es una expresión regular que debe coincidir con la ruta completa dentro del repositorio
- El tamaño del archivo no supera ``max_size`` (predeterminado: ``10000000`` bytes)

Repositorio grande
------------------

**Síntoma**: El rastreo tarda mucho tiempo o hay memoria insuficiente

**Solución**:

1. Excluir archivos innecesarios con ``exclude_pattern``
2. Filtrar solo directorios específicos con ``include_pattern``
3. Usar rastreo diferencial (configurar ``prev_commit_id``)
4. Ajustar el intervalo de rastreo

Especificación de rama
----------------------

Para rastrear una rama diferente a la predeterminada, especifique el nombre de la rama o etiqueta usando el parámetro ``commit_id``:

::

    uri=https://github.com/company/repo.git
    base_url=https://github.com/company/repo/blob/develop/
    commit_id=develop

Para rastrear una etiqueta, esta debe haberse obtenido. Si el valor predeterminado de ``ref_specs`` no obtiene las etiquetas, especifique ``ref_specs=+refs/tags/*:refs/tags/*`` (solo se obtienen las etiquetas, no las ramas):

::

    uri=https://github.com/company/repo.git
    base_url=https://github.com/company/repo/blob/v1.0/
    commit_id=v1.0
    ref_specs=+refs/tags/*:refs/tags/*

Generación de URL
=================

Patrones de configuración de base_url
-------------------------------------

**GitHub**:

::

    base_url=https://github.com/user/repo/blob/master/

**GitLab**:

::

    base_url=https://gitlab.com/user/repo/-/blob/main/

**Bitbucket**:

::

    base_url=https://bitbucket.org/user/repo/src/master/

La URL se genera concatenando directamente ``base_url`` con la ruta del archivo (sin insertar ningún separador). Por lo tanto, ``base_url`` debe terminar con una barra diagonal ``/``.

En la ruta del archivo, solo ``%``, ``#`` y ``?`` se codifican con porcentaje (``%`` se convierte en ``%25``, ``#`` en ``%23`` y ``?`` en ``%3F``), de modo que un nombre de archivo que los contenga no se interprete como una secuencia de escape, un fragmento o una consulta. Por ejemplo, ``100%.txt`` se convierte en ``100%25.txt``. El resto de los caracteres, incluidos ``/``, los espacios y los caracteres no ASCII, se conservan tal cual, y ``base_url`` no se modifica. La codificación se aplica una sola vez, por lo que un ``%23`` que ya esté en el nombre del archivo se convierte en ``%2523``. La misma URL se utiliza para eliminar los archivos borrados. El campo ``path`` no se codifica, por lo que una URL construida en un script (``"https://..." + path``) tampoco se codifica.

Generación de URL en script
---------------------------

::

    url=url
    title=name
    content=content

O con URL personalizada:

::

    url="https://github.com/mycompany/repo/blob/main/" + path
    title=name
    content=content

Información de referencia
=========================

- :doc:`ds-overview` - Descripción general de conectores de almacén de datos
- :doc:`ds-database` - Conector de base de datos
- :doc:`../../admin/dataconfig-guide` - Guía de configuración de almacén de datos
- `GitHub Personal Access Tokens <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token>`_
- `GitLab Personal Access Tokens <https://docs.gitlab.com/ee/user/profile/personal_access_tokens.html>`_
