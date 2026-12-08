# std-3: the edit loop, and how its gate reads "equal" (issue #45, ADR-028)

Work package std-3 (PLAN.md section 13.4, deliverable D1), track std.
PLAN.md: "The `edit-decision` skill, the decision log, and the viewer's
Decisions and Changes views (section 7.6). A demo script with three edits
on the pilot: the end of the treatment-emergent window, the age groups,
and the Total column." Its gate: "for the three scripted edits, the
changed cells predicted from the graph equal the observed diff. An edit
with no catalog alternative is flagged as custom and files a proposal. The
log is written." The part takes in issue #45, which proposes how to read
"equal". The choices are in docs/decisions/ADR-028.md; its decision 1, the
reading, interprets PLAN.md and is the owner's, who approved the
recommended reading (below, "The reading of equal").

PLAN.md, `standard/` (schemas, catalogs, houses, the backlog), every
frozen version, the method registry, the generator and read-2a's kept dry
run are not changed. No model was called and nothing was spent.

## What changed

- `src/specfirst/edit/rebuild.py` (std-2b's module):
  - a diff says by whom the change was observed (`referee`: `full` with
    `--full`, else `rebuild`), carries `surplus` (for cells in all and by
    output, for results and for ADaM columns: predicted, changed, changed
    and predicted, predicted and unchanged, the share) and
    `predicted.rerun` (datasets, analyses and grids made again, each out
    of how many);
  - `sound(made)`: no observed change was missed; `equal(made)`: sound and
    no surplus cell (the strict reading); `problems(made, strict=True)`
    fails a surplus too, by output;
  - `specfirst rebuild --strict`, `--random N` and `--seed TEXT`
    (`sample_edits`: seeded random edits of one to three decisions);
  - `Plants.extra_edges`: `derives_from` edges added to the graph (the
    planted edge that is too wide); `static_cells`: the printed cells a
    set of changed elements reaches by the graph alone (an output whole
    when one of its groupings may list other groups);
  - the lines of a diff name, for a changed cell, the row and column that
    stood at its place before when they differ (`cell_line`), and count
    the changed cells that are moved, gone or new places
    (`place_counts`);
  - a sample of random edits fails when fewer than half of its edits
    build or none changes a printed cell (`random_problems`).
- `src/specfirst/edit/loop.py` (new): `specfirst edit <study>`, the edit
  folder, the decision log and its checks (the chain, the seal, each line
  bound to the diff and grids of its number, the Decisions view held to
  the vector of the log), the custom edit and its proposal, the decision
  records an edit writes, the views.
- `src/specfirst/edit/page.py` (new): the page of an edit folder, with the
  Decisions view and the Changes view, and the check that reads the kind
  and the printed text of every cell back from the page.
- `src/specfirst/cli.py`: the subcommand `edit`; the three new flags of
  `rebuild`.
- `src/specfirst/gates.py`: the gate `std-3`.
- `.claude/skills/edit-decision/SKILL.md` (new): the skill.
- `scripts/edit_demo.sh` (new): the demo.
- `scripts/edit_demo.fragment.yaml` (new): the hand-written fragment of
  the demo's custom edit.
- Tests: tests/unit/test_edit.py (24, no build), tests/edit/ (17 cases
  with builds, marker `evidence`, run by the gate).
- Documents: ADR-028, this report, CLAUDE.md (the commands), lessons 93
  to 97, docs/state/std.md.

## The reading of "equal" (ADR-028, decision 1; issue #45, item 1)

PLAN.md asks that the predicted changed cells "equal" the observed diff.
ADR-026 (decision 6) says the prediction is wider than the change by
design and left the reading to std-3. Issue #45 proposes: every observed
changed cell is predicted and a miss fails (soundness); the full build of
the edited vector gives the observed set (the referee); the predicted
cells that do not change (the surplus) are reported by output and fail
nothing.

What the strict reading (predicted cells = changed cells) would mean on
the pilot was measured before any of this part's code was written: std-2b's
`specfirst rebuild cdiscpilot01 --edit all --full --diff --out
build/std3-measure/cdiscpilot01` wrote one diff per scripted edit (not in
git), and the table below counts their `predicted.cells` and
`changed.cells`. The same edits, on the code of this part, are the case
E1-pilot of the gate (docs/reports/std-3.gate.log, the clean clone of the
commit the gate names), which prints:

```
E1-GATE
```

| Scripted edit | Predicted cells | Changed cells | Predicted, unchanged | Sound | Strict |
| --- | --- | --- | --- | --- | --- |
| teae-window | 786 | 0 | 786 | yes | fails |
| age-groups | 84 | 55 (51 moved, 4 gone) | 29 | yes | fails |
| total-column | 36 | 9 (9 new) | 27 | yes | fails |
| the three | 906 | 64 | 842 (93%) | yes | fails |

A cell is a place: the number of its row and of its column (std-2b,
`rebuild.cell_changes`). The age groups have one row fewer, so every row
below them moves up one place: 51 of the 55 changed cells stand where
another row stood before (moved), and 4 are the places of the last row,
which the table no longer has (gone). Read by row label, the edit changes
the rows of the age groups and their p-value; the rows of sex, ethnicity,
race and height print the same. The lines, the log and the page say so
(`rebuild.place_counts`).

All three are sound, each rebuild is its full build byte for byte, and
the strict reading fails all three. It cannot pass with a static graph:
the pilot's data do not tell "no end" from an end 30 days after the
treatment end (the same ADAE, the same results, the same tables: std-2d
classes `ae.teae.end` unseparated, ADR-027), and only the data say so.
The demographics table is predicted whole, because its rows change
(`whole: Out_DM`): 29 of its places print the same text. The 27 of the
summary are the cells of the three arms' columns, which a Total column
does not change.

The gate std-3 runs the recommended reading. The tool gives both:
`specfirst rebuild --strict` and `problems(made, strict=True)` fail the
surplus by output (case E4-strict: "predicted and unchanged: 27 of 36
cells of Out_AESUM").

The owner's answer (2026-12-07, through the base session): the
recommended reading, as above; PLAN.md is not changed. Their words, in
translation: "no miss is enough (Recommended)". ADR-028 records it in
decision 1.

## Issue #45, item by item

### 1. Soundness, with the full build as referee

`rebuild.diff` lists what changed and was not predicted (`not_predicted`:
cells, results, ADaM columns, output parts; std-2b) and `problems` fails
each. With `--full` the edited vector is built in full, the diff is taken
against that build's truth (the rebuild must be that build, byte for
byte: `full: []`), and the diff says `referee: full`. Without it the diff
says `referee: rebuild`, and the lines say what that means: "observed by
the rebuild itself (no --full: a miss in what it kept is not seen)". The
gate's check "three edits" fails an edit that was not held to a full
build or is not that build.

### 2. The surplus; an edge that is too wide; a missing edge

The surplus is in the diff (`surplus.cells`, `surplus.by_output`,
`surplus.results`, `surplus.columns`) and in the lines above. It fails
nothing.

The edge that is too wide (case E2-wide): the pilot's age groups, with
one `derives_from` edge added to the graph, from `adam:ADAE.TRTEMFL` to
`adam:ADSL.AGEGR1` (`Plants.extra_edges`). The control and the plant
(docs/reports/std-3.gate.log):

```
E2-GATE
```

```
  predicted: 1 spec elements; 5 ADaM columns (ADAE.AOCCFL, ADAE.AOCCPFL, ADAE.AOCCSFL, ADAE.TRTEMFL, ADSL.AGEGR1); 13 analyses; outputs Out_AESOCPT, Out_AESUM, Out_DM (whole: Out_DM); 870 cells
  rebuilt: ADaM ADSL, ADAE (kept: ADVS); 13 analyses run again; groupings listed otherwise: Grp_AGEGR1
  ...
  the full build of the edited vector: the same, byte for byte
  run again: datasets 2 of 3, analyses 13 of 26, outputs 3 of 3
  sound: yes, observed by the full build: 55 of 55 changed cells predicted, 19 of 19 results, 1 of 1 ADaM columns
  surplus: 815 of 870 predicted cells unchanged (93.7%); results 1572 of 1591; ADaM columns 4 of 5; equal (the strict reading): no
    Out_AESOCPT: predicted 762, changed 0, surplus 762 (100.0%)
    Out_AESUM: predicted 24, changed 0, surplus 24 (100.0%)
    Out_DM: predicted 84, changed 55, surplus 29 (34.5%)
```

The edge costs a dataset, 11 analyses and two grids made again, changes
no result (the rebuild is still the full build), and shows where the
issue asks: the surplus rises from 29 to 815 cells, by the cells of the
two adverse event tables, each named with 100%.

The missing edge (case E3-missing). On the pilot's three edits no
observed change crosses a `derives_from` edge between datasets (the
window changes nothing; the age groups are read by the table from the
changed column itself), so an edge removed there fails nothing (lesson
95). It is planted on SEP01's edit `actual-arm` (subject L4 counted in
its planned arm), where `ADVS.TRTA` takes the arm from `ADSL.TRT01A`:
that one edge is dropped from the graph (`Plants.edges`). The control
runs ADVS again; the plant keeps the old ADVS (docs/reports/std-3.gate.log):

