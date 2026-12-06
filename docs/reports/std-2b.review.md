# std-2b: review (rule R7)

- Package: std-2 (PLAN.md section 13.4), part std-2b (ADR-026), track std
- Commits reviewed: `849ca50` against main `45c48db`
  (`git diff 45c48db 849ca50`; in that range `7cda5be` changes
  docs/state/std.md only), plus the uncommitted report draft
  docs/reports/std-2b.md
- Reviewer: a fresh context
- Date: 2026-12-04

## What I checked and how

- Read CLAUDE.md (R1 to R11), PLAN.md section 7.6 and section 13.4 (std-2,
  std-3), ADR-025 (its status line, question 4 answered A; decision 1),
  ADR-026, the report draft, and the worktree gate's output (gate2b.out in
  the base session's scratchpad: GATE std-2b PASS, 9 checks, run at
  `7cda5be` with the change uncommitted; the worktree now differs from
  `849ca50` by the untracked draft only).
- Read the whole change: src/specfirst/edit/rebuild.py line by line, the
  diffs of runner.py, cli.py and gates.py, the three test files, ADR-026 and
  the CLAUDE.md line. Held rebuild.py against the chain it mirrors:
  score/candidate.py (the compile and build caches of `Machine`, `_build`,
  `_adam`, `_tables`, `element_changes`, `passes_through`, `cell_paths`),
  gen/gold.py (`resolve_groupings`, `python_results`), machine/ard.py
  (`Engine.results`, `run`, `_referenced`), machine/ars.py (`reads`,
  `columns`, `display_sections`), gen/display.py (`build`),
  machine/graph.py (`build_graph`, `_trace_column`), machine/lineage.py
  (the context dependencies), compile/compiler.py (`FRAGMENT_PARTS`,
  `ARS_LISTS`, `_compile_tables`, `_without_what_is_gone`, the pending
  mode).
