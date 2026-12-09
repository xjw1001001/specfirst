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

## Pass 2

Reviewed commit: `35e60b4` (track/site); its code is that of `d10949d`
(`git diff --stat d10949d..35e60b4`: docs/reports/site-2.md and this
file). Range: `git diff 188aff3..35e60b4`: the compact card (a) and the
answers to the findings of pass 1 (b). The pass-1 text committed in
`35e60b4` is the text written (compared byte for byte). One more commit,
`cf7a930` (tiles three to a row on a phone, the notes folded, the card
check again), came after `35e60b4` while this pass ran; it is not reviewed
here. As in pass 1, every result comes from a clone detached at `35e60b4`
(`/tmp/rv/clone2`), the code of `188aff3` exported beside it for the data
comparison.

### What was read

- `git diff 188aff3..35e60b4`: viewer/progress.html (the narrow block, the
  wide `.units th .m` rule), progress.py (`COLUMNS` with the classes c-*,
  the state copy in `_row`, `_gap_cell`, `_about`), progressgate.py
  (`_scored_cells`, `MAY_HIDE`, `overall_totals`, `nojs_problems`,
  `CARD_RULES`, `CARD_CLASS`, `WIDTHS`, `_fixed_rem`, `card_problems`,
  `PAIRS`, `COLOUR_PROPERTIES`, `NOT_COLOURS`, `contrast_problems`, the
  plants), gates.py, tests/unit/test_progress.py, ADR-040 (decision 6,
  decision 7's table and the paragraph under it), docs/reports/site-2.md.
- The screenshots taken at `d10949d` (notes folder, `site-2/`): the
  390 px ones cut into parts at full size (demo light, live dark), and
  the report's measures (cards 148 to 215 px on the demo, 173 to 197 px
  live; 1595 px for the demo's nine cards against about 2890 px before).

### Commands and their output

```text
$ git checkout --quiet 35e60b4 && git log --oneline -1   (in the clone)
35e60b4 site-2: review pass 1 (signed 188aff3); the report: the compact card, the final measures, what pass 1 changed
specfirst from /tmp/rv/clone2/src/specfirst/__init__.py
$ python -m pytest tests/unit/test_progress.py -q -p no:cacheprovider
..............................................................           [100%]
62 passed in 25.43s
exit 0
$ ruff check .
All checks passed!
exit 0
$ python -m specfirst.asciicheck
ASCII check: 1392 files checked, 0 with non-ASCII bytes
exit 0
$ python -m specfirst.progressgate page nojs cards contrast
== page
  build: exit 0: progress: 9 rows (9 not scored); commit 35e60b4c76ce; API available; wrote ...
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
  the checkout's page: build exit 0: progress: 9 rows (9 not scored); commit 35e60b4c76ce; API available; wrote ...
  the scored page: build exit 0: progress: 9 rows (5 not scored, 3 scored on train or dev, 1 scored on test); commit 146a7ba6d326; API available; wrote ...
  the checkout's page: 0 problems
  the scored page: 0 problems
  planted on the scored page: a row hidden until the script shows it: found
  planted on the scored page: a score written by the script: found
  planted on the scored page: the filter bar shown without the script: found
  planted on the scored page: a control without a label: found
  planted on the scored page: the rows' group hidden until a script shows it: found
  planted on the scored page: a rule of the stylesheet that hides the rows: found
  planted on the scored page: the gap with the other sign, arrow and words: found
  planted on the scored page: a sealed score whose split is not named: found
  planted on the scored page: the Overall's columns under each other's headings: found
== cards
  the checkout's page: build exit 0: progress: 9 rows (9 not scored); commit 35e60b4c76ce; API available; wrote ...
  the scored page: build exit 0: progress: 9 rows (5 not scored, 3 scored on train or dev, 1 scored on test); commit 146a7ba6d326; API available; wrote ...
  the checkout's page: 0 problems
  the scored page: 0 problems
  planted on the scored page: no narrow rule: found
  planted on the scored page: a cell without its label: found
  planted on the scored page: a label that is not its column's: found
  planted on the scored page: a table with a fixed minimum width: found
  planted on the scored page: a cell without its role: found
  planted on the scored page: a card whose first line lacks the state: found
  planted on the scored page: Train and Test on lines of their own: found
  planted on the scored page: the open items on two lines: found
  planted on the scored page: the muted cells not last: found
  planted on the scored page: column names removed for screen readers: found
  planted on the scored page: an empty Train left out of its card: found
  planted on the scored page: a cell without its line's class: found
  planted on the scored page: a grid of fixed tracks wider than a phone: found
  planted on the scored page: a width in characters wider than a phone: found
  planted on the scored page: a rule after the narrow block that undoes it: found
== contrast
  build: exit 0: progress: 9 rows (9 not scored); commit 35e60b4c76ce; API available; wrote ...
  light: 23 tokens; the closest pair --bar-4 on --surface, 3.10:1
  dark: 23 tokens; the closest pair --muted on --none-bg, 5.96:1
  the page: 0 problems
  planted on the page: a muted text too light: found
  planted on the page: a dark theme's link too dark: found
  planted on the page: two steps of the bar swapped: found
  planted on the page: a colour outside the tokens: found
  planted on the page: a colour named, in a border: found
  planted on the page: a colour by a function of CSS Color 4: found
exit 0
```

The reviewer's probes (a script in the scratch folder, run from the
clone; pages built at 2026-12-09T06:11:00Z with the API fixtures; arrows
written here as (up) and (down)):

