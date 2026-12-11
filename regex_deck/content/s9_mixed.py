from cards import F, P, S, Section, V, W

SECTION = Section(9, "Mixed practice", [
    W("Validate a 24-hour time",
      variants=[
          V("Match a time ``HH:MM`` in 24-hour format, ``00:00`` to ``23:59``",
            yes=["09:30", "23:59", "00:00", "19:05"], no=["24:00", "12:60", "9:30", "12:5"],
            answer=[r"([01]\d|2[0-3]):[0-5]\d", r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"],
            wrong=[r"\d{2}:\d{2}", r"[0-2]\d:[0-5]\d", r"[01]\d|2[0-3]:[0-5]\d"]),
          V("Match a 12-hour time like ``9:30`` or ``12:05`` (hours 1–12, no leading zero)",
            yes=["9:30", "12:05", "1:00", "10:59"], no=["13:00", "0:30", "09:30", "12:60"],
            answer=[r"(1[0-2]|[1-9]):[0-5]\d", r"(?:1[0-2]|[1-9]):[0-5][0-9]"],
            wrong=[r"[1-9]|1[0-2]:[0-5]\d", r"\d{1,2}:[0-5]\d"]),
      ],
      why=r"Ranges of numbers become alternatives by digit: hours 00–19 are `[01]\d`, 20–23 "
          r"`2[0-3]`. Group the alternatives, or `|` splits the whole pattern."),

    F("Find hashtags",
      variants=[
          V("Find every hashtag (but not a ``#`` inside a word)", text="Loving #regex and #Python3! #1 not#tag",
            find=["#regex", "#Python3", "#1"], answer=[r"(?<!\w)#\w+", r"\B#\w+"], wrong=[r"#\w+"]),
          V("Find every @mention (but not the @ in an email address)", text="ask @ann or bob@x.io, cc @c_d",
            find=["@ann", "@c_d"], answer=[r"(?<!\w)@\w+", r"\B@\w+"], wrong=[r"@\w+"]),
      ],
      why=r"`(?<!\w)` says 'not straight after a word character'. `\B` works too: before a ``#``, "
          r"a boundary would mean a word character sits just before it."),

    W("Identifiers",
      variants=[
          V("Match a Python identifier: a letter or underscore, then letters, digits or underscores",
            yes=["_private", "x", "snake_case2"], no=["2fast", "has-dash", ""],
            answer=[r"[A-Za-z_]\w*", r"[A-Za-z_][A-Za-z0-9_]*"], wrong=[r"\w+"]),
          V("Match a CSS class name: letters, digits, ``-`` or ``_``, not starting with a digit",
            yes=["btn-primary", "_x", "a1"], no=["1col", "-", "has space"],
            answer=r"-?[A-Za-z_][\w-]*", wrong=[r"[\w-]+"]),
          V("Match an all-caps constant like ``MAX_SIZE``: capitals and underscores, at least 2 characters",
            yes=["MAX_SIZE", "PI", "A_B_C"], no=["Max_Size", "X", "MAX-SIZE"],
            answer=r"[A-Z_]{2,}", wrong=[r"[A-Za-z_]{2,}"]),
      ],
      why=r"Describe the first character separately when it has its own rule, then use `*` for "
          r"the rest."),

    F("Extract numbers",
      variants=[
          V("Find every number, including negatives and decimals", text="x=-3.5, y=12, w=7.",
            find=["-3.5", "12", "7"], answer=[r"-?\d+(\.\d+)?", r"-?\d+(?:\.\d+)?"],
            wrong=[r"-?\d+\.?\d*", r"\d+"]),
          V("Find every price like ``$5`` or ``$5.99`` (with the $)", text="$5, $5.99, $.50, 5$",
            find=["$5", "$5.99"], answer=[r"\$\d+(\.\d{2})?", r"\$\d+(?:\.\d\d)?"],
            wrong=[r"\$\d*\.?\d+", r"\$[\d.]+"]),
          V("Find every year from 1900 to 2099", text="1899 1900 1999 2000 2099 2100 19999",
            find=["1900", "1999", "2000", "2099"], answer=[r"\b(19|20)\d\d\b", r"\b(?:19|20)\d{2}\b"],
            wrong=[r"(19|20)\d\d", r"\b19|20\d\d\b"]),
      ],
      why=r"Make optional parts optional as a unit, `(\.\d+)?`, so a lone dot can't sneak in, and "
          r"use `\b` so you don't take a piece of a longer number."),

    W("Match a whole structure",
      variants=[
          V("Match an IPv4-style address: four groups of 1–3 digits separated by dots",
            yes=["192.168.0.1", "8.8.8.8", "10.0.0.255"], no=["192.168.0", "1.2.3.4.5", "1234.1.1.1", "1.2.3.a"],
            answer=[r"\d{1,3}(\.\d{1,3}){3}", r"(\d{1,3}\.){3}\d{1,3}"], wrong=[r"[\d.]+"],
            note=r"This shape check also accepts ``999.1.1.1``. Checking 0–255 in a regex is possible "
                 r"but long; usually you'd split on dots and compare numbers."),
          V("Match exactly three comma-separated fields, none empty, like ``a,b,c``",
            yes=["a,b,c", "1,22,333", "x y,z,w"], no=["a,b,c,d", "a,b", "a,,c"],
            answer=[r"[^,]+,[^,]+,[^,]+", r"[^,]+(,[^,]+){2}"], wrong=[r".+,.+,.+"]),
          V("Match a three-part numeric version like ``1.2.3``: three runs of digits joined by dots", yes=["1.0.0", "10.20.30", "0.1.12"],
            no=["1-2-3", "1.0", "1.0.0.0", "v1.0.0"],
            answer=[r"\d+\.\d+\.\d+", r"\d+(\.\d+){2}"], wrong=[r"\d+.\d+.\d+"]),
          V("Match a string in double quotes that may contain escaped quotes, like ``\"say \\\"hi\\\"\"``",
            yes=[r'"a\"b"', '""', '"plain"'], no=[r'"a\"', '"a"b"', '"unclosed'],
            answer=[r'"(?:[^"\\]|\\.)*"', r'"([^"\\]|\\.)*"'], wrong=[r'"[^"]*"', r'".*"']),
      ],
      why=r"Build the pattern part by part: what each piece may contain, and how many times. "
          r"Negated classes like `[^,]+` keep each piece from running into the next."),

    W("Fix the bug", mode="search",
      variants=[
          V("Find lines that are exactly ``cat`` or ``dog``. This pattern also finds ``hotdog``: fix it.",
            given=r"^cat|dog$", yes=["dog", "cat"], no=["hotdog", "catalog", "cat dog"],
            answer=[r"^(cat|dog)$", r"^(?:cat|dog)$"]),
          V("Find prices like ``$4.99``. This pattern also finds ``$4x99``: fix it.",
            given=r"\$\d+.\d\d", yes=["$4.99", "cost: $10.00"], no=["$4x99", "4.99", "$4.9"],
            answer=r"\$\d+\.\d\d"),
          V("Find lines containing the word ``cat``. This pattern also finds ``concat``: fix it.",
            given=r"cat", yes=["the cat", "cat"], no=["concat", "cats", "catalog"],
            answer=r"\bcat\b"),
          V("Find lines that start with a digit. This pattern also finds ``a1``: fix it.",
            given=r"\d", yes=["1a", "42"], no=["a1", "x", " 7"], answer=r"^\d"),
          V("Find lines with a 3-letter word in capitals, like ``USA``. This pattern also finds ``usa``: fix it.",
            given=r"\b[A-z]{3}\b", yes=["in the USA", "ABC"], no=["usa", "USAF", "U_S"],
            answer=r"\b[A-Z]{3}\b"),
      ],
      why=r"The bugs here are the classics: an ungrouped `|`, an unescaped `.`, a missing `\b` or "
          r"`^`, and `[A-z]`, which lets in ``[ \ ] ^ _`` and the backtick."),

    P("Anchors and classes together", r"^[A-Z][a-z]+$",
      yes=["Hello", "Ab", "Zebra"],
      no=["hello", "HELLO", "Hello!", "A"],
      why=r"One capital, then **one or more** lowercase letters, and nothing else before or after."),

    F("Repeated words, any case",
      task="Find each word written twice in a row, ignoring case",
      text="The the cat sat sat on this isle",
      find=["The the", "sat sat"],
      answer=r"\b(\w+) \1\b", wrong=[r"(\w+) \1"], flags="i",
      why=r"With `i`, the backreference ignores case too. Without `\b`, ``this isle`` would match: "
          r"``is is``."),

    W("Strings without something",
      variants=[
          V("Match a string that contains no digits (the empty string counts)",
            yes=["", "no digits here", "a-b"], no=["abc1", "9", "x 2 y"],
            answer=[r"\D*", r"[^0-9]*"], wrong=[r"[^0-9]+"]),
          V("Match a string that contains no ``x`` at all", yes=["", "abc", "XYZ"], no=["box", "x", "xx"],
            answer=r"[^x]*", wrong=[r"[^x]+"]),
          V("Match a line that doesn't start with ``#``", yes=["", "code", "a # b"], no=["# comment", "#"],
            answer=[r"(?!#).*", r"([^#].*)?"], wrong=[r"[^#].*"]),
      ],
      why=r"Describe what each character may be, then allow any number of them, including zero. "
          r"To forbid something only at the start, use a negative lookahead."),

    S("Mask all but the last 4 digits", r"\d(?=\d{4})", "*", ["4111111111111111", "card 12345678"],
      expect="************1111",
      why=r"Each digit that still has at least four digits after it is replaced. The lookahead "
          r"checks without consuming, so every digit gets its own turn."),

    S("Wrap words in tags", r"\b(\w+)\b", r"<\1>", ["hi there", "a-b c"],
      expect="<hi> <there>",
      why=r"Each word is captured and written back inside angle brackets. Only the words match; the "
          r"spaces and punctuation between them stay as they are."),

    F("Words of an exact length",
      variants=[
          V("Find every word of exactly 4 letters", text="This is a test of four word sizes",
            find=["This", "test", "four", "word"], answer=r"\b[A-Za-z]{4}\b", wrong=[r"[A-Za-z]{4}"]),
          V("Find every word of 2 or 3 letters", text="I am not a fan of long words",
            find=["am", "not", "fan", "of"], answer=r"\b[A-Za-z]{2,3}\b", wrong=[r"[A-Za-z]{2,3}"]),
      ],
      why=r"Without `\b`, a quantifier happily takes a slice of a longer word."),
])
