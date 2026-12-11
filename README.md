# Regex for Anki

An Anki deck for learning regular expressions by using them. You predict what patterns match,
pick the strings they match, and type patterns that the card tests on the spot. Drills change
every review, so you practise the skill rather than memorising one answer.

**[Download Regex.apkg](https://github.com/jupsh/anki-regex/releases/latest/download/Regex.apkg)**,
then in Anki choose **File → Import**.

## What's in it

157 notes in nine sections, from plain characters to lookaround, plus an optional reference:

1. Basics · 2. Character classes and word boundaries · 3. Repetition · 4. Groups and alternation ·
5. Lookaround · 6. Lines and flags · 7. Search and replace · 8. Tools and flavors (Python,
JavaScript, grep, sed) · 9. Mixed practice

- **47 concept cards** that ask why, or what happens if: *Why does `".*"` match too much? Does a
  lazy quantifier find the shortest match?*
- **72 drills with 177 variants.** Each review picks a variant at random, and never the same one
  twice in a row:
  - **Write** (25): type a pattern, or fix a buggy one. The card runs it against test strings
    and marks each ✓ or ✗, so any correct pattern counts, not just the reference answer. The
    front shows a sample of the test strings, different each time; the verdict uses all of
    them, and lists any unshown one your pattern gets wrong.
  - **Predict** (20): what does this pattern match in this text? The back highlights every match
    and shows what each group captured.
  - **Pick** (14): tap the strings the pattern matches; the back marks each pick right or wrong.
  - **Replace** (13): type the result of a search-and-replace.
- **38 syntax reference notes** (`Regex::Syntax reference`), each with a syntax → meaning and a
  meaning → syntax card. This is the only pure memorisation in the deck, and it's optional.

Patterns are colour-coded the same way everywhere: character classes teal, quantifiers orange,
groups purple, lookaround pink, anchors red, alternation blue, backreferences green. Subject text
shows spaces as dots, tabs as → and newlines as ↵, so you can count them.

<table>
  <tr><th scope="col" colspan="2">Write: the back tests what you typed</th></tr>
  <tr><th scope="col">Front</th><th scope="col">Back</th></tr>
  <tr>
    <td><img src="doc/write-front.png" width="380"></td>
    <td><img src="doc/write-back.png" width="380"></td>
  </tr>
</table>

<table>
  <tr><th scope="col" colspan="2">Pick</th></tr>
  <tr><th scope="col">Front</th><th scope="col">Back</th></tr>
  <tr>
    <td><img src="doc/pick-front.png" width="380"></td>
    <td><img src="doc/pick-back.png" width="380"></td>
  </tr>
</table>

<table>
  <tr><th scope="col" colspan="2">Predict</th></tr>
  <tr><th scope="col">Front</th><th scope="col">Back</th></tr>
  <tr>
    <td><img src="doc/predict-front.png" width="380"></td>
    <td><img src="doc/predict-back.png" width="380"></td>
  </tr>
</table>

## Studying

**Order.** Sections are subdecks, introduced in order with Anki's default settings. Within a
section, each idea is explained on a concept card before the drills that use it.

**Typing.** On a write card, type your pattern and press **Enter** (on a phone, tap *Show
answer*). The back runs it and shows which test strings it gets wrong. You can keep editing it
there to experiment. For whole-string tasks the anchors are implied, so `\d{3}` is enough.

Typed patterns run in **JavaScript's** regex engine, the one inside Anki. It's very close to
Python's and PCRE's, but named groups are `(?<name>...)`, not Python's `(?P<name>...)`, and there's
no `x` flag. Where engines behave differently, the cards say so.

**Grading.**

- **Good:** your first attempt passed every test (or every pick was right).
- **Hard:** you got there, but only after a small slip.
- **Again:** your first attempt failed, or you needed the answer.

On predict cards, count it right if you found every match.

**Tags**, for [filtered decks](https://docs.ankiweb.net/filtered-decks.html):

| Tag | What it marks |
|---|---|
| `Regex::Concept` | why/what-if questions |
| `Regex::Write`, `Regex::Predict`, `Regex::Pick`, `Regex::Replace` | the drill types |
| `Regex::Reference` | the optional syntax reference |

To skip pure recall, suspend the reference cards: search `deck:"Regex::Syntax reference"`.

## How it's built

The deck follows a few well-established principles for learning with flashcards:

- **Understand, then practise.** Concept cards explain first; drills use the idea right after.
- **Produce, don't just recognise.** Most drills make you write a pattern or predict a result,
  which builds more durable memory than recognising the right answer.
- **Vary the practice.** Random variants and sampled test strings keep reviews from becoming
  rote, and you can't pass by remembering one string.
- **Separate look-alikes.** Easily confused pairs get their own contrast cards: `^` inside and
  outside brackets, `m` vs `s`, `\b` vs `\B`, greedy vs lazy, lookahead vs lookbehind.
- **Interleave.** The last section mixes problems from every section, so you practise choosing
  the right tool, not just using the one a section is about.
- **One idea per card,** with immediate, specific feedback.

Every drill is checked when the deck is built: patterns run in Python's `re` and, through Node,
in JavaScript, with the same code the cards use to grade you. The build stops if a reference
answer fails a test, if an expected match is wrong, or if the two engines disagree and the card
doesn't explain why. Each write drill also lists common wrong answers (forgetting to escape a dot,
a greedy `.*`, an ungrouped `|`), and the build checks that the test strings always shown on that
card catch every one of them.

## Building it yourself

Needs [uv](https://docs.astral.sh/uv/) and [Node.js](https://nodejs.org/) (for the JavaScript
checks).

```sh
uv run python regex_deck/build.py                 # writes dist/Regex.apkg
uv run python regex_deck/build.py --html out.html # plus an interactive preview of every card
```

The preview works like Anki: type into a card and press Enter, or click *Show answer*. Cards live
in `regex_deck/content/`, one module per section; see [CONTRIBUTING.md](CONTRIBUTING.md). Note
GUIDs come from each drill's skill name and each concept card's front, so keep those stable.

## Contributing

Spotted a mistake? [Open an issue](https://github.com/jupsh/anki-regex/issues). To change the
deck yourself, see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Public domain ([Unlicense](LICENSE.md)).
