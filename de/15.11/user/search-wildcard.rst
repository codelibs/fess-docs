====================
Wildcard-Suche
====================

Sie können Wildcards für ein oder mehrere Zeichen innerhalb von Suchbegriffen verwenden. ? kann als Wildcard für ein Zeichen angegeben werden, und \* kann als Wildcard für mehrere Zeichen angegeben werden. Wildcards können für Wörter verwendet werden. Wildcard-Suchen für Sätze sind nicht möglich.

Verwendung
-----------

Um eine Ein-Zeichen-Wildcard zu verwenden, nutzen Sie ? wie folgt:

::

    te?t

In diesem Fall passt es auf Wörter wie text oder test, bei denen an der Stelle von ? ein beliebiges einzelnes Zeichen steht.

Um eine Mehrzeichen-Wildcard zu verwenden, nutzen Sie \* wie folgt:

::

    test*

In diesem Fall passt es auf Wörter wie test, tests oder tester, bei denen an der Stelle von \* eine beliebige Zeichenfolge aus null oder mehr Zeichen steht. Außerdem

::

    te*t

kann innerhalb des Suchbegriffs verwendet werden. Darüber hinaus

::

    *test

kann auch am Anfang des Suchbegriffs verwendet werden.

Sie können die Wildcard-Suche auch auf ein bestimmtes Feld anwenden. Im folgenden Beispiel werden im Feld title Dokumente gesucht, die ein mit te beginnendes und mit t endendes Wort enthalten.

::

    title:te*t

Wenn kein Feld angegeben wird, erfolgt die Suche in den Feldern title und content.

Hinweise zur Anwendung
----------------------

Beachten Sie bei der Verwendung der Wildcard-Suche die folgenden Punkte:

* Wildcards werden auf im Index registrierte Zeichenketten (Token) angewendet. Da der Suchbegriff nicht erneut analysiert wird, funktionieren Wildcards für Japanisch nicht wie erwartet, wenn der Index beispielsweise mit bi-gram erstellt wurde, da Japanisch dabei als bedeutungslose Zeichenkette fester Länge behandelt wird. Wenn Sie Wildcards für Japanisch verwenden möchten, nutzen Sie bitte Felder, die morphologische Analyse verwenden.
* Muster, die am Anfang oder in der Mitte des Suchbegriffs eine Wildcard (``*``, ``?``) enthalten, unterscheiden zwischen Groß- und Kleinschreibung. Da im Index registrierte Wörter normalerweise in Kleinbuchstaben umgewandelt werden, verwenden Sie im Muster bitte Kleinbuchstaben. Beispielsweise stimmen ``Te*t``, ``Te?t`` und ``*Test`` nicht mit dem in Kleinbuchstaben registrierten ``test`` überein. Dagegen wird bei Mustern, die nur am Ende ein ``*`` haben (z. B. ``Test*``), der Suchbegriff als Präfixsuche in Kleinbuchstaben umgewandelt und analysiert; ``Test*`` stimmt daher auch mit ``test`` überein.
* Eine Suche mit einer Wildcard am Anfang (zum Beispiel ``*test``) durchsucht alle Wörter im Index und kann daher länger dauern.
