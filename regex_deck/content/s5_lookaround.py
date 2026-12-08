from cards import C, F, M, P, S, Section, V, W

SECTION = Section(5, "Lookaround", [
    C(r"What does `(?=...)` do?",
      r"It's a **lookahead**: it checks that the text ahead matches, without consuming it. "
      r"`\d+(?= dollars)` matches ``100`` in ``100 dollars`` and leaves `` dollars`` unmatched.",
      r"Like `^` and `\b`, a lookaround is zero-width: it tests a position."),

    C(r"What do `(?=x)`, `(?!x)`, `(?<=x)` and `(?<!x)` each check?",
      r"`(?=x)`: x comes **next**. `(?!x)`: x does **not** come next. `(?<=x)`: x came **just "
      r"before**. `(?<!x)`: x did **not** come just before.",
      r"`=` means 'is there', `!` means 'is not'; the `<` points back, towards text already passed."),

    M("Lookahead checks without consuming", [r"\d+(?=px)", r"\d+px"], ["10px 20em 30px", "5px5"],
      expect=["10", "30"],
      why=r"`(?=px)` insists on ``px`` after the digits but doesn't include it in the match. "
          r"Without the lookahead, ``px`` is part of the match."),

    M("Lookbehind checks what came before", [r"(?<=\$)\d+", r"\$\d+"], ["$5 and 7 and $30", "US$2 or 3$"],
      expect=["5", "30"],
      why=r"`(?<=\$)` requires a ``$`` just before the digits without including it, so only the "
          r"digits are matched."),

    P("Negative lookahead", r"\bfoo(?!bar)",
      yes=["food", "foo", "foo bar", "foobaz"],
      no=["foobar", "foobarfoobar", "afoo"],
      why=r"`(?!bar)` fails only when ``bar`` comes right after ``foo``. ``food`` passes: it's "
          r"followed by ``d``. (And `\b` stops the second ``foo`` in ``foobarfoobar``.)"),

    C(r"Why does `\d+(?!%)` match ``5`` in ``50%``?",
      r"When the lookahead fails after ``50``, the engine **backtracks**: `\d+` gives up the ``0``, "
      r"and now the next character is ``0``, not ``%``, so the lookahead passes. Forbid digits "
      r"too: `\d+(?![\d%])`.",
      r"Lookarounds don't stop backtracking. Ask what the quantifier before them could give back."),

    F("Lookahead with backtracking in mind",
      variants=[
          V("Find the numbers that are **not** percentages", text="50% of 200 is 100",
            find=["200", "100"], answer=[r"\d+(?![\d%])", r"\b\d+\b(?!%)"], wrong=[r"\d+(?!%)"]),
          V("Find the numbers **not** followed by ``px``", text="12px 7em 340px 9",
            find=["7", "9"], answer=[r"\d+(?!\d|px)", r"\b\d+(?!\d|px)"], wrong=[r"\d+(?!px)"]),
          V("Find the numbers **not** preceded by ``-``", text="3 -4 15 -16",
            find=["3", "15"], answer=[r"(?<![-\d])\d+", r"(?<!-)\b\d+"], wrong=[r"(?<!-)\d+"]),
      ],
      why=r"A failing lookaround makes the quantifier before it back off a character and try "
          r"again. Exclude digits in the lookaround (or use `\b`) so a shorter number can't sneak "
          r"through."),

    F("Lookbehind",
      variants=[
          V("Find the amounts after ``$`` (just the digits)", text="$5, 7, $30, US$2",
            find=["5", "30", "2"], answer=r"(?<=\$)\d+", wrong=[r"\$\d+"]),
          V("Find the handles after ``@`` (without the @)", text="hi @ann and @bob_2!",
            find=["ann", "bob_2"], answer=r"(?<=@)\w+", wrong=[r"@\w+"]),
          V("Find the values after ``id=`` (just the value)", text="id=7 uid=8 id=42",
            find=["7", "42"], answer=r"(?<=\bid=)\d+", wrong=[r"(?<=id=)\d+"]),
      ],
      why=r"Lookbehind checks the text just before the match without including it, so you get "
          r"only the part you want."),

    C(r"Why can lookaheads express **and**, which a regex normally can't?",
      r"Each lookahead at the start checks a condition from the **same position** without moving. "
      r"Stack them: `^(?=.*\d)(?=.*[A-Z]).{8,}$` means it has a digit **and** a capital **and** is "
      r"8 or more characters long.",
      r"`.*` inside each lookahead lets the condition be met anywhere in the string."),

    W("Combine conditions with lookaheads",
      variants=[
          V("At least 8 characters, including a digit", yes=["pass1word", "12345678", "password9"],
            no=["password", "pass1"], answer=r"(?=.*\d).{8,}",
            wrong=[r".{8,}\d", r"(?=\d).{8,}"]),
          V("Contains both a letter and a digit, any length", yes=["1a", "a1", "abc123"],
            no=["abc", "123", ""], answer=r"(?=.*[a-zA-Z])(?=.*\d).*",
            wrong=[r"[a-zA-Z]+\d+"]),
          V("Doesn't contain ``password`` anywhere (case-sensitive)",
            yes=["hunter2", "Password1", "pass word"], no=["mypassword", "password"],
            answer=[r"(?!.*password).*", r"((?!password).)*"], wrong=[r"(?!password).*", r"[^password]*"]),
          V("4 to 8 characters, with no spaces and at least one capital letter",
            yes=["abC1", "Hello", "ABCDEFGH"], no=["abcd", "Ab cd", "Abcdefghi"],
            answer=r"(?=.*[A-Z])\S{4,8}", wrong=[r"[A-Z]\S{3,7}"]),
      ],
      why=r"Put each requirement in its own `(?=.*...)` at the start; then the main pattern "
          r"describes the overall shape. A negative lookahead `(?!.*x)` forbids x anywhere."),

    C(r"Which engines limit what can go inside a lookbehind?",
      r"Python's «re» needs a **fixed width**: `(?<=\$\d+)` is an error ('look-behind requires "
      r"fixed-width pattern'), and so is `(?<=a|bc)`. JavaScript and .NET allow any pattern.",
      r"Go's «regexp», RE2 and Rust's «regex» (ripgrep's default) have no lookaround at all."),

    S("Insert at a position", r"(?<=\d)(?=(\d{3})+(?!\d))", ",", ["1234567", "price 1000"],
      expect="1,234,567",
      why=r"The pattern matches only **positions**: after a digit, where the digits to the right "
          r"come in groups of three. Replacing an empty match inserts text."),

    S("Split camelCase", r"(?<=[a-z])(?=[A-Z])", " ", ["camelCaseName", "iPhoneApp"],
      expect="camel Case Name",
      why=r"Both lookarounds are zero-width, so the match is the empty position between a lowercase "
          r"and an uppercase letter."),
])
