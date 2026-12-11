# Contributing

Thanks for helping! Seen a wrong explanation, a confusing drill or a missing topic?
[Open an issue](https://github.com/jupsh/anki-regex/issues). Pull requests are welcome too.

## Making changes

Cards live in `regex_deck/content/`, one module per section (`s1_basics.py` … `s9_mixed.py`),
plus `reference.py` for the optional syntax reference. The card types are in
`regex_deck/cards.py`:

| Helper | Card | What the learner does |
|---|---|---|
| `C(front, back, why)` | concept | answers a why or what-if question |
| `M(skill, pattern, text, why, expect=...)` | predict | predicts every match |
| `P(skill, pattern, yes, no, why)` | pick | taps the strings that match |
| `W(skill, variants=[V(task, yes, no, answer, wrong)], why)` | write | types a pattern that's tested |
| `F(skill, variants=[V(task, text=..., find=..., answer)], why)` | write, find mode | types a pattern that must find exactly these matches |
| `S(skill, pattern, repl, text, why, expect=...)` | replace | types the result |
| `R(syntax, meaning, example)` | reference | recalls it both ways |

`pattern`, `text` and `flags` in `M`, and `text` in `S`, can be lists: every combination becomes
a variant, and each review shows one at random. Write drills take a list of `V(...)` variants.

**Card text** uses a small markup: `` `pattern` `` is a highlighted regex, ``` ``text`` ``` a
subject string (spaces shown), `«code»` plain code such as `«re.sub»`, `**bold**` is bold, and a
blank line starts a new paragraph. Use raw strings, and use `r"""..."""` when the text contains a
`"`.

**Write drills** run in JavaScript, so their answers use `(?<name>...)` for named groups and no
`x` flag. Each review shows a sample of the `yes` and `no` strings, but **always `yes[0]` and
`no[0]`**: put the most telling cases first. The back grades against every string, shown or
not, so the task text must say enough to decide all of them. List tempting wrong answers in
`wrong`: the build checks that each one fails on `yes[0]` or `no[0]`, so the learner can see why
it's wrong from the front. A `given` pattern (a bug to fix) is pre-filled in the box and checked
the same way.

Build with `uv run python regex_deck/build.py --html out.html` and try your cards in `out.html`.
The build stops when:

- a reference answer fails one of its tests, in Python or in JavaScript;
- a wrong answer (or a `given` bug) would pass the always-shown tests;
- a predict, pick or replace drill's `expect` doesn't match what Python computes;
- Python and JavaScript disagree (on a match, or on what a group captured) and the drill has
  no `flavor` note explaining why, or it has one but they agree. A drill with a `flavor` note
  says "In Python:" on its front, since its answers follow Python;
- a skill name or concept front is used twice.

Every push and pull request is also built on GitHub.

## Content rules

- **Understanding first.** Concept cards ask why, or what happens if. Pure recall belongs in the
  reference.
- **One idea per card.** A predict text should be short enough to scan in a few seconds; a pick
  card shows 5 strings.
- **Contrast look-alikes.** If two things are easily confused, write a card that sets them side
  by side.
- **Engine differences are facts to check.** Note them only after running the pattern in each
  engine you mention.
- **Keep skills stable.** A drill's `skill` and a concept's `front` identify the note in people's
  collections. Rewording a concept front makes it a new note.

## Versioning and releases

Releases are numbered `x.y`:

- `y` goes up for content changes: new, corrected or removed cards or variants.
- `x` goes up when users would lose progress on upgrade, for example when many skills are
  renamed.

To release:

1. Update the counts in `README.md` if they changed, and commit.
1. Tag the commit and push the tag, e.g. `git tag v1.1 && git push origin v1.1`.
1. GitHub builds the deck and creates a **draft release** with the `.apkg` attached.
1. Write the release notes from a user's point of view (which cards and drills changed), then
   publish the release.
1. Update the deck on [AnkiWeb](https://ankiweb.net/decks/): import the new `.apkg` into Anki,
   sync, then select _Actions_ > _Share_ on the deck, update the description if needed, tick the
   _Copyright_ box and click _Share_.
