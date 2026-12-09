# site-2: review (fresh context, rule R7)

Reviewed commit: `188aff3` (track/site), the tip when the review started.
Its code is that of `1ea0837`, where the clean-clone gate site-2 runs
(`git diff --stat 1ea0837 188aff3`: docs/reports/site-2.md only). Main is
`da974f5`.

The tip moved while the review ran: `b924b12` (docs), `37eac08` and
`ed806c6` (work in progress: the card layout, `progress.COLUMNS`, `_row`),
`8adeb97` (the card check rewritten, new plants), and an uncommitted change
of ADR-040 in the worktree. None of them is reviewed here (finding 6). Every
result below comes from a clone detached at `188aff3` (`/tmp/rv/clone`
under WSL, the site worktree's environment, `PYTHONPATH` set to the clone's
`src`), not from the worktree.

## What was read

- CLAUDE.md; docs/decisions/ADR-040.md, all, and "Amendment of site-2".
- `git diff da974f5..188aff3`: src/specfirst/progress.py, roundfiles.py,
  progressgate.py, gates.py ("site-2"), viewer/progress.html,
  tests/unit/test_progress.py, CHANGELOG.md, docs/lessons.md.
- docs/reports/site-2.md; the screenshots demo-1280-light and
  demo-390-dark of the notes folder.
- For the data: `specfirst.score.build` (OutputScore, the nesting of strict,
  lenient, produced) and the round session's `build_counts` and
  `standard/schemas/round.schema.json` on origin/track/rounds (outputs
  required, `gold` = outputs that do not wait).

## Commands and their output

The clone, then the four commands of the brief (WSL, Ubuntu 24.04):

```text
$ git -c safe.directory='*' clone --quiet --no-checkout <the main repository> /tmp/rv/clone
$ git checkout --quiet 188aff3 && git log --oneline -1
188aff3 site-2: the report (the gate's section follows the gate)
specfirst from /tmp/rv/clone/src/specfirst/__init__.py
$ python -m pytest tests/unit/test_progress.py -q -p no:cacheprovider
..............................................................           [100%]
62 passed in 24.54s
exit 0
$ ruff check .
All checks passed!
exit 0
$ python -m specfirst.asciicheck
ASCII check: 1391 files checked, 0 with non-ASCII bytes
exit 0
$ python -m specfirst.progressgate page nojs cards contrast
== page
  build: exit 0: progress: 9 rows (9 not scored); commit 188aff3b2390; API available; wrote /tmp/specfirst-progress-page-yi6iafhk/site/index.html and /tmp/specfirst-progress-page-yi6iafhk/site/progress.json
  scripts off: 9 rows, 0 problems
  planted: rows written by a script: 9 problems (found)
  planted: a committed template whose script says Fresh when stale: build exit 0
  the script is the pinned one: 0 problems; planted: 1 found
    planted: the page's script (SHA-256 c29ac54b1881) is not the one whose rule progress.freshness holds (34f6bd8a0ed5)
  the label: 0 problems; planted: 1 found
    planted: data-stale-hours ['2600']: not 26
  the rule at 0 h, 25 h, 26 h, 26 h 1 s, 27 h, 30 d: 0 problems; planted: 2 found
    planted: 26 h 1 s after the build: Fresh, 26 h; not Stale, 26 h
    planted: 27 h after the build: Fresh, 27 h; not Stale, 27 h
  pushcheck folder: 2 files, 0 findings
  planted: an e-mail address in the page: 1 findings
  kit IDs on the page: 0; planted: 1 found
== nojs
  the checkout's page: build exit 0: progress: 9 rows (9 not scored); commit 188aff3b2390; API available; wrote ...
  the scored page: build exit 0: progress: 9 rows (5 not scored, 3 scored on train or dev, 1 scored on test); commit d44661a9da6a; API available; wrote ...
  the checkout's page: 0 problems
  the scored page: 0 problems
  planted on the scored page: a row hidden until the script shows it: found
  planted on the scored page: a score written by the script: found
  planted on the scored page: the filter bar shown without the script: found
  planted on the scored page: a control without a label: found
== cards
  the checkout's page: build exit 0: progress: 9 rows (9 not scored); commit 188aff3b2390; API available; wrote ...
  the scored page: build exit 0: progress: 9 rows (5 not scored, 3 scored on train or dev, 1 scored on test); commit d44661a9da6a; API available; wrote ...
  the checkout's page: 0 problems
  the scored page: 0 problems
  planted on the scored page: no narrow rule: found
  planted on the scored page: a cell without its label: found
  planted on the scored page: a label that is not its column's: found
  planted on the scored page: a table with a fixed minimum width: found
  planted on the scored page: a cell without its role: found
== contrast
  build: exit 0: progress: 9 rows (9 not scored); commit 188aff3b2390; API available; wrote ...
  light: 23 tokens; the closest pair --bar-4 on --surface, 3.10:1
  dark: 23 tokens; the closest pair --muted on --none-bg, 5.96:1
  the page: 0 problems
  planted on the page: a muted text too light: found
  planted on the page: a dark theme's link too dark: found
  planted on the page: two steps of the bar swapped: found
  planted on the page: a colour outside the tokens: found
exit 0
```

