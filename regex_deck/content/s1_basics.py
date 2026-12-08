from cards import C, M, P, S, Section, V, W

SECTION = Section(1, "Basics", [
    C(r"Where does the pattern `cat` match in ``concatenate``?",
      r"Inside the word: con**cat**enate. Plain characters match that exact sequence **anywhere** in "
      r"the text, not just as a whole word.",
      r"A regex describes a pattern the engine tries at every position, left to right. To match only "
      r"the word, add word boundaries: `\bcat\b`."),

    P("Plain characters match anywhere, case-sensitively", r"cat",
      yes=["concatenate", "cat", "a cat!", "scatter"],
      no=["Cat", "c-a-t", "cart", "CAT"],
      why=r"Every character must appear, in order and next to each other, and case matters "
          r"(unless you turn on the `i` flag)."),

    C(r"Why does `3.14` match ``3x14``?",
      r"`.` is special: it matches **any one character** (except a newline). For a literal dot, "
      r"escape it: `3\.14`.",
      r"Unescaped dots usually 'work' in tests, because the real text has a dot there. The bug only "
      r"shows when something else sits in that spot."),

    P("An unescaped dot matches any character", r"3.14",
      yes=["3x14", "3.14", "3 14", "3.145"],
      no=["314", "3..14", "3.4", "31.4"],
      why=r"`.` stands for exactly one character, any character. It can't match nothing (``314``) "
          r"or two characters (``3..14``)."),

    W("Escape metacharacters",
      variants=[
          V("Match exactly ``1+1=2``", yes=["1+1=2"], no=["11=2", "111=2", "1+1=22"],
            answer=r"1\+1=2", wrong=["1+1=2"]),
          V("Match exactly ``(a)``", yes=["(a)"], no=["a", "(a", "a)"],
            answer=r"\(a\)", wrong=["(a)"]),
          V("Match exactly ``$5.00``", yes=["$5.00"], no=["$5x00", "5.00", "$5.000"],
            answer=r"\$5\.00", wrong=["$5.00", r"\$5.00"]),
          V("Match exactly ``a.b*c``", yes=["a.b*c"], no=["axb*c", "a.bbc", "a.c"],
            answer=r"a\.b\*c", wrong=["a.b*c", r"a.b\*c"]),
          V("Match exactly ``what?``", yes=["what?"], no=["what", "wha"],
            answer=r"what\?", wrong=["what?"]),
          V("Match exactly ``a|b``", yes=["a|b"], no=["a", "b"],
            answer=r"a\|b", wrong=["a|b"]),
      ],
      why=r"Outside a character class these are special: `.` `^` `$` `*` `+` `?` `(` `)` `[` `]` "
          r"`{` `}` `|` `\`. A backslash before one makes it literal."),

    M("* + ? on the same text", [r"ab*", r"ab+", r"ab?"], "a ab abbb",
      expect=["a", "ab", "abbb"],
      why=r"`*` means zero or more, `+` one or more, `?` zero or one, and each repeats only the `b` "
          r"right before it. So `ab*` and `ab?` can match a lone ``a``; `ab+` can't."),

    C(r"In `ab+`, what does the `+` repeat? How would you repeat ``ab`` instead?",
      r"Only the `b`. A quantifier applies to the **single item** just before it: one character, "
      r"class, escape or group. To repeat ``ab``, group it: `(ab)+` or `(?:ab)+`.",
      r"`ab+` matches ``abbb``; `(ab)+` matches ``ababab``."),

    M("A quantifier repeats one item", [r"ab+", r"(?:ab)+"], ["abbb ababab", "abab abb"],
      expect=["abbb", "ab", "ab", "ab"],
      why=r"`ab+` repeats only the `b`; `(?:ab)+` repeats the whole group ``ab``."),

    C(r"`^` and `$` don't match any characters. What do they match?",
      r"**Positions**: `^` the start of the string, `$` the end. They check where the engine is "
      r"without consuming anything (they're **zero-width**).",
      r"So `^cat` matches ``catalog`` but not ``bobcat``, and `^cat$` matches only ``cat`` itself."),

    P("^ pins a match to the start", r"^cat",
      yes=["catalog", "cat", "cat nap"],
      no=["bobcat", " cat", "the cat", "Cat"],
      why=r"`^` only matches at position 0, so ``cat`` must be the very first thing: even a leading "
          r"space stops it."),

    S("^ and $ insert at a position", r"^", "> ", ["hello", "two words"],
      expect="> hello",
      why=r"`^` matches the empty position at the start, so replacing it inserts text there and "
          r"deletes nothing. `$` does the same at the end."),

    W("Anchor a search", mode="search",
      variants=[
          V("Find lines that **start** with ``#``", yes=["# Title", "#tag", "#"],
            no=["a # b", " #indented", "x#"], answer=r"^#", wrong=["#"]),
          V("Find lines that **end** with ``;``", yes=["x = 1;", "return;", ";"],
            no=["a; b", ";x", "f(;;) {"], answer=r";$", wrong=[";"]),
          V("Find lines that are exactly ``END``", yes=["END"],
            no=["END.", "THE END", "ENDING", "END END"], answer=r"^END$", wrong=["END", "^END"]),
          V("Find lines that **start** with ``Error:``", yes=["Error: disk full", "Error:"],
            no=["No Error: ok", " Error: x", "error: x"], answer=r"^Error:", wrong=["Error:"]),
      ],
      why=r"In a search, a pattern can match anywhere; anchors are what tie it to the start (`^`) "
          r"or end (`$`) of the line."),

    M("Dot stops at newlines", r"a.c", ["abc a\nc a.c", "a c\na\tc"],
      expect=["abc", "a.c"],
      why=r"`.` matches any character **except a newline**: spaces and tabs count, ``\n`` doesn't. "
          r"The `s` flag (dot-all) lets it match newlines too."),

    P("? makes one item optional", r"https?://",
      yes=["https://a.io", "http://a.io", "see http://x"],
      no=["htps://a.io", "httpss://", "http:/a.io", "ftp://a.io"],
      why=r"`?` makes just the `s` optional: zero or one of it. ``httpss://`` fails because after "
          r"``https`` the pattern needs ``://``."),

    W("Optional and repeated characters",
      variants=[
          V("Match ``color`` and ``colour``", yes=["color", "colour"],
            no=["colouur", "colr", "colouor"], answer=r"colou?r", wrong=["colour", "colou*r"]),
          V("Match ``go``, ``goo``, ``gooo``… (a g, then one or more o)", yes=["go", "goooo", "goo"],
            no=["g", "gog", "oo"], answer=r"go+", wrong=["go*"]),
          V("Match ``ha``, ``haha``, ``hahaha``…", yes=["haha", "ha", "hahaha"],
            no=["hah", "h", "haa"], answer=[r"(ha)+", r"(?:ha)+"], wrong=["ha+"]),
          V("Match ``file`` with an optional ``s`` and an optional ``!`` (``files!``, ``file``…)",
            yes=["files!", "file", "files", "file!"], no=["filess", "fil", "file!!"],
            answer=r"files?!?", wrong=["files*!*"]),
      ],
      why=r"`?` is zero or one, `+` one or more, `*` zero or more, each of the one item before it. "
          r"To repeat several characters, group them."),
])
