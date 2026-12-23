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
- Tests: tests/unit/test_edit.py (26, no build), tests/edit/ (17 cases
  with builds, marker `evidence`, run by the gate).
- Documents: ADR-028, this report, CLAUDE.md (the commands), lessons 99
  to 103, docs/state/std.md.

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
--- E1-pilot
rebuild --diff teae-window on cdiscpilot01/sdtm:
  ...
  predicted: 2 spec elements; 4 ADaM columns (ADAE.AOCCFL, ADAE.AOCCPFL, ADAE.AOCCSFL, ADAE.TRTEMFL); 11 analyses; outputs Out_AESOCPT, Out_AESUM; 786 cells
  rebuilt: ADaM ADAE (kept: ADSL, ADVS); 11 analyses run again
  changed: ADaM none; 0 results; 0 cells
  the full build of the edited vector: the same, byte for byte
  run again: datasets 1 of 3, analyses 11 of 26, outputs 2 of 3
  sound: yes, observed by the full build: 0 of 0 changed cells predicted, 0 of 0 results, 0 of 0 ADaM columns
  surplus: 786 of 786 predicted cells unchanged (100.0%); results 1572 of 1572; ADaM columns 4 of 4; equal (the strict reading): no
  ...
rebuild --diff age-groups on cdiscpilot01/sdtm:
  ...
  predicted: 1 spec elements; 1 ADaM columns (ADSL.AGEGR1); 2 analyses; outputs Out_DM (whole: Out_DM); 84 cells
  rebuilt: ADaM ADSL (kept: ADAE, ADVS); 2 analyses run again; groupings listed otherwise: Grp_AGEGR1
  changed: ADaM ADSL.AGEGR1 264; 19 results; 55 cells (51 at a place another row or column held before; 4 at a place the table no longer has); output parts {'Out_DM': ['rows']}
  ...
  the full build of the edited vector: the same, byte for byte
  run again: datasets 1 of 3, analyses 2 of 26, outputs 1 of 3
  sound: yes, observed by the full build: 55 of 55 changed cells predicted, 19 of 19 results, 1 of 1 ADaM columns
  surplus: 29 of 84 predicted cells unchanged (34.5%); results 0 of 19; ADaM columns 0 of 1; equal (the strict reading): no
  ...
rebuild --diff total-column on cdiscpilot01/sdtm:
  ...
  predicted: 12 spec elements; 0 ADaM columns; 9 analyses; outputs Out_AESUM (whole: Out_AESUM); 36 cells
  rebuilt: ADaM none (kept: ADSL, ADAE, ADVS); 9 analyses run again; groupings listed otherwise: Grp_Total_AESUM
  changed: ADaM none; 17 results; 9 cells (9 at a new place); output parts {'Out_AESUM': ['columns']}
  ...
  the full build of the edited vector: the same, byte for byte
  run again: datasets 0 of 3, analyses 9 of 35, outputs 1 of 3
  sound: yes, observed by the full build: 9 of 9 changed cells predicted, 17 of 17 results, 0 of 0 ADaM columns
  surplus: 27 of 36 predicted cells unchanged (75.0%); results 0 of 17; ADaM columns 0 of 0; equal (the strict reading): no
  ...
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
--- E2-wide
rebuild --diff age-groups on cdiscpilot01/sdtm:
  ...
  predicted: 1 spec elements; 1 ADaM columns (ADSL.AGEGR1); 2 analyses; outputs Out_DM (whole: Out_DM); 84 cells
  rebuilt: ADaM ADSL (kept: ADAE, ADVS); 2 analyses run again; groupings listed otherwise: Grp_AGEGR1
  ...
  the full build of the edited vector: the same, byte for byte
  run again: datasets 1 of 3, analyses 2 of 26, outputs 1 of 3
  sound: yes, observed by the full build: 55 of 55 changed cells predicted, 19 of 19 results, 1 of 1 ADaM columns
  surplus: 29 of 84 predicted cells unchanged (34.5%); results 0 of 19; ADaM columns 0 of 1; equal (the strict reading): no
    Out_DM: predicted 84, changed 55, surplus 29 (34.5%)
```

```
rebuild --diff age-groups on cdiscpilot01/sdtm:
  ...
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
101). It is planted on SEP01's edit `actual-arm` (subject L4 counted in
its planned arm), where `ADVS.TRTA` takes the arm from `ADSL.TRT01A`:
that one edge is dropped from the graph (`Plants.edges`). The control
runs ADVS again; the plant keeps the old ADVS (docs/reports/std-3.gate.log):