```
E3-GATE
```

Both arms of the referee fail the plant: the change of `ADVS.TRTA` was
not predicted, and the rebuild, which kept the old ADVS, is not the full
build. The printed cells are all predicted in both runs (SEP01's one
table reads `ADAE.TRTA` and `ADSL.TRT01A`, whose edges stand): a check of
cells alone would have passed the plant, which is why soundness is held
on ADaM columns and results too, and why the rebuild is held to the full
build byte for byte.

### 3. The Changes view draws three kinds

Per logged edit the page draws every printed cell of every output as
`changed` (before struck through, after in bold), `predicted` (reached by
the decision, the same text on these data) or `not-reached`; a fourth
kind, `missed` (changed and not predicted), appears only when an edit was
not sound. The legend says of the second kind: "Unchanged is a property
of these data, not of the rule". `page.problems` reads the kind of every
cell back from the written page and holds it against the diff (case
L9-page plants a changed cell drawn as predicted and a predicted cell
drawn as not reached; L10-missed an edit with no cell predicted). The
kinds on the pilot's demo page are under "The page", below.

### 4. What a rebuild runs again; random edits

As ADR-026, decision 4: the datasets with a reached column, the analyses
the edit reaches and those whose operations refer to one of them, the
grids of the outputs that name one. The diff now counts it
(`predicted.rerun`; the lines "run again:" above: for the window 1 of 3
datasets, 11 of 26 analyses, 2 of 3 grids). The full build checks it on
the scripted edits (the gates std-2b and std-3), on every single-decision
edit of the pilot (std-2d's matrix: rebuilt from what the graph reaches
and built in full, the two matrices are the same bytes; each rebuild is
not held to its own full build there) and on seeded
random edits of one to three decisions at once: `specfirst rebuild
<study> --random N --full`, in the gate 8 on the pilot and 12 on SEP01
(docs/reports/std-3.gate.log, the check "random edits"):

