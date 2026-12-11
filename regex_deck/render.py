"""HTML for patterns, subject strings and card text.

Patterns are syntax-highlighted with one CSS class per kind of token, so the same colour always
means the same thing: classes teal, quantifiers orange, groups purple, lookaround pink, anchors
red, alternation blue, backreferences green, escaped literals grey.
"""

import html
import re

FLAG_NAMES = {"i": "ignore case", "m": "multiline", "s": "dot matches newline", "x": "verbose"}


def _span(cls, text):
    return f'<span class="t-{cls}">{html.escape(text)}</span>'


def _escape_token(p, i):
    """The escape starting at p[i] == '\\': (token, css class)."""
    n = p[i + 1:i + 2]
    # an unclosed \g< or \p{ falls through to the two-character case, so the highlighter advances
    if n in ("g", "k") and p[i + 2:i + 3] == "<" and (end := p.find(">", i)) >= 0:
        return p[i:end + 1], "ref"
    if n in ("p", "P") and p[i + 2:i + 3] == "{" and (end := p.find("}", i)) >= 0:
        return p[i:end + 1], "cls"
    if n == "x":
        return p[i:i + 4], "esc"
    if n == "u":
        return p[i:i + 6], "esc"
    tok = p[i:i + 2]
    if n and n in "dDwWsS":
        return tok, "cls"
    if n and n in "bBAZz":
        return tok, "anc"
    if n.isdigit():
        return tok, "ref"
    return tok, "esc"


GROUP_OPEN = re.compile(r"\((\?(?:[:>|]|[=!]|<[=!]|P?<\w+>|P=\w+\)|[aiLmsux-]+\)|[aiLmsux-]+:))?")
QUANT = re.compile(r"(?:[*+?]|\{\d+(?:,\d*)?\}|\{,\d+\})[?+]?")


def highlight(p):
    """A regex as HTML with every token wrapped in a span.t-<kind>."""
    out, stack, i, lit = [], [], 0, ""

    def flush():
        nonlocal lit
        if lit:
            out.append(html.escape(lit))
            lit = ""

    while i < len(p):
        c = p[i]
        if c == "\\" and i + 1 < len(p):
            flush()
            tok, cls = _escape_token(p, i)
            out.append(_span(cls, tok))
            i += len(tok)
        elif c == "[":
            flush()
            j = i + 1
            if p[j:j + 1] == "^":
                j += 1
            if p[j:j + 1] == "]":
                j += 1
            while j < len(p) and p[j] != "]":
                j += 2 if p[j] == "\\" else 1
            if j >= len(p):  # no closing bracket: a lone [ is just text
                lit += c
                i += 1
                continue
            body = p[i + 1:j]
            neg = body.startswith("^")
            inner = html.escape(body[1:] if neg else body)
            out.append('<span class="t-cls">[' + ('<span class="t-neg">^</span>' if neg else "")
                       + inner + "]</span>")
            i = j + 1
        elif c == "(":
            flush()
            m = GROUP_OPEN.match(p, i)
            prefix = m.group(1) or ""
            if prefix.endswith(")") and not prefix.startswith("?P="):  # inline flags (?i)
                out.append(_span("flag", m.group(0)))
            elif prefix.startswith("?P="):
                out.append(_span("ref", m.group(0)))
            else:
                cls = "look" if prefix in ("?=", "?!", "?<=", "?<!") else "grp"
                stack.append(cls)
                out.append(_span(cls, m.group(0)))
            i = m.end()
        elif c == ")":
            flush()
            out.append(_span(stack.pop() if stack else "grp", c))
            i += 1
        elif (m := QUANT.match(p, i)) and c in "*+?{":
            flush()
            out.append(_span("q", m.group(0)))
            i = m.end()
        elif c in "^$":
            flush()
            out.append(_span("anc", c))
            i += 1
        elif c == "|":
            flush()
            out.append(_span("alt", c))
            i += 1
        elif c == ".":
            flush()
            out.append(_span("cls", c))
            i += 1
        else:
            lit += c
            i += 1
    flush()
    return "".join(out)


def highlight_repl(r):
    """A replacement string: group references highlighted."""
    parts = re.split(r"(\\g<\w+>|\\\d+|\$\d+|\$<\w+>|\$&)", r)
    return "".join(_span("ref", s) if k % 2 else visible(s) for k, s in enumerate(parts))


def visible(s):
    """Plain text with spaces, tabs and newlines made visible (the CSS draws them)."""
    s = html.escape(s, quote=False)
    s = s.replace(" ", '<span class="sp"> </span>').replace("\t", '<span class="tab">\t</span>')
    return s.replace("\n", '<span class="nl"></span>\n')


def subject(text, spans=()):
    """A subject string with the given (start, end) spans highlighted; empty spans become a bar."""
    out, pos = [], 0
    for k, (s, e) in enumerate(spans):
        out.append(visible(text[pos:s]))
        if s == e:
            out.append('<span class="empty"></span>')
        else:
            out.append(f'<mark class="m{k % 2}">{visible(text[s:e])}</mark>')
        pos = e
    out.append(visible(text[pos:]))
    return '<span class="subj">' + "".join(out) + "</span>" if text else '<span class="subj nil">empty string</span>'


def quoted(s):
    """A match or group value as a chip."""
    if s is None:
        return '<span class="chip none">no match</span>'
    return f'<span class="chip">{visible(s)}</span>' if s else '<span class="chip nil">empty</span>'


def flags_html(flags):
    if not flags:
        return ""
    return '<div class="flags">' + " ".join(
        f'<span class="flag"><b>{f}</b> {FLAG_NAMES[f]}</span>' for f in flags) + "</div>"


def pattern_html(p, flags=""):
    return f'<div class="pattern"><code class="rx">{highlight(p)}</code></div>' + flags_html(flags)


def markup(text):
    """Card text: `pattern` is a highlighted regex, ``text`` a subject string, «code» plain code,
    **bold**, and a blank line starts a new paragraph. Everything else is escaped."""
    out = []
    for k, part in enumerate(re.split(r"(``.*?``|`[^`]+`|«[^»]+»)", text, flags=re.S)):
        if k % 2 == 0:
            s = html.escape(part, quote=False)
            s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
            s = re.sub(r"\n\s*\n", "</p><p>", s)
            out.append(s.replace("\n", " "))
        elif part.startswith("«"):
            out.append(f'<code class="py">{html.escape(part[1:-1])}</code>')
        elif part.startswith("``"):
            out.append(f'<code class="s">{visible(part[2:-2])}</code>')
        else:
            out.append(f'<code class="rx">{highlight(part[1:-1])}</code>')
    return "<p>" + "".join(out) + "</p>"