```
--- E3-missing
rebuild --diff actual-arm on sep01/reference:
  trt.actual.source (mod-treatment): 'Actual treatment is the actual arm of the subject (DM.ACTARM).' -> 'Actual treatment is the same as planned treatment.'
  predicted: 1 spec elements; 3 ADaM columns (ADAE.TRTA, ADSL.TRT01A, ADVS.TRTA); 7 analyses; outputs Out_AESUM; 21 cells
  rebuilt: ADaM ADSL, ADAE, ADVS; 7 analyses run again
  changed: ADaM ADSL.TRT01A 1, ADVS.TRTA 2; 11 results; 11 cells
  ...
  the full build of the edited vector: the same, byte for byte
  run again: datasets 3 of 3, analyses 7 of 7, outputs 1 of 1
  sound: yes, observed by the full build: 11 of 11 changed cells predicted, 11 of 11 results, 2 of 2 ADaM columns
  ...
rebuild --diff actual-arm on sep01/reference:
  trt.actual.source (mod-treatment): 'Actual treatment is the actual arm of the subject (DM.ACTARM).' -> 'Actual treatment is the same as planned treatment.'
  predicted: 1 spec elements; 2 ADaM columns (ADAE.TRTA, ADSL.TRT01A); 7 analyses; outputs Out_AESUM; 21 cells
  rebuilt: ADaM ADSL, ADAE (kept: ADVS); 7 analyses run again
  changed: ADaM ADSL.TRT01A 1, ADVS.TRTA 2; 11 results; 11 cells
  ...
  the full build of the edited vector: 1 differences
  run again: datasets 2 of 3, analyses 7 of 7, outputs 1 of 1
  sound: NO, observed by the full build: 11 of 11 changed cells predicted, 11 of 11 results, 1 of 2 ADaM columns
  surplus: 10 of 21 predicted cells unchanged (47.6%); results 28 of 39; ADaM columns 1 of 2; equal (the strict reading): no
    Out_AESUM: predicted 21, changed 11, surplus 10 (47.6%)
  problem: not predicted: columns adam:ADVS.TRTA
  problem: the rebuild and the full build: ADaM ADVS: the tables differ in adam:ADVS.TRTA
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
rebuild cdiscpilot01: the old vector (56 decisions) built in full on cdiscpilot01/sdtm in 20.2 seconds
...
rebuild --diff random-7 on cdiscpilot01/sdtm:
  demo.age.groups (mod-demographics): 'Age groups are below 65, 65 to 80 (80 included), and above 80 years.' -> 'Age groups are below 65 years, and 65 years and above.'
  tfl.ae.socpt.counts (tfl-ae-soc-pt): 'The adverse event table by system organ class and preferred term counts subjects.' -> 'The adverse event table by system organ class and preferred term counts subjects and events.'
  tfl.quantile.definition (tfl-demographics): 'Quantiles in the demographics table follow SAS definition 5 (R type 2), the empirical distribution function with averaging.' -> 'Quantiles in the demographics table follow R type 7, linear interpolation of the order statistics.'
  predicted: 9 spec elements; 1 ADaM columns (ADSL.AGEGR1); 0 analyses; outputs none; 0 cells
  rebuilt: ADaM ADSL (kept: ADAE, ADVS); 0 analyses run again; groupings listed otherwise: Grp_AGEGR1
  the edited vector fails: results: operation 'Mth_EventCount_n' ('Count of records') of method 'Mth_EventCount' is not bound to the method registry
  the full build of the edited vector: the same, byte for byte
  run again: datasets 1 of 3, analyses 0 of 0, outputs 0 of 0
  seconds: rebuild 2.3, full build 23.8
...
random edits: 8; 7 build, 7 of them sound; 5 change a printed cell; 1 do not build
rebuild: PASS
rebuild sep01: the old vector (36 decisions) built in full on sep01/reference in 0.9 seconds
...
random edits: 12; 12 build, 12 of them sound; 3 change a printed cell; 0 do not build
rebuild: PASS
-- PASS random edits (310.1 s)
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
logged). Run in this worktree at `156596f` (its code unchanged; under
WSL, `. scripts/env.sh`), each into its own log (build/std3-fix/list.log
and show.log, not in git); the folder `build/std3-fix/empty` was removed
before and does not exist after them:

```
$ specfirst edit cdiscpilot01 --folder build/std3-fix/empty --list ae.teae.end > build/std3-fix/list.log 2>&1; echo "list=$?"
list=0
$ cat build/std3-fix/list.log
ae.teae.end: When does treatment emergence end?
  units: mod-ae-emergence
  no_end
    {"rule": "no_end"}: Treatment emergence has no end date.
  last_dose_plus_days: slots days (int; for example 30)
    {"days": 30, "rule": "last_dose_plus_days"}: Treatment emergence ends 30 days after the treatment end date, that day included.
```

```
$ specfirst edit cdiscpilot01 --folder build/std3-fix/empty --set ae.teae.end mod-ae-emergence '{"rule": "last_dose_plus_days", "days": 30}' --show > build/std3-fix/show.log 2>&1; echo "show=$?"
show=0
$ cat build/std3-fix/show.log
edit ae.teae.end (mod-ae-emergence) of cdiscpilot01:
  old: Treatment emergence has no end date.
  new: Treatment emergence ends 30 days after the treatment end date, that day included.
