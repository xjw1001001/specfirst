# site-2: the progress page as a dashboard (report)

Track site, branch `track/site`. Decisions: docs/decisions/ADR-040.md,
its last section "Amendment of site-2". Review:
docs/reports/site-2.review.md. Gate log: docs/reports/site-2.gate.log.
The coordinating session asked for the redesign for the owner and
approves texts for the owner. The data of site-1 stays: rows, states,
scores, pairing and the freshness rule are computed as before. PLAN.md,
`standard/schemas/`, every frozen version, ci.yml, pages.yml and the kept
dry run of read-2a are unchanged. No kit, task or run changes. Spend:
none. The design, the stylesheet and the texts are written for this page;
nothing is copied from elsewhere.

## What was asked, and where it is

| Item of the request | Where |
| --- | --- |
| 1. Phones first: under about 700 px one card per unit (name and kind on top, then state, scores, open items, branch); nothing scrolls sideways but a table in its own box | `viewer/progress.html`, the rule `@media (max-width: 43.75rem)`; each cell's `data-label`; the check "card layout" |
| 2. Light and dark themes by CSS variables and `prefers-color-scheme`, WCAG AA in both; system fonts, monospace for hashes and IDs only, numbers right-aligned in tabular figures; a grey page, white cards, hairlines, rounded corners | the tokens of `:root` and of the dark rule; the check "contrast" |
| 3. Header: title, provenance (the commit linked, when committed, when built), the freshness pill, green or amber, with its rule | `progress.render`, the template's header; the pill is site-1's label, now with a class |
| 4. Summary tiles: rows, train, test, not scored, open backlog and issues, branches in flight | `progress.tiles`; three to a row on a phone |
| 5. Overall: per train and test one stacked bar of the score classes, strict first, a legend, the numbers as text, a palette apart for colour-blind readers; nothing scored is one line | `progress.overall`, `progress._bar`, `progress._overall`; the outputs of the scored line (`roundfiles._outputs`, progress.json format 2) |
| 6. The table: sticky header, compact rows, the state as a pill with its word, the hash to 12 characters with the whole in `title`, the gap signed with an arrow, branch and PR as links, filters (kind, state, contributor, text) by the script; full reading with scripts off | `progress._row`, `progress._table`; the script's second part; the check "no-JS reading" |
| 7. Lettered notes; "How to read this page" in a closed `details` | `progress.NOTES`, `progress._howto`; on a phone the notes, "The standard" and "How this page was built" fold too (`progress._fold`) |
| 8. Focus visible, controls labelled, `prefers-reduced-motion` | `:focus-visible` in the template, the labels of the filter bar, the reduced-motion rule |
| 9. No network, nothing fetched, the same CSP, ASCII, deterministic | as in site-1, held by its checks, which run on this page |

## Decisions

The amendment of ADR-040 holds them; in short:

- **Columns** (decision 2): Unit, State, Train, Test, Train - test, Open,
  Branches, Confirmed, Contributors, Newest round, Unit hash. The kind sits
  in the unit's cell as a small label, and Current goes ("older code"
  stands in the score's cell). With 12 columns the table was 1386 px wide
  in a box of 1204 px at 1280 px (lesson 127); with 11, details on second
  lines and wrapping headers it fits.
- **The Overall classes** (decision 4): the scored line's
  `build.twin.outputs` (gold, produced, strict, lenient, nested as
  `specfirst.score.build` writes them) are read with its cells and stand
  beside each score in progress.json, format 2. A scored line without
  them, or with counts that are not nested, stops the build, as its cells
  do. The bar has four classes, strict first: strict; lenient and not
  strict; produced and not lenient; in gold and not produced.
- **The palette of the bar**: one hue in four steps of lightness, darkest
  (light theme) or lightest (dark theme) for strict, so the order reads in
  grey and for every colour vision; the counts and shares are printed
  beside the swatches, and a 2 px gap in the surface colour parts the
  segments.
