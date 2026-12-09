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
  in a box of 1204 px at 1280 px (lesson 119); with 11, details on second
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
  side; the open items, branches and confirmed defaults; a muted last line,
  the newest round first. The state on the first line is a copy in the unit's cell that only a
  phone shows ("State:" for screen readers), and the State cell gives way.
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

Both pages were built from commit `3c1ba4d` at 2026-12-09 08:00 UTC: the
checkout's page ("live", nothing scored yet, the API answers of the
fixtures) and the page of `progressgate.scored_repository` ("demo", four
rows with rounds). Google Chrome 158.0.8127.91 for Windows, headless
(`--headless=new`, a profile of its own in a scratch folder, extensions
off), was driven over its DevTools protocol by a node script, shoot.mjs,
under node v22.15.0 for Windows. For each page it set the viewport (390 px
as a mobile device, 1280 px), `prefers-color-scheme` light or dark and
`prefers-reduced-motion: reduce`, turned scripts off for one shot, loaded
the file, measured, and took a full-height screenshot; then it exercised
the filters. The script lies outside the repository and the gate; a copy
is with the screenshots, in the notes folder of this group of sessions,
`site-2/3c1ba4d/shoot.mjs`. `$S` is a scratch folder outside every
checkout.

```text
# WSL, in the worktree, after . scripts/env.sh:
$ specfirst progress --out $S/live --api tests/unit/progress_fixtures/api --built-at 2026-12-09T08:00:00Z
progress: 9 rows (9 not scored); commit 3c1ba4d51ed1; API available; wrote .../live/index.html and .../live/progress.json
$ python -m specfirst.progressgate demo $S/demo 2026-12-09T08:00:00Z
progress: 9 rows (5 not scored, 3 scored on train or dev, 1 scored on test); commit adf769b263b2; API available; wrote .../demo/index.html and .../demo/progress.json
# Windows, Git Bash, in $S:
$ "/c/Program Files/nodejs/node.exe" shoot.mjs "$S/shots" "live=file:///$S/live/index.html" "demo=file:///$S/demo/index.html"
live-390-light.png           doc 390/390   box [358, 358]   h 3339 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
live-390-light-noscript.png  doc 390/390   box [358, 358]   h 3087 filters hidden | Turns stale 26 hours after the build |
live-390-dark.png            doc 390/390   box [358, 358]   h 3339 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
live-1280-light.png          doc 1280/1280 box [1246, 1246] h 2230 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
live-1280-dark.png           doc 1280/1280 box [1246, 1246] h 2230 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-390-light.png           doc 390/390   box [358, 358]   h 3723 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-390-light-noscript.png  doc 390/390   box [358, 358]   h 3471 filters hidden | Turns stale 26 hours after the build |
demo-390-dark.png            doc 390/390   box [358, 358]   h 3723 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-1280-light.png          doc 1280/1280 box [1246, 1246] h 2428 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.
demo-1280-dark.png           doc 1280/1280 box [1246, 1246] h 2428 filters shown  | Fresh: built 0 h ago; stale after 26 hours | Showing 9 of 9 rows.

live-390-*   cards 173 173 173 173 173 173 173 194 197
live-1280-*  rows  56 56 56 56 56 76 56 76 55 | cols 307 118 88 88 93 80 110 88 97 82 95
demo-390-*   cards 148 148 148 214 148 214 190 169 214
demo-1280-*  rows  56 76 76 73 56 76 73 76 72 | cols 243 187 90 90 89 80 90 88 97 96 95
```

"doc" is the document's `scrollWidth`/`clientWidth`, "box" the table
box's: equal means nothing scrolls sideways, at either width. "cards" are
the heights of the rows in px. At 390 px the pages were, in px:

| Commit | What changed | live | demo |
| --- | --- | --- | --- |
| `1ea0837` | the first screenshots | 6223 | 6340 |
| `d10949d` | the compact card | 4930 | 5044 |
| `3c1ba4d` | the tiles three to a row and the four folds | 3339 | 3723 |

The demo's nine cards took about 2890 px before the compact card and
1593 px now (55 %); the tiles and the folds took the rest. The 1280 px
measures are those of `d10949d`, unchanged. The screenshots are with the
coordinating session (the notes folder of this group, `site-2/3c1ba4d/`),
not in the repository. A screenshot of a page with an inner scroll box
shows the box's first screen only (lesson 121); at 1280 px all nine rows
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
Python made each `\b` a backspace (lesson 122). The test of the plants
stopped on it.

## The gate

GATE

## Limits

- The gate does not render the page. Widths, wrapping and the look are
  measured above, once, at two widths; a later change of the stylesheet
  needs that measure again (lesson 119).
- The contrast check knows the pairs of tokens listed in
  `progressgate.PAIRS`, by hand. A rule that sets a new token on a new
  background needs a line there. A colour outside the tokens fails the
  check as hex, as a colour function or as a word in a property that
  takes a colour; a colour in a property outside that list (`filter:
  drop-shadow(...)`, say) passes, and a gradient fails even of tokens.
- The checks read the stylesheet's rules one by one and do not resolve
  the cascade beyond what they name (a rule after the narrow block that
  touches the table fails, as does `!important`; a more specific rule
  before it could still undo one). The width check fails closed on some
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
- The screenshots, in `site-2/3c1ba4d/` of the notes folder (those of
  `d10949d` in `site-2/`), for the check before the merge.
- The amendment's decisions 6 and 7 now also say what the folds, the
  tiles, the column numbers and review pass 2 changed.
- pages.yml deploys on every push to main now that `PAGES_ENABLED` is
  set: the merge publishes the new page.
