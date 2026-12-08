from cards import C, S, Section

SECTION = Section(7, "Search and replace", [
    C(r"In a replacement, how do you insert what group 1 matched? And the whole match?",
      r"Group 1: `\1` in Python and sed (Python also `\g<1>`), «$1» in JavaScript, .NET and Java. "
      r"Whole match: `\g<0>` in Python, «$&» in JavaScript, «&» in sed.",
      r"So a literal ``&`` in a sed replacement must be written «\&», and a literal ``$`` in a "
      r"JavaScript one «$$»."),

    S("Swap two words", r"(\w+) (\w+)", r"\2 \1", ["hello world", "Ada Lovelace"],
      expect="world hello",
      why=r"Group 1 is the first word, group 2 the second; the replacement writes them back in the "
          r"other order."),

    S("Reformat a date", r"(\d{4})-(\d{2})-(\d{2})", r"\3/\2/\1", ["2024-01-15", "due 1999-12-31!"],
      expect="15/01/2024",
      why=r"Capture each part, then rearrange: text outside the match (``due``, ``!``) is kept as "
          r"it is."),

    S("Use the whole match", r"\d+", r"[\g<0>]", ["a1b22", "x 7 y 10"],
      expect="a[1]b[22]",
      why=r"`\g<0>` is the whole match, so this wraps each number in brackets without any groups."),

    S("Named groups in a replacement", r"(?P<last>\w+), (?P<first>\w+)", r"\g<first> \g<last>",
      ["Lovelace, Ada", "Turing, Alan"],
      expect="Ada Lovelace",
      why=r"Names read better than numbers when a pattern has several groups. JavaScript writes "
          r"them `(?<last>...)` and «$<last>»."),

    S("Collapse whitespace", r"\s+", " ", ["a  b\t\tc", "x \n y"],
      expect="a b c",
      why=r"`\s+` matches each **run** of whitespace, tabs and newlines included, and each run "
          r"becomes one space."),

    S("Empty matches get replaced too", r"x*", "-", ["abc", "axc"],
      expect="-a-b-c-",
      why=r"`x*` matches the empty string at every position where there's no ``x``, so the "
          r"replacement goes in between every character. Use `x+` to replace only real x's."),

    S("Replace only the first match", r"\d+", "#", ["a1 b2 c3", "10 and 20"], count=1,
      expect="a# b2 c3",
      why=r"With «count=1», Python's «re.sub» stops after the first match. JavaScript's «replace» "
          r"does this by default, unless the regex has the `g` flag."),

    S("Remove a repeated word", r"\b(\w+) \1\b", r"\1", ["it is is fine", "the the end"],
      expect="it is fine",
      why=r"The match covers both copies (``is is``); replacing it with `\1` keeps one."),

    C(r"In Python, why is `\10` in a replacement risky, and what's the fix?",
      r"`\10` means **group 10**, not group 1 followed by ``0``; if there's no group 10, Python "
      r"raises 'invalid group reference'. Write `\g<1>0`.",
      r"JavaScript's «$10» falls back to «$1» then ``0`` when there's no group 10, which hides the "
      r"bug until a tenth group is added."),

    C(r"When should the replacement be a function instead of a string?",
      r"When it needs computation. Python: «re.sub(r'\d+', lambda m: str(int(m[0]) * 2), 'a1 b20')» "
      r"gives ``a2 b40``. JavaScript: «s.replace(/\d+/g, m => m * 2)».",
      r"The function gets the match object (Python) or the match and groups (JavaScript) and "
      r"returns the replacement text."),
])
