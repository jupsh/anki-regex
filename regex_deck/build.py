"""Build the Regex Anki deck.

    uv run python regex_deck/build.py            # -> dist/Regex.apkg
    uv run python regex_deck/build.py --html X   # also write an interactive HTML preview

Cards live in regex_deck/content/, one module per section. Every drill is checked in Python's
`re` and, through Node, in JavaScript's engine, which grades typed answers in Anki: the build
stops if a reference answer fails a test, a wrong answer would pass, or the two engines disagree
without the card saying so.
"""

import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from functools import reduce
from pathlib import Path

import genanki

HERE = Path(__file__).parent
ROOT = HERE.parent
DIST = ROOT / "dist"
DECK_NAME = "Regex"
sys.path.insert(0, str(HERE))

from cards import Concept, Pick, Predict, Ref, Replace, Write  # noqa: E402
from content import REFERENCE, SECTIONS  # noqa: E402
from render import (highlight, highlight_repl, markup, pattern_html, quoted,  # noqa: E402
                    subject)

CONCEPT_MODEL_ID = 1765190401
DRILL_MODEL_ID = 1765190402
REF_MODEL_ID = 1765190403

CSS = (HERE / "card.css").read_text()
JS = (HERE / "card.js").read_text()
if "{{" in JS or "}}" in JS:
    raise SystemExit("card.js must not contain two curly braces in a row: Anki reads them as a field")

LABEL = '<div class="label">{{Section}} <span class="kind">· %s</span></div>'

CONCEPT_MODEL = genanki.Model(
    CONCEPT_MODEL_ID, "Regex · Concept",
    fields=[{"name": n} for n in ("Front", "Back", "Why", "Section")],
    templates=[{
        "name": "Concept",
        "qfmt": '<div class="wrap concept">' + LABEL % "concept" + '<div class="front">{{Front}}</div></div>',
        "afmt": '<div class="wrap concept">' + LABEL % "concept" + '<div class="front">{{Front}}</div>'
                '<hr id="answer"><div class="back">{{Back}}</div>'
                '{{#Why}}<div class="why">{{Why}}</div>{{/Why}}</div>',
    }],
    css=CSS,
)

DRILL_MODEL = genanki.Model(
    DRILL_MODEL_ID, "Regex · Drill",
    fields=[{"name": n} for n in ("Skill", "Kind", "Data", "Why", "Flavor", "Section")],
    templates=[{
        "name": "Drill",
        "qfmt": '<div class="wrap drill {{Kind}}">' + LABEL % "{{Kind}}" +
                '<div class="rx-card"></div><div class="rx-data" hidden>{{Data}}</div>'
                f'<script>{JS}\nRX.front(document.currentScript);</script></div>',
        "afmt": '<div class="wrap drill {{Kind}}">' + LABEL % "{{Kind}}" +
                '<div class="rx-card"></div>'
                '{{#Why}}<div class="why">{{Why}}</div>{{/Why}}'
                '{{#Flavor}}<div class="flavor">{{Flavor}}</div>{{/Flavor}}'
                '<div class="skill">{{Skill}}</div><div class="rx-data" hidden>{{Data}}</div>'
                f'<script>{JS}\nRX.back(document.currentScript);</script></div>',
    }],
    css=CSS,
)

REF_MODEL = genanki.Model(
    REF_MODEL_ID, "Regex · Reference",
    fields=[{"name": n} for n in ("Syntax", "Meaning", "Example", "Section")],
    templates=[
        {
            "name": "Syntax → meaning",
            "qfmt": '<div class="wrap ref">' + LABEL % "reference" +
                    '<div class="pattern big"><code class="rx">{{Syntax}}</code></div>'
                    '<div class="prompt">What does it mean?</div></div>',
            "afmt": '<div class="wrap ref">' + LABEL % "reference" +
                    '<div class="pattern big"><code class="rx">{{Syntax}}</code></div><hr id="answer">'
                    '<div class="back">{{Meaning}}</div>'
                    '{{#Example}}<div class="why">{{Example}}</div>{{/Example}}</div>',
        },
        {
            "name": "Meaning → syntax",
            "qfmt": '<div class="wrap ref">' + LABEL % "reference" +
                    '<div class="back">{{Meaning}}</div><div class="prompt">How do you write it?</div></div>',
            "afmt": '<div class="wrap ref">' + LABEL % "reference" +
                    '<div class="back">{{Meaning}}</div><hr id="answer">'
                    '<div class="pattern big"><code class="rx">{{Syntax}}</code></div>'
                    '{{#Example}}<div class="why">{{Example}}</div>{{/Example}}</div>',
        },
    ],
    css=CSS,
)