- Read the ten diffs the worktree run wrote
  (build/rebuild/cdiscpilot01/*.json, build/rebuild/sep01/*.json) and
  listed, with a short read-only Python script, each one's predicted sets,
  its changed results with a null before or after, and `full` and
  `not_predicted`.
- Checked every caller of `runner.run_project` (gen/gold.py:350 and 533,
  machine/build.py:105, machine/byresult.py:357 and 767,
  machine/smefacts.py:280, score/candidate.py:527,
  tests/pilot/test_pilot.py:83 and 264, tests/unit/test_build.py:40): all
  pass three positional arguments; with `given` None the loop is the old
  one (runner.py:184-194).
- Checked that PLAN.md and standard/ are not in the diff; that the
  templates of open-default@2 write no `subSectionId` and no
  `globalDisplaySections`; the bases of its ADaM specs; the table families
  of catalog@2 and its entry `tfl.ae.summary.rows`; and that SEP01 includes
  the adverse event summary only (gen/sep01.py:51).
- Compared every number of the draft with the gate output and the diffs:
  54 decisions; the predicted and changed counts of the six edits of the
  pilot and the four of SEP01; the six changed ADVS columns; 23 tests in
  tests/unit/test_rebuild.py; 6 planted cases passed; the quoted problem
  lines of R1 to R4; ten P1 lines. All match, apart from F8.
- ASCII and LF: no byte outside ASCII and no CR in rebuild.py, the two new
  test files, ADR-026 and the draft.
- Nothing was run: no gate, test, build or rebuild (the clean-clone gate
  holds the heavy lock). F1 and F5 are traced in the code, not run.
- Found right, no finding:
  - `same()` compares the failure, the compiled files, the layouts, the
    ARD rows (their whole text), groups, grids, outputs not produced,
    outputs, pending, through, the ARS file, edges, warnings, cell paths,
    the order of the ADaM datasets and their Arrow IPC bytes. What the
    rebuild reuses from the old build (given tables, old rows, kept grids
    and paths) is held against objects the full build makes anew, so the
    check is not true by construction. I found no field or comparison
    through which a real difference slips.
  - With `--full`, a change that was not predicted is always a problem:
    columns, results and cells by ID, outputs by their printed parts.
  - The planted defects fail for the stated reasons (gate2b.out 269-321):
    R1 through `same()` only; R2 through the unpredicted ADVS.TRTA and
    `same()`; R3 through the unpredicted results and cell and `same()`;
    R4 through the unpredicted cell alone, the rebuild being the full
    build. Each test asserts its own lines. The controls mean something:
    in C2 and `no-change` the full build is the old build itself (the
    machine's cache), so a rebuild that runs nothing is held to the old
    build.
  - Determinism of a diff: no clock (seconds are printed, never written),
    no path, `data` is the dataset's name, every set is sorted before it
    reaches a diff, `dumps` sorts keys and writes ASCII.
  - Scope (R9): no change of PLAN.md or standard/ (schemas, catalog@2,
    open-default@2, the method registry); the module sits where PLAN.md
    section 12 puts `edit/`.

## Findings

### F1 (blocking): an edit that takes analyses out fails the check although the rebuild is right

`affected_analyses` walks the analyses of the new event only
(rebuild.py:261), and rebuild.py:478 keeps `affected & set(event.analyses)`.
An analysis the old event has and the new one has not is never in
`prediction.analyses`, although its element `ars:<id>` is in
`prediction.elements` and ADR-026 decision 3 (ADR-026.md:59-62) counts an
analysis "whose ARS element ... changed" as reached. The rebuild drops its
rows (rebuild.py:481-482), as the full build does, so `same()` is empty;
but `result_changes` lists each old row with `after` null, rebuild.py:740
makes every one "not predicted: results ...", and `main` ends in FAIL.
When the edited compile has no reporting event at all, `_tables` returns
at rebuild.py:459-460 before `prediction.outputs` and `whole` are set
(rebuild.py:515-517), so every old result, every old cell and the gone
output are "not predicted".

Failure scenarios (traced, not run):

- `specfirst rebuild sep01 --set tfl.ae.summary.rows tfl-ae-summary
  '{"rule": "stated_rows", "rows": ["ANY"]}' --full`, one of the catalog's
  own example values (catalog@2/entries/tfl.ae.summary.rows.yaml): the
  analyses of the other five rows leave the event, and all their results
  are named as not predicted.
- `specfirst rebuild cdiscpilot01 --set tfl.output.include tfl-demographics
  '{"rule": "not_included"}' --full`: the An_DM_* analyses leave the event
  (compiler.py:767-769 builds the included families only). The old build
  ran them (age-groups.json lists An_DM_AGEGR1_* results before the edit),
  so all their rows are named, although Out_DM itself is predicted (gone,
  whole).
- `specfirst rebuild sep01 --set tfl.output.include tfl-ae-summary
  '{"rule": "not_included"}' --full`: SEP01 includes no other family, the
  edited compile has no ARS (compiler.py:768), and every result, every
  cell of Out_AESUM and the output are named.

Why it blocks: ADR-026 (lines 15-17) names std-2c and std-2d's mutations
of the pilot as users. A mutation runner tries every alternative, so taking
out rows, columns or tables is routine there, as is an undo in std-3's
loop; each such run fails on a miss that is not one. No scripted edit takes
anything out (in the ten diffs every result with a null after belongs to an
analysis still in the event), so the gate does not see it.

Fix: add the analyses of the old event that the new event lacks to
`prediction.analyses`; when `built.ars` is None, predict every old analysis
and every old output (whole) before returning. Add a removal edit to
`SEP01_EDITS` and `PILOT_EDITS` (one of the values above), so check 5 and
P1 hold it.

### F2 (not blocking): without `--full` a miss in what the rebuild keeps is not seen; three miss classes no scripted edit exercises

Without a full build the diff reads what changed from the rebuild itself
(rebuild.py:706), and `main` and the CLI build no full build unless asked
(rebuild.py:985, `--full`). A dataset given from the old build, a result
taken from the old ARD, or a grid kept by `_keep` that should have changed
then shows as unchanged, and nothing is "not predicted". Only a column
missed inside a dataset that is run again is still named (its table is
made anew). Of the four plants, only R4 would be found without `--full`:
R1 and R2 keep an old table, R3 keeps old results, and in each the rebuild
then shows nothing unpredicted.

Miss classes the code allows and no scripted edit exercises (as far as I
could check, none can occur on compiled builds of open-default@2 today):

- Titles and footnotes from another output. `ars.display_sections` takes
  subsections that other outputs' displays write, and the event's global
  sections (ars.py:381-389). A change of output B's subsection names
  `ars:B` only; output A, which names it, is kept (rebuild.py:495-500). The
  house templates write no `subSectionId` and no `globalDisplaySections`
  (a change of the latter is `ars:@event` anyway).
- Dataset-level reads and coverage gaps. graph.py turns a base dataset, a
  row template's dataset or a read of `ALIAS.*` into `trace.inputs`
  (graph.py:165-169, 213-214, 237-238), and an unknown or unresolved name
  into a gap (209-212), never into a `derives_from` edge; the rebuild reads
  the edges only (rebuild.py:422, 427). A dataset whose rows come from an
  ADaM dataset that is run again, or a column with a gap, is not reached.
  The house's bases are SDTM (open-default@2/adam/adae.yaml:27,
  adsl.yaml:30, advs.yaml:36) and no `.*)` read occurs in the house or in
  catalog@2; a custom row template (std-3) could read an ADaM dataset. I
  could not check whether a compiled column of the pilot has a gap (that
  needs a build).
- A grouping listed anew as the only cause. No scripted edit has one (in
  `total-column` the grouping is a new element, in `age-groups` AGEGR1 is
  a reached column), so this branch is exercised by neither the gate nor a
  plant. On SEP01 and the pilot the arms are fixed; on a kit they follow
  the decisions (score/kit.py, `case`).

For std-3: its three scripted edits are held byte for byte by check 5, so
none of this touches them. Any other edit of the loop is trusted on the
static prediction alone. Suggest: say in the report that a diff without
`--full` cannot find a miss in what it keeps; let std-3's loop run
`--full` (about 20 seconds on the pilot) or record whether a diff was held;
or run a dataset again when its coverage has a gap or a dataset-level
input that is run again.

### F3 (not blocking): std-3's gate asks for equality; this prediction is a superset by design

PLAN.md:1155-1156: "for the three scripted edits, the changed cells
predicted from the graph equal the observed diff." The rebuild predicts
wider (ADR-026 decision 6): `teae-window` 24 cells predicted and 2
changed, `total-column` 36 and 9, SEP01's `window-36` 18 and 0. Neither
ADR-026 nor the report says how std-3 meets "equal": a prediction narrowed
by the data, or the reading "every changed cell was predicted", which
changes PLAN's words and needs the owner through an ADR. The written diff
also keeps only the number of predicted cells (rebuild.py:121,
`"cells": len(self.cells)`), so a diff file cannot be held against its
changed cells afterwards. Suggest a line in the report's "What it does not
do" and in docs/state/std.md for std-3, and writing the predicted cell IDs.

### F4 (not blocking): results and cells are paired by positional IDs

The groups of a grouping listed from data get IDs by their place in sorted
order (gen/gold.py:248-259), and cells by row and column number
(gen/display.py:148). An edit that lists other groups pairs unlike groups:
age-groups.json:20-36 gives `Grp_TRT01A_1/Grp_AGEGR1_1` "before 42, after
14", the 65-to-80 group before and the below-65 group after; the below-65
counts (14, 11, 8) do not change, yet they appear as "before" of
`Grp_AGEGR1_2` and "after" of `Grp_AGEGR1_1`. `cell_changes` labels a
changed cell with the new grid's row and column labels only
(rebuild.py:601-606), so once the demographics table is printed (layout
v0, std-2c) the age-groups edit will show the old 65-to-80 text under the
new row label. The report's "19 results change" is right by ID. For the
Changes view of std-3: carry each result's group name and condition
(`Build.groups` has them) and both labels of a cell when they differ.

### F5 (not blocking): a failing edited vector fails the check for the wrong reason

The rebuild builds the graph and sets `built.edges` and `built.through`
before it runs yamaa (rebuild.py:417-423, the run at 439); the full build
runs yamaa first and sets them after (candidate.py:527-534). When yamaa
fails on the edited vector, the full build has no edges and no through, the
rebuild has both, and `same()` reports "edges: differ" and "through: N
differ" (rebuild.py:648-655): FAIL for a reason that is not the
prediction. When both `build_graph` and the run would fail, the two
failure texts differ as well. If yamaa's message names a file of the
temporary folder (`specfirst-rebuild-*` against `specfirst-score-*`, both
random), the texts differ and the diff of that edit is not P1
(unconfirmed: I saw no yamaa message). std-3's custom fragments are where
a vector that does not run is likely. Fix: set edges and through after the
run, or clear them when it fails.

### F6 (not blocking): P1 is checked in one process

`_rebuild_again` (gates.py:717-733) runs in the gate's own process, after
`_rebuild` wrote the diffs in the same process, so any order that depends
on PYTHONHASHSEED is the same in both passes and the check cannot see it.
By reading I found no such dependence: every set is sorted before it
reaches a diff (rebuild.py:220-244, 469, 478, 559-563, 584, 598, 694,
728-733). Suggest the second pass in a subprocess, or the SHA-256 of each
diff in the gate log, so the clean clone's run can be compared with the
worktree's (the clone's build/rebuild is deleted with the clone).

### F7 (not blocking): what the planted defects and the scripted edits do not cover

The plants change the datasets, the edges, the analyses and the cells.
None drops a changed element (`element_changes`, `extra_elements`), keeps
an output the edit reaches (`layout_analyses`, `_keep`), or ignores a
grouping listed anew; no scripted edit takes anything out (F1). The study
given as a kit folder (rebuild.py:932-940), claimed by ADR-026 decision 1
and the report, is run by no test and no gate check, and a malformed kit
raises `score.kit.KitError`, a RuntimeError that `main` does not catch
(rebuild.py:1010), so it ends in a traceback. Suggest the removal edit of
F1, one plant for an element and one for a kept output, and a test of
`study()` on a written kit (or narrow the claim to the two studies).

### F8 (not blocking): the report's text

- docs/reports/std-2b.md:184-187: "the rebuild compiles both vectors,
  builds both graphs and lists the old build's groupings". The old
  vector's compile is the machine's cached one (candidate.py:411-419), and
  the old graph is not built again (rebuild.py:427 takes the old build's
  edges). The rebuild compiles the edited vector; the full build, timed
  after it (rebuild.py:953-955), takes that compile from the cache, so its
  seconds leave the compile out. Say so: on SEP01 a rebuild with a compile
  is compared with a full build without one.
- docs/reports/std-2b.md:212 says R2 drops "every derives_from edge into an
  ADSL column"; ADR-026.md:106 says "the edges out of ADSL" and the test's
  docstring (test_rebuild_planted.py:10) "out of an ADSL column". The plant
  (test_rebuild_planted.py:97) drops the edges whose source (`to`) is an
  ADSL column. Use one wording.
- The block under "The result" and the seconds in the prose (lines
  160-166 and 184-185: 1.0 to 1.7, 20.4 to 20.7, 20.1, 21.6, 1.4 to 1.6
  against 0.9) are the worktree run's. When the clean clone's log replaces
  the block, the prose has to follow it.

### F9 (note): smaller points

- The branch of `extra_elements` for a fragment changed outside its parts
  (rebuild.py:149-155) cannot fire on a compile: the compiler refuses any
  other part (compiler.py:439-442), so only `yamaa` and `type` remain. The
  unit test (test_rebuild.py:29-32) feeds a `filter` that no compile
  writes. Harmless.
- `main` catches errors of the setup only; an OSError or another error
  inside `run_edit` ends in a traceback (rebuild.py:1014-1016).
- The diff does not show `pending` or `warnings` that change (an edit with
  `--set ... null` leaves elements pending); `same()` holds them.
- `not_predicted.outputs` works per output: a changed title or label of an
  output built again for another reason is not a problem. Acceptable under
  layout draft 0.
- CLAUDE.md:16 does not name `--out DIR`, which the CLI and the report
  have.
- `runner.run_project` takes a given table as it is; checking that its
  columns are the plan's columns would refuse a wrong given instead of
  building on it.

Not signed: blocking findings F1.

## Pass 2

- Commits reviewed: `c5cf433` against `849ca50` (`git diff 849ca50
  c5cf433`), with the whole change against main (`git diff 45c48db
  c5cf433`), plus the uncommitted report draft docs/reports/std-2b.md and
  its section "The review's first pass"
- Reviewer: the same fresh context as pass 1
- Date: 2026-12-05

### What I checked and how

Read only, as in pass 1: no gate, test, build or rebuild was run (a
clean-clone gate held the heavy lock). The placeholders of the report
and the pasted pilot block are left aside, as asked.

- Each fix of `c5cf433` against its finding: rebuild.py, runner.py,
  gates.py, tests/rebuild/test_rebuild_planted.py,
  tests/unit/test_rebuild.py (28 tests, as the report says),
  tests/unit/test_build.py, CLAUDE.md, ADR-026.md.
- The removed-analyses path of `_tables` (rebuild.py:469-546): an
  analysis of the old event that the new one lacks goes to
  `prediction.removed` (496-497); its old ARD rows are not carried over
  (500-501 keep only analyses of the new event); `predicted_cells` (564)
  and `diff()` (797, 808, 824) count it as predicted. Found right.
- The no-event path (473-477): every old analysis taken out, every old
  output whole, before anything runs; `old_listed` gives nothing for an
  old vector without an event (461-462); the other direction (no event
  before, one after) makes every output whole through `old_units` (514).
  `diff()` at 802 takes the event of the side that has the cell's path;
  `cell_paths` gives every cell of a grid a path (candidate.py:124-135),
  so `ars.index(None)` is not reached. Found right.
- `unpath` (rebuild.py:700-706): the pattern covers both folder prefixes
  (candidate.py:513, rebuild.py:410) and the characters tempfile puts in
  a name; it is used in `same()` (719-721) and in the diff's `failure`
  (786). Found right.
- The outputs plant (523-526): it cuts `rebuilt` and `whole`; the outputs
  gone are added after it (544-546). R6-output keeps the old grid and is
  named twice (the unpredicted cell, "grids: 1 differ"). Found right.
- The group names in `result_changes` (613-646) against `Result.row()`
  (ard.py:174-186, 522-526), and in the 13 written diffs: every changed
  result whose ID carries a group ID has its names; the results without
  names are p-values (`*`, nothing to name) and groups listed by value
  (`=...`, named by the ID). age-groups.json: `Grp_AGEGR1_1` before
  "65-80", after "<65". See G4 for the case the loop misses.
- The runner's given check (runner.py:192-195) and its unit test on the
  toy kit. See G6.
- `main` (rebuild.py:1082-1133): `KitError` and the errors of one edit
  end in FAIL lines; the unit test covers an unknown study, a folder
  that is no kit, and a failing edit.
- ADR-026's new text, decision by decision, against the code: 3 (removed
  analyses, outputs, cells), 4 (the given check; edges and through set
  after the run, rebuild.py:452), 5 (cells by ID, group names, old
  labels, pending, warnings, a failure without its folder), 7 (the new
  edits, rebuild.py:963, 978, 981), 8 (R2 in one wording with the report
  and the test's docstring, R5, R6, C3, and why a listed grouping has no
  plant), 9 (the SHA-256, gates.py:736-738), and the three new points of
  "What it does not do". Each matches the code. The reason given for no
  plant of a listed grouping holds on the run: the edits whose
  groupings change are age-groups (AGEGR1 reached), the two Total
  columns (a new ARS element) and demographics-out (the analyses go),
  rebuild_both.out lines 15, 23, 62, 89.
- The evidence: rebuild_both.out (both studies PASS, every edit "the
  same, byte for byte"; demographics-out, rows-any and summary-out take
  13, 5 and 7 analyses out; ruff clean), plants2b.out (9 passed; C3-kit
  with three decisions at once, 7 analyses taken out among them;
  R5-element and R6-output named), and the 13 diffs (no path, no
  seconds; `removed`, the cells by ID, `pending`, `warnings`).
- The report's table "The review's first pass", row by row, against the
  code and the run.

### The findings of pass 1

- F1 (blocking): fixed. `Prediction.removed` (rebuild.py:475, 496-497),
  an output that named a removed analysis (520-522), the cells (564),
  the diff (797). The three removal edits pass byte for byte
  (rebuild_both.out:59-65, 116-145), and C1 asserts rows-any and
  summary-out.
- F2: fixed as text (ADR-026 "What it does not do", the module's text,
  CLAUDE.md); a diff held to its full build carries the key `full`, so a
  reader can tell which were held. Of the three miss classes, the listed
  grouping is answered in ADR-026 decision 8; the other two stay as
  pass 1 described them, under the general sentence. Enough for std-2b.
- F3: fixed: the diff lists the predicted cells by ID
  (`Prediction.as_dict`, rebuild.py:126-130), and ADR-026 leaves the
  reading of "equal" to std-3.
- F4: fixed for every scripted edit; G4 is a case it misses.
- F5: the edges and the through are set after the run (rebuild.py:452),
  and failures are compared without the folder; G5 is what remains.
- F6: fixed: the gate logs the SHA-256 of each diff; the comparison with
  the worktree's waits on the clean clone (P1-SHA).
- F7: fixed: R5-element, R6-output, C3-kit, `KitError` caught.
- F8: the R2 wording is one (report:218, ADR-026 decision 8,
  test_rebuild_planted.py:10-12); the compile is said (report:187-190);
  G1 and G2 are what is left of it.
- F9: every point taken (the fragment branch said in ADR-026, the errors
  of an edit caught, pending and warnings in the diff, `--out` in
  CLAUDE.md, the given check), but `not_predicted.outputs` per output,
  which pass 1 accepted.

### Findings

#### G1 (not blocking): the report says the seconds compare the builds after the compile; the rebuild's include it

docs/reports/std-2b.md:292-293: "The times compare the two builds after
the compile." The rebuild is timed from rebuild.py:1050 to 1052, and
`Rebuilder.rebuild` compiles the edited vector inside that window
(rebuild.py:361, a compile the machine has not made yet); the full build
is timed after it and takes that compile from the cache. So the
rebuild's seconds include the compile and the full build's do not, as
the report itself says at 187-190. Scenario: a reader of SEP01's
"rebuild 1.2, full build 0.9" (rebuild_both.out:76) takes them as like
for like after the compile and concludes that the rebuild's own work is
slower than a full build. Fix: "The rebuild's seconds include the edited
vector's compile; the full build's do not."

#### G2 (not blocking): the prose under "The result" still counts six edits of the pilot

docs/reports/std-2b.md:149, "What the six edits of the pilot show": the
pilot has seven scripted edits now (rebuild.py:947-965, and the report's
own line 201). demographics-out is not described: 13 analyses and 117
results taken out, no printed cell (`Out_DM` is not built under layout
draft 0), and its line "groupings listed otherwise: Grp_AGEGR1,
Grp_ETHNIC, Grp_RACEGR1, Grp_SEX" (rebuild_both.out:62) names the four
groupings that go with the table, which a reader takes for groupings
listed anew. The seconds in the prose (163-169: 1.0 to 1.7, 20.4 to
20.7, 20.1, 21.6) follow the block when it is refilled (pass 1, F8);
the worktree's run has 1.0 to 2.0 against 20.4 to 21.4, and 20.3 and
20.9 for the two edits that reach ADVS. Scenario: the
reader of the merged report finds a seventh edit in the block that no
sentence explains. Fix: seven, a bullet for demographics-out, the
numbers from the clone's block.

#### G3 (not blocking): the branch for an output that named a removed analysis is run by nothing

rebuild.py:520-522 builds again an output whose old layout named an
analysis taken out. No scripted edit, plant or unit test reaches it: in
rows-any the layout's rows change, so the output is whole by the first
branch (514-517; rebuild_both.out:118, "whole: Out_AESUM"), and in
demographics-out and summary-out the output goes. I found no edit that
would reach it: a layout that names a removed analysis while neither the
layout nor `ars:<output>` changes would stop in `display.build`.
Scenario: a later change breaks the branch (for example it reads the new
unit in `self.old.layouts`) and every check stays green. Suggest a unit
test of `_tables` on a small case, or a comment that the first branch
carries every removal seen so far.

#### G4 (not blocking): `_groups_of` stops at the first missing group number

rebuild.py:613-620 reads `group1_...`, `group2_...` and stops at the
first number a row lacks. The engine numbers a result's groups by their
place in `orderedGroupings` and gives a count only the groupings with
`resultsByGroup` (ard.py:522-526, row() at 178-184). An analysis whose
first grouping is compared and whose second is listed by ID writes its
counts with `group2_*` only; `_groups_of` returns nothing for them.
Scenario: an edit of the second grouping's groups (as age-groups does)
on such an analysis shows "before 42, after 14" with no names, the case
F4 was about. No analysis of the two studies has that shape (every
named result in the 13 diffs has its names). Fix: read every
`group<n>_groupingId` key of the row instead of counting up from 1.

#### G5 (not blocking): a vector on which the graph and the run both fail still differs from its full build

What remains of F5. The rebuild resolves the plans and builds the graph
before it runs yamaa (rebuild.py:427-431, the run at 450); the full
build runs first and builds the graph after (candidate.py:527, 531).
Scenario: a custom fragment of std-3 that reads a column no spec makes,
if `graph.build_graph` refuses it and yamaa refuses it too: the rebuild
fails with the graph's text, the full build with the runner's, and
`same()` (rebuild.py:719-721) reports "failure: ... differ", so the edit
FAILs under `--full` for a reason that is not the prediction. I did not
confirm that one vector makes both fail. Fix: on a `GraphError` before
the run, run every dataset and raise the runner's error if there is
one, else the graph's.

#### G6 (note): the given check refuses a missing column only

runner.py:192-195 refuses a given table that lacks a column of its
plan; an extra column or another column order is taken as it is. In
the rebuild a given table is the old table of a dataset whose spec did
not change (a changed spec reaches its columns, `_spec_changes`), so
this can only follow a miss of the prediction, which `--full` sees by
the table bytes and nothing sees without it, as ADR-026 now says.
ADR-026 decision 4 describes the check exactly. No change needed.

Signed, on the condition that the clean-clone gate std-2b passes on `c5cf433` and its P1 SHA-256 of each diff equals the worktree's.