$ ls build/std3-fix/empty
ls: cannot access 'build/std3-fix/empty': No such file or directory
```

Steps 2 to 4, the edit is made (`--set ID UNIT VALUE --reason TEXT
[--full]`): the vector of the folder's log is built in full, the edit is
rebuilt from what the graph reaches and diffed (with `--full` against the
full build of the edited vector), the line is appended to the log, and
the records, the views and the page are written. `scripts/edit_demo.sh
FOLDER` makes the three edits of the plan on the pilot and one edit no
catalog alternative fits. The gate's checks "three edits" and "P1 of the
loop" run it twice, into build/gates/std-3/demo-1 and demo-2 of the
clean clone, and end (docs/reports/std-3.gate.log):

```
edit_demo: the page is /tmp/specfirst-clean-ALSZBZ/specfirst/build/gates/std-3/demo-1/index.html
the log: 4 lines, /tmp/specfirst-clean-ALSZBZ/specfirst/build/gates/std-3/demo-1/decisions.log.jsonl
edit 1 ae.teae.end: observed by the full build; 0 of 0 changed cells predicted; 786 of 786 predicted cells unchanged; equal (the strict reading): no
    Out_AESOCPT: predicted 762, changed 0, surplus 762 (100.0%)
    Out_AESUM: predicted 24, changed 0, surplus 24 (100.0%)
edit 2 demo.age.groups: observed by the full build; 55 of 55 changed cells predicted (51 at a place another row or column held before; 4 at a place the table no longer has); 29 of 84 predicted cells unchanged; equal (the strict reading): no
    Out_DM: predicted 84, changed 55, surplus 29 (34.5%)
edit 3 tfl.columns.total: observed by the full build; 9 of 9 changed cells predicted (9 at a new place); 27 of 36 predicted cells unchanged; equal (the strict reading): no
    Out_AESUM: predicted 36, changed 9, surplus 27 (75.0%)