- **One script, still pinned** (decision 6): the freshness part is
  site-1's, with the pill's class added; the filter part only sets
  `hidden` on rows and writes "Showing N of M rows."; the filter bar is
  `hidden` in the markup and the script shows it. `progress.SCRIPT_SHA256`
  is the new script's.
- **The compact card** (decision 6; asked by the coordinating session after
  it saw the first screenshots, where a card had about 12 label and value
  lines): the lines of a card are flex lines placed by a class on each
  cell (`c-score`, `c-open`, `c-meta` ...) and two zero-height breaks: the
  unit, its kind and its state; the title; Train, Test and the gap side by
  side, the gap's name above its value; the open items, branches and
  confirmed defaults; a muted last line, the newest round first. The state
  on the first line is a copy in the unit's cell that only a phone shows
  ("State:" for screen readers), and the State cell gives way.
  The column names of the open items and the last line are hidden from
  sight, not removed.
- **The phone's tiles and folds** (decision 6; asked by the coordinating
  session when it approved the compact card): under 43.75 rem the tiles
  stand three to a row, the number at 1.375 rem and the label at 0.75 rem
  (1.875 and 0.8125 on a wide screen), so the seven take three short rows.
  The lettered notes, "The standard" and "How this page was built" are
  closed `details` elements (class `fold`), one line each, holding the
  content of their wide blocks (class `wide`), which a phone hides; the
  note letters of the header row (class `nm`), whose targets fold, are
  hidden on a phone. A wide screen hides the folds, so the 1280 px page is
  as before. The folds hold the same text without ids, so no id is twice
  in the page.
- **Table semantics on a card**: a card's CSS display drops a table's
  semantics in some browsers, so rows and cells carry `role="row"`,
  `rowheader` and `cell`, and the card check holds them. A card also
  leaves the State cell and empty cells out of the accessibility tree, so
  each header and cell names its column's number (`aria-colindex`), and
  table navigation keeps each value under its own header.
- **The gate holds markup and stylesheet** (decision 7): WSL has no
  browser. The screenshots below, and the coordinating session's look at
  the deployed page, are the evidence of the rendering.

## The page, measured in a browser

Both pages were built from commit `c4e03a8` at 2026-12-09 10:00 UTC: the
checkout's page ("live", nothing scored yet, the API answers of the
fixtures) and the page of `progressgate.scored_repository` ("demo", four
rows with rounds). Google Chrome 158.0.8127.91 for Windows, headless
(`--headless=new`, a profile of its own in a scratch folder, extensions
off), was driven over its DevTools protocol by a node script, shoot.mjs,
under node v22.15.0 for Windows. For each page it set the viewport (320,
360 and 390 px as a mobile device, 1280 px), `prefers-color-scheme` light
or dark and `prefers-reduced-motion: reduce`, turned scripts off for one
shot, loaded the file, measured, and took a full-height screenshot; then
it exercised the filters. The script lies outside the repository and the
gate; a copy is with the screenshots, in the notes folder of this group of
sessions, `site-2/c4e03a8/shoot.mjs`. `$S` is a scratch folder outside
every checkout.