DECK_DESCRIPTION = (
    "Regular expressions, learned by using them: predict what a pattern matches, pick the strings "
    "it matches, and type patterns that the card tests on the spot. Drills change every review "
    "(different tasks, test strings and texts), so you practise the skill, not one answer. "
    "<b>Grading:</b> Good if your first attempt passed every test; Hard if it passed after a "
    "small slip; Again if it failed. <b>Typed patterns</b> run in JavaScript's regex engine; "
    "the explanations note where Python, grep or sed differ. The <i>Syntax reference</i> "
    "subdeck is optional pure recall."
)

PYFLAGS = {"i": re.I, "m": re.M, "s": re.S, "x": re.X}


def pyflags(f):
    return reduce(lambda a, c: a | PYFLAGS[c], f, 0)


def to_js(p):
    """Python-only spellings of named groups -> JavaScript's."""
    p = re.sub(r"\(\?P<(\w+)>", r"(?<\1>", p)
    return re.sub(r"\(\?P=(\w+)\)", r"\\k<\1>", p)


def to_py(p):
    """JavaScript named groups -> Python's (Python 3.12 has only the (?P<name>) spelling)."""
    p = re.sub(r"\(\?<(\w+)>", r"(?P<\1>", p)
    return re.sub(r"\\k<(\w+)>", r"(?P=\1)", p)


def js_repl(r):
    """A Python replacement string -> JavaScript's: \\1 -> $1, \\g<0> -> $&, \\g<name> -> $<name>."""
    out = r.replace("$", "$$")
    out = re.sub(r"\\g<0>", "$&", out)
    out = re.sub(r"\\g<(\d+)>", r"$\1", out)
    out = re.sub(r"\\g<(\w+)>", r"$<\1>", out)
    return re.sub(r"\\(\d+)", r"$\1", out)


def deck_id(name):
    return 1_700_000_000 + int(hashlib.sha1(name.encode()).hexdigest()[:7], 16)


def short_id(*parts):
    return hashlib.sha1("\x1f".join(parts).encode()).hexdigest()[:10]


class Problems(list):
    def add(self, where, msg):
        self.append(f"{where}: {msg}")


# --------------------------------------------------------------------------- drills

def groups_html(rx, matches):
    if not rx.groups:
        return ""
    names = {i: n for n, i in rx.groupindex.items()}
    head = "".join(f"<th>{i}{' ' + names[i] if i in names else ''}</th>" for i in range(1, rx.groups + 1))
    rows = "".join("<tr><td>" + quoted(m.group(0)) + "</td>" +
                   "".join(f"<td>{quoted(g) if g is not None else '<span class=\"chip none\">—</span>'}</td>"
                           for g in m.groups()) + "</tr>" for m in matches)
    return f'<table class="groups"><tr><th>match</th>{head}</tr>{rows}</table>'


def engine(d):
    """Answers follow Python. Where JavaScript disagrees (a drill with a flavor note), the front says
    so up front: the learner can't pick between the two otherwise."""
    return '<span class="engine">In Python:</span> ' if getattr(d, "flavor", "") else ""


def compile_predict(d, problems, jobs):
    variants, has_groups = [], False
    for k, (p, t, f) in enumerate(d.variants):
        rx = re.compile(p, pyflags(f))
        has_groups |= rx.groups > 0
        ms = list(rx.finditer(t))
        spans = [m.span() for m in ms]
        if k == 0 and d.expect is not None and [m.group(0) for m in ms] != d.expect:
            problems.add(d.skill, f"expected {d.expect}, Python finds {[m.group(0) for m in ms]}")
        found = ('<span class="k">matches</span> ' + " ".join(quoted(m.group(0)) for m in ms)
                 if ms else '<span class="k">no match</span>')
        variants.append({"p": pattern_html(p, f), "t": subject(t), "r": subject(t, spans),
                         "m": found + groups_html(rx, ms)})
        if "x" not in f:
            # each match as [start, end, group 1, group 2, ...]: the card shows the captures too
            want = [[*m.span(), *m.groups()] for m in ms]
            jobs.append(({"t": "spans", "p": to_js(p), "f": f, "text": t},
                         lambda got, want=want: got == want,
                         d, f"{p!r} /{f} on {t!r}"))
    prompt = ("What does it match, and what does each group capture?" if has_groups
              else "What does it match? Every match, left to right.")
    return {"kind": "predict", "variants": variants, "prompt": engine(d) + prompt}