edit 4 custom:ae-teae-end-end_of_study: flagged as custom (entry ae.teae.end has no alternative 'end_of_study'); proposal proposals/0004-ae-teae-end-end_of_study.yaml; fragment proposals/0004-ae-teae-end-end_of_study.fragment.yaml
-- PASS three edits (182.9 s)
...
P1 changes/0001.json: the same bytes, sha256 b62a6d5c5b4cb432b849e39e1042b624dbec4f7e2da1744316ee5990d9023e6f
P1 changes/0001.view.json: the same bytes, sha256 6870481605ec45d0fde50a563b63f07bc6a0ec4baa9fc5ec24e4b709c83b65cc
P1 changes/0002.json: the same bytes, sha256 8118bfdfe90aeb3a3c812b2aaab4202b3b3d1c2c80dd6a7f369d249c98c44f18
P1 changes/0002.view.json: the same bytes, sha256 2c352c32ba0ff99f64090c6cef35d696eadf334f4a467906d54359d52723e266
P1 changes/0003.json: the same bytes, sha256 2a6076347a972958741b607eef5052f4bacd27f46238e2a0cf471e06729ed761
P1 changes/0003.view.json: the same bytes, sha256 9751c8d1a1f385a872988e4fd3d15131e4acb0c5090f33efe7af98658a0b800e
P1 decisions.jsonl: the same bytes, sha256 3e4b4c993d70a608fcc12842b59b15ff881db535e66070c00f15c6f559a833f3
P1 decisions.log.jsonl: the same bytes, sha256 5718e7374da12adc79e2ef90416ecd3f8ef5290f31425b6b2896bf2e66bb1a63
P1 decisions.view.json: the same bytes, sha256 39afd4f87daad4f2489d560d4bf0d643c3aff9adfc97a25ee447ae5ff1c06d4e
P1 index.html: the same bytes, sha256 cf9cd8ed92249a4b0ff1f58091790e893c3faa99c27a0a397a0600e7f8adbad6
P1 proposals/0004-ae-teae-end-end_of_study.fragment.yaml: the same bytes, sha256 0301c49741054be89b4c58c7a57396682730426c66e5b907473f3242b189cb31
P1 proposals/0004-ae-teae-end-end_of_study.yaml: the same bytes, sha256 af6d6b0f99e432635998037c6d2423368c87cc77027de3aee8e06a88c77e6787
-- PASS P1 of the loop (197.4 s)
```

The folder the demo writes, as the clean-clone script copied it back
(build/gates/std-3/clone/demo-1, not in git): its SHA-256, the bytes, the
file. The hashes are those of the P1 lines above.

```
$ cd build/gates/std-3/clone/demo-1
$ find . -type f | sort | sed 's|^\./||' | while read f; do printf '%s  %s  %s\n' "$(sha256sum "$f" | cut -c1-64)" "$(wc -c < "$f")" "$f"; done
b62a6d5c5b4cb432b849e39e1042b624dbec4f7e2da1744316ee5990d9023e6f  26365  changes/0001.json
6870481605ec45d0fde50a563b63f07bc6a0ec4baa9fc5ec24e4b709c83b65cc  120759  changes/0001.view.json
8118bfdfe90aeb3a3c812b2aaab4202b3b3d1c2c80dd6a7f369d249c98c44f18  38497  changes/0002.json
2c352c32ba0ff99f64090c6cef35d696eadf334f4a467906d54359d52723e266  130898  changes/0002.view.json
2a6076347a972958741b607eef5052f4bacd27f46238e2a0cf471e06729ed761  13235  changes/0003.json
9751c8d1a1f385a872988e4fd3d15131e4acb0c5090f33efe7af98658a0b800e  125377  changes/0003.view.json
3e4b4c993d70a608fcc12842b59b15ff881db535e66070c00f15c6f559a833f3  1462  decisions.jsonl
5718e7374da12adc79e2ef90416ecd3f8ef5290f31425b6b2896bf2e66bb1a63  3417  decisions.log.jsonl
39afd4f87daad4f2489d560d4bf0d643c3aff9adfc97a25ee447ae5ff1c06d4e  130049  decisions.view.json
cf9cd8ed92249a4b0ff1f58091790e893c3faa99c27a0a397a0600e7f8adbad6  473465  index.html
0301c49741054be89b4c58c7a57396682730426c66e5b907473f3242b189cb31  773  proposals/0004-ae-teae-end-end_of_study.fragment.yaml
af6d6b0f99e432635998037c6d2423368c87cc77027de3aee8e06a88c77e6787  612  proposals/0004-ae-teae-end-end_of_study.yaml
```

A line of the log (the second edit; `time` is the demo's fixed clock),
and the proposal of the custom edit:

```
$ sed -n 2p decisions.log.jsonl
{"cells": {"changed": 55, "gone": 4, "moved": 51, "new": 0, "predicted": 84, "surplus": 29}, "diff": "changes/0002.json", "diff_sha256": "8118bfdfe90aeb3a3c812b2aaab4202b3b3d1c2c80dd6a7f369d249c98c44f18", "id": "demo.age.groups", "kind": "catalog", "n": 2, "new": {"rule": "lt65_ge65"}, "new_statement": "Age groups are below 65 years, and 65 years and above.", "old": {"rule": "lt65_65to80_gt80"}, "old_statement": "Age groups are below 65, 65 to 80 (80 included), and above 80 years.", "previous": "dc2d8c1daaa46144c6f8408fcf206731d35d2e9f405d5129e810887b96ca21a6", "reason": "Two age groups: below 65, and 65 and above.", "referee": "full", "sound": true, "study": "cdiscpilot01", "time": "2026-12-07T00:00:02Z", "unit": "mod-demographics", "view": "changes/0002.view.json", "view_sha256": "2c352c32ba0ff99f64090c6cef35d696eadf334f4a467906d54359d52723e266"}
```

```
$ cat proposals/0004-ae-teae-end-end_of_study.yaml
proposal:
  alternatives:
  - no_end
  - last_dose_plus_days
  catalog: catalog@3
  fragment: proposals/0004-ae-teae-end-end_of_study.fragment.yaml
  id: p0004.ae-teae-end-end_of_study
  kind: add an alternative
  layer: catalog
  log_line: 4
  no_alternative_fits: entry ae.teae.end has no alternative 'end_of_study'
  reason: Count events up to the end of the study as treatment-emergent.
  record: custom:ae-teae-end-end_of_study
  statement: Treatment emergence ends at the end of the study.
  status: open
  study: cdiscpilot01
  target: ae.teae.end
  unit: mod-ae-emergence
  value:
    rule: end_of_study