```
RANDOM-GATE
```

| Study | Random edits | Of one, two, three decisions | Change a printed cell | Do not build | Sound, the rebuild its full build |
| --- | --- | --- | --- | --- | --- |
| cdiscpilot01 | 8 | 5, 1, 2 | 5 | 1 | 7 sound; 8 their full builds |
| sep01 | 12 | 3, 7, 2 | 3 | 0 | 12 sound; 12 their full builds |

The pilot's `random-7` is a vector that does not build (it asks the table
by organ class and term for event counts, whose operation is not bound in
the method registry: std-2d's review, F4): it is not sound (`rebuild.sound`
is false on a failure), and the rebuild fails as the full build does. Such
an edit holds nothing about the prediction, so the sample fails when
fewer than half of its edits build or none changes a printed cell
(`rebuild.random_problems`, from the review's F4; the line "random
edits:" of the output). A sample of
20 says little about what it did not draw: std-2d's matrix (136 values,
each rebuilt and built in full) is the wider check of single decisions.

## The edit loop (PLAN.md section 7.6)

Section 7.6 has four steps; `specfirst edit <study>` is one command per
step, and the skill `.claude/skills/edit-decision` tells an agent which to
run when (ADR-028, decisions 4 to 8).

Step 1, the decision is found (`--list`, `--list ID`) and the edit shown
as two statements (`--set ID UNIT VALUE --show`; nothing is built or
logged):