def compile_pick(d, problems, jobs):
    rx = re.compile(d.pattern, pyflags(d.flags))
    test = rx.fullmatch if d.full else rx.search
    choices = []
    for s, want in [(s, True) for s in d.yes] + [(s, False) for s in d.no]:
        m = test(s)
        if bool(m) != want:
            problems.add(d.skill, f"{s!r} should {'' if want else 'not '}match {d.pattern!r}")
        choices.append({"s": subject(s), "r": subject(s, [m.span()] if m else []), "y": want})
        if "x" not in d.flags:
            jobs.append(({"t": "test", "p": to_js(d.pattern), "f": d.flags, "s": s, "full": d.full},
                         lambda got, want=want: got is want, d, f"{s!r}"))
    if len(d.yes) < 1 or len(d.no) < 1 or len(d.yes) + len(d.no) < d.show:
        problems.add(d.skill, "a pick needs a yes, a no and at least `show` strings")
    prompt = engine(d) + ("Which strings does it match <b>completely</b>?" if d.full
              else "Which strings contain a match?") + ' <span class="muted">Tap them.</span>'
    return {"kind": "pick", "pattern": pattern_html(d.pattern, d.flags), "prompt": prompt,
            "choices": choices, "show": d.show}


def check_write_py(d, v, pattern):
    """Python's verdict on a write answer: None if it passes every case, else a reason."""
    rx = re.compile(to_py(pattern), pyflags(d.flags))
    if d.mode == "find":
        got = [m.group(0) for m in rx.finditer(v.text)]
        return None if got == v.find else f"finds {got}"
    test = rx.fullmatch if d.mode == "full" else rx.search
    bad = [s for s in v.yes if not test(s)] + [s for s in v.no if test(s)]
    return f"wrong on {bad}" if bad else None


def compile_write(d, problems, jobs):
    if d.mode not in ("full", "search", "find"):
        problems.add(d.skill, f"unknown mode {d.mode}")
    if "x" in d.flags:
        problems.add(d.skill, "JavaScript has no x flag, so a write drill can't use it")
    variants = []
    for v in d.variants:
        answers = v.answer if isinstance(v.answer, list) else [v.answer]
        where = f"{d.skill} / {(v.task or '')[:40]}"
        if not v.task:
            problems.add(where, "no task")
            continue
        if d.mode == "find":
            if v.text is None or v.find is None:
                problems.add(where, "find mode needs text and find")
                continue
        elif not v.yes or not v.no:
            problems.add(where, "needs at least one yes and one no")
            continue
        if set(v.yes) & set(v.no):
            problems.add(where, f"in both yes and no: {set(v.yes) & set(v.no)}")
        jv = {"yes": v.yes, "no": v.no, "text": v.text, "find": v.find}
        all_cases = [[s, True] for s in v.yes] + [[s, False] for s in v.no]
        key_cases = [[v.yes[0], True], [v.no[0], False]] if d.mode != "find" else []
        for a in answers:
            if reason := check_write_py(d, v, a):
                problems.add(where, f"answer {a!r} in Python: {reason}")
            jobs.append(({"t": "write", "v": jv, "mode": d.mode, "flags": d.flags, "answer": a,
                          "cases": all_cases},
                         lambda got: got.get("ok") is True, d, f"answer {a!r} (JavaScript)"))
        for w in v.wrong + ([v.given] if v.given else []):
            jobs.append(({"t": "write", "v": jv, "mode": d.mode, "flags": d.flags, "answer": w,
                          "cases": key_cases},
                         lambda got: got.get("ok") is False and not got.get("error"), d,
                         f"wrong answer {w!r} must fail on yes[0]/no[0] and compile"))
        alts = ""
        if len(answers) > 1:
            alts = "Also right: " + ", ".join(f'<code class="rx">{highlight(a)}</code>' for a in answers[1:])
        variants.append({"task": markup(v.task), "yes": v.yes, "no": v.no, "text": v.text, "find": v.find,
                         "given": v.given, "a": highlight(answers[0]), "alts": alts,
                         "note": markup(v.note) if v.note else ""})
    return {"kind": "write", "mode": d.mode, "flags": d.flags, "show": d.show, "variants": variants}