```

### The page

index.html of that folder: the Decisions view (the vector after the four
edits, the custom edit apart, each decision with its record, its status,
its P4 class from std-2d where the record has one, and the cells another
value of its entry reaches), then the Changes view, the last edit first.
Each edit has its section: the reason, the old and new statements,
whether every observed change was predicted and by whom it was observed,
the counts of cells, results and ADaM columns, what was run again, then
one grid per output, drawn whole, under a heading that counts its kinds;
an output no cell of which is reached is folded. The headings of the four
sections:

```
$ perl -0ne 'while (/(<h2>Edit .*?<\/h2>|<h3><code>Out_\w+<\/code>.*?<\/h3>|<summary><code>Out_\w+<\/code>: \d+ changed.*?<\/summary>)/g) { my $s=$1; $s =~ s/<[^>]*>//g; print "$s\n"; }' index.html
Edit 4: custom:ae-teae-end-end_of_study (mod-ae-emergence)
Edit 3: tfl.columns.total (tfl-ae-summary)
Out_AESOCPT: 0 changed; 0 predicted, unchanged; 765 not reached
Out_AESUM: 9 changed (9 at a new place); 27 predicted, unchanged; 0 not reached; other parts that differ: columns
Out_DM: 0 changed; 0 predicted, unchanged; 80 not reached
Edit 2: demo.age.groups (mod-demographics)
Out_AESOCPT: 0 changed; 0 predicted, unchanged; 765 not reached
Out_AESUM: 0 changed; 0 predicted, unchanged; 27 not reached
Out_DM: 55 changed (51 at a place another row or column held before; 4 at a place the table no longer has); 29 predicted, unchanged; 0 not reached; other parts that differ: rows
Edit 1: ae.teae.end (mod-ae-emergence)
Out_AESOCPT: 0 changed; 762 predicted, unchanged; 3 not reached
Out_AESUM: 0 changed; 24 predicted, unchanged; 3 not reached
Out_DM: 0 changed; 0 predicted, unchanged; 84 not reached
```

The kinds of an edit count the cells of the table after it and those it
no longer has: the summary has 27 cells before the Total column and 36
after it (9 new); the demographics table has 84 before the age groups and
80 after them, and edit 2 counts 84 (4 gone). The page is one file with
no script, no `src` and no link out (`grep` finds none); the page check
(`page.problems`) reads the kind and the printed text of each of these
cells back from it.

## Planted defects (rule R5)

Every check of the gate, of the diff, of the log, of the folder and of
the page was seen failing on a plant of its own. The review found seven
branches of the folder check that were not (F2) and, in its second pass,
two more (F14: a line that names the grids of another edit, a folder
without its page); all are now planted (L12-folder and the unit tests
below). The cases with builds are tests/edit/ (marker `evidence`; the
gate's check "planted defects" runs the 17 and fails when one is missing
from its report); the checks that need no build are planted in
tests/unit/test_edit.py (26 tests, run by `make test` and CI).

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
...`); the place counts of moved, gone and new cells; a catalog line that
names the diff or the grids of another number (`edit 2: names the view
changes/0001.view.json, not changes/0002.view.json`) and a folder without
its page (`index.html: not written`; F14); a line whose number is no
integer: none, a text, or `true`, which Python counts equal to 1
(`decisions.log.jsonl line 1: numbered None`; F17: the folder check
raised on it before, see "Before and after").

### Before and after

Two checks were met by a defect that was really there, one plant was
wrong, and the review's second pass found a defect of the folder check
itself.

- The records of a custom edit. The first run of tests/edit
  (build/std3-edit-tests.log, before the fix: 14 of 16 passed) failed
  the control L1 on the folder check: `decisions.jsonl: <root>: 'scoring'
  is a required property`. A custom record (catalog@3's record schema,
  version 1) had no `scoring`. It now has `scoring: excluded` (nothing is
  built from it), and the unit test
  `test_the_records_of_the_loop_fit_the_record_schema` holds the records
  both kinds of edit write, as `loop.edited_record` and
  `loop.custom_record` write them, to the schema itself (lesson 100; the
  first version of the test held a hand-written copy of the catalog
  edit's record, the review's F5).
- The cells the Decisions view gives a decision. The view is written
  before an edit, from the graph alone (`rebuild.static_cells`). E1 now
  asserts that it covers every cell of the tables as they stand that the
  edit then changed. Written before its fix and run on the code without
  it, it failed on the age groups (`SPECFIRST_STRICT=1 python -m pytest
  tests/edit/test_edit_reading.py -s -q -m evidence -k E1`, into
  build/std3-try/e1-before.log; lines 2, 14, 32, 78 and 93 of its 93, the
  rest left out at each "..."):

  ```
  --- E1-pilot
  ...
    the Decisions view before the edit: 786 cells reached by 2 other values; 0 standing cells changed, 0 of them not reached
  ...
    the Decisions view before the edit: 10 cells reached by 4 other values; 55 standing cells changed, 45 of them not reached
  ...
  E           AssertionError: ('age-groups', ['cell:Out_DM/r10/c1', 'cell:Out_DM/r10/c2', 'cell:Out_DM/r10/c3', 'cell:Out_DM/r10/c4', 'cell:Out_DM/r11/c1'])
  ...
  1 failed, 4 deselected in 89.33s (0:01:29)
  ```

  The view counted the cells of the analyses the edit reaches, but the
  age groups move the rows of the demographics table, and a cell is a
  place: every cell of it changes place. `static_cells` now counts an
  output whole when one of its groupings may list other groups (its ARS
  element changed, or it is data-driven and its variable is reached), as
  the rebuild's prediction does. After the fix (the same command with
  `-k "E1 or E3"`, into build/std3-try/e1-after.log, on the code of
  `5d23e1f`; lines 2, 14, 32, 50, 52 and 90 of its 90; the gate's log of
  the final commit prints the same three lines):

  ```
  --- E1-pilot
  ...
    the Decisions view before the edit: 786 cells reached by 2 other values; 0 standing cells changed, 0 of them not reached
  ...
    the Decisions view before the edit: 84 cells reached by 4 other values; 55 standing cells changed, 0 of them not reached
  ...
    the Decisions view before the edit: 27 cells reached by 3 other values; 0 standing cells changed, 0 of them not reached
  ...
  --- E3-missing
  ...
  2 passed, 3 deselected in 137.05s (0:02:17)
  ```

  (The Total column changes no standing cell: its nine cells are new.)

