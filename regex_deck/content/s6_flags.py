from cards import C, F, M, P, Section, V

SECTION = Section(6, "Lines and flags", [
    C(r"What does the `m` (multiline) flag change?",
      r"Only `^` and `$`: they also match at the start and end of **every line**, not just of the "
      r"whole string. Everything else stays the same; in particular `.` still stops at newlines.",
      r"Python: «re.M»; JavaScript: «/.../m»; inline: `(?m)`."),

    C(r"`m` vs `s`: which flag does what?",
      r"`m` (multiline) changes `^` and `$`: they match at line breaks. `s` (dot-all) changes `.`: "
      r"it matches newlines too. They're independent, and the names don't help: 'single-line' "
      r"mode is the `s` flag, and it has nothing to do with `^` and `$`.",
      r"Python: «re.M», «re.S» (also called «re.DOTALL»). JavaScript: `m`, `s`."),

    M("^ with and without m", r"^\w+", ["one two\nthree four", "a\nb c\nd"], flags=["", "m"],
      expect=["one"],
      why=r"Without `m`, `^` is only the start of the whole text. With `m`, it's also the start of "
          r"each line, so every line's first word matches."),

    M("$ with and without m", r"\w+$", ["red fox\nblue whale", "a b\nc"], flags=["", "m"],
      expect=["whale"],
      why=r"Without `m`, `$` is only the end of the text; with `m`, also the end of each line."),

    M("Dot with and without s", r"<p>.*</p>", ["<p>a\nb</p>", "<p>x</p>\n<p>y</p>"], flags=["", "s"],
      expect=[],
      why=r"Without `s`, `.` can't cross the newline, so a pattern that has to span lines fails. "
          r"With `s` it can, and the greedy `.*` then runs to the last ``</p>``."),

    F("Multiline anchors",
      variants=[
          V("Find each whole line that starts with ``id:``", text="id: 1\nuuid: 9\nid: 22",
            find=["id: 1", "id: 22"], answer=r"^id:.*", wrong=[r"id:.*"]),
          V("Find the last word of each line", text="red fox\nblue whale\nfish",
            find=["fox", "whale", "fish"], answer=r"\w+$", wrong=[r"\w+\b"]),
          V("Find each line that is just a number", text="12\nabc 3\n456\n7x",
            find=["12", "456"], answer=r"^\d+$", wrong=[r"\d+", r"^\d+"]),
          V("Find each whole line that starts with ``#``", text="# Title\ntext # not\n#tag",
            find=["# Title", "#tag"], answer=r"^#.*", wrong=[r"#.*"]),
      ],
      flags="m",
      why=r"With `m`, `^` and `$` mark the ends of every line, so a multi-line text works like a "
          r"list of separate lines."),

    P("The i flag applies everywhere", r"^[a-z]+$", flags="i",
      yes=["Hello", "ABC", "x"],
      no=["a1", "a b", "Ünïcode"],
      why=r"With `i`, `[a-z]` matches capitals too: case-insensitivity applies to classes, not just "
          r"plain letters. Accented letters still aren't in the range ``a-z``."),

    C(r"How do you turn on a flag inside the pattern itself?",
      r"Start the pattern with an inline flag group: `(?i)` for ignore case, `(?m)`, `(?s)`, or "
      r"several at once: `(?im)`. Python, PCRE, Java, .NET and Go support them.",
      r"JavaScript doesn't: there flags go after the closing slash, «/hello/i». Python 3.11+ insists "
      r"the global flags come at the very start of the pattern."),

    C(r"What does the `x` (verbose) flag let you do?",
      r"Write **whitespace** and **comments** (from `#` to the end of the line) inside the "
      r"pattern: they're ignored, so a long "
      r"pattern can be laid out over several lines with notes. Match a real space as `\ ` or `[ ]`.",
      r"Python: «re.X» («re.VERBOSE»); also PCRE, Perl, .NET and Java. JavaScript has no such flag."),
])