def compile_replace(d, problems, jobs):
    rx = re.compile(d.pattern, pyflags(d.flags))
    variants = []
    for k, t in enumerate(d.texts):
        out = rx.sub(d.repl, t, count=d.count)
        if k == 0 and d.expect is not None and out != d.expect:
            problems.add(d.skill, f"expected {d.expect!r}, Python gives {out!r}")
        if "\n" in out or out != out.strip():
            problems.add(d.skill, f"result {out!r} is hard to type (newline or edge spaces)")
        variants.append({"p": pattern_html(d.pattern, d.flags), "r": highlight_repl(d.repl),
                         "t": subject(t), "out": out})
        if "x" not in d.flags:
            jobs.append(({"t": "sub", "p": to_js(d.pattern), "f": d.flags, "r": js_repl(d.repl),
                          "text": t, "count": d.count},
                         lambda got, out=out: got == out, d, f"{t!r}"))
    prompt = engine(d) + "What's the result?" + (" (first match only)" if d.count == 1 else " (every match)")
    return {"kind": "replace", "variants": variants, "prompt": prompt}


COMPILERS = {Predict: compile_predict, Pick: compile_pick, Write: compile_write, Replace: compile_replace}


def run_js(jobs, problems):
    """Run every job in Node and record disagreements. A drill with a `flavor` note must
    disagree somewhere (that's what the note explains); one without must agree everywhere."""
    node = shutil.which("node")
    if not node:
        raise SystemExit("needs Node.js to check drills in JavaScript (or pass --skip-js)")
    res = subprocess.run([node, str(HERE / "check.mjs")], input=json.dumps([j for j, *_ in jobs]),
                         capture_output=True, text=True, check=True)
    results = json.loads(res.stdout)
    differs = {}
    for (job, ok, d, what), got in zip(jobs, results):
        if isinstance(got, dict) and got.get("error") and job["t"] != "write":
            agree = False
        else:
            agree = ok(got)
        if job["t"] == "write":
            if not agree:
                problems.add(d.skill, f"{what}: JavaScript says {got}")
        elif not agree:
            differs.setdefault(id(d), (d, []))[1].append(what)
        else:
            differs.setdefault(id(d), (d, []))
    for d, diffs in differs.values():
        if diffs and not d.flavor:
            problems.add(d.skill, f"JavaScript disagrees with Python on {diffs}; explain in flavor=")
        if not diffs and d.flavor:
            problems.add(d.skill, "has a flavor note but JavaScript agrees everywhere")


# --------------------------------------------------------------------------- build

def build(html_out=None, only=None, skip_js=False):
    problems, jobs, entries = Problems(), [], []
    skills, fronts = set(), set()
    for sec in SECTIONS:
        deck = f"{DECK_NAME}::{sec.num} {sec.title}"
        for c in sec.cards:
            if isinstance(c, Concept):
                if c.front in fronts:
                    problems.add(c.front[:40], "duplicate concept")
                fronts.add(c.front)
                if only and not re.search(only, c.front, re.I):
                    continue
                entries.append((deck, sec, "concept", c, None))
                continue
            if c.skill in skills:
                problems.add(c.skill, "duplicate skill (skills identify notes)")
            skills.add(c.skill)
            if only and not re.search(only, c.skill, re.I):
                continue
            data = COMPILERS[type(c)](c, problems, jobs)
            data["id"] = short_id(c.skill)
            entries.append((deck, sec, data["kind"], c, data))
    if jobs and not skip_js:
        run_js(jobs, problems)
    if problems:
        raise SystemExit(f"{len(problems)} problem(s):\n  " + "\n  ".join(problems))

    decks, notes, preview = {}, [], []
    for deck_name, sec, kind, c, data in entries:
        label = f"{sec.num} · {sec.title}"
        if kind == "concept":
            fields = [markup(c.front), markup(c.back), markup(c.why) if c.why else "", label]
            note = genanki.Note(model=CONCEPT_MODEL, fields=fields, tags=["Regex::Concept"],
                                guid=genanki.guid_for("rx-concept", c.front))
        else:
            blob = html.escape(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
            fields = [html.escape(c.skill), kind, blob, markup(c.why) if c.why else "",
                      markup(c.flavor) if getattr(c, "flavor", "") else "", label]
            note = genanki.Note(model=DRILL_MODEL, fields=fields, tags=[f"Regex::{kind.capitalize()}"],
                                guid=genanki.guid_for("rx", c.skill))
        decks.setdefault(deck_name, []).append(note)
        preview.append((note.model, fields))

    ref_deck = f"{DECK_NAME}::Syntax reference"
    for r in REFERENCE:
        if only and not re.search(only, r.syntax + " " + r.meaning, re.I):
            continue
        fields = [highlight(r.syntax), markup(r.meaning), markup(r.example) if r.example else "",
                  "Syntax reference"]
        note = genanki.Note(model=REF_MODEL, fields=fields, tags=["Regex::Reference"],
                            guid=genanki.guid_for("rx-ref", r.syntax))
        decks.setdefault(ref_deck, []).append(note)
        preview.append((note.model, fields))

    parent = genanki.Deck(deck_id(DECK_NAME), DECK_NAME, description=DECK_DESCRIPTION)
    package_decks, due = [parent], 0
    for name, ns in decks.items():
        deck = genanki.Deck(deck_id(name), name)
        for n in ns:
            due += 1
            n.due = due
            deck.add_note(n)
        package_decks.append(deck)

    out = (ROOT / "build" if only else DIST) / "Regex.apkg"  # partial builds stay out of dist/
    out.parent.mkdir(parents=True, exist_ok=True)
    genanki.Package(package_decks).write_to_file(out)
    counts = {}
    for _, _, kind, _, _ in entries:
        counts[kind] = counts.get(kind, 0) + 1
    n_ref = sum(len(ns) for name, ns in decks.items() if name == ref_deck)
    print(f"wrote {out}  ({', '.join(f'{v} {k}' for k, v in counts.items())}, {n_ref} reference; "
          f"{sum(len(d['variants']) for *_, d in entries if d and 'variants' in d)} drill variants)")
    if html_out:
        write_preview(Path(html_out), preview)


# --------------------------------------------------------------------------- preview

def render_template(tmpl, model, fields):
    values = dict(zip((f["name"] for f in model.fields), fields))
    tmpl = re.sub(r"\{\{#(\w+)\}\}(.*?)\{\{/\1\}\}", lambda m: m.group(2) if values[m.group(1)] else "",
                  tmpl, flags=re.S)
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], tmpl)