```
LIST-OUTPUT
```

```
SHOW-OUTPUT
```

Steps 2 to 4, the edit is made (`--set ID UNIT VALUE --reason TEXT
[--full]`): the vector of the folder's log is built in full, the edit is
rebuilt from what the graph reaches and diffed (with `--full` against the
full build of the edited vector), the line is appended to the log, and
the records, the views and the page are written. `scripts/edit_demo.sh
FOLDER` makes the three edits of the plan on the pilot and one edit no
catalog alternative fits. The gate's checks "three edits" and "P1 of the
loop", run in place with the gate's own functions on the tree of this
commit:

```
DEMO-OUTPUT
```

The folder the demo writes:

```
FOLDER-OUTPUT
```

A line of the log (the second edit), and the proposal of the custom
edit:

```
LINE-OUTPUT
```

```
PROPOSAL-OUTPUT
```

### The page

PAGE-OUTPUT

## Planted defects (rule R5)

Every check of the gate, of the diff, of the log, of the folder and of
the page was seen failing on a plant of its own; the review found seven
branches of the folder check that were not (F2), and they are now
planted (L12-folder and the unit tests below). The cases with builds are
tests/edit/ (marker `evidence`; the gate's check "planted defects" runs
the 17 and fails when one is missing from its report); the checks that
need no build are planted in tests/unit/test_edit.py (24 tests, run by
`make test` and CI).

The reading (tests/edit/test_edit_reading.py; the pilot and SEP01):

| Case | What is planted | What the check says |
| --- | --- | --- |
| E1-pilot | nothing: the three edits of the plan, each held to its full build | sound, the rebuild the full build; the surplus is predicted minus changed, by output; the window changes no cell. Its last assertion (the Decisions view) was planted by writing it before its fix: "Before and after", below |
| E2-wide | one edge too wide: `ADAE.TRTEMFL` said to derive from `ADSL.AGEGR1` | nothing fails; ADAE is run again; the surplus rises from 29 to 815 cells and the lines name `Out_AESOCPT` and `Out_AESUM` |
| E3-missing | SEP01, `actual-arm`: the edge `ADVS.TRTA` to `ADSL.TRT01A` dropped | `not predicted: columns adam:ADVS.TRTA`; `the rebuild and the full build: ADaM ADVS: the tables differ in adam:ADVS.TRTA` |
| E4-strict | the strict reading asked of the Total column | `predicted and unchanged: 27 of 36 cells of Out_AESUM` |
| E5-random | nothing: six seeded random edits of SEP01 | the sample is the same twice, one of its edits changes more than one decision, each builds, is sound (`rebuild.sound`) and is its full build |

The loop (tests/edit/test_edit_loop.py; one folder of three edits written
on SEP01, each plant on a copy of it):

