from cards import C, M, P, Section, V, W

SECTION = Section(2, "Character classes and word boundaries", [
    C(r"How many characters does `[aeiou]` match?",
      r"Exactly **one**: any one of the characters listed. To match a run of them, add a "
      r"quantifier: `[aeiou]+`.",
      r"A class is a set of choices for a single position: `gr[ae]y` matches ``gray`` and ``grey`` "
      r"but not ``graey``."),

    M("A class matches one character", r"gr[ae]y", ["gray grey graey gry", "grey gray greay"],
      expect=["gray", "grey"],
      why=r"`[ae]` fills exactly one position with ``a`` or ``e``. ``graey`` needs two characters "
          r"there, ``gry`` none."),

    C(r"What's the difference between `^[a-z]` and `[^a-z]`?",
      r"`^[a-z]`: a lowercase letter **at the start**. `[^a-z]`: **one character that isn't** a "
      r"lowercase letter, anywhere.",
      r"`^` negates a class only when it's the first thing inside the brackets. Outside brackets "
      r"it's the start anchor."),

    P("A negated class still needs a character", r"q[^u]",
      yes=["Iraqi", "qatar", "q!", "faq page"],
      no=["Iraq", "quiet", "q", "queue"],
      why=r"`[^u]` means **one character that isn't u**: it can't match nothing. In ``Iraq`` "
          r"there's no character after the ``q`` at all."),

    M("Ranges in a class", r"[a-f0-9]+", ["cafe 42 bad xyz", "0xbeef deadline"],
      expect=["cafe", "42", "bad"],
      why=r"`a-f` and `0-9` are ranges; the class matches one character from either, and `+` "
          r"repeats it. ``xyz`` has nothing in range."),

    C(r"Inside `[...]`, which characters are still special?",
      r"Only four: `]` ends the class, `\` escapes, `^` negates (if first), and `-` makes a range "
      r"(if between two characters). Everything else is literal: `[.*+?$|]` matches one of those "
      r"symbols.",
      r"So `gr[a|e]y` is a mistake: inside brackets ``|`` is just a character, and the pattern also "
      r"matches ``gr|y``."),

    P("Metacharacters are literal inside a class", r"[.?*]+", full=True,
      yes=["...", "?*", ".?.", "*"],
      no=["a.b", "!", ".a", "+"],
      why=r"Inside brackets `.` `?` and `*` lose their powers: `[.?*]` is one of those three "
          r"symbols, nothing else."),

    C(r"Why does `[+-*]` raise an error?",
      r"`+-*` reads as a **range** from ``+`` to ``*``, and ``*`` comes before ``+`` in ASCII, so "
      r"the range is backwards. Put the `-` first or last (`[-+*]`, `[+*-]`) or escape it (`[+\-*]`).",
      r"Python says 'bad character range', JavaScript 'range out of order'."),

    P("[A-z] is not just letters", r"[A-z]+", full=True,
      yes=["a_b", "Hello", "x^y", "a[b]"],
      no=["a-b", "a b", "a1"],
      why=r"Between ``Z`` and ``a`` in ASCII sit ``[ \ ] ^ _ `` and the backtick, so `[A-z]` lets "
          r"them in. Write `[A-Za-z]`."),

    W("Character classes",
      variants=[
          V("Match ``gray`` or ``grey``", yes=["grey", "gray"], no=["gr|y", "graey", "gry"],
            answer=[r"gr[ae]y", r"gr(a|e)y"], wrong=[r"gr[a|e]y"]),
          V("Match a single vowel, upper or lower case", yes=["E", "a", "u"], no=["b", "ae", "Y"],
            answer=[r"[aeiouAEIOU]"], wrong=[r"[aeiou]"]),
          V("Match a hex number like ``0x1F``: ``0x``, then one or more hex digits",
            yes=["0x1F", "0xff", "0x0"], no=["0x", "0xG1", "1F", "0X1F"],
            answer=r"0x[0-9a-fA-F]+", wrong=[r"0x[0-9a-f]+", r"0x[0-9a-fA-F]*"]),
          V("Match a lowercase word: one or more of a–z", yes=["hello", "a"], no=["", "Hello", "abc1"],
            answer=r"[a-z]+", wrong=[r"[a-z]*"]),
          V("Match one character that is **not** a digit or a space", yes=["x", "-", "é"],
            no=[" ", "7", "ab"], answer=r"[^0-9 ]", wrong=[r"[^0-9]"]),
      ],
      why=r"A class is one position with a set of allowed characters; `[^...]` is one position "
          r"with a set of forbidden ones."),

    C(r"What do `\d`, `\w` and `\s` match?",
      r"One character each: `\d` a **digit**; `\w` a **word character** (letter, digit or "
      r"underscore); `\s` **whitespace** (space, tab, newline…). The capitals negate them: `\D` "
      r"`\W` `\S`.",
      r"They work inside classes too: `[\w.-]` is a word character, dot or hyphen."),

    M(r"\w is letters, digits and underscore", r"\w+", ["it's re-done, ok_2", "x=y+z_1 (a.b)"],
      expect=["it", "s", "re", "done", "ok_2"],
      why=r"`\w` is ``[A-Za-z0-9_]``: apostrophes, hyphens and dots break a run, underscores don't."),

    M(r"\s covers tabs and newlines", r"\S+", ["a\tb c\n d", "  x \t\ty\n"],
      expect=["a", "b", "c", "d"],
      why=r"`\S` is anything but whitespace, and whitespace includes tabs and newlines, so each of "
          r"them ends a run."),

    W("Shorthand classes",
      variants=[
          V("Match a time like ``9:05`` or ``12:30`` (digits, colon, digits)",
            yes=["12:30", "9:05", "0:00"], no=["12:", "12-30", ":30", "ab:cd"],
            answer=r"\d+:\d+", wrong=[r"\d*:\d*"]),
          V("Match a username: letters, digits and underscores only, at least one",
            yes=["A", "user_42", "x"], no=["", "user-42", "has space"],
            answer=[r"\w+", r"[A-Za-z0-9_]+"], wrong=[r"\w*", r"[a-z0-9_]+"]),
          V("Match a string with no whitespace in it", yes=["a-b_c!", "abc", "x"],
            no=["a b", "tab\there", "end\n"], answer=r"\S+", wrong=[r"\w+"]),
          V("Match two words separated by whitespace, like ``hello world``",
            yes=["a\tb", "hello world", "x  y"], no=["helloworld", "hello world!", " a b"],
            answer=r"\w+\s+\w+", wrong=[r"\w+ \w+"]),
      ],
      why=r"`\d` digit, `\w` letter/digit/underscore, `\s` any whitespace including tabs and "
          r"newlines. Capitals mean 'anything but'."),

    C(r"What exactly is `\b`?",
      r"A **position** (zero-width), between a word character (`\w`) and a non-word character, or "
      r"at the start or end of the string next to a word character. `\bcat\b` finds ``cat`` as a "
      r"whole word.",
      r"`\b` is defined by `\w`, so it treats ``don't`` as two words and ``snake_case`` as one."),

    M(r"Where \b matches", r"\b", ["it's 3pm", "a-b c"],
      expect=["", "", "", "", "", ""],
      why=r"Every match is empty: `\b` matches positions, one at each edge of every run of word "
          r"characters. ``it's 3pm`` has three runs (``it``, ``s``, ``3pm``), so six boundaries."),

    P(r"\b marks whole words", r"\bcat\b",
      yes=["cat-like", "the cat sat", "cat", "(cat)"],
      no=["concat", "cats", "category", "bobcat"],
      why=r"``cat-like`` counts: ``-`` isn't a word character, so there's a boundary after "
          r"``cat``. In ``cats`` the ``s`` is, so there isn't."),

    C(r"`\b` vs `\B`: where does each match?",
      r"`\b` where a word character meets a non-word character (or the string's edge). `\B` "
      r"everywhere else: between two word characters, or two non-word characters.",
      r"`\Bcat\B` finds ``cat`` only in the middle of a word, as in ``locate``."),

    W("Whole words", mode="search",
      variants=[
          V("Find lines containing the word ``is`` (not ``this`` or ``island``)",
            yes=["is it?", "it is here", "so it is"], no=["island", "this", "his isle"],
            answer=r"\bis\b", wrong=["is", r"\bis", " is "]),
          V("Find lines containing the number ``42`` on its own (not ``142`` or ``420``)",
            yes=["answer: 42!", "42", "(42)"], no=["420", "1421", "x42"],
            answer=r"\b42\b", wrong=["42", r"\b42"]),
          V("Find lines containing a word that **starts** with ``pre``",
            yes=["a preview", "prefix", "it's pre-war"], no=["spread", "interpret", "cypress"],
            answer=r"\bpre", wrong=["pre"]),
      ],
      why=r"`\b` on each side makes the text a whole word: there must be a non-word character "
          r"(or the edge of the line) next to it."),
])