PREVIEW_JS = r"""
function show(card, side) {
  var qa = card.querySelector('.qa');
  qa.innerHTML = card.dataset[side] ? JSON.parse(card.dataset[side]) : '';
  // run scripts the way Anki's reviewer does: replace each with a fresh copy, in place
  Array.prototype.forEach.call(qa.getElementsByTagName('script'), function (old) {
    var s = document.createElement('script');
    s.appendChild(document.createTextNode(old.innerHTML));
    old.replaceWith(s);
  });
}
window.pycmd = function (cmd) {
  if (cmd === 'ans' && window.__current) show(window.__current, 'a');
};
document.addEventListener('click', function (e) {
  var b = e.target.closest('button[data-side]');
  if (!b) return;
  var card = b.closest('.pv');
  window.__current = card;
  show(card, b.dataset.side);
});
document.addEventListener('focusin', function (e) {
  var card = e.target.closest('.pv');
  if (card) window.__current = card;
});
// render every front without each typed drill grabbing focus (and scrolling the page to it)
window.__rxNoFocus = true;
Array.prototype.forEach.call(document.querySelectorAll('.pv'), function (c) { show(c, 'q'); });
window.__rxNoFocus = false;
"""


def write_preview(path, preview):
    """Every card, rendered like Anki: front first, Show answer swaps in the back."""
    blocks = []
    for k, (model, fields) in enumerate(preview):
        for t in model.templates:
            q = render_template(t["qfmt"], model, fields)
            a = render_template(t["afmt"], model, fields)
            blocks.append(
                f'<section class="pv" id="c{k}-{t["name"][:4]}" data-q="{html.escape(json.dumps(q))}" '
                f'data-a="{html.escape(json.dumps(a))}"><div class="bar">'
                f'<button data-side="q">Front</button><button data-side="a">Show answer</button>'
                f'<span>{html.escape(model.name)} · {html.escape(t["name"])}</span></div>'
                f'<div class="card"><div class="qa"></div></div></section>')
    page_css = ("body{margin:0;background:#e7e5e4} .pv{max-width:700px;margin:18px auto;background:#fff;"
                "border-radius:10px;overflow:hidden;box-shadow:0 1px 3px #0002} .bar{padding:6px 10px;"
                "font:13px sans-serif;background:#f5f5f4;display:flex;gap:8px;align-items:center}"
                ".bar span{color:#78716c} body.night .card{background:#1c1c1e}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("<!doctype html><html><head><meta charset='utf-8'>"
                    f"<style>{CSS}\n{page_css}</style></head><body>" + "".join(blocks) +
                    f"<script>{PREVIEW_JS}</script></body></html>")
    print(f"preview: {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", help="write an interactive HTML preview to this path")
    ap.add_argument("--only", help="only build cards whose skill or front matches this regex")
    ap.add_argument("--skip-js", action="store_true", help="don't check drills in JavaScript")
    args = ap.parse_args()
    build(args.html, args.only, args.skip_js)
