from cards import C, F, M, P, Section, V, W

SECTION = Section(4, "Groups and alternation", [
    C(r"What does the `|` split in `^cat|dog$`?",
      r"The **whole pattern**: it means `^cat` **or** `dog$`. Alternation binds more loosely than "
      r"anything else, including anchors. To limit it, group: `^(cat|dog)$`.",
      r"So `^cat|dog$` matches ``catalog`` (starts with cat) and ``hotdog`` (ends with dog)."),

    P("| splits the whole pattern", r"^cat|dog$",
      yes=["hotdog", "catalog", "cat", "dog"],
      no=["dogs", "a cat", "bobcat", "doge"],
      why=r"It's `^cat` or `dog$`: lines starting with ``cat`` or ending with ``dog``. ``dogs`` "
          r"does neither."),

    W("Group alternatives", mode="search",
      variants=[
          V("Find lines that are exactly ``cat`` or exactly ``dog``", yes=["dog", "cat"],
            no=["hotdog", "catalog", "cat dog"],
            answer=[r"^(cat|dog)$", r"^(?:cat|dog)$"], wrong=[r"^cat|dog$"]),
          V("Find lines starting with ``GET`` or ``POST``, then a space", yes=["POST /api", "GET /"],
            no=["GETX /", "FORGET /", "PUT /"],
            answer=[r"^(GET|POST) ", r"^(?:GET|POST) "], wrong=[r"^GET|POST "]),
          V("Find lines ending in ``.jpg`` or ``.png``", yes=["a.png", "photo.jpg"],
            no=["apng", "a.png.txt", "jpg"],
            answer=[r"\.(jpg|png)$", r"\.(?:jpg|png)$"], wrong=[r"\.jpg|png$", r".(jpg|png)$"]),
          V("Find lines that start with ``Re:`` or ``Fwd:``", yes=["Fwd: hi", "Re: lunch"],
            no=["About Fwd: x", "Re lunch", "re: x"],
            answer=[r"^(Re|Fwd):", r"^(?:Re|Fwd):"], wrong=[r"^Re|Fwd:"]),
      ],
      why=r"`|` splits everything around it unless a group contains it. Put the alternatives in "
          r"`(...)` or `(?:...)` and keep the anchors outside."),

    C(r"What does `a|ab` match in ``ab``?",
      r"Just ``a``. Python, JavaScript, PCRE and Perl try the alternatives **left to right** and take "
      r"the first that works, not the longest. Put the longer alternative first: `ab|a`.",
      r"POSIX tools («grep -E», «sed -E», awk) are different: they take the longest match at the "
      r"leftmost position, so there `a|ab` matches ``ab``."),

    M("The first alternative that works wins", [r"a|ab", r"ab|a"], ["ab a abc", "aab"],
      expect=["a", "a", "a"],
      why=r"At each position the engine tries the alternatives in order and keeps the first that "
          r"matches. `a|ab` never gets to ``ab``, because ``a`` already worked."),

    F("Order alternatives",
      variants=[
          V("Find every month name: ``Jan``, ``January``, ``Jun`` or ``June``",
            text="Jan January Jun June", find=["Jan", "January", "Jun", "June"],
            answer=[r"January|June|Jan|Jun", r"Jan(uary)?|June?"], wrong=["Jan|January|Jun|June"]),
          V("Find each keyword: ``in``, ``int`` or ``interface``",
            text="interface in int", find=["interface", "in", "int"],
            answer=[r"interface|int|in", r"in(t(erface)?)?"], wrong=["in|int|interface"]),
      ],
      why=r"When one alternative is a prefix of another, the shorter one wins if it comes first. "
          r"Longest first, or make the extra part optional."),

    C(r"How are capturing groups numbered?",
      r"By their **opening parenthesis**, counting from the left. In `((a)(b))`, group 1 is ``ab``, "
      r"group 2 ``a``, group 3 ``b``. Group 0 is the whole match.",
      r"Groups capture the text they matched, for the replacement (`\1`) or for a backreference "
      r"later in the pattern."),

    M("Groups are numbered by opening parenthesis", [r"(\d+)-((\d+)-(\d+))", r"((\w+)@(\w+))\.(\w+)"],
      ["2024-01-15", "ann@mail.com"],
      why=r"Count the `(` from the left: nested groups get numbers in the order they open, not the "
          r"order they close."),

    C(r"`(\d)+` matches ``123``. What does group 1 hold?",
      r"``3``. A repeated group is overwritten on each repetition and keeps only its **last** "
      r"iteration. To capture all the digits, put the quantifier inside: `(\d+)`.",
      r"Same in Python, JavaScript, PCRE and .NET (whose «Captures» collection can list them all)."),

    M("A repeated group keeps its last iteration", [r"(\d)+", r"(\d+)"], ["123 45", "7 89"],
      expect=["123", "45"],
      why=r"`(\d)+` captures one digit at a time and keeps the last one; `(\d+)` captures the whole run."),

    C(r"Why use `(?:...)` instead of `(...)`?",
      r"It groups **without capturing**: same effect on `|` and quantifiers, but no group number. "
      r"Use it when you only need the grouping.",
      r"The groups you do care about keep their numbers when you add more grouping, and the engine "
      r"does less work. In Python it also stops «findall» returning groups instead of matches."),

    C(r"How do you name a group, and refer to it?",
      r"Python: `(?P<year>\d{4})`, referred to as `(?P=year)` in the pattern and `\g<year>` in a "
      r"replacement. JavaScript, .NET and PCRE: `(?<year>\d{4})`, with `\k<year>` and (JS) "
      r"«$<year>».",
      r"PCRE accepts both spellings; Python 3.12 accepts only `(?P<...>)`. Typed patterns in this "
      r"deck run in JavaScript, so use `(?<name>...)` there."),

    C(r"What does `\1` match inside a pattern?",
      r"The **same text** group 1 matched, not the same pattern. `(\w)\1` matches a doubled "
      r"character like ``oo`` in ``book``; `(\w)\w` would match any two word characters.",
      r"With an unbounded group, backreferences go beyond 'regular': `(\w+)\1` matches a word "
      r"followed by itself, ``abcabc``, however long the word. No finite automaton can, because "
      r"it would have to remember the whole word. (`(\w)\1` alone is still regular: one "
      r"character is a finite amount to remember.)"),

    M("A backreference repeats the matched text", r"(\w)\1", ["bookkeeper", "aabbcd"],
      expect=["oo", "kk", "ee"],
      why=r"Group 1 grabs one character, then `\1` demands the very same character again."),

    W("Backreferences", mode="search",
      variants=[
          V("Find a doubled letter, like ``oo`` in ``book``", yes=["book", "coffee"],
            no=["bok", "abab", "a b"], answer=r"(\w)\1", wrong=[r"\w\w", r"(\w)+"]),
          V("Find a string quoted with matching quotes: ``'hi'`` or ``\"hi\"``",
            yes=['say "hi"', "say 'hi'"], no=["say \"hi'", "say 'hi\""],
            answer=[r"""(['"])[^'"]*\1""", r"""(['"]).*?\1"""], wrong=[r"""['"][^'"]*['"]"""]),
          V("Find a word typed twice in a row, like ``the the``",
            yes=["is the the end", "I I agree"], no=["the then", "the end", "then the"],
            answer=r"\b(\w+) \1\b", wrong=[r"(\w+) \1"]),
          V("Find a 4-letter palindrome, like ``abba`` or ``noon``",
            yes=["noon", "an abba song"], no=["abca", "abab", "nope"],
            answer=r"(\w)(\w)\2\1", wrong=[r"(\w)(\w)\1\2", r"(\w)\w\w\1"]),
      ],
      why=r"`\1` must equal what group 1 matched. Add `\b` when the repeated text has to be a "
          r"whole word."),
])