```text
# WSL, in the worktree, after . scripts/env.sh:
$ specfirst progress --out $S/live --api tests/unit/progress_fixtures/api --built-at 2026-12-09T10:00:00Z
progress: 9 rows (9 not scored); commit c4e03a873844; API available; wrote .../live/index.html and .../live/progress.json
$ python -m specfirst.progressgate demo $S/demo 2026-12-09T10:00:00Z
progress: 9 rows (5 not scored, 3 scored on train or dev, 1 scored on test); commit 177665ebc993; API available; wrote .../demo/index.html and .../demo/progress.json
# Windows, Git Bash, in $S:
$ WIDTHS=320,360,390,1280 "/c/Program Files/nodejs/node.exe" shoot.mjs "$S/shots" "live=file:///$S/live/index.html" "demo=file:///$S/demo/index.html"
live-320-light.png           doc 320/320   box [288, 288]   spill 0 h 3815 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
live-320-dark.png            doc 320/320   box [288, 288]   spill 0 h 3815 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
live-360-light.png           doc 360/360   box [328, 328]   spill 0 h 3476 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
live-360-dark.png            doc 360/360   box [328, 328]   spill 0 h 3476 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
live-390-light.png           doc 390/390   box [358, 358]   spill 0 h 3339 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
live-390-light-noscript.png  doc 390/390   box [358, 358]   spill 0 h 3087 filters hidden | Turns stale 26 hours after the build |
live-390-dark.png            doc 390/390   box [358, 358]   spill 0 h 3339 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
live-1280-light.png          doc 1280/1280 box [1246, 1246] spill 0 h 2236 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
live-1280-dark.png           doc 1280/1280 box [1246, 1246] spill 0 h 2236 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-320-light.png           doc 320/320   box [288, 288]   spill 0 h 4146 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-320-dark.png            doc 320/320   box [288, 288]   spill 0 h 4146 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-360-light.png           doc 360/360   box [328, 328]   spill 0 h 3854 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-360-dark.png            doc 360/360   box [328, 328]   spill 0 h 3854 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-390-light.png           doc 390/390   box [358, 358]   spill 0 h 3725 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-390-light-noscript.png  doc 390/390   box [358, 358]   spill 0 h 3473 filters hidden | Turns stale 26 hours after the build |
demo-390-dark.png            doc 390/390   box [358, 358]   spill 0 h 3725 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-1280-light.png          doc 1280/1280 box [1246, 1246] spill 0 h 2428 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-1280-dark.png           doc 1280/1280 box [1246, 1246] spill 0 h 2428 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.

live-320-*   cards 197 197 218 197 197 218 197 218 197
live-360-*   cards 173 173 173 173 173 218 173 194 197
live-390-*   cards 173 173 173 173 173 173 173 194 197
live-1280-*  rows  56 56 56 56 56 76 56 76 55 | cols 307 118 88 88 93 80 110 88 97 82 95
demo-320-*   cards 172 172 193 214 172 235 215 193 232
demo-360-*   cards 148 148 148 214 148 235 215 169 232
demo-390-*   cards 148 148 148 214 148 214 191 169 215
demo-1280-*  rows  56 76 76 73 56 76 73 76 72 | cols 243 187 90 90 89 80 90 88 97 96 95
```

"doc" is the document's `scrollWidth`/`clientWidth`, "box" the table
box's: equal means nothing scrolls sideways, at any of the four widths.
"spill" is the most that the content of a card, of its unit's cell or of
another cell reaches past its own box (`scrollWidth - clientWidth`), in
px; at `3c1ba4d` it was 13, 23 and 37 at 390, 360 and 320 px, and the
document was 324 px wide at 320 (review pass 3, P3-1). "cards" are the
heights of the rows in px. At 390 px the pages were, in px:

| Commit | What changed | live | demo |
| --- | --- | --- | --- |
| `1ea0837` | the first screenshots | 6223 | 6340 |
| `d10949d` | the compact card | 4930 | 5044 |
| `3c1ba4d` | the tiles three to a row and the three folds | 3339 | 3723 |
| `c4e03a8` | the gap's name above its value | 3339 | 3725 |

The demo's nine cards took about 2890 px before the compact card and
1595 px now (55 %); the tiles and the folds took the rest. At 1280 px the
live page is 6 px taller than at `d10949d`: "How this page was built" now
names read-1d's content check, a longer name. The screenshots are with the
coordinating session (the notes folder of this group, `site-2/c4e03a8/`),
not in the repository. A screenshot of a page with an inner scroll box
shows the box's first screen only (lesson 129); at 1280 px all nine rows
fit in it.

The filters, exercised by the page's own script at 1280 px (one choice per
control, each followed by a reset; the resets are left out but the last):

```text
live
   reset: 9 rows; Showing 9 of 9 rows.
   f-kind="module": 5 rows; Showing 5 of 9 rows.
   f-kind="table_family": 4 rows; Showing 4 of 9 rows.
   f-state="no entries": 0 rows; Showing 0 of 9 rows.
   f-who="xjw1001001": 9 rows; Showing 9 of 9 rows.
   f-text="vitals": 1 rows; Showing 1 of 9 rows.
   f-text="no such text": 0 rows; Showing 0 of 9 rows.
   reset: 9 rows; Showing 9 of 9 rows.
demo
   (the same, with f-who="planted", the author of the scored copy's commit)
```