The reviewer's probes (a script in the scratch folder, run from the clone;
the pages built at 2026-12-09T05:35:00Z with the API fixtures):

```text
== 1. the pin
scripts in the template: 1 sha256 34f6bd8a0ed5 pin 34f6bd8a0ed5 equal: True
script writes: ['className', 'hidden', 'textContent']
== 2. the scored page, twice (other seed, zone, locale, folder)
index.html same bytes: True
progress.json same bytes: True
== 3. CSP and what the page loads (scored page; the live page the same)
scored CSP: default-src 'none'; base-uri 'none'; form-action 'none'; style-src 'sha256-..'; script-src 'sha256-..'
scored every inline block hashed: True styles 1 scripts 1
scored style attributes: 0 event handlers: 0 <link/<img/<iframe/<object: [] url( or @import in CSS: False src=: 0
scored hrefs: GitHub blob/<sha>/docs/rounds/... (4), commit/<sha>, issues?q=...label%3A<unit> (2), progress.json
scored non-ASCII: False
== 4. Overall: the bars and the sums
overall_counts: {'train': {'strict': 10, 'lenient': 3, 'produced': 2, 'not produced': 1}, 'test': {'strict': 4, 'lenient': 3, 'produced': 1, 'not produced': 2}}
progress.overall classes: the same; (gold, right, cells): train (16, 966, 1280), test (10, 530, 800)
bar: [('c1', 0.0, 62.5), ('c2', 62.5, 18.8), ('c3', 81.3, 12.5), ('c4', 93.8, 6.2)] contiguous: True ends at: 100.0
bar: [('c1', 0.0, 40.0), ('c2', 40.0, 30.0), ('c3', 70.0, 10.0), ('c4', 80.0, 20.0)] contiguous: True ends at: 100.0
_bar, a part at zero in the middle: c1 0-33.3, c3 33.3-66.7, c4 66.7-100 (no rect for c2)
live Overall: Overall e Nothing is scored yet: no unit or table family has a round record with a score.
live has svg: False
== 5. the data: progress.json of the code of main (da974f5) and of site-2 on the scored repo
main exit 0
site-2 exit 0
format: 1 -> 2
equal but format and outputs: True
== 6. the outputs of a scored line refused
good: {'strict': 1, 'lenient': 1, 'produced': 2, 'gold': 2}
missing, list, produced > gold, strict > lenient, bool, negative, string, float: each refused
build None: None
== 7. colour pairs
light lowest of PAIRS: bar-4/surface 3.10 (3.0), muted/none-bg 5.73, muted/page 5.84, link/page 6.12
dark lowest of PAIRS: muted/none-bg 5.96, bar-4/surface 4.24 (3.0), muted/surface-2 6.64, control/surface 4.73 (3.0)
not in PAIRS: control/page 4.19 (light), 5.26 (dark)
bar steps on surface: light 11.01, 6.88, 4.5, 3.1; dark 12.38, 8.97, 6.27, 4.24
adjacent bar steps: light 1.6, 1.53, 1.45; dark 1.38, 1.43, 1.48
filter bar and notes inside .card.flush (transparent): True
== 8. defects of the kinds the checks name, not planted by the gate
nojs_problems (scored page), baseline: []
  the whole table hidden (<table hidden>): PASSES []
  the table body hidden (<tbody hidden>): PASSES []
  rows hidden by the stylesheet until a script shows them: PASSES []
  the table's section hidden: PASSES []
  the gap's arrow and words inverted: PASSES []
  'older code' dropped from the cells: PASSES []
  'dev' and 'sealed' dropped from the cells: PASSES []
  an Overall share printed wrong (62.5% -> 26.5%): PASSES []
  a bar drawn with wrong widths: PASSES []
  the Overall numbers of train and test swapped: PASSES []
  Cells right printed wrong: PASSES []
card_problems (scored page):
  a table min-width in ch (.units { min-width: 120ch }): PASSES []
  tiles of fixed tracks (repeat(4, 12rem)): PASSES []
  cells that never wrap (.units td { white-space: nowrap }): PASSES []
  the labels hidden by a later rule (td::before display none): PASSES []
  flex-basis beyond a phone (.field { flex: 1 1 30rem }): PASSES []
contrast_problems (scored page):
  .tile { border: 1px solid silver; }: PASSES []
  .tile { color: navy; }: PASSES []
  .tile { outline: 2px solid red; }: PASSES []
  .tile { background: oklch(70% 0.1 200); }: PASSES []
  .tile { color: hwb(0 50% 50%); }: PASSES []
  .chip { color: var(--border); }: PASSES []
  .tile .l { color: var(--bar-4); }: PASSES []
== 9. accessibility in the markup
controls: f-kind, f-state, f-who (select), f-text (input); labels: f-kind, f-state, f-who, f-text
gap cells: <span aria-hidden="true">+2.0 &#9650;</span><span class="vh">train 2.0 points higher than test</span>
details: howto, decisions, handovers, none open
notes: note-a to note-e, each referenced
about hashes: <li>core: <code>  (12 characters, no title)
== 10. getElementById ids the script asks for: freshness, filters, units, f-kind, f-state, f-who, f-text, f-shown
```

