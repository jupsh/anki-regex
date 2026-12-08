from cards import C, F, M, P, Section, V, W


def digits(n):
    return "".join(str((i * 7 + 3) % 10) for i in range(n))


SECTION = Section(3, "Repetition", [
    C(r"`a{2,4}` runs into ``aaaaa``. How many a's does the first match take, and why?",
      r"**Four.** Quantifiers are **greedy**: they take as many repetitions as they're allowed, and "
      r"give some back only if the rest of the pattern needs them to.",
      r"`{3}` is exactly 3, `{2,4}` 2 to 4, `{2,}` 2 or more. The leftover ``a`` can't make a "
      r"second match on its own, because it needs at least two."),

    W("Counted repetition",
      variants=[V(f"Match exactly {n} digits", yes=[digits(n), "9" * n, "0" * n],
                  no=[digits(n + 1), digits(n - 1), "x" * n], answer=rf"\d{{{n}}}", wrong=[r"\d+"])
                for n in (2, 3, 4, 5)] + [
          V("Match a hex colour like ``#1a2B3c``: ``#``, then exactly 6 hex digits",
            yes=["#1a2B3c", "#FFFFFF", "#000000"], no=["#1234567", "#12345", "#GGGGGG", "1a2b3c"],
            answer=r"#[0-9a-fA-F]{6}", wrong=[r"#[0-9a-fA-F]+"]),
          V("Match a ZIP code: 5 digits, optionally followed by ``-`` and 4 digits",
            yes=["12345-6789", "12345"], no=["123456789", "12345-678", "1234", "12345-"],
            answer=[r"\d{5}(-\d{4})?", r"\d{5}(?:-\d{4})?"], wrong=[r"\d{5}-?(\d{4})?"]),
          V("Match 2 to 4 lowercase letters", yes=["ab", "abcd", "xyz"], no=["abcde", "a", "ab1"],
            answer=r"[a-z]{2,4}", wrong=[r"[a-z]{2-4}", r"[a-z]{2,}"]),
          V("Match 3 or more ``!``", yes=["!!!!!!", "!!!"], no=["!!", "!", "!!!?"],
            answer=r"!{3,}", wrong=[r"!{3}", r"!+"]),
      ],
      why=r"`{n}` exactly n, `{n,m}` from n to m, `{n,}` n or more. They count the one item before "
          r"them, so group several characters first: `(-\d{4})?`."),

    M("Greedy vs lazy", [r"<.+>", r"<.+?>"], ["<b>bold</b> text", "<i>a</i> and <i>b</i>"],
      expect=["<b>bold</b>"],
      why=r"`.+` is greedy: it runs to the end, then backs up only as far as the **last** ``>``. "
          r"`.+?` is lazy: it stops at the **first** ``>`` that lets the match succeed."),

    C(r"""Why does `".*"` on ``say "hi" and "bye"`` match ``"hi" and "bye"``?""",
      r"""`.*` is **greedy**: it runs to the end of the line, then backtracks only as far as the """
      r"""**last** quote. Fix it with a lazy `".*?"`, or better, a negated class: `"[^"]*"`.""",
      r"""The negated class says exactly what may appear inside (anything but a quote), so it can't """
      r"""overrun a quote and never needs to backtrack."""),

    F("Stop at the first delimiter",
      variants=[
          V("Find each quoted string, quotes included", text='say "hi" and "bye"',
            find=['"hi"', '"bye"'], answer=[r'"[^"]*"', r'".*?"'], wrong=[r'".*"']),
          V("Find each quoted value, quotes included", text='x="1", y="", z="3"',
            find=['"1"', '""', '"3"'], answer=[r'"[^"]*"', r'".*?"'], wrong=[r'".*"', r'"[^"]+"']),
          V("Find each HTML tag", text="<p>Hi <b>there</b></p>",
            find=["<p>", "<b>", "</b>", "</p>"], answer=[r"<[^>]+>", r"<.+?>"], wrong=[r"<.+>"]),
          V("Find each ``[bracketed]`` note", text="a [1] b [note 2] c []",
            find=["[1]", "[note 2]", "[]"], answer=[r"\[[^\]]*\]", r"\[.*?\]"],
            wrong=[r"\[.*\]", r"\[[^\]]+\]"]),
      ],
      why=r"""`.*` swallows everything up to the **last** delimiter. Say what's allowed inside """
          r"""instead: anything but the closing delimiter, `[^"]*`. A lazy `.*?` also works."""),

    C(r"Does a lazy quantifier find the **shortest** possible match?",
      r"No. The engine still starts at the **leftmost** position that can match; lazy only makes it "
      r"stop as early as possible from there. `a.*?b` on ``aaab`` matches all of ``aaab``.",
      r"Leftmost beats shortest: the match starting at the first ``a`` succeeds, so later, shorter "
      r"matches are never tried."),

    M("Leftmost wins over shortest", r"a.*?b", ["aaab", "xaayb ab"],
      expect=["aaab"],
      why=r"The engine tries start positions left to right and takes the first that works. From the "
          r"first ``a``, `.*?` has to stretch to reach a ``b``."),

    C(r"Why does `\d*` find a match in ``abc``, which has no digits?",
      r"`*` allows **zero** repetitions, so the pattern matches the empty string at position 0. A "
      r"pattern that can match nothing always matches. Use `+` when you need at least one.",
      r"In a search for something that must be there, `\d*` is almost always a bug."),

    M("* can match nothing", r"\d*", ["a1b22", "xy"],
      expect=["", "1", "", "22", ""],
      why=r"At every position where no digit starts, `\d*` matches the empty string (the red bars). "
          r"Where digits start, it takes all of them."),

    P("{n,m} counts the item before it", r"^ab{2,3}c$",
      yes=["abbc", "abbbc"],
      no=["ababc", "abc", "abbbbc", "abbc!"],
      why=r"`{2,3}` repeats just the `b`, two or three times. To repeat ``ab``, it would need a "
          r"group: `(ab){2,3}`."),

    C(r"Why can `(a+)+$` take forever on ``aaaaaaaaaaaaaaaaaaaaaaaaaaaaaab``?",
      r"The nested quantifiers give the engine exponentially many ways to split the a's between "
      r"the inner and outer `+`. When `$` fails at the ``b``, a backtracking engine tries every "
      r"split before giving up. `a+$` matches the same strings and fails fast.",
      r"This is **catastrophic backtracking** (a ReDoS risk). Warning signs: a quantified group that "
      r"contains a quantifier, or alternatives that can match the same text, like `(a|a)*`."),

    W("Repetition, all together",
      variants=[
          V("Match a decimal number like ``3.14``: digits, a dot, digits (no sign)",
            yes=["3.14", "0.5", "10.25"], no=["3,14", "3.", ".5", "3.1.4"],
            answer=r"\d+\.\d+", wrong=[r"\d+.\d+"]),
          V("Match a number with an optional decimal part: ``7``, ``7.5`` (but not ``7.``)",
            yes=["7", "7.5", "123.456"], no=["7.", ".5", "7.5.5"],
            answer=[r"\d+(\.\d+)?", r"\d+(?:\.\d+)?"], wrong=[r"\d+\.?\d*"]),
          V("Match a word of letters followed by 1 to 3 digits: ``abc1``, ``x999``",
            yes=["abc1", "x999", "Hello12"], no=["abc1234", "abc", "123"],
            answer=r"[A-Za-z]+\d{1,3}", wrong=[r"[A-Za-z]+\d+"]),
      ],
      why=r"Pick the quantifier that says what you mean: `+` at least one, `?` optional, `{n,m}` a "
          r"range. Optional parts with several characters need a group."),
])