The freshness part of the script under node, as pages.yml runs it (node
through WSL interop here, by hand, on the live page of commit `d10949d`;
in CI on the runner):

```text
$ python -m specfirst.progressgate stale <live>/index.html
  0 h after the build: {'text': 'Fresh: built 0 h ago; stale after 26 hours', 'cls': 'pill fresh'}
  25 h after the build: {'text': 'Fresh: built 25 h ago; stale after 26 hours', 'cls': 'pill fresh'}
  26 h after the build: {'text': 'Fresh: built 26 h ago; stale after 26 hours', 'cls': 'pill fresh'}
  26 h 1 s after the build: {'text': 'Stale: built 26 h ago; stale after 26 hours', 'cls': 'pill stale'}
  27 h after the build: {'text': 'Stale: built 27 h ago; stale after 26 hours', 'cls': 'pill stale'}
  30 d after the build: {'text': 'Stale: built 720 h ago; stale after 26 hours', 'cls': 'pill stale'}
stale rule by node: 0 problems; planted: a script that never says stale: found
```

The bar's steps, through the ordinal checks of a palette validator (a
script of the agent's tools, outside the repository and the gate), run
once per theme with the theme's card surface:

```text
$ node validate_palette.js "#003b7a,#155aa7,#3d78c2,#6295d4" --ordinal --mode light --surface "#ffffff"
$ node validate_palette.js "#c4e1ff,#92c1fd,#64a1ee,#4682cc" --ordinal --mode dark --surface "#1b1e23"
Palette (light, surface #ffffff, ordinal ramp): 4 slots   #003b7a,#155aa7,#3d78c2,#6295d4
  [PASS] Lightness monotone     steps read light->dark
  [PASS] Adjacent dL            all gaps >= 0.06
  [PASS] Light-end contrast     #6295d4 at 3.10:1 vs surface
  [PASS] Single hue             hue spread 1 degree
Palette (dark, surface #1b1e23, ordinal ramp): 4 slots    #c4e1ff,#92c1fd,#64a1ee,#4682cc
  [PASS] Lightness monotone     steps read light->dark
  [PASS] Adjacent dL            all gaps >= 0.06
  [PASS] Light-end contrast     #4682cc at 4.24:1 vs surface
  [PASS] Single hue             hue spread 6 degrees
```

## Review pass 1 and what changed

The fresh-context reviewer signed `188aff3` (docs/reports/site-2.review.md,
pass 1) with six findings, none blocking for that commit:

1. The no-JS check held less than the amendment said. It now also holds:
   no table, rows' group or box `hidden`; no rule of the stylesheet that
   hides anything but the few named in `progressgate.MAY_HIDE`; each
   score's change or "first", its split and "older code"; the gap's sign,
   arrow and words; under each column of Overall its own classes with
   their shares, the outputs in gold and the cells right. Five plants
   more.
2. The check of colours outside the tokens now finds any colour function
   and any word in a property that takes a colour that is not one of a
   short list of non-colours (`silver`, `navy`, `oklch(...)`); two plants
   more. The pair `--control` on `--page` (the filter bar stands on the
   page) is in PAIRS. The amendment says that PAIRS is a list kept by
   hand.
3. The width check now reads widths, flex bases and grid tracks in px,
   rem, em and ch, a `repeat(N, ...)` N times, and refuses a rule after
   the narrow block that touches the table; three plants more. The
   amendment says that the gate does not resolve the cascade further and
   that the browser measure is the evidence of the layout.
4. The gate's descriptions name the right numbers of plants.
5. The core and machine hashes and the branch tips are shown to 12
   characters with the whole in a `title`.
6. The commits after `188aff3` (the compact card and the above) are in
   review pass 2, and the gate runs on `d10949d`.

## Review pass 2 and what changed