The node run of pages.yml, by hand: the Windows host's node through WSL
interop, put on PATH as `node` for this one command (outside the gate, as
the report did):

```text
$ python -m specfirst.progressgate stale <scored page>
  0 h after the build: {'text': 'Fresh: built 0 h ago; stale after 26 hours', 'cls': 'pill fresh'}
  25 h after the build: {'text': 'Fresh: built 25 h ago; stale after 26 hours', 'cls': 'pill fresh'}
  26 h after the build: {'text': 'Fresh: built 26 h ago; stale after 26 hours', 'cls': 'pill fresh'}
  26 h 1 s after the build: {'text': 'Stale: built 26 h ago; stale after 26 hours', 'cls': 'pill stale'}
  27 h after the build: {'text': 'Stale: built 27 h ago; stale after 26 hours', 'cls': 'pill stale'}
  30 d after the build: {'text': 'Stale: built 720 h ago; stale after 26 hours', 'cls': 'pill stale'}
stale rule by node: 0 problems; planted: a script that never says stale: found
exit 0
$ python -m specfirst.progressgate stale <live page>
  (the same six lines)
stale rule by node: 0 problems; planted: a script that never says stale: found
exit 0
```

`git diff --stat da974f5 188aff3 -- .github PLAN.md standard/schemas
src/specfirst/harness/kept`: empty.

## What holds

1. Phones first: the rule `@media (max-width: 43.75rem)` turns rows into
   cards (unit, kind chip and title on top; then State, Train, Test,
   Train - test, Open, Branches and the rest, each with its `data-label`);
   empty cells leave the card but Train and Test; the header row is hidden
   from sight only; the table box does not scroll there. On a wide screen
   the box scrolls, at most the window's height, under a sticky header. The
   screenshots and the report's widths (390/390, 1280/1280) agree.
2. Themes by tokens and `prefers-color-scheme`; every pair of PAIRS meets
   its minimum in both themes (closest: bar-4 on surface, 3.10:1 light);
   system font stack; `code` for IDs and hashes only; `.num` right-aligned
   in tabular figures; grey page, white surfaces, hairlines, 12 px corners.
3. Header: title; the commit linked to GitHub (12 characters, whole hash
   in its title), committed and built times in `time` elements; the pill
   (green "Fresh", amber "Stale", the rule in the text; with scripts off it
   reads "Turns stale 26 hours after the build").
4. Tiles: counted from progress.json as the amendment says (unit test).
   "with a test round" counts a test round on older code too (the scored
   page: 2, where one row is "scored on test"); the label says so.
5. Overall: the class sums equal an independent sum of progress.json; the
   bars are contiguous, strict first, and end at 100.0; a part at zero draws
   nothing; counts and shares as text beside swatches; with nothing scored
   one line and no SVG. One hue in four lightness steps, ordered by
   contrast in both themes; neighbours differ by about 1.4 to 1.6:1, parted
   by a 2 px gap, the numbers printed.
6. Table: pills with their words, unit hash to 12 with the whole in a
   title, the gap with sign, arrow and a visually hidden sentence (arrow
   aria-hidden), branch, PR, issue search and round file as links. The
   script sets `className`, `hidden` and `textContent` (the label and the
   count line) only: it writes no row (also a unit test).
7. Notes a to e, each referenced; "How to read this page" and the two
   other `details` closed.
8. `:focus-visible` with `--focus` (3:1 or more on page, surface,
   surface-2); each of the four controls has its label; the filter bar is
   `hidden` until the script; `prefers-reduced-motion` honoured; nothing
   animates.