```text
== 1. the pin
pin equal: True ; script unchanged since 188aff3: True
== 2. the pages
scored page twice (seed 9, Pacific/Auckland, C.UTF-8, another folder): True
non-ASCII: False style attributes: 0
== 3. the data: collect() by the code of 188aff3 and of 35e60b4, same repositories
scored repository : progress.json the same bytes: True 14191 bytes
the clone at 35e60b4 : progress.json the same bytes: True 13594 bytes
== 4. each plant, and the problems it raises (baseline: [] for all three checks)
nojs: 9 plants
  a row hidden until the script shows it: 1: ['mod-treatment: the row is hidden without scripts']
  a score written by the script: 1: ["mod-ae-emergence: '80.0%' is not in its row without scripts"]
  the filter bar shown without the script: 1: ['the filter bar is shown without scripts, where its controls do nothing']
  a control without a label: 1: ['a control without a label: <select id="f-kind">']
  the rows' group hidden until a script shows it: 1: ['the table or its box is hidden without scripts: <tbody role="rowgroup" hidden>']
  a rule of the stylesheet that hides the rows: 1: ["a rule of the stylesheet hides '.units tbody tr'"]
  the gap with the other sign, arrow and words: 2: ["tfl-ae-summary: '+2.0 (up)' is not in its row ...", "tfl-ae-summary: 'train 2.0 points higher than test' is not in its row ..."]
  a sealed score whose split is not named: 1: ["tfl-ae-summary: 'sealed' is not in its row without scripts"]
  the Overall's columns under each other's headings: 10: ["Overall, Train or dev: 'strict 10 (62.5%)' is not printed under it", ...]
cards: 15 plants
  no narrow rule: 1: ['no rule @media (max-width: 43.75rem): on a phone the table stays a table']
  a cell without its label: 1: ['mod-treatment: cell 2 has no data-label']
  a label that is not its column's: 1: ["mod-treatment: cell 3 says 'Test', its column is 'Train'"]
  a table with a fixed minimum width: 2: ["'.units {min-width: 60rem}': a fixed width beyond a phone (20rem)", 'rules after @media (max-width: 43.75rem) that may undo it: .units']
  a cell without its role: 1: ['mod-treatment: a row or cell without its role']
  a card whose first line lacks the state: 1: ["mod-treatment: the first line of the card does not hold the row's state"]
  Train and Test on lines of their own: 2: ['... no Train and Test side by side (.units td.c-score {order: 2; flex: 1 1 0})', '... no the gap beside the scores (.units td.c-gap {order: 2; flex: 1 1 0})']
  the open items on two lines: 1: ['... no the open items on one line (.units td.c-open br {display: none})']
  the muted cells not last: 1: ['... no a muted last line (.units td.c-meta {order: 6; color: var(--muted)})']
  column names removed for screen readers: 1: ["... '.units td.c-meta::before' takes a column's name from screen readers too; hide it from sight only"]
  an empty Train left out of its card: 1: ['mod-treatment: the cell Train is left out of the card']
  a cell without its line's class: 1: ["mod-treatment: cell 6 without its line's class c-open"]
  a grid of fixed tracks wider than a phone: 1: ["'.tiles {grid-template-columns: repeat(4, 12rem)}': a fixed width beyond a phone (20rem)"]
  a width in characters wider than a phone: 1: ["'.overall {min-width: 120ch}': a fixed width beyond a phone (20rem)"]
  a rule after the narrow block that undoes it: 1: ['rules after @media (max-width: 43.75rem) that may undo it: .units tbody tr']
contrast: 6 plants
  a muted text too light: 4: ['light: --muted on --page is 2.28:1, under 4.5:1', ...]
  a dark theme's link too dark: 3: ['dark: --link on --page is 2.87:1, under 4.5:1', ...]
  two steps of the bar swapped: 1: ["light: the bar's classes are not ordered by contrast, strict first (11.01, 4.50, 6.88, 3.10)"]
  a colour outside the tokens: 1: ['a colour outside the tokens: #777777']
  a colour named, in a border: 1: ["a colour outside the tokens: '.tile {border: 1px solid silver}'"]
  a colour by a function of CSS Color 4: 2: ['a colour outside the tokens: oklch(', "... '.tile {outline: 2px solid oklch(0.6 0.1 250)}'"]
== 5. real defects of the kinds the checks name (scored page)
no-JS reading:
  the units' section hidden (attribute after aria-labelledby): PASSES []
  the units' section hidden (attribute first): PASSES []
  <main hidden>: PASSES []
  the table in a closed details: PASSES []
  rows hidden, written display:none without a space: PASSES []
  rows clipped out of sight (the .vh pattern on the tbody): PASSES []
  content-visibility: hidden on the tbody: found ["a rule of the stylesheet hides '.units tbody'"]
  the State cell hidden on a wide screen too (a MAY_HIDE selector outside the narrow block): PASSES []
  empty cells hidden on a wide screen too: PASSES []
  the wide rule that hides the state copy removed (state twice on a wide screen): PASSES []
card layout:
  the wide rule that hides the state copy removed: PASSES []
  #units tbody tr { display: table-row } after the narrow block: PASSES []
  .units tbody tr { display: table-row !important } before the narrow block: PASSES []
  .wrap { padding-left: 25rem }: PASSES []
  .tiles { width: 100vw; padding: 0 2rem }: PASSES []
  .tiles { grid: auto / repeat(4, 12rem) }: PASSES []
  .units td::before { display: none } outside the narrow block, before it: PASSES []
contrast:
  .tile { border-top-color: silver; }: PASSES []
  .tile { border-inline-start: 2px solid navy; }: PASSES []
  html { scrollbar-color: gray white; }: PASSES []
  a { -webkit-tap-highlight-color: red; }: PASSES []
  .tile { color: CanvasText; }: found
  .tile { border-top: 1px solid red; }: found
== 6. false positives on sound rules
  .tile { text-decoration: underline wavy var(--link); }: found
  .tile { border: 1px groove var(--border); }: found
  .tile { background: linear-gradient(var(--surface), var(--surface-2)); }: found
  a { text-decoration: underline from-font; }: found
  .tile { box-shadow: 0 1px 2px var(--border), inset 0 0 0 1px var(--border); }: PASSES []
  .grid2 { min-width: min(100%, 30rem); }: found
  .grid2 { grid-template-columns: repeat(auto-fit, minmax(min(22rem, 100%), 1fr)); }: found
  .grid2 { width: clamp(12rem, 50%, 40rem); }: found
  .field { flex: 1 1 22rem; }: found
  @media (min-width: 60rem) { .grid2 { grid-template-columns: 1fr 24rem; } }: found
  @media (min-width: 60rem) { .units tbody th { min-width: 22rem; } }: found (width, and a rule after the narrow block)
  summary::-webkit-details-marker { display: none; }: found
  @media print { .filters { display: none; } }: found
== 7. a card's markup and text
tfl-ae-summary: <th scope="row" role="rowheader"><code>tfl-ae-summary</code> <span class="chip">table family</span> <span class="pill st-test m"><span class="vh">State: </span>scored on test</span><span class="title">...</span></th><td role="cell" class="c-state" data-label="State">...
Open cell textContent: 'backlog 0issues 1'
the rowheader's text (narrow, copy shown): 'tfl-ae-summary table family State: scored on testSummary table of adverse events'
the rowheader's text (wide, copy hidden): 'tfl-ae-summary table family Summary table of adverse events'
cells per row and the state cell's index: 11 [1]
aria-colindex anywhere: False
```

### What holds

- The data: (a) and (b) change no number. `collect()` by the code of
  `188aff3` and of `35e60b4` writes the same progress.json bytes, on the
  scored repository and on the checkout; the script and its pin are those
  of pass 1; the scored page is the same bytes in two processes; ASCII, no
  style attribute (the CSP is unchanged).
- Each of the 15 new plants fails its check for its own reason (section
  4): the problem it raises names the defect planted, and nothing else.