The reviewer signed `35e60b4` (pass 2: the compact card and the answers to
pass 1) with seven findings, none blocking; `3c1ba4d` answers them, with
the folds and tiles asked for in between (`cf7a930`):

1. P2-1, the state's two places: the card check now holds that a wide
   screen hides the state's copy and the folds, and a phone the State
   cell, the open items' break, empty cells, the wide blocks and the note
   letters, each on its side only (`progressgate.WIDE_HIDES`,
   `PHONE_HIDES`); two plants.
2. P2-2, the table hidden in other ways: the no-JS check now reads the
   elements around the table (none `hidden`, none a closed `details`),
   refuses the class `vh` on any element of the table but a span and any
   rule that clips but those of `progressgate.MAY_CLIP`, and reads a rule
   that hides with spaces or without; four plants.
3. P2-3, the widened checks: fewer false alarms (wide-only and print
   rules, `min()` with a relative length, the floor of `clamp()`, a flex
   basis that can shrink, the border and decoration words `groove`,
   `wavy`, `from-font` and others), and more defects found (margins and
   paddings, the `grid` shorthand, widths in vw, `!important` outside
   `[hidden]` and the motion rule, a later rule that names the table by id
   or element, a colour in any property named `...-color` and in the
   logical border properties); five plants. The amendment no longer says
   "in any form". The sound rules the reviewer named, each added to the
   page by hand, now pass:

   ```text
   .overall { width: min(100%, 30rem); } -> []
   .overall { width: clamp(10rem, 50%, 40rem); } -> []
   .tiles { grid-template-columns: repeat(auto-fill, minmax(min(22rem, 100%), 1fr)); } -> []
   .overall { flex: 1 1 22rem; } -> []
   @media (min-width: 60rem) { .tiles { grid-template-columns: repeat(4, 12rem); } } -> []
   a { text-decoration: underline wavy var(--link); } -> []
   .tile { border: 2px groove var(--border); } -> []
   a { text-decoration-color: from-font; } -> []
   ```

4. P2-4, table navigation on a card: every header and cell names its
   column's number (`aria-colindex`); one plant. The open items have a
   space before their line break, so they read "backlog 0 issues 1".
5. P2-5, the card against the request: the newest round comes first on
   the last line (class `c-new`, order 6; one plant), and a column name on
   a card does not break inside ("Train - test"). Open and Branches share
   a line only when they fit; see Limits.
6. P2-6: the no-JS check no longer divides by a count of no cells; it
   expects "-", as the page prints.
7. P2-7: `cf7a930` and `3c1ba4d` go to review pass 3, and the gate runs
   on `3c1ba4d`.

What each new plant raises, on the scored page (the first problem of
each):

```text
nojs | the units' section hidden -> the table is inside an element hidden or closed: <section class="card flush" aria-labelledby="h-uni
nojs | the table inside a closed details element -> the table is inside an element hidden or closed: <details>
nojs | a rule that hides the rows, without spaces -> a rule of the stylesheet hides '.units tbody'
nojs | the rows clipped to nothing -> a <tbody> of the table clipped to nothing (class vh)
card | no fold for the standard -> no fold 'The standard' for a phone
card | the notes' fold open by default -> the fold 'Notes' is open by default
card | a note left out of the notes' fold -> the fold 'Notes' does not hold the text of its wide form
card | the wide blocks shown on a phone beside their folds -> @media (max-width: 43.75rem): no the wide blocks giving way to their folds (.wide {display: none})
card | the tiles without their phone rule -> @media (max-width: 43.75rem): no three tiles to a row (.tiles {grid-template-columns: repeat(3, minmax(0, 1fr))})
card | the tiles' numbers as large as on a wide screen -> @media (max-width: 43.75rem): .tile .n not smaller than on a wide screen (None rem against 1.875 rem)
card | the state's copy shown on a wide screen too -> '.units th .m' is not hidden on a wide screen
card | the State column hidden on a wide screen too -> '.units td.c-state' is hidden on a wide screen, not on a phone only
card | the newest round not first on the last line -> @media (max-width: 43.75rem): no the newest round first on the last line (.units td.c-meta.c-new {order: 6})
card | a cell without its column's number -> mod-treatment: a cell without its column's number (aria-colindex)
card | a padding wider than a phone -> '.overall {padding-left: 25rem}': a fixed width beyond a phone (20rem)
card | a width in vw -> '.overall {width: 100vw}': a width in vw, which counts the scroll bar and not the padding
card | a rule before the narrow block with !important -> '.units tbody tr {display: table-row !important}': !important can undo the narrow rule from anywhere
card | a rule after the narrow block that names the table by its id -> rules after @media (max-width: 43.75rem) that may undo it: #units tr
contrast | a colour named in a longhand of a border -> a colour outside the tokens: '.tile {border-inline-start: 2px solid teal}'
```

