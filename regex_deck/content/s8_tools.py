from cards import C, P, Section

SECTION = Section(8, "Tools and flavors", [
    C(r"Python: why write patterns as raw strings, «r'\bcat\b'»?",
      r"In a normal string Python handles backslashes first: «'\b'» becomes a backspace character, "
      r"so the regex engine never sees `\b`. In «r'...'» the backslash reaches the engine "
      r"untouched.",
      r"`\d` happens to survive in a normal string (Python leaves unknown escapes alone, with a "
      r"warning), which hides the habit until `\b` silently fails."),

    C(r"Python: how do «re.search», «re.match» and «re.fullmatch» differ?",
      r"«search» finds a match **anywhere**. «match» only at the **start** of the string. "
      r"«fullmatch» only if the **whole** string matches.",
      r"«re.M» doesn't move where «re.match» starts: it still tries only the start of the "
      r"string, never the start of a later line. Anchors inside the pattern do follow «re.M»: "
      r"«re.match(r'a$', 'a\nb', re.M)» matches, and without «re.M» it doesn't."),

    C(r"Python: what does «re.findall(r'(\w+)@(\w+)', 'a@b c@d')» return?",
      r"``[('a', 'b'), ('c', 'd')]``. When the pattern has groups, «findall» returns the "
      r"**groups**, not the whole match (with one group, just that group's text).",
      r"For whole matches, use non-capturing groups `(?:...)` or loop over «re.finditer» and use "
      r"«m.group(0)»."),

    C(r"""Python: does `^\d+$` match ``"123\n"`` (with a newline at the end)?""",
      r"**Yes.** In Python (and Perl and PCRE), `$` also matches just before a newline at the very "
      r"end of the string. For the true end, use `\Z` in Python, or «re.fullmatch».",
      r"JavaScript's `$` (without `m`) matches only at the very end, so there the answer is no. "
      r"A trailing newline is exactly what you get when reading lines from a file."),

    C(r"Does `\d` match ``٣`` (the Arabic-Indic digit three)?",
      r"In **Python**, yes: in «str» patterns `\d` matches any Unicode digit and `\w` any Unicode "
      r"letter, unless you pass «re.ASCII». In **JavaScript**, no: `\d` is always ``[0-9]``.",
      r"Write `[0-9]` when you mean ASCII digits, for example before converting with «int()»."),

    C(r"JavaScript: why does «'a-b-c'.replace(/-/, '+')» give ``a+b-c``?",
      r"Without the «g» flag, «replace» changes **only the first** match. Use «/-/g» or "
      r"«replaceAll».",
      r"Python is the opposite: «re.sub» replaces every match unless you pass «count»."),

    C(r"JavaScript: why does a regex with the «g» flag alternate true/false when you call «.test()» "
      r"on the same string?",
      r"A global regex remembers «lastIndex», where its last match ended, and the next «test» "
      r"starts searching there. After a match at the end, the next search fails and resets "
      r"«lastIndex» to 0.",
      r"Don't reuse a «/g» regex for «test»; or set «re.lastIndex = 0» first."),

    C(r"grep: why doesn't «grep 'a+'» find ``aaa``?",
      r"Plain «grep» uses POSIX **basic** regular expressions (BRE), where `+`, `?`, `|`, `(` `)` "
      r"and `{` `}` are ordinary characters. «grep 'a+'» looks for ``a+`` literally. Use «grep -E» "
      r"(extended) for the usual meanings.",
      r"GNU grep also accepts «\+», «\?» and «\|» in basic mode. «sed» is basic too, unless you "
      r"pass «-E»."),

    C(r"grep and sed: why doesn't «grep -E '\d+'» find digits?",
      r"POSIX regular expressions have **no** `\d`; GNU grep and sed read it as the letter ``d``. "
      r"Write `[0-9]` or `[[:digit:]]`, or use «grep -P» for Perl-style syntax (GNU grep).",
      r"`\w`, `\s` and `\b` do work in GNU grep and sed, as extensions."),

    C(r"sed: how do you capture a group and use it in the replacement?",
      r"«sed -E 's/([a-z]+)@([a-z]+)/\2 at \1/'». Without «-E», the parentheses need backslashes: "
      r"«\(...\)». In the replacement, «&» is the whole match.",
      r"So a literal ampersand in the replacement is «\&». The delimiter can be any character, "
      r"which helps with paths: «s|/usr|/opt|»."),

    C(r"POSIX tools (grep -E, sed -E, awk): what does `a|ab` match in ``ab``?",
      r"``ab``. POSIX engines take the **longest** match starting at the leftmost position. "
      r"Perl-style engines (Python, JavaScript, PCRE) take the first alternative that works: ``a``.",
      r"So the order of alternatives matters in Python and JavaScript, but not in «grep -E»."),

    C(r"Which engines have no backreferences or lookaround, and what do you get in exchange?",
      r"RE2-style engines: Go's «regexp», RE2 itself and Rust's «regex» (and so «ripgrep» by "
      r"default). Dropping those features lets them **guarantee linear-time** matching: no "
      r"catastrophic backtracking, whatever the pattern.",
      r"«rg -P» switches ripgrep to PCRE2 when you need lookaround or backreferences."),

    P("Python's \\d is Unicode", r"^\d+$",
      yes=["٣٤", "42", "0"],
      no=["4a", "", "4 2"],
      why=r"Python's `\d` matches any character Unicode classes as a decimal digit, including "
          r"Arabic-Indic ``٣٤``. Answers on this card follow Python.",
      flavor=r"In JavaScript `\d` is only ``[0-9]``, so ``٣٤`` doesn't match there."),
])