- The card, line by line, against the coordinating session's words (the
  markup, the stylesheet and the screenshots at 390 px):
  - line 1, the unit ID, the kind tag and the state pill: yes; when they
    do not fit the pill goes to the next line (mod-ae-emergence,
    tfl-demographics, tfl-vitals-by-visit on the demo);
  - line 2, the title: yes (`.title` is a block in the unit's cell);
  - line 3, Train and Test side by side, each value with its small note,
    and the gap when there is one: yes (`flex: 1 1 0`, thirds or halves);
    the gap's label breaks inside its third ("Train -" over "test +2.0
    (up)") on the demo;
  - Open and Branches: the open items are one line ("backlog 0 | issues
    0", a hairline in place of the middle dot); Branches joins that line
    only when it fits: on the live page, where every card has
    track/catalog4, "Branches track/catalog4 no pull request" is a line of
    its own on every card (finding P2-5);
  - the muted last line (contributors, newest round, unit hash, in that
    order rather than the request's): yes; it wraps the hash to a second
    line when the newest round is shown; with all three empty no cell is
    shown and the zero-height break adds nothing (no `row-gap`);
  - empty cells are left out, Train and Test always show (held by the
    card check); a card is about half its old height (the report: 1595
    against about 2890 px for the demo's nine).
- The state copy is announced once per layout: on a wide screen the copy
  is `display: none` (`.units th .m`, outside the narrow block), on a card
  the State cell is (`.units td.c-state`), so each layout has one state in
  the accessibility tree, the card's named "State: ...". Only the card's
  half is held by a check (finding P2-1).
- Accessible names on a card: the unit's cell, as the row header, reads
  unit, kind, "State: ..." and the title; every other cell begins with its
  column's name from `data-label` (`::before`), shown beside the scores,
  the branches and the confirmed defaults, and clipped from sight but kept
  on the open items and the last line; the gap reads its sentence, the
  arrow being `aria-hidden`.
- Findings 1 to 5 of pass 1 are answered: the no-JS check now holds the
  qualifiers, the gap's sign, arrow and words, a hidden rows' group or box,
  the stylesheet's hiding rules and the Overall per column; the colour
  check finds colour functions and colour words in the properties it
  lists, and PAIRS has `--control` on `--page`; the width check reads
  widths, flex bases and grid tracks in px, rem, em and ch; the gates.py
  texts give 9, 15 and 6 plants, as the lists hold; core, machine and the
  branch tips are shown to 12 characters with the whole in a `title`. The
  report's Limits now say what the colour and cascade checks leave out.

### Findings

- P2-1. Not blocking. progressgate, `MAY_HIDE` and `CARD_RULES`: the two
  places of the state are held on the card's side only. Removing the wide
  rule `.units th .m { display: none; }` (the state shown and read twice
  on a wide screen) passes the no-JS and card checks; so does
  `.units td.c-state { display: none; }` or `.units td.empty { display:
  none; }` outside the narrow block (the State column empty on a wide
  screen, where its copy is hidden too; the wide table's cells shifted),
  since `MAY_HIDE` allows those selectors in any block. Hold the wide rule
  outside the narrow block, and the `MAY_HIDE` entries `.units td.c-state`
  and `.units td.empty` inside it only.
- P2-2. Not blocking. `nojs_problems`, "no row, table or box hidden" and
  "no rule that hides anything but MAY_HIDE": the search for `hidden`
  starts inside the section's own tag, so `hidden` on the section itself
  (before or after `aria-labelledby`), on `<main>`, or a closed `details`
  around the table box passes; `_HIDES` matches "display: none" with the
  space the template writes, so `display:none` passes; the clipping
  pattern of `.vh` put on the tbody passes. Search from `<main>` (or every
  ancestor of `#units`), read each declaration as property and value
  without regard to spaces, or say in the amendment that the check reads
  attributes and those spellings only.
- P2-3. Not blocking. The widened checks, both ways. They refuse sound
  rules (fail closed; none is in the stylesheet now, the cost is an edit
  of the check later): the width check reads every rule whatever its media
  query, so a wide-only `@media (min-width: ...)` rule with a track over
  20 rem fails, as do `min(100%, 30rem)`, `clamp(12rem, 50%, 40rem)`,
  `minmax(min(22rem, 100%), 1fr)` (the usual guard against overflow) and
  `flex: 1 1 22rem`; the colour check refuses non-colour words it does not
  list (`wavy`, `groove`, `from-font`, a `linear-gradient()` of tokens);
  the hiding check refuses `summary::-webkit-details-marker` and a print
  rule. And defects of their kind still pass: a rule after the narrow
  block whose selector names the table by `#units` (the test looks for
  `.units` or `.tablebox`), an `!important` rule before it, `padding-left:
  25rem`, `width: 100vw` with padding, the `grid` shorthand; a colour word
  in a property outside `COLOUR_PROPERTIES` (`border-top-color`,
  `border-inline-start`, `scrollbar-color`, `-webkit-tap-highlight-color`).
  The report's Limits say the last; the amendment's "no colour outside the
  tokens in any form ... a word in a property that takes a colour" reads
  wider than the list. Skip rules inside `@media (min-width: ...)`, take
  the first argument of `min()`, `clamp()` and of a `minmax()` holding
  one, or narrow the words.
- P2-4. Not blocking. Accessibility of a card's columns. On a card the
  State cell and every empty cell are `display: none`, so they leave the
  accessibility tree; an ARIA table numbers its columns by the cells
  present, so each later cell falls under the header of the column before
  it (Train under "State") when a screen reader moves through the table by
  column. Each cell still begins with its own column's name, so no value
  is unnamed, but the header the reader adds is wrong. `aria-colindex` on
  the header and body cells pins them. This follows from how browsers
  build ARIA tables; it was not tried with a screen reader. A nit beside
  it: on a card the `<br>` of the open items is `display: none` and
  nothing parts "backlog 0" from "issues 0" in the text ("backlog 0issues
  1" as textContent, and likely in the accessible text); a space before the
  `<br>` fixes it.
- P2-5. Not blocking; for the coordinating session. "One line for Open
  and Branches" holds only when they fit at 390 px: on the live page every
  card with a branch shows Branches on its own line (live-390-dark). The
  muted line comes in the order contributors, newest round, hash (the
  amendment's order; the request named the newest round first).
- P2-6. Not blocking. `nojs_problems` computes the share of "Cells right"
  as `Fraction(right, cells)` without a guard: a column whose rounds have
  outputs in gold but no gold cells (every cell waits) raises
  ZeroDivisionError in the check, where the page prints "-".
- P2-7. Not blocking for `35e60b4`; for the merge. `cf7a930` changes
  progress.py, the template, progressgate.py and gates.py after
  `35e60b4`; neither this pass nor the gate queued on `d10949d` covers it.

The amendment's decision 6 says truly what the card is and does (but
P2-5's "with the branches" when they fit). Its decision 7 table says more
than the checks hold in P2-1 to P2-3; the report's Limits say part of it.
(a) and (b) change neither the data nor progress.json.

Verdict: SIGNED (35e60b4)

## Pass 3

Reviewed commit: `40d469b` (track/site); its code is that of `3c1ba4d`
(`git diff --stat 3c1ba4d..40d469b`: ADR-040, docs/lessons.md,
docs/reports/site-2.md, docs/state/base.md). Range: `git diff
35e60b4..40d469b`: the phone's tiles and folds (`cf7a930`, a), the answers
to the findings of pass 2 (`3c1ba4d`, b), the docs (`40d469b`, c); `48f41e4`
commits the pass-2 text, the same bytes as written (compared with `cmp`).
Every result below comes from a clone detached at `40d469b`
(`/tmp/rv/clone3`), the code of `35e60b4` exported beside it for the data
comparison. Two commits came on track/site after `40d469b` (`f8bbdbf`, a
merge of main, and `e064a01`); they are not reviewed here.

### What was read

- `git diff 35e60b4..40d469b`: progress.py (`_note` with class `nm`,
  `_fold`, `_row` with `aria-colindex` and the space before the `<br>`,
  `COLUMNS` with `c-new`, `_table`'s two forms of the notes, `_about`'s
  two blocks and their folds), viewer/progress.html (`.fold` outside the
  narrow block; in it the tiles, `.wide, .nm`, `.fold`, `c-new`, `nowrap`
  on the column names), progressgate.py (`WIDE_HIDES`, `PHONE_HIDES`,
  `MAY_CLIP`, `open_elements`, the new parts of `nojs_problems`,
  `without_blocks`, `FOLDS`, `fold_problems`, `_font_rem`, `WIDTHS`,
  `_fixed_rem` with `min()` and `clamp()`, the vw, `!important` and
  later-rule tests, the `aria-colindex` tests, `COLOUR_PROPERTIES`,
  `NOT_COLOURS`, the guard on "Cells right", the 19 new plants), gates.py,
  ADR-040 (decisions 6 and 7), lesson 122, docs/reports/site-2.md (the
  tiles and folds, the measures, "Review pass 2 and what changed", the
  Limits), docs/state/base.md. tests/unit/test_progress.py is unchanged in
  the range; its plant tests run over the three plant lists, so they take
  the new plants in.
- The screenshots at `3c1ba4d` (notes folder, `site-2/3c1ba4d/`): the
  demo's 390 px light page cut into parts at full size, the live page's
  last cards and folds, against the old `d10949d` ones (`site-2/`).

### Commands and their output

```text
$ git checkout --quiet 40d469b && git log --oneline -1   (in the clone)
40d469b site-2: the amendment, report, lesson 122 and state for the phone's folds and tiles and review pass 2
specfirst from /tmp/rv/clone3/src/specfirst/__init__.py
$ python -m pytest tests/unit/test_progress.py -q -p no:cacheprovider
..............................................................           [100%]
62 passed in 23.39s
exit 0
$ ruff check .
All checks passed!
exit 0
$ python -m specfirst.asciicheck
ASCII check: 1392 files checked, 0 with non-ASCII bytes
exit 0
$ python -m specfirst.progressgate page nojs cards contrast
== page
  build: exit 0: progress: 9 rows (9 not scored); commit 40d469b8bd6c; API available; wrote ...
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
  the checkout's page: build exit 0: progress: 9 rows (9 not scored); commit 40d469b8bd6c; API available; wrote ...
  the scored page: build exit 0: progress: 9 rows (5 not scored, 3 scored on train or dev, 1 scored on test); commit 2356e3702b29; API available; wrote ...
  the checkout's page: 0 problems
  the scored page: 0 problems
  planted on the scored page: a row hidden until the script shows it: found
  planted on the scored page: a score written by the script: found
  planted on the scored page: the filter bar shown without the script: found
  planted on the scored page: a control without a label: found
  planted on the scored page: the rows' group hidden until a script shows it: found
  planted on the scored page: a rule of the stylesheet that hides the rows: found
  planted on the scored page: the gap with the other sign, arrow and words: found
  planted on the scored page: a sealed score whose split is not named: found
  planted on the scored page: the Overall's columns under each other's headings: found
  planted on the scored page: the units' section hidden: found
  planted on the scored page: the table inside a closed details element: found
  planted on the scored page: a rule that hides the rows, without spaces: found
  planted on the scored page: the rows clipped to nothing: found
== cards
  the checkout's page: build exit 0: progress: 9 rows (9 not scored); commit 40d469b8bd6c; API available; wrote ...
  the scored page: build exit 0: progress: 9 rows (5 not scored, 3 scored on train or dev, 1 scored on test); commit 2356e3702b29; API available; wrote ...
  the checkout's page: 0 problems
  the scored page: 0 problems
  planted on the scored page: no narrow rule: found
  planted on the scored page: a cell without its label: found
  planted on the scored page: a label that is not its column's: found
  planted on the scored page: a table with a fixed minimum width: found
  planted on the scored page: a cell without its role: found
  planted on the scored page: a card whose first line lacks the state: found
  planted on the scored page: Train and Test on lines of their own: found
  planted on the scored page: the open items on two lines: found
  planted on the scored page: the muted cells not last: found
  planted on the scored page: column names removed for screen readers: found
  planted on the scored page: an empty Train left out of its card: found
  planted on the scored page: a cell without its line's class: found
  planted on the scored page: a grid of fixed tracks wider than a phone: found
  planted on the scored page: a width in characters wider than a phone: found
  planted on the scored page: a rule after the narrow block that undoes it: found
  planted on the scored page: no fold for the standard: found
  planted on the scored page: the notes' fold open by default: found
  planted on the scored page: a note left out of the notes' fold: found
  planted on the scored page: the wide blocks shown on a phone beside their folds: found
  planted on the scored page: the tiles without their phone rule: found
  planted on the scored page: the tiles' numbers as large as on a wide screen: found
  planted on the scored page: the state's copy shown on a wide screen too: found
  planted on the scored page: the State column hidden on a wide screen too: found
  planted on the scored page: the newest round not first on the last line: found
  planted on the scored page: a cell without its column's number: found
  planted on the scored page: a padding wider than a phone: found
  planted on the scored page: a width in vw: found
  planted on the scored page: a rule before the narrow block with !important: found
  planted on the scored page: a rule after the narrow block that names the table by its id: found
== contrast
  build: exit 0: progress: 9 rows (9 not scored); commit 40d469b8bd6c; API available; wrote ...
  light: 23 tokens; the closest pair --bar-4 on --surface, 3.10:1
  dark: 23 tokens; the closest pair --muted on --none-bg, 5.96:1
  the page: 0 problems
  planted on the page: a muted text too light: found
  planted on the page: a dark theme's link too dark: found
  planted on the page: two steps of the bar swapped: found
  planted on the page: a colour outside the tokens: found
  planted on the page: a colour named, in a border: found
  planted on the page: a colour by a function of CSS Color 4: found
  planted on the page: a colour named in a longhand of a border: found
exit 0
```

The reviewer's probes (scripts in the scratch folder, run from the clone;
pages built at 2026-12-09T08:00:00Z with the API fixtures; each new plant
with every problem it raises; abridged where marked):

```text
== 1. the pin
pin equal: True ; script unchanged since 188aff3: True
== 2. the pages
scored page twice (seed 9, Pacific/Auckland, C.UTF-8, another folder): True
non-ASCII: False style attributes: 0
== 3. the data: collect() by the code of 35e60b4 and of 40d469b, same repositories
scored repository : progress.json the same bytes: True 14191 bytes
the clone at 40d469b : progress.json the same bytes: True 13593 bytes
written progress.json equals collect(): True
== 4. baseline and each new plant's problems (all of them)
baseline nojs: [] cards: [] contrast: []
live nojs: [] cards: [] contrast: []
nojs | the units' section hidden: 1: the table is inside an element hidden or closed: <section class="card flush" aria-labelledby="h-uni
nojs | the table inside a closed details element: 1: the table is inside an element hidden or closed: <details>
nojs | a rule that hides the rows, without spaces: 1: a rule of the stylesheet hides '.units tbody'
nojs | the rows clipped to nothing: 1: a <tbody> of the table clipped to nothing (class vh)
cards | no fold for the standard: 1: no fold 'The standard' for a phone
cards | the notes' fold open by default: 1: the fold 'Notes' is open by default
cards | a note left out of the notes' fold: 1: the fold 'Notes' does not hold the text of its wide form
cards | the wide blocks shown on a phone beside their folds: 1: ...: no the wide blocks giving way to their folds (.wide {display: none})
cards | the tiles without their phone rule: 1: ...: no three tiles to a row (.tiles {grid-template-columns: repeat(3, minmax(0, 1fr))})
cards | the tiles' numbers as large as on a wide screen: 1: ...: .tile .n not smaller than on a wide screen (None rem against 1.875 rem)
cards | the state's copy shown on a wide screen too: 1: '.units th .m' is not hidden on a wide screen
cards | the State column hidden on a wide screen too: 1: '.units td.c-state' is hidden on a wide screen, not on a phone only
cards | the newest round not first on the last line: 1: ...: no the newest round first on the last line (.units td.c-meta.c-new {order: 6})
cards | a cell without its column's number: 1: mod-treatment: a cell without its column's number (aria-colindex)
cards | a padding wider than a phone: 1: '.overall {padding-left: 25rem}': a fixed width beyond a phone (20rem)
cards | a width in vw: 1: '.overall {width: 100vw}': a width in vw, which counts the scroll bar and not the padding
cards | a rule before the narrow block with !important: 1: '.units tbody tr {display: table-row !important}': !important can undo the narrow rule from anywhere
cards | a rule after the narrow block that names the table by its id: 1: rules after @media (max-width: 43.75rem) that may undo it: #units tr
contrast | a colour named in a longhand of a border: 1: a colour outside the tokens: '.tile {border-inline-start: 2px solid teal}'
(every plant of the three lists changes the page; none raises)
== 5. ids, links, folds (the same on the live page)
scored ids: 20 duplicates: []
scored in-page links: note-a 2, note-b 1, note-c 1, note-d 1, note-e 1; missing targets: []
scored aria references missing: []
scored folds: 3 ['Notes', 'The standard', 'How this page was built'] ids inside folds: [[], [], []]
scored sup markers: 6, all <sup class="nm">
scored wide elements: ['<ol class="notes wide" type="a">', '<div class="grid2 wide">']
scored #note-a..#note-e: target in a wide block; links outside .nm: 0
@media preludes: dark, (max-width: 43.75rem), reduced motion (no print rule)
== 6. aria-colindex
header: 1 Unit, 2 State, 3 Train, 4 Test, 5 Train - test, 6 Open, 7 Branches, 8 Confirmed, 9 Contributors, 10 Newest round, 11 Unit hash
every row, both pages: th 1, td 2..11 in column order: True (18 rows)
hidden on a card (scored): ['2', '5', '7', '8', '10'] ... ['2', '7', '8'] (the State cell and the empty ones)
aria-colcount on the table: False
Open cell textContent: 'backlog 0 issues 1'
```

The pass-2 probes again, on this commit (abridged):

```text
no-JS: <section hidden> (either place), <main hidden>, the table in a closed details,
  display:none without a space, the .vh clip on the tbody, content-visibility: hidden: found
cards: the wide .units th .m rule removed; #units tbody tr after the narrow block;
  !important before it; padding-left: 25rem; width: 100vw; grid: auto / repeat(4, 12rem): found
contrast: border-top-color: silver; border-inline-start: ... navy; scrollbar-color: gray white;
  -webkit-tap-highlight-color: red; color: CanvasText; border-top: ... red: found
sound rules that now pass: wavy, groove, from-font, box-shadow of tokens, min(100%, 30rem),
  minmax(min(22rem, 100%), 1fr), clamp(12rem, 50%, 40rem), flex: 1 1 22rem,
  @media (min-width: 60rem) { .grid2 {grid-template-columns: 1fr 24rem} }
still refused: linear-gradient() of tokens (the Limits say so);
  @media (min-width: 60rem) { .units tbody th {min-width: 22rem} } after the narrow block (the later-rule test);
  summary::-webkit-details-marker { display: none }; @media print { .filters { display: none } } (no-JS check)
```

New probes of the new rules ("PASSES" is a defect or a sound rule the
checks do not see; "found" is a problem raised; no-JS, card and contrast
checks together):

```text
misses
  a fold hidden by its attribute (<details class="card fold" hidden>): PASSES
  a fold's content inside a <div hidden>: PASSES
  the notes' fold holding the wide list with its ids (each note id twice): PASSES
  a note marker without class nm (a link to a target a phone hides): PASSES
  .wide { display: block } at the end of the narrow block: PASSES
  div.grid2 { display: grid } before the narrow block (more specific than .wide): PASSES
  .tiles { grid-template-columns: 1fr } at the end of the narrow block: PASSES
  .tiles .n { font-size: 2.5rem } at the end of the narrow block: PASSES
  details.fold { display: none } at the end of the narrow block: found
  the section in a closed <dialog>; aria-hidden="true" on the section: PASSES
  ! important (with a space); !IMPORTANT: PASSES
  [role="row"] { display: table-row } or main * { display: revert } after the narrow block: PASSES
  width: 100dvw; min-width: 100vmax: PASSES
false positives
  <caption class="vh"> in the table (a sound pattern): found
  .tile { clip-path: inset(0 round 8px) }; .tile { clip-path: none }: found
  width: 50vw; width: min(30rem, 90vw): found
  .units tbody tr { display: flex !important } inside the narrow block: found
  td in a later reduced-motion rule; .foot td after the narrow block: found
  margin: 12rem auto 0; an open details around the table: PASSES (right)
```

The cards measured in a browser, by hand, outside the gate: a script of
the reviewer's (node for Windows driving Chrome 158 headless through its
DevTools protocol, a profile in the scratch folder) on the scored page
built above, at each width with mobile emulation under 700 px. "plain" is
the page; "gap12" the same with tfl-vitals-by-visit's gap made "-12.5
(down)"; "wrap" the same with `white-space: nowrap` taken out of
`.units td::before` and the CSP's style hash written again. "doc" is the
document's scrollWidth/clientWidth; "gap" the gap cell's
scrollWidth/clientWidth; "right" the gap cell's right edge, the card's
content edge and the card's border, in px:

```text
page   width  doc        gap      right (cell / content / border)
plain  320    324/320    112/75   287 / 287 / 304
plain  360    360/360    112/89   327 / 327 / 344
plain  390    390/390    112/99   357 / 357 / 374
gap12  320    332/320    119/75
gap12  360    360/360    119/89
gap12  390    390/390    119/99
wrap   320    320/320    75/75
wrap   360    360/360    89/89
wrap   390    390/390    99/99
plain  700    700/700    folds shown (60 px each), .wide and .nm display none, tiles in 3 rows
plain  701    701/701    folds display none, the wide blocks shown
plain  1280   1280/1280  height 2428 (as at d10949d), folds display none, tiles in one row
```

### What holds

- The data: (a), (b) and (c) change no number. `collect()` by the code of
  `35e60b4` and of `40d469b` writes the same progress.json bytes on the
  scored repository and on the checkout, and the build writes what
  `collect()` gives; progress.py's changes are markup only. The script and
  its pin are those of pass 1; the scored page is the same bytes in two
  processes; ASCII, no style attribute.
- Each of the 19 new plants (4 no-JS, 14 card, 1 contrast) raises one
  problem, and it names the defect planted. The gates.py texts give 13, 29
  and 7 plants, as the lists hold; the plant tests read the lists.
- The request (a), at 390 px: the seven tiles stand three to a row in
  three short rows (3, 3, 1), the number at 1.375 rem and the label at
  0.75 rem (1.875 and 0.8125 on a wide screen); the notes, "The standard"
  and "How this page was built" are closed `details`, one line each (60 px
  in Chrome), in the place of their wide forms, which a phone does not
  show. At 1280 px the page is as before: the only new rule outside the
  narrow block is `.fold { display: none; }` (and `.fold` added to two
  font rules), the heights are those of `d10949d` (2230 and 2428), the
  folds are `display: none` and the wide blocks shown. The switch is at
  700 px and 701 px exactly, both forms in the same media query.
- Scripts off: a `details` opens without a script; the folds hold the
  same text as their wide forms (held by the card check), and the script,
  unchanged since `188aff3`, does not know them.
- Read once per layout: in each layout one form is `display: none`, so it
  is out of the accessibility tree and out of find-in-page; no id is twice
  in the page (the folds hold none); the six note links all sit in
  `<sup class="nm">`, which a phone hides where their targets fold, so no
  link on a phone leads to a hidden note. The notes name their columns in
  their text ("Train, Test: ...", "Open: ..."), so they read on a phone
  without the letters.
- `aria-colindex` is right: the header numbers 1 to 11 in the order of
  `COLUMNS`, every row's header cell 1 and its cells 2 to 11 in the same
  order, on both pages; the cells a card hides (State, the empty ones)
  keep their numbers, so the cells shown stay under their own headers.
  The open items read "backlog 0 issues 1"; the newest round comes first
  on the last line (screenshots); "Cells right" with no cells expects
  "-", as `_share` prints.
- P2-1 to P2-6 are answered as the report says, checked by the pass-2
  probes again above, but for two false alarms of P2-3 that remain (P3-4).

### Findings

- P3-1. Not blocking for `40d469b`; to fix before the merge. The
  template's narrow block, `.units td::before { ... white-space: nowrap;
  ... }` (new in `3c1ba4d`): with the column name kept on one line,
  "Train - test +2.0 (up)" has no break left, and the gap cell, a third of
  its line with `min-width: 0`, is 112 px of content in a box of 99 px at
  390 px, 89 at 360 and 75 at 320. At 390 px the arrow ends 13 px past the
  cell, inside the card's padding (the report's own screenshot shows it at
  the card's edge); at 360 px it lies on the card's border; at 320 px it
  passes the window and the page scrolls sideways (doc 324/320; 332/320
  with a gap of "-12.5 (down)"), against "nothing scrolls sideways" in the
  amendment and the 20 rem the card check takes as the narrowest phone.
  With the label free to wrap, as at `d10949d`, the cell fits at all three
  widths and the page is 320/320. No check renders, so the gate passes;
  the report measured 390 and 1280 px only (lesson 119 asks for each
  width). Let the gap's label wrap (no `nowrap` on `td.c-gap::before`),
  or give the gap its own line, and measure at 360 and 320 px as well.
- P3-2. Not blocking. `fold_problems` holds that each fold is present,
  closed and holds its text, not that it can be seen or that it is
  without ids: `<details class="card fold" hidden>` (which `[hidden] {
  display: none !important }` hides on a phone, where the wide form is
  hidden too) and a fold's content inside `<div hidden>` pass every check;
  a fold that keeps its wide form's ids (each `note-x` twice) passes,
  though the docstring and the report say "without ids"; a note marker
  without class `nm` (a link a phone shows to a note it hides) passes. The
  page has none of these today. Refuse `hidden` on and in a fold and any
  `id=` in it, and every `href="#note-` outside a `<sup class="nm">`.
- P3-3. Not blocking. The cascade inside the narrow block: `CARD_RULES`
  and the tile and fold rules are held as present, not as winning. A later
  rule in the same block (`.wide { display: block }`, `.tiles {
  grid-template-columns: 1fr }`, `.tiles .n { font-size: 2.5rem }`) or a
  more specific rule before it (`div.grid2 { display: grid }`) undoes one
  and passes. The Limits name "a more specific rule before it" only; add
  the later rule in the block, or hold that no later rule of the block
  sets the same property on the same selector.
- P3-4. Not blocking. The new rules, both ways, in small forms. Misses:
  `! important` with a space and `!IMPORTANT` (both valid CSS); a later
  rule that names the rows by `[role="row"]` or `main *`; `100dvw` and
  `100vmax`; a `<dialog>` around the table, and `aria-hidden="true"` on
  the section (a screen reader would lose the table). False alarms: a
  visually hidden `<caption class="vh">` (a sound pattern for the table's
  name) and any `clip-path`, even `none` or a rounded `inset()`; `50vw`
  and `min(30rem, 90vw)`; `!important` inside the narrow block; a later
  rule that names `td` anywhere (a reduced-motion rule, `.foot td`). Still
  from P2-3: `summary::-webkit-details-marker { display: none }` and a
  print rule that hides the filters fail the no-JS check; the report's
  answer to P2-3 ("fewer false alarms (wide-only and print rules ...)")
  holds for the width check, not for that one.
- P3-5. Nit. With `aria-colindex` and cells out of the accessibility tree
  on a card, `aria-colcount="11"` on the table would state the number of
  columns; ARIA asks for it when not all columns are present. Not tried
  with a screen reader.
- P3-6. Nits in the docs: the report's table of heights says "the four
  folds" (three: Notes, The standard, How this page was built; "How to
  read this page" was closed before); ADR-040 decision 6 has a new prose
  line of 99 characters.

The amendment's decisions 6 and 7 say truly what the folds, tiles, column
numbers and checks are and do, but for "nothing scrolls sideways" under
390 px (P3-1) and the holds of P3-2 and P3-3. (a), (b) and (c) change
neither the data nor progress.json.

Verdict: SIGNED (40d469b)

## Pass 4

Reviewed commit: `add5d03` (track/site); its code is that of `c4e03a8`
(`git diff --stat c4e03a8..add5d03`: ADR-040, docs/reports/site-2.md and
this file). Range: `git diff 40d469b..add5d03`: the merge of main with
read-1d (`f8bbdbf`, a), roundfiles after read-1d's review P2-N3
(`e064a01`, b), the scored copy's freeze tags and the answers to pass 3
(`b35ce42`, `10ec8ac`, `c4e03a8`, c), the docs (`3e508d1`, `add5d03`, d);
`f6ff519` commits the pass-3 text, the same bytes as written. Every
result below comes from a clone detached at `add5d03` (`/tmp/rv/clone4`),
the code of `40d469b` and of `e064a01` exported beside it for the data
comparisons.

### What was read

- `git diff 40d469b..add5d03` for site-2's files: progress.py
  (`aria-colcount`), viewer/progress.html (the gap's name above its
  value, `nowrap` gone from the column names), progressgate.py (the
  `aria-hidden`, `dialog`, `caption` and clip changes of `nojs_problems`;
  `fold_problems`' hidden, ids and note-letter rules; the one-line rule
  for column names; viewport units; `!important` in any spelling;
  `[role` after the narrow block; `aria-colcount`; `_round`'s freeze tag;
  the seven new plants), roundfiles.py (`NOTES`, `is_note`, `parse` with
  `_shown`), gates.py, tests/unit/test_progress.py, ADR-040 (decisions 6
  and 7), docs/reports/site-2.md (the measure at four widths, "The merge
  of main (read-1d) and the round reader", "Review pass 3 and what
  changed", Limits), docs/lessons.md.
- The merge: `git show --cc f8bbdbf` (one resolution, docs/lessons.md),
  what it took from each parent (below); from main, the parts that read
  docs/rounds/ (`roundcheck.committed_problems`, `shown_path`, NOTE),
  `rounds.content_problems`, docs/rounds/README.md, and read-1d's review
  P2-N3.
- The screenshots at `c4e03a8` (notes folder, `site-2/c4e03a8/`): the
  demo's last cards at 320 and 360 px, cut at full size.

### Commands and their output

```text
$ git checkout --quiet add5d03 && git log --oneline -1   (in the clone)
add5d03 site-2: ADR-040, a line wrapped
specfirst from /tmp/rv/clone4/src/specfirst/__init__.py
$ python -m pytest tests/unit/test_progress.py -q -p no:cacheprovider
.....................................................................    [100%]
69 passed in 37.73s
exit 0
$ python -m pytest tests/unit/test_schemas.py -q -p no:cacheprovider
160 passed in 7.39s
$ ruff check .
All checks passed!
exit 0
$ python -m specfirst.asciicheck
ASCII check: 1402 files checked, 0 with non-ASCII bytes
exit 0
$ python -m specfirst.progressgate
== workflow
.github/workflows/pages.yml: 0 problems
  planted: an action pinned by tag: found
  planted: a deploy job without the variable: found
  planted: contents: write: found
  planted: a build job with a condition: found
  planted: an API step that stops the build: found
  planted: no push scan of the page: found
  planted: no stale rule by node: found
== twice
  planted: a connection under the cut: refused (socket.gaierror: [Errno -3] Temporary failure in name resolution)
  first build: exit 0: progress: 9 rows (9 not scored); commit add5d0374ff1; API available; wrote ...
  second build: exit 0: progress: 9 rows (9 not scored); commit add5d0374ff1; API available; wrote ...
  third, other API answers build: exit 0: progress: 9 rows (9 not scored); commit add5d0374ff1; API available; wrote ...
  index.html and progress.json of the two builds: the same bytes
  planted: other API answers: progress.json differs
  track/unreadable, a standard that cannot be read: problem 'standard/versions.yaml cannot be read (FileNotFoundError)'; two builds: the same bytes; a folder of the build named: no
== rounds
  the content check: specfirst.score.rounds.content_problems (on the checkout) and specfirst.roundfiles.kit_id_problems
  the dev example of round@0 committed, with a README beside it: exit 0; tfl-ae-summary train 77.5%, state scored on train or dev, records read 1
  planted: a sealed round with a kit ID as its freeze tag, committed: exit 1: progress: docs/rounds/tfl-ae-summary/round-001.json: the content check refuses it: conditions/freeze (value): a kit ID; conditions/freeze (value): refused, a string of the form of a kit ID; files written: none
== page
  build: exit 0: progress: 9 rows (9 not scored); commit add5d0374ff1; API available; wrote ...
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
  the checkout's page: build exit 0: ...; the scored page: build exit 0: ... (commit 1660f5ba65ce)
  the checkout's page: 0 problems
  the scored page: 0 problems
  planted on the scored page: (the 13 plants of pass 3): found, each
  planted on the scored page: the units' section hidden from screen readers: found
== cards
  the checkout's page: build exit 0: ...; the scored page: build exit 0: ...
  the checkout's page: 0 problems
  the scored page: 0 problems
  planted on the scored page: (the 29 plants of pass 3): found, each
  planted on the scored page: the gap's name beside its value: found
  planted on the scored page: the column names kept on one line: found
  planted on the scored page: the standard's fold hidden: found
  planted on the scored page: the notes' fold keeping the ids of the wide notes: found
  planted on the scored page: a note letter shown on a phone: found
  planted on the scored page: the table without its column count: found
== contrast
  light: 23 tokens; the closest pair --bar-4 on --surface, 3.10:1
  dark: 23 tokens; the closest pair --muted on --none-bg, 5.96:1
  the page: 0 problems
  planted on the page: (the 7 plants of pass 3): found, each
exit 0
$ python -m specfirst.lessons
lessons: 127 rows, numbered 1 to 127
$ wc -l < CLAUDE.md
59
```

The lines "(the N plants of pass 3): found, each" stand for the lines
quoted in pass 3, which the run printed again, each "found". The run
also started tests/unit/test_rounds.py beside test_schemas.py; that file
generates a kit and makes runs in its fixtures, which read-1d's lesson
119 keeps under the heavy lock, so the reviewer stopped that process
(exit 143) and ran test_schemas.py alone. The clean-clone gate runs the
whole suite.

The merge, against each parent (in the clone):

```text
$ git diff --stat 93d04eb f8bbdbf -- <main's files: src/specfirst/score, cli.py, schemas.py, standard, docs/rounds, ADR-039, ADR-016, test_rounds.py, test_schemas.py, pushcheck-allow.txt, CLAUDE.md, read-1d's state and reports>
(nothing: the merge holds them as main has them)
$ git diff 40d469b f8bbdbf -- src/specfirst/progress.py src/specfirst/progressgate.py src/specfirst/roundfiles.py viewer docs/decisions/ADR-040.md docs/state/base.md | wc -l
0
$ git diff 93d04eb f8bbdbf -- src/specfirst/gates.py | grep -c '^[+-]'   (site's lines added to main's)
39
$ git diff da974f5 40d469b -- src/specfirst/gates.py | grep -c '^[+-]'  (site's own change since the base)
39
```

docs/reports/site-2.md changes in the merge by its four lesson numbers, and
tests/unit/test_progress.py takes main's change of it (read-1d's
`7783b0d`, the tests that read both ways); `git show --cc` has one
resolution, docs/lessons.md (read-1d's 119 to 123, site-2's 124 to 127).

The reviewer's probes (scripts in the scratch folder, run from the clone;
pages built at 2026-12-09T10:00:00Z with the API fixtures; abridged where
marked):

```text
== 1. the pin
pin equal: True ; script unchanged since 188aff3: True
== 2. the pages
scored page twice (seed 9, Pacific/Auckland, C.UTF-8, another folder): True
non-ASCII: False style attributes: 0
round_check (live and scored): specfirst.score.rounds.content_problems (on the checkout) and specfirst.roundfiles.kit_id_problems
live page says: <li>0 round records read; each passed the content check <code>specfirst.score.rounds.content_problems (on the checkout) and specfirst.roundfiles.kit_id_problems</code>.</li>
freeze tags in the scored repository: train None, train None, dev None, sealed 'freeze-1', dev None, train None, test None
files in the checkout's docs/rounds: ['docs/rounds/README.md']
== 3. the data: collect() by three codes, same repositories
scored repository : e064a01 vs add5d03 (c) the same bytes: True 14317 bytes
scored repository : 40d469b vs add5d03, the differences: [('/inputs/round_check', 'specfirst.roundfiles.kit_id_problems (until specfirst.score.rounds is on main)', 'specfirst.score.rounds.content_problems (on the checkout) and specfirst.roundfiles.kit_id_problems')]
the clone at add5d03 : e064a01 vs add5d03 (c) the same bytes: True 13719 bytes
the clone at add5d03 : 40d469b vs add5d03, the differences: (the same one difference)
written progress.json equals collect(): True
== 4. baseline and each new plant's problems (all of them)
baseline nojs: [] cards: [] contrast: []; live: the same
nojs | the units' section hidden from screen readers: 1: the table is inside an element hidden or closed: <section class="card flush" aria-labelledby="h-uni
cards | the gap's name beside its value: 1: ...: no the gap's name above its value, so it fits a third of a narrow card (.units td.c-gap::before {display: block})
cards | the column names kept on one line: 1: ...: '.units td::before' keeps a column's name on one line, which can push its cell past the card
cards | the standard's fold hidden: 1: the fold 'The standard' or a part of it is hidden
cards | the notes' fold keeping the ids of the wide notes: 1: the fold 'Notes' repeats ids of its wide form
cards | a note letter shown on a phone: 1: a note letter shown on a phone, where its note is folded: <sup>
cards | the table without its column count: 1: the table does not state its 11 columns (aria-colcount)
(every plant of the three lists changes the page; none raises)
== 5. ids, links, the table
ids: 20, duplicates: [] (both pages); note links: 6, each in <sup class="nm">
table tag: <table id="units" class="units" role="table" aria-colcount="11">
== 6. roundfiles: notes, places, kit IDs (parse with b"{}" or a record of another schema)
docs/rounds/README.md: note=True
docs/rounds/notes.txt, docs/rounds/.gitkeep, docs/rounds/readme.md, docs/rounds/sub/README.md,
  docs/rounds/tfl-ae-summary/README.md, docs/rounds/tfl-ae-summary/.gitkeep: note=False,
  parse -> <path>: a round file is docs/rounds/<unit>/round-<NNN>.json
docs/rounds/<kit ID>/round-001.json -> docs/rounds/?/round-001.json: not a record of specfirst/round@0
docs/rounds/<kit ID>.json -> docs/rounds/?: a round file is docs/rounds/<unit>/round-<NNN>.json
docs/rounds/x-<kit ID>-y/round-001.json -> docs/rounds/?/round-001.json: not a record of specfirst/round@0
docs/rounds/<kit ID in capitals>/round-001.json -> docs/rounds/?/round-001.json: a round file is ...
docs/rounds/seed-20261201/round-001.json -> docs/rounds/seed-20261201/round-001.json: not a record of specfirst/round@0
```

The pass-3 probes again, and probes of the new rules (no-JS, card and
contrast checks together; "PASSES" is a defect or a sound rule the checks
do not see):

```text
now found (pass 3's misses): a fold hidden by its attribute; a fold's content in a <div hidden>;
  the notes' fold with the wide list's ids; a note marker without class nm; a closed <dialog>
  around the section; aria-hidden on the section; ! important; !IMPORTANT; [role="row"] after
  the narrow block; 100dvw; 100vmax; 100svw; aria-hidden on a td or on a cell's div
now passing (pass 3's false alarms): <caption class="vh"> in the table; an open <dialog>
still passing (cascade, Limits): .wide { display: block } or .tiles { grid-template-columns: 1fr }
  at the end of the narrow block; div.grid2 { display: grid } before it;
  .units td.c-gap::before { display: inline } at the end of the narrow block
still refused (Limits): 50vw; min(30rem, 90vw); !important inside the narrow block; a later td rule
.tile { clip-path: none; }  -> found: a rule of the stylesheet clips '.tile' to nothing
.tile { clip: auto; }       -> found: a rule of the stylesheet clips '.tile' to nothing
.tile{clip-path:none}       -> []
the rule's regex (?<![a-z-])clip(?:-path)?\s*:\s*(?!none\b|auto\b) on 'clip-path: none': match 'clip-path:'
new rules, misses:
  white-space: nowrap on .units td.c-gap (inherited by its ::before): PASSES
  white-space: nowrap on .units td::before outside the narrow block: PASSES
  text-wrap: nowrap; text-wrap-mode: nowrap on .units td::before: PASSES
  ' <a href="#note-e">see note e</a>' after the text of a heading: PASSES
  aria-hidden="true" on a fold: PASSES
new rules, false alarms:
  white-space: pre-wrap; white-space: pre-line on .units td::before: found (keeps a column's name on one line)
  a note link in a <span> inside <sup class="nm">: found
```

The cards measured in a browser, by hand, outside the gate, as in pass 3
(the reviewer's script, Chrome 158 headless through its DevTools
protocol, mobile emulation under 700 px) on the scored and live pages
built above; "gap12" is the scored page with tfl-vitals-by-visit's gap
made "-12.5 (down)"; "spill" the most that any shown row or cell of the
table reaches past its own box (scrollWidth - clientWidth):

```text
page   width  doc        spill  gap      right (cell / content / border)
plain  320    320/320    0      75/75    287 / 287 / 304
plain  360    360/360    0      89/89    327 / 327 / 344
plain  390    390/390    0      99/99    357 / 357 / 374
gap12  320    320/320    0      75/75
gap12  360    360/360    0      89/89
gap12  390    390/390    0      99/99
plain  700    700/700    0      folds shown, the wide blocks and the letters none, tiles in 3 rows
plain  701    701/701    0      folds none, the wide blocks shown
plain  1280   1280/1280  0      height 2428, tiles in one row
live   320 360 390 1280: doc equal to the width, spill 0; heights 3815, 3476, 3339, 2236
```

### What holds

- P3-1 is fixed. The gap's name stands above its value on a card, the
  column names may wrap, and at 320, 360 and 390 px the gap cell fits
  its third (75, 89 and 99 px of content in boxes of the same width), no
  cell or row spills, and the page does not scroll sideways, with "+3.0"
  or "-12.5" (pass 3: 112 px of content, 324/320 and 332/320). The
  screenshots at 320 and 360 px show "Train - test" over "+3.0 (up)"
  inside the card. The heights are the report's at each width; at 1280
  px the scored page is 2428 px as before, and the live page 2236 (6 px
  more, the longer name of the content check).
- Each of the 7 new plants raises one problem, and it names the defect
  planted. The gates.py texts give 14 and 35 plants, as the lists hold.
- P3-2 is answered (each of its four cases is now found), P3-5 too
  (`aria-colcount="11"`, held, one plant), P3-6 too; P3-3 is written in
  the amendment and the Limits; P3-4 in part (P4-1, P4-2).
- The data: (c) changes no byte of progress.json: `collect()` by the
  code of `e064a01` and of `add5d03` gives the same bytes on the scored
  repository and on the checkout. Over the whole range the one change
  is `inputs.round_check`, now read-1d's check: the page names it ("each
  passed the content check specfirst.score.rounds.content_problems (on
  the checkout) and specfirst.roundfiles.kit_id_problems"), on the
  checkout's page and on the scored one. The scored copy's rounds name a
  freeze tag on the sealed round only, as read-1d's check asks; the page
  reads no freeze tag, and the rounds check's plant is refused for its
  kit ID by both checks, without printing it.
- The merge brought main's files as main has them, left site-2's code,
  template, ADR-040 and state untouched, and its gates.py is main's plus
  site-2's own 39 lines; the report changed by its four lesson numbers,
  test_progress.py by main's own change. The lessons are numbered 1 to
  127, and CLAUDE.md is 59 lines.
- docs/rounds/ is now read alike by the page and by read-1d: the README
  beside the unit folders is the only note for both
  (`roundfiles.NOTES`, `roundcheck.NOTE`), and any other file at any depth
  stops the page's build by its place, where `round check` refuses it;
  before `e064a01` the page skipped every file directly in docs/rounds/.
  The checkout holds the README only, so the page reads 0 records as
  before. read-1d's checks take from roundfiles its `KIT_ID` only, which
  is unchanged. A kit ID in a path is shown as `?` in every error of
  `parse`, also as part of a name or in capitals.

### Findings

- P4-1. Not blocking. progressgate, `nojs_problems`: the clip rule's
  exemption of `none` and `auto` does not work on the stylesheet as it
  is written. In `(?<![a-z-])clip(?:-path)?\s*:\s*(?!none\b|auto\b)` the
  second `\s*` gives back the space, and the lookahead then sees " none",
  so `clip-path: none` and `clip: auto` (with the space that `css_rules`
  keeps, as the template writes) are still refused; only `clip-path:none`
  passes. The report's answer to P3-4 says `clip-path: none` is no longer
  refused. Write `:(?!\s*(?:none|auto)\b)` and hold the sound forms in a
  unit test.
- P4-2. Not blocking. The new rules hold what is planted, in the forms
  planted. The note-letter rule reads the tag just before `<a
  href="#note-`, so a link to a note after text (a heading's or a
  paragraph's "see note e") passes, and a link inside a `<span>` in
  `<sup class="nm">` is refused. The one-line rule reads `td ...
  ::before` rules of the narrow block with `white-space: nowrap` or
  `pre`: `nowrap` on `.units td.c-gap` (which its `::before` inherits),
  on `.units td::before` outside the narrow block (which applies on a
  phone too), and `text-wrap: nowrap` pass, and `pre-wrap` and
  `pre-line`, which wrap, are refused (`pre\b` matches before the
  hyphen). The fold rule does not see `aria-hidden="true"` on a fold. A
  later rule in the narrow block that sets the gap's name inline again
  passes, as the Limits say of the cascade. None of these is on the page;
  the measure above is the evidence for P3-1.
- P4-3. Nit, for the coordinating session. `roundfiles._shown` hides
  parts of the form of a kit ID only, where read-1d's `shown_path` shows
  `?` for every part that is not the folder, a unit of the catalogs, a
  round file's name or the note: a folder named by a seed or a decision
  ID would stand in the page's build error (and the Pages workflow's
  log) and not in `round check`'s. P2-N3 asked for kit IDs, which hold.
- P4-4. Nits in the docs: the report's Limits still say the widths were
  "measured above, once, at two widths" (four now); besides pass 1, pass
  3 of this file also says "lesson 119" for the measure in a browser,
  which is lesson 124 since the merge (the passes above are left as
  written).

The amendment's decisions 6 and 7 say truly what the page and the checks
do, but for the clip exemption (P4-1) and the forms of P4-2. (c) and (d)
change neither the data nor progress.json; the merge changes
`inputs.round_check` only, to read-1d's content check.

Verdict: SIGNED (add5d03)

## Pass 5

Reviewed commit: `e262c73` (track/site); its code is that of `f6e258e`.
Range: `git diff add5d03..e262c73`: progressgate.py and one unit test
(`f6e258e`, the answers to P4-1 and to part of P4-2), this file's pass 4
(`9a60ca2`, the same bytes as written), the report (`e262c73`: "Review
pass 4 and what changed", Limits). Every result below comes from a clone
detached at `e262c73` (`/tmp/rv/clone5`); the code of `add5d03` is the
clone of pass 4 (`/tmp/rv/clone4`).

### What was read

`git diff add5d03..e262c73`: in progressgate.py the clip rule of
`nojs_problems`, the hidden test and the note-link rule of
`fold_problems`, the one-line rule of `card_problems`; in
tests/unit/test_progress.py `_with_rule` and
`test_the_forms_review_pass_4_named_are_read_as_they_mean`;
docs/reports/site-2.md.

### Commands and their output

```text
$ git checkout --quiet e262c73 && git log --oneline -1   (in the clone)
e262c73 site-2: the report for review pass 4
specfirst from /tmp/rv/clone5/src/specfirst/__init__.py
$ python -m pytest tests/unit/test_progress.py -q -p no:cacheprovider
......................................................................   [100%]
70 passed in 35.52s
exit 0
$ ruff check .
All checks passed!
exit 0
$ python -m specfirst.asciicheck
ASCII check: 1402 files checked, 0 with non-ASCII bytes
exit 0
$ python -m specfirst.progressgate
(workflow, twice, rounds, page: as in pass 4, every plant found or refused)
== nojs:  the checkout's page: 0 problems; the scored page: 0 problems; 14 plants, each found
== cards: the checkout's page: 0 problems; the scored page: 0 problems; 35 plants, each found
== contrast: the page: 0 problems; 7 plants, each found
exit 0
```

tests/unit/test_rounds.py was not started. The new test on the code of
`add5d03`: pytest puts the checkout's own src first (pyproject's
`pythonpath`), so the test file of `e262c73` was copied into the clone at
`add5d03` and run there, then the clone restored:

```text
$ python -m pytest -q -p no:cacheprovider "tests/unit/test_progress.py::test_the_forms_review_pass_4_named_are_read_as_they_mean"
>           assert progressgate.nojs_problems(_with_rule(page, rule), data) == [], rule
E           AssertionError: .overall { clip-path: none; }
1 failed in 3.85s
```

The test stops at its first assert; the reviewer's probe reads each form
by both codes (the scored page of pass 4; "found" is a problem raised):

```text
form                                                code of add5d03   code of e262c73
sound   clip-path: none / clip: auto                found / found     passes / passes
defect  clip-path: inset(50%), clip: rect(...) on tbody  found        found
sound   white-space: pre-wrap / pre-line on a name  found / found     passes / passes
sound   white-space: break-spaces; text-wrap: balance  passes         passes
defect  white-space: nowrap / pre on a name         found             found
defect  text-wrap: nowrap / text-wrap-mode: nowrap  passes / passes   found / found
defect  aria-hidden on a fold / on a part of it     passes / passes   found / found
defect  a note link after text; the test's form;
        a note link after a closing tag             passes (all 3)    found (all 3)
sound   a space between sup.nm and its link; class "x nm"  passes     passes
sound   a note link in a span inside sup.nm         found             found (failing closed, as the report says)
sound   an empty <span aria-hidden="true"> in a fold  passes          found
left    nowrap on the gap's cell; nowrap on td::before
        outside the narrow block                    passes            passes
left    a note link with href in single quotes after text  passes     passes
```

### What holds

- Each change does what it says: `clip-path: none` and `clip: auto` as
  the template writes them pass, and a real clip is still found;
  `pre-wrap`, `pre-line` (and `break-spaces`) pass, and `nowrap`, `pre`,
  `text-wrap: nowrap` and `text-wrap-mode: nowrap` are found;
  `aria-hidden="true"` on a fold or on an element in it is found; a note
  link after plain text or after another tag is found, a space after the
  `sup` and a second class pass.
- The new test fails on the code of `add5d03` (at P4-1, its first
  assert), and the probe shows the old code wrong on every form the test
  holds. With the code of `e262c73` both pages give no problem in any
  check, and every plant is found: nothing sound on the page now fails.
- The report states what is left of P4-2 (`nowrap` on the gap's cell or
  outside the narrow block, a later rule in the narrow block, a note link
  in a span inside `sup.nm`) and P4-3 (a follow-up after both tracks
  merge) truly, P4-4 too (four widths; passes 1 and 3 say "lesson 119").

### Findings

- P5-1. Nit. The fold rule now refuses any `aria-hidden="true"` in a
  fold, also an empty decorative span (found above); the fold holds its
  wide block's markup, so an icon added to "The standard" or "How this
  page was built" would fail the card check. None is there today.
- P5-2. Nit. The report says the leftovers of P4-2 are "written below",
  but the Limits name only the later rule inside the narrow block; the
  `nowrap` forms and the span inside `sup.nm` stand in the section on
  pass 4 only. Two new lines of the report are over 80 characters (the
  test's name, and Limits' "four widths").

Verdict: SIGNED (e262c73)