A plant of the folds' own check was first not found: the edit script
that wrote the check put `\bopen\b` in a string that was not raw, and
Python made each `\b` a backspace (lesson 130). The test of the plants
stopped on it.

## The merge of main (read-1d) and the round reader

Main gained read-1d (`6b83949`: `specfirst.score.rounds` and its content
check) and was merged into track/site (`f8bbdbf`). The lessons of read-1d
are 119 to 123, so those of site-2 became 124 to 127; ops' amendment
then took 124 to 126 on main, so they are 127 to 130 (passes 1 and 3 of
the review say "lesson 119", and the review texts keep the numbers they had
when written: 119 and 124 are 127 now, 127 is 130).

- The page names the content check it ran, chosen from what the commit
  has (`roundfiles.content_check`); on the checkout's page: "0 round
  records read; each passed the content check
  `specfirst.score.rounds.content_problems (on the checkout) and
  specfirst.roundfiles.kit_id_problems`.", no longer the
  fallback "until specfirst.score.rounds is on main". read-1d's check
  takes no `root`, so it reads the standard of the checkout that runs it.
- read-1d's check holds that only a sealed round names its freeze tag.
  The scored copy of the gate (`progressgate.scored_repository`) turned
  the sealed example into a test round and kept its tag, and the check
  refused it: the scored page did not build, and three tests and the
  checks nojs and cards stopped on it. `_round` now clears the tag of a
  round that is not sealed.
- From the review of read-1d (P2-N3), in `roundfiles`: `is_note` takes
  the README of docs/rounds/ only (`NOTES`), so any other file there is
  read as a record and stops the build by its place; and `parse` names a
  file by its path with a part of the form of a kit ID shown as `?`, so
  no error repeats a kit ID. Plants: a stray file beside the README; a
  kit ID as a folder and as a file name.

After the merge, in WSL, on `c4e03a8`:

```text
$ ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 1402 files checked, 0 with non-ASCII bytes
$ python -m pytest tests/unit/test_progress.py -q
69 passed in 159.05s (0:02:39)
$ python -m specfirst.progressgate        # workflow twice rounds page nojs cards contrast
...
  the content check: specfirst.score.rounds.content_problems (on the checkout) and specfirst.roundfiles.kit_id_problems
...
exit 0; 77 lines of plants, none NOT FOUND
```

## Review pass 3 and what changed

The reviewer signed `40d469b` (pass 3: the folds and tiles and the
answers to pass 2) with six findings; P3-1 was to be fixed before the
merge. `b35ce42` to `c4e03a8` answer them:

1. P3-1, the gap overflowed its third of a card: the column names were
   kept on one line (`white-space: nowrap`, added for P2-5), and "Train -
   test" with "+2.0" and its arrow did not fit. On a card the gap's name
   now stands above its value, and no column name in sight is kept on one
   line (a name hidden from sight takes no room). The measure above, at
   320, 360 and 390 px, shows no spill; two plants.
