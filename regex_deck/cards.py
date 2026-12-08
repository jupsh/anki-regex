"""The card types the content modules use. See CONTRIBUTING.md for how to write each one.

Card text (fronts, backs, tasks, explanations) uses a small markup: `pattern` is a highlighted
regex, ``text`` a subject string, «code» plain code (Python, JavaScript, shell), **bold** is
bold, and a blank line starts a new paragraph.

Patterns are written as Python raw strings and checked in Python's `re`. Every drill is also run
in JavaScript, the engine that grades typed answers in Anki: where the two disagree, the drill
must say so in `flavor`, or the build stops.
"""

from dataclasses import dataclass, field


@dataclass
class Concept:
    """A question that needs understanding, not just recall: why, predict, compare, fix."""
    front: str
    back: str
    why: str = ""


@dataclass
class Predict:
    """Show a pattern and a text; the learner predicts every match. One variant per
    (pattern, text, flags), picked at random at review time."""
    skill: str
    variants: list  # [(pattern, text, flags)]
    why: str
    expect: list | None = None  # the first variant's matches, checked by the build
    flavor: str = ""


@dataclass
class Pick:
    """Tap the strings the pattern matches. `yes` and `no` are pools: each review shows `show`
    of them, always including yes[0] and no[0], so put the most telling cases first."""
    skill: str
    pattern: str
    yes: list
    no: list
    why: str
    flags: str = ""
    full: bool = False  # True: the whole string must match; False: a match anywhere
    flavor: str = ""
    show: int = 5


@dataclass
class Variant:
    """One version of a write drill. `answer` is a pattern or a list of them (the first is shown
    as the reference, the rest as alternatives). `wrong` lists tempting wrong answers: the build
    checks each fails on the always-shown cases yes[0] and no[0], so a review can't let it pass."""
    task: str
    yes: list = field(default_factory=list)
    no: list = field(default_factory=list)
    answer: object = None
    wrong: list = field(default_factory=list)
    given: str | None = None  # a buggy pattern to fix, pre-filled in the box
    text: str | None = None   # find mode: the text to search
    find: list | None = None  # find mode: the matches wanted, in order
    note: str = ""            # extra explanation for this variant only


@dataclass
class Write:
    """Type a pattern; the card tests it. mode: full (whole string), search (anywhere) or find
    (exactly these matches in a text). Patterns run in JavaScript, so named groups are
    (?<name>...)."""
    skill: str
    variants: list
    why: str
    mode: str = "full"
    flags: str = ""
    show: int = 3  # test strings shown per column


@dataclass
class Replace:
    """Show a substitution; the learner types the result. Python replacement syntax (\\1, \\g<name>)."""
    skill: str
    pattern: str
    repl: str
    texts: list
    why: str
    flags: str = ""
    expect: str | None = None  # the first text's result, checked by the build
    count: int = 0
    flavor: str = ""


@dataclass
class Ref:
    """Optional pure recall, both directions: syntax -> meaning and meaning -> syntax."""
    syntax: str
    meaning: str
    example: str = ""


@dataclass
class Section:
    num: int
    title: str
    cards: list


def _list(x):
    return list(x) if isinstance(x, (list, tuple)) else [x]


def C(front, back, why=""):
    return Concept(front, back, why)


def M(skill, pattern, text, why, flags="", expect=None, flavor=""):
    """Variants: every pattern x text x flags combination. expect is for the first one."""
    return Predict(skill, [(p, t, f) for f in _list(flags) for p in _list(pattern) for t in _list(text)],
                   why, expect, flavor)


def P(skill, pattern, yes, no, why, flags="", full=False, flavor="", show=5):
    return Pick(skill, pattern, list(yes), list(no), why, flags, full, flavor, show)


def V(task, yes=(), no=(), answer=None, wrong=(), given=None, text=None, find=None, note=""):
    return Variant(task, list(yes), list(no), answer, list(wrong), given, text,
                   list(find) if find is not None else None, note)


def W(skill, task=None, yes=(), no=(), answer=None, why="", wrong=(), given=None, mode="full",
      flags="", variants=None, show=3, text=None, find=None, note=""):
    if variants is None:
        variants = [V(task, yes, no, answer, wrong, given, text, find, note)]
    return Write(skill, variants, why, mode, flags, show)


def F(skill, task=None, text=None, find=None, answer=None, why="", wrong=(), flags="", variants=None):
    """A find-mode write drill: find exactly these matches in a text."""
    if variants is None:
        variants = [V(task, answer=answer, wrong=wrong, text=text, find=find)]
    return Write(skill, variants, why, "find", flags)


def S(skill, pattern, repl, text, why, flags="", expect=None, count=0, flavor=""):
    return Replace(skill, pattern, repl, _list(text), why, flags, expect, count, flavor)


def R(syntax, meaning, example=""):
    return Ref(syntax, meaning, example)