- The plant of E3 (lesson 101). The first plant dropped every edge from
  `ADVS.TRTA` to ADSL (five: to `STUDYID`, `USUBJID`, `TRT01A`, `TRTSDTM`
  and `TRTSTMF`) and the test, which
  asks for the one edge that carries the arm, failed on its own plant
  (`assert 5 == 1`). It now drops `ADVS.TRTA` to `ADSL.TRT01A` alone; the
  output under item 2 is that plant's.
- A log line whose number is no integer (the review's second pass, F17,
  found by reading the code). The folder check found an edit's files by
  its number and raised on a line without one, and `log_problems` let a
  line numbered `true` pass, since Python counts `True` equal to 1. The
  edit command refuses such a folder first and the gate counts a crash as
  a failure, so nothing passed wrongly. The unit test
  `test_a_line_whose_number_is_not_an_integer_is_named_not_raised`, run
  on the code before the fix (`loop.py` of `b20a0af` put in place for one
  run: `python -m pytest tests/unit/test_edit.py -q -p no:cacheprovider
  -k "not_an_integer or another_edit"`, into
  build/std3-fix/f14-f17-before.log; lines 1, 20, 28, 29, 41, 44, 46, 48
  and 49 of its 49, the rest left out at each "..."), and on the code of
  `156596f` (the whole file, the same command without `-k`, into
  f14-f17-after.log, both of its 2 lines):

  ```
  .F                                                                       [100%]
  ...
  >       none = planted([{k: v for k, v in entries[0].items() if k != "n"}, entries[1]])
  ...
  src/specfirst/edit/loop.py:584: in folder_problems
      found += _bound(folder, entry)
  ...
  >       for field, name in (("diff", f"{CHANGES}/{number:04d}.json"),
  ...
  E                           TypeError: unsupported format string passed to NoneType.__format__
  ...
  src/specfirst/edit/loop.py:635: TypeError
  ...
  FAILED tests/unit/test_edit.py::test_a_line_whose_number_is_not_an_integer_is_named_not_raised
  1 failed, 1 passed, 24 deselected in 8.91s
  ```

  ```
  ..........................                                               [100%]
  26 passed in 7.91s
  ```

  The test of F14 (`another_edit`) passes on both: its checks were there,
  and it is the plant that shows them failing. The full unit suite on
  `156596f` (`python -m pytest -m "not evidence" -q`, lesson 58; into
  build/std3-fix/unit-all.log): `1959 passed, 77 deselected`.

## The gate

`specfirst gate std-3` (gates.py, ADR-028): environment, pins, lint, unit
tests, three edits, P1 of the loop, random edits, planted defects, cache
untouched, ASCII. Against PLAN.md's gate: the three scripted edits are
sound, each observed by the full build of its edited vector and each
rebuild that build byte for byte (the check "three edits"; the reading of
"equal" above); the custom edit is flagged and files its proposal (edit 4
of the demo); the log is written, four lines, and a second run of the demo
writes the same bytes (the check "P1 of the loop").

### On clean clones

The gates first ran on clean clones of `61a1446` (the review's first
fixes): std-3 passed there. While std-2b ran, main moved (ops-1, ADR-034),
so that run was stopped and main was merged into track/std (`b20a0af`).
The review's second pass gave `156596f`, and the gates that count ran on
clean clones of it, one after the other under the lock, on 2026-12-08:
std-3, and the gates its code reaches, std-2b (the diff, the check and
the command of `rebuild`, which this part changes) and std-2d (its matrix
is rebuilt by the same `rebuild`). The command, per gate (the script sees
the lock held by its caller and does not take it again):

```
flock /run/lock/specfirst-heavy.lock taskset -c 0-3 bash scripts/clean_clone_gate.sh <wp> /mnt/d/trial_work/specfirst/.git 156596f80bb0b18e4db8fc8bc561967f06e0aaf8
```

All three passed; each ran the full unit suite, `1959 passed, 77
deselected`:

| Gate | Time (EST, 2026-12-08) | Checks | What it holds here |
| --- | --- | --- | --- |
| std-3 | 02:55 to 03:25 | 10 | the three edits and the custom one; P1 of the loop; 20 random edits; the planted defects (17 cases) |
| std-2b | 03:25 to 03:49 | 9 | the rebuild of 13 edits on the pilot and SEP01, each sound and its full build; P1 of the diff; the planted defects |
| std-2d | 03:49 to 05:51 | 11 | by result; the matrix, rebuilt and built in full, the same bytes |

Their logs are docs/reports/std-3.gate.log, std-3.std-2b.gate.log and
std-3.std-2d.gate.log, as each clean clone wrote them (`gate <wp> at
commit 156596f80bb0b18e4db8fc8bc561967f06e0aaf8 (clean)` on the first
line). The blocks quoted above from docs/reports/std-3.gate.log are of
that log (the demo folder listed under "The edit loop" is the copy of its
clean clone). std-3's ends:

```
PASS  environment          0.4 s
PASS  pins                 1.6 s
PASS  lint                 0.1 s
PASS  unit tests         825.7 s
PASS  three edits        182.9 s
PASS  P1 of the loop     197.4 s
PASS  random edits       310.1 s
PASS  planted defects    166.5 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE std-3: PASS
```