9. CSP as site-1 (both inline blocks hashed); no style attribute, event
   handler, `src`, link, image, `url(` or `@import`; the hrefs are
   navigation; ASCII; the scored page twice in two processes (seed, zone,
   locale, folder): the same bytes.

The data: `roundfiles._outputs` refuses missing, non-dict, non-nested,
boolean, negative, string and float counts; progress.json of main's code
and of site-2's code on the same scored repository are equal but `format`
and `outputs`, so the scores are unchanged. The node stand-in of pages.yml
answers `getElementById("filters")` with null, so the filter part returns
at once and the freshness part runs as before (the run above).

## Findings

1. Not blocking. `progressgate.nojs_problems` and `scripts_off_problems`;
   ADR-040, amendment, decision 7, row "no-JS reading". The check holds less
   than "every row shown and none `hidden` ... each row's state, scores, gap
   and hash as progress.json says, the Overall numbers as text". It reads
   the `hidden` attribute of each `<tr>` only: a `hidden` table, tbody or
   section, or a stylesheet rule that hides the rows until a script shows
   them, passes (probe 8); that is the defect the check names. Scores are
   held by value only ("dev", "sealed", "older code" may go), the gap by its
   magnitude only (`lstrip("-")`: a page with the opposite sign, arrow and
   words passes; the unit test holds `_signed` and `_gap_cell`, not the
   page), and the Overall by the class counts anywhere in the block (shares,
   "Cells right", bar widths and which column the numbers stand under are
   not held; the unit test on the fixed scored page holds two shares, the
   cells right and the bars' ends). Either hold the table's ancestors and
   the stylesheet's hiding rules (only `[hidden]` and the narrow
   `td.empty`), the sign and the qualifiers per row, or narrow the words.
2. Not blocking. `progressgate.contrast_problems`, "no colour outside the
   tokens"; the report's Limits ("a colour written outside the tokens fails
   the check"). The pattern finds hex, `rgb()`/`hsl()` and eight colour
   names directly after a colon: `border: 1px solid silver`, `color: navy`,
   `outline: 2px solid red`, `oklch(...)` and `hwb(...)` pass (probe 8). The
   check does not read which token a rule sets on which background: PAIRS is
   a hand list, so text in `--border` (1.43:1) or `--bar-4` passes; the
   report says this, the amendment's "each pair of colour tokens the
   stylesheet sets on each other (progressgate.PAIRS)" reads as if derived.
   One pair the page uses is not in PAIRS: `--control` on `--page` (the
   filter bar stands in the transparent `.card.flush`), 4.19:1 light, 5.26:1
   dark, so it holds unchecked. Add it, and match colour keywords and
   functions anywhere in a value.
3. Not blocking. `progressgate.card_problems`, "no width beyond a phone".
   It reads `width`/`min-width` in px, rem, em and the first argument of
   `minmax(` only, over the whole stylesheet (not "outside the table's box"
   as the amendment says): `min-width: 120ch`, `repeat(4, 12rem)`,
   `flex: 1 1 30rem` pass, and a later rule that undoes the narrow rule
   (`.units td::before { display: none }`) passes, since the check looks for
   declarations inside the block and does not resolve the cascade. The
   report's measure in a browser is the real evidence (lesson 119); say so
   in the amendment's row, or widen the pattern.
4. Not blocking. `gates.py`, gate "site-2": the card layout check is
   described with "four plants"; `CARD_PLANTS` has five, as the amendment's
   table lists.
5. Not blocking. `progress._about`: request item 6 asks for hashes of 12
   characters with the whole hash in a title. The table and the header do
   it; "The standard" shows core and machine to 12 characters without a
   title, and "How this page was built" the branch tips to 7, without one
   (the whole values are in progress.json).
6. Not blocking for `188aff3`; blocking for a merge of the present tip.
   The branch moved during the review: `37eac08`, `ed806c6` and `8adeb97`
   change progress.py, the template and progressgate.py (the card layout and
   its check, new plants), and ADR-040 has an uncommitted change. Neither
   this review nor the gate on `1ea0837` covers them. A run of the checks in
   the worktree during the review (not used above) built from those commits
   in turn: at `37eac08` and `ed806c6` "card layout" failed on both pages
   ("no rows as grid cards", "no the unit on top"), the template having
   changed before the check. Before the merge: the gate site-2 on the final
   commit, a review pass over `188aff3..` that commit, and the screenshots
   measured again, since the cards changed.

The amendment says truly what the code of `188aff3` does in decisions 2, 4
and 6; its decision 7 table claims more than the checks hold (findings 1
to 3). The page meets the nine items of the request.

Verdict: SIGNED (188aff3)