| Case | What is planted | What the check says |
| --- | --- | --- |
| L1-loop | nothing | three lines (catalog, catalog, custom); no problem; the custom edit has its record (`asked`), its proposal and its fragment and changes no vector; the kinds drawn add up to the counts of each diff |
| L2-line | the reason of line 1 changed | `line 2: does not follow the line before it` |
| L3-last | the reason of the last line changed | the chain holds (no line follows it); the seal: `not the log the Decisions view was written from`; the next edit is refused with the same words and appends nothing |
| L4-removed | line 2 removed | `line 2: numbered 3`; `line 2: does not follow` |
| L5-diff | a logged diff changed; the grids of a Changes view changed | `changes/0001.json is not the file the line names`; `changes/0002.view.json is not the file the line names` |
| L6-old | the old value of line 2 changed | `line 2: the old value of tfl.columns.total` is not the vector's |
| L7-unflagged | the custom edit logged as a catalog edit; then its proposal removed and its fragment changed | `edit 3: no catalog alternative fits ... not flagged as custom`; the proposal `is not there`; the fragment `is not the file the line names` |
| L8-no-statement | a custom edit without its statement; with a fragment that is a list; an edit with a blank reason; an edit to the value the vector has | each exits 1 (`a custom edit needs its statement`, `the fragment bad.yaml is no YAML mapping`, `needs its reason`, `has that value already`); the log is the same bytes and no proposal is filed |
| L9-page | a changed cell drawn as predicted; a predicted cell drawn as not reached; a script; an edit's section gone; a decision's row gone | `is drawn predicted, and is changed`; `is drawn not-reached, and is predicted`; `the page has a <script>`; `edit 3 has no section`; `the decision ae.teae.end (mod-ae-emergence) has no row` |
| L10-missed | an edit rebuilt with no cell predicted | the edit exits 1 (`edit: FAIL`); the log line says `sound: false` and `not predicted: cells cell:Out_AESUM/r2/c1`; the page draws that cell `missed` |
| L11-again | nothing: the page written again; the three edits again in another folder | the same bytes: the page, and each of the 10 files of the folder |
| L12-folder | each on its own copy: a line not in the canonical form; a sound line with a problem; a line without its diff; a line naming edit 1's diff; edit 1's diff in edit 2's file; a custom line with another ID; a custom line without its proposal; the custom record `stated`; the record of an edited decision removed; the grids of edit 2 removed; a changed cell's row removed from the grids; a decision removed from the Decisions view; its custom edits removed; a printed number changed | `line 1: not in the canonical form`; `edit 1: the rebuild and the full build: planted`; `edit 2: no diff`; `edit 2: names the diff changes/0001.json, not changes/0002.json`; `edit 2: its diff does not change tfl.columns.total ...`; `a custom edit with the ID ...`; `a custom edit that files no proposal`; `the custom record ... is not in decisions.jsonl as asked`; `no record of tfl.columns.total ...`; `its diff or its grids are not in the folder`; `1 changed cells of the diff are in no grid of the page`; `not the vector of the log`; `not the custom edits of the log`; `the cell cell:Out_AESUM/r2/c1 prints ...` |

The checks of the gate (tests/unit/test_edit.py,
`test_the_checks_of_the_std3_gate_fail`: the gate's own functions on
folders written by hand, no build). "three edits" fails when the demo
exits 1, when the folder has a problem, when the first three lines are
not the three edits of the plan in order, when an edit was not held to a
full build, when a rebuild is not its full build, when a change was not
predicted, when there is no custom edit, when there are two, and when the
custom edit keeps no fragment. "P1 of the loop" fails when a file
differs, when one is missing, when the demo exits 1 and when the first
folder is not there. "random edits" fails when either study's run does.

Without a build (tests/unit/test_edit.py): a log line written otherwise
than in the canonical form; the records an edit and a custom edit write,
as `loop.edited_record` and `loop.custom_record` write them, without
`scoring` (the schema says `'scoring' is a required property`); a sample
of random edits where fewer than half build, or none changes a printed
cell (`random_problems`, and `rebuild.main` exits 1 on it); a page whose
predicted cell prints another number, or whose changed cell has its
before and after swapped (`the cell ... prints ..., and its grids say
...`); the place counts of moved, gone and new cells.

### Before and after

Two checks were met by a defect that was really there, and one plant was
wrong.

- The records of a custom edit. The first run of tests/edit
  (build/std3-edit-tests.log, before the fix: 14 of 16 passed) failed
  the control L1 on the folder check: `decisions.jsonl: <root>: 'scoring'
  is a required property`. A custom record (catalog@3's record schema,
  version 1) had no `scoring`. It now has `scoring: excluded` (nothing is
  built from it), and the unit test
  `test_the_records_of_the_loop_fit_the_record_schema` holds the records
  both kinds of edit write, as `loop.edited_record` and
  `loop.custom_record` write them, to the schema itself (lesson 94; the
  first version of the test held a hand-written copy of the catalog
  edit's record, the review's F5).