2. P3-2: a fold may be neither hidden nor hold a part that is, nor hold
   ids (the wide notes keep them); every link to a note, in the header
   row and on Overall, is a letter in a `<sup class="nm">` that a phone
   hides; three plants. The first form of the last rule read the header
   row only, and its plant, which takes the class off the first letter
   (Overall's), was not found; the rule reads every link to a note now.
3. P3-3, the cascade inside the narrow block: not held; Limits says so.
4. P3-4: `! important` and `!IMPORTANT`, `dvw`, `svw`, `lvw`, `vi`,
   `vmax` and `vmin`, a later rule by `[role`, `aria-hidden` on an element
   around the table or of it (a span aside), a closed `dialog` are found
   (one plant, the section hidden from screen readers); `<caption
   class="vh">` is no longer refused, and `clip-path: none` was meant not
   to be (pass 4 found that it still was; see below). The other false
   alarms stay, failing closed (Limits).
5. P3-5: the table states its column count (`aria-colcount="11"`), and
   the card check holds it; one plant.
6. P3-6: the report's "four folds" are three (with "How to read this
   page", which was one before); the ADR's long line is wrapped.

The commits after `40d469b` (the merge, `roundfiles`, the answers to pass
3) go to review pass 4, and the gate runs on the final commit.

## Review pass 4 and what changed

The reviewer signed `add5d03` (pass 4: the merge, the round reader, the
answers to pass 3) with four findings, none blocking. The gate had not
started on `add5d03` (its job still waited for the lock and was
withdrawn), so `f6e258e` answers the two in the checks:

1. P4-1: the exemption of `clip-path: none` and `clip: auto` gave back
   the space before its look-ahead and refused them as the template
   writes them; it reads `:(?!\s*(?:none|auto)\b)` now.
2. P4-2: `white-space: pre-wrap` and `pre-line` on a column name pass
   (they wrap); `text-wrap: nowrap` is found; a fold hidden from screen
   readers (`aria-hidden`) is found; a link to a note is held by what
   stands before it from the last tag on, so a link after plain text is
   found.

A unit test holds each
(`test_the_forms_review_pass_4_named_are_read_as_they_mean`): the two
clips and the two wrapping forms raise nothing; a clip of the rows'
group, `text-wrap: nowrap`, a fold hidden from screen readers and a note
link after plain text each raise a problem. What is left of P4-2 is in
Limits; P4-3 and P4-4 below.

- P4-3 (a nit, a follow-up): `roundfiles._shown` hides the parts of a
  path that have the form of a kit ID; read-1d's `shown_path` hides every
  part that is not the folder, a catalog unit, a round file name or the
  README. A folder named by a seed or a decision ID would show in the
  page's build error, not in `round check`'s. Using read-1d's function
  from roundfiles is the follow-up, for site or rounds, after both are
  merged.
- P4-4: Limits now say four widths; the review's own texts keep the
  lesson numbers they had when written.

## The gate

On a clean clone of `e262c73` (the fixes of review pass 4; what follows
it on the branch changes docs only, apart from the merge of main below),
from the worktree, on slot 2 of the heavy lock by hand, as the
coordinating session's rule for slots 2 and 3 says:

```
flock /run/lock/specfirst-heavy.2.lock taskset -c 8-11 env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.2.lock scripts/clean_clone_gate.sh site-2 "" e262c7378f87cec19e9cb493b11738f0b8534aa8
```

The job waited for the slot until after main's amendment of ADR-034 was
merged into the worktree, so the script that ran was the amended one; it
counted the slot as its own ("heavy lock
/run/lock/specfirst-heavy.2.lock: held by the caller ... not taken
again") and gated the commit it was given. Its own output ends
`clean_clone_gate exit 0`. Its log is docs/reports/site-2.gate.log; the
summary:

```
gate site-2 at commit e262c7378f87cec19e9cb493b11738f0b8534aa8 (clean)
2336 passed, 77 deselected in 1369.08s (0:22:49)
  the content check: specfirst.score.rounds.content_problems (on the checkout) and specfirst.roundfiles.kit_id_problems
  light: 23 tokens; the closest pair --bar-4 on --surface, 3.10:1
  dark: 23 tokens; the closest pair --muted on --none-bg, 5.96:1
PASS  environment          0.5 s
PASS  lint                 0.1 s
PASS  unit tests        1370.4 s
PASS  workflow             0.1 s
PASS  same bytes, no network     17.0 s
PASS  round files          3.9 s
PASS  page                 6.0 s
PASS  no-JS reading        6.5 s
PASS  card layout          6.3 s
PASS  contrast             3.7 s
PASS  ASCII                0.0 s
GATE site-2: PASS
```

Each check of site-2 finds all its plants on both pages: no-JS reading
14 of 14, card layout 35 of 35, contrast 7 of 7; the checks of site-1
find theirs as in site-1's gate.

### Main merged again after the gate

`fa42f5a` merges main at `5b02b63` (ops' amendment of ADR-034: two slots
of the heavy lock, a lock of CORE). Only docs/lessons.md conflicted: ops
took 124 to 126, so site-2's lessons are 127 to 130. Nothing in src/ or
tests/ conflicted (`src/specfirst/gates.py` merged by itself and holds
both). By the coordinating session's rule, `make test` and `make lint` on
the merge commit keep the gate of `e262c73`:

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1414 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 130 rows, numbered 1 to 130, and none of the new ones is on origin/main
$ python -m specfirst.resources hold gate -- make test
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
2359 passed, 77 deselected in 5597.28s (1:33:17)
```

## Limits

- The gate does not render the page. Widths, wrapping and the look are
  measured above, once, at four widths (320 to 1280 px); a later change
  of the stylesheet needs that measure again (lesson 127). The card check
  does not find `nowrap` on the gap's cell itself, or on a column name
  outside the narrow block (review pass 4, P4-2); the measure would.
- The contrast check knows the pairs of tokens listed in
  `progressgate.PAIRS`, by hand. A rule that sets a new token on a new
  background needs a line there. A colour outside the tokens fails the
  check as hex, as a colour function or as a word in a property that
  takes a colour; a colour in a property outside that list (`filter:
  drop-shadow(...)`, say) passes, and a gradient fails even of tokens.
- The checks read the stylesheet's rules one by one and do not resolve
  the cascade beyond what they name (a rule after the narrow block that
  touches the table fails, as does `!important`; a later rule inside the
  narrow block, or a more specific rule before it, could still undo one).
  Some sound rules fail closed: a width in vw under 100, a later rule that
  names `td` for another table, `summary::-webkit-details-marker` hidden,
  a print rule that hides the filters, a note link in a span inside
  `sup.nm` (P4-2), any `aria-hidden="true"` inside a fold, a decorative
  icon too (P5-1). The width check fails closed on some
  sound forms (`max()`, a `grid` shorthand with rows, the top and bottom
  of a margin shorthand counted with its sides). Ways to hide the table
  other than those named (a height or font size of 0, a transform) pass
  the no-JS check; the screenshots without scripts are the evidence.
- On a card, Open and Branches share a line only when they fit: on the
  live page at 390 px a branch with "no pull request" takes a line of its
  own.
- The filter part of the script runs in no automated check: pages.yml's
  node run covers the freshness part, and the filters were exercised by
  hand as shown above. With scripts off the filters are hidden, and the
  no-JS check holds that every row stands in the page.
- The state filter lists all five states; a state no row has shows
  "Showing 0 of 9 rows."

## For the coordinating session

- The amendment of ADR-040 (as sent, then brought in line with the final
  design: the kind in the unit's cell, 11 columns, empty cells left out
  of a card, the roles, the scored page in the gate).
- The screenshots, in `site-2/c4e03a8/` of the notes folder (those of
  `3c1ba4d` and of `d10949d` beside them), for the check before the
  merge.
- site-2 changes code (gates.py among it): its merge waits for the hold
  on code merges to be lifted.
- For read-1e (track/rounds, not merged), whichever merges second: rounds
  adds `kit_sets` to the three fixtures of tests/unit/progress_fixtures/
  rounds/ and to one test of test_progress.py, and the sealed record of
  the plant `with_kit_id` (progressgate) then needs `kit_sets: "seeds"`,
  so that it fails for its kit ID alone.
- The amendment's decisions 6 and 7 now also say what the folds, the
  tiles, the column numbers and review pass 2 changed.
- pages.yml deploys on every push to main now that `PAGES_ENABLED` is
  set: the merge publishes the new page.