std-2b's (docs/reports/std-3.std-2b.gate.log; its P1 lines are the
SHA-256 of the diffs of this part, with their new fields):

```
...
rebuild: PASS
-- PASS rebuild (225.1 s)
...
-- PASS P1 of the diff (207.2 s)
...
9 passed in 38.14s
...
GATE std-2b: PASS
```

std-2d's (docs/reports/std-3.std-2d.gate.log): the matrix has the SHA-256
of std-2d's report, `c9de2262...`, so the rebuild of this part gives the
same matrix:

```
...
by result: a second check gives the same problems, counts, decisions, groups, joint, others, held_by_others: yes
...
  problems: 0
matrix written to build/separation/cdiscpilot01-own.json, sha256 c9de2262198d600eeafc215e7058e2b27df712765d4622732934f15d98db6b45
the pilot's records against the matrix: 0 problems
-- PASS matrix (888.0 s)
...
every value built in full: 137 builds, sha256 c9de2262198d600eeafc215e7058e2b27df712765d4622732934f15d98db6b45; the same bytes as the rebuilt matrix
-- PASS reproducible (3084.7 s)
...
4 passed in 190.11s (0:03:10)
...
GATE std-2d: PASS
```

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
- The page check (`page.problems`) holds the kind and the printed text of
  every cell, every edit's section and every decision's row. It does not
  hold where a cell stands (its row and column, their labels), the counts
  in the headings and in the paragraph of an edit, or the values in the
  rows of the Decisions view (review F13). The place counts in a heading
  are those of all the output's changed cells, the missed ones included,
  while the heading counts the missed cells apart.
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

## The review and the fixes

docs/reports/std-3.review.md (a fresh context). The first pass, on
`5d23e1f`: SIGNED on conditions: F1, F3 and F5 fixed, F2 planted or the
sentence narrowed; F8, each quoted block names its log and code, and the
gate std-2b is shown on the commit; the clean-clone gate std-3 passes on
the commit of the fixes and fills the placeholders. F4, F6 and F7 were
recommended before the merge; F9 to F12 were notes. What changed after
it (`61a1446`):

- F1: the block of the strict reading is the output of the case E1-pilot
  of the gate, quoted above from its log.
- F2: the branches of the folder check that had no plant are planted (the
  case L12-folder; a line not in the canonical form, in the unit tests).
- F3: the pilot's row of the random edits counts 7 sound of 8, and says
  why `random-7` is not (`rebuild.sound` is false on a failure).
- F4: a sample of random edits fails when fewer than half of its edits
  build or none changes a printed cell (`rebuild.random_problems`); E5
  asserts soundness.
- F5: the unit test holds the records of both kinds of edit, as
  `loop.edited_record` and `loop.custom_record` write them, to the schema
  (lesson 100).
- F6, F10: `page.problems` holds what each cell prints; the folder check
  holds each line to the diff and grids of its number, the diff to the
  line's decision, and the Decisions view to the vector of the log.
- F7: the changed cells that are moved, gone or new places are counted
  apart (`rebuild.place_counts`) in the lines, the log, the page and the
  gate.
- F8: each quoted block names its log and its code; the gates std-2b and
  std-2d run on clean clones of the final commit ("The gate", above).
- F9: ADR-028, decision 5, says the record's scoring is `scored`, as
  compile/records.py writes a person's answer, although the study's
  reference does not follow an edit and nothing scores an edit folder.
- F11: ADR-028 names the middle reading (an early cutoff on what the
  rebuild observes) and says std-2d's two matrices are the same bytes,
  not each rebuild its own full build.
- F12: the test path in page.py; the five edges of E3's first plant named
  (lesson 101); the demo's proposal of `end_of_study` under "What it does
  not do".

The second pass (the same reviewer, on `61a1446` and the merge of main
`b20a0af`), its first part: not signed yet, as agreed; conditions 1 and
3 of the first pass met on `61a1446`, the merge clean. New: F14
(blocking: two branches of the folder check without a plant), F15 (the
lesson numbers after the merge), F13, F16 and F17 (notes). What changed
after it (`156596f`, code and tests; this report and docs/state/std.md
in the docs commit after the gates):

- F13: a cell the page draws in no grid is named "in no grid", not
  "None"; what the page check does not hold is under "What it does not
  do".
- F14: planted in the unit tests: a line that names the diff or the grids
  of another number, and a folder without its page.
- F15: lessons 99 to 103 here, after ops-1's 93 to 98.
- F16: the two cut logs of "Before and after" name their command and the
  lines kept, and mark each cut.
- F17: a line whose number is no integer is named, not raised on, and
  `true` is no longer read as 1 (`type(n) is int`); its plant fails on
  the code before the fix ("Before and after", above).