- The cells the Decisions view gives a decision. The view is written
  before an edit, from the graph alone (`rebuild.static_cells`). E1 now
  asserts that it covers every cell of the tables as they stand that the
  edit then changed. Written before its fix and run on the code without
  it (build/std3-try/e1-before.log), it failed on the age groups:

  ```
  --- E1-pilot
    the Decisions view before the edit: 786 cells reached by 2 other values; 0 standing cells changed, 0 of them not reached
    the Decisions view before the edit: 10 cells reached by 4 other values; 55 standing cells changed, 45 of them not reached
  E           AssertionError: ('age-groups', ['cell:Out_DM/r10/c1', 'cell:Out_DM/r10/c2', 'cell:Out_DM/r10/c3', 'cell:Out_DM/r10/c4', 'cell:Out_DM/r11/c1'])
  1 failed, 4 deselected in 89.33s (0:01:29)
  ```

  The view counted the cells of the analyses the edit reaches, but the
  age groups move the rows of the demographics table, and a cell is a
  place: every cell of it changes place. `static_cells` now counts an
  output whole when one of its groupings may list other groups (its ARS
  element changed, or it is data-driven and its variable is reached), as
  the rebuild's prediction does. After the fix (build/std3-try/e1-after.log,
  on the code of `5d23e1f`; the gate's log of the final commit prints the
  same three lines):

  ```
  --- E1-pilot
    the Decisions view before the edit: 786 cells reached by 2 other values; 0 standing cells changed, 0 of them not reached
    the Decisions view before the edit: 84 cells reached by 4 other values; 55 standing cells changed, 0 of them not reached
    the Decisions view before the edit: 27 cells reached by 3 other values; 0 standing cells changed, 0 of them not reached
  --- E3-missing
  2 passed, 3 deselected in 137.05s (0:02:17)
  ```

  (The Total column changes no standing cell: its nine cells are new.)

- The plant of E3 (lesson 95). The first plant dropped every edge from
  `ADVS.TRTA` to ADSL (five: to `STUDYID`, `USUBJID`, `TRT01A`, `TRTSDTM`
  and `TRTSTMF`) and the test, which
  asks for the one edge that carries the arm, failed on its own plant
  (`assert 5 == 1`). It now drops `ADVS.TRTA` to `ADSL.TRT01A` alone; the
  output under item 2 is that plant's.

## The gate

GATE

## What it does not do

- A custom edit is not built, and a fragment given with it is kept, not
  compiled or checked: the compiler refuses a custom record, and no build
  of this chain takes a hand-written fragment (ADR-028, decision 6).
- A proposal is a file in the edit folder. Nothing is added to
  standard/BACKLOG.yaml and no issue is opened: both are the owner's acts.
- The loop works where `specfirst rebuild` works (ADR-026, decision 1):
  the pilot's own vector, SEP01, a generated kit's folder. The real kit's
  build from Pilot 7's specifications is not edited, and the review page
  of ADR-022 is not changed: the edit loop has a page of its own.
- The cells of a decision in the Decisions view are a lower bound of what
  an arbitrary value reaches: those the values `compiler.other_values`
  tries reach, on the current build. A data-driven grouping that would
  list other groups because the records an analysis reads change is not
  seen without the edited build.
- Rows are not aligned by label. A cell is a place, so an edit that
  changes the number of rows of a table (the age groups) shows every
  later row as changed, each with the row that stood at its place named,
  and counts them apart (moved, gone, new) in the lines, the log and the
  page.
- A proposal does not name the records of standard/BACKLOG.yaml that
  have its target. The demo's custom edit proposes `end_of_study`, which
  catalog@2 removed on the owner's answer (i03.end-of-study-removed); its
  fragment's comment says so, the proposal does not.
- The log is sealed against accident, not against intent: who rewrites
  the log, the diffs and the views together is not seen. A folder without
  its Decisions view has no seal on its last line. Approvals by a named
  person (ADR-022, the owner's answer Q4) are not in the log.
- The skill was not run by a model: its commands are held to the parser
  (unit test) and the demo script runs the same commands. Whether an
  agent finds the right decision from a person's words is not measured
  here.
- The SHA-256 of the diffs std-2b's report quotes are those of its
  commit: a diff now has more fields, so its bytes differ. std-2b's gate
  compares a diff with its own second run and passes.

## Review

REVIEW