The second part of the second pass, on the docs commit `32cd878`: SIGNED
(code `156596f`, 2026-12-08). Every condition of the first pass and F14
are met; the quoted blocks were checked line by line against the logs
they name, and the three committed gate logs are those of the clean
clones byte for byte. Its notes, left as the report states them: the page
check does not hold where a cell stands or the counts of its headings
(F13), rows are not aligned by label, and the floor of the random sample
is low. One corner it found, not fixed before the merge: `specfirst edit
--page` on a log line with `"n": null` raises a TypeError in
`page._files` instead of naming the line; it writes nothing and exits
non-zero (`specfirst edit --set` refuses such a folder first). It agreed
to merge into main without a new gate: main's commits since the merge
`b20a0af` change three documents track/std does not touch, and no code.

## The edit on the CSR tables (catalog4, 2026-12-22)

PLAN.md section 13.4 asks for the demo again on the CSR tables. The loop does
not reach them, so `scripts/csr_edit.py` runs the one edit that does, the end
of the treatment-emergent window, on the build that is held to the CSR
(ADR-028, the amendment of 2026-12-22, which also says what this does not
prove). Under WSL, three and a quarter minutes; long lines are wrapped here:

```
$ python scripts/csr_edit.py
ae.teae.end, 30 days: defined anew adam:ADAE.TRTEMFL; 15 columns reached; cells of ADaM changed:
      none
  results changed 0, changed and NOT predicted 0
  Out14-5-01: rows 255 and 255; cells: predicted 1270, changed 0, predicted and unchanged 1270,
        changed and NOT predicted 0
  Out14-5-02: rows 5 and 5; cells: predicted 20, changed 0, predicted and unchanged 20, changed
        and NOT predicted 0
  Out14-7-04: rows 46 and 46; cells: predicted 0, changed 0, predicted and unchanged 0, changed
        and NOT predicted 0
ae.teae.end, 7 days: defined anew adam:ADAE.TRTEMFL; 15 columns reached; cells of ADaM changed:
      ADAE.AOCCFL 1, ADAE.AOCCPFL 3, ADAE.AOCCSFL 3, ADAE.TRTEMFL 4
  results changed 43, changed and NOT predicted 0
  Out14-5-01: rows 255 and 253; cells: predicted 1270, changed 777, predicted and unchanged 493,
        changed and NOT predicted 0; other parts changed: rows
  Out14-5-02: rows 5 and 5; cells: predicted 20, changed 0, predicted and unchanged 20, changed
        and NOT predicted 0
  Out14-7-04: rows 46 and 46; cells: predicted 0, changed 0, predicted and unchanged 0, changed
        and NOT predicted 0
  planted, the graph without adam:ADAE.TRTEMFL: NOT predicted {'columns': 4, 'results': 43,
        'cells': 777, 'other parts': 1}
csr edit: 0 problems
```

- At 7 days two rows of Table 14-5.01 go and 43 results (ARD rows) change,
  all of analyses the graph reaches; the text of 20 printed results changes
  (counted by the reviewer). The other changed cells hold results that stand
  in another row, since a cell ID is a place.
- At 30 days no cell of ADaM changes, as docs/reports/std-2a.md found.
- The first run found one changed cell of Table 14-5.01 that was not
  predicted: an empty cell of the last row, which goes. A cell without a
  result has no path in the graph; it is predicted with its row. The first
  form of that rule also covered a cell with a result in one build and none
  in the other, which can hide a miss; the review found it (V1).
- Why csr-real-4b is enough: the graph reaches columns of ADAE and ADTTE
  only, and no other reporting event of the CSR's tables reads either.
- Planted in the run: the prediction without TRTEMFL. It is the one changed
  element, so nothing is predicted: this shows that a miss is counted, not
  that a gap elsewhere in the graph is found. Planted in
  tests/unit/test_csr_edit.py (13 passed): an edge that one build lacks, a
  changed column, result, cell and title that nobody predicted, each alone, a
  dataset that changed and was given, a recorded value that changes ADaM, a
  run in which nothing changes, a finished build with another grid, and the
  exit code. Of the reviewer's 19 defects of the script the first tests saw
  8; the tests now see all but one, an edit that takes the recorded value,
  which would stop the run on the pilot ("no window changes a cell").
- The same run with `--build`, which holds the grids before the edit to those
  of a finished build of the kit (2026-12-23). All three commands ran on the
  clean commit `f69370e4`, each under a slot of the heavy lock, and ended
  with 0; the build needs `--allow-proposed`, since nobody has confirmed 142
  of the kit's decisions. Below are the check's verdict lines, the last one
  shortened. The script took 3.6 minutes; its lines after the first are those
  above, word for word:

  ```
  $ specfirst build cdiscpilot01 --allow-proposed
  $ specfirst check cdiscpilot01 --allow-proposed
  P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
  trace: complete
  results: pass
  grids: 35 outputs, pass
  references: 30 records for 30 outputs with a reference; 30 of them signed off
  $ python scripts/csr_edit.py --build build/kits/cdiscpilot01
  before the edit: 3 of 3 grids are those of the finished build
  csr edit: 0 problems
  ```
- The review: docs/reports/std-3.review.md, "The edit on the CSR tables".
