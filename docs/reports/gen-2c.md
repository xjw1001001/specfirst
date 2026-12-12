# gen-2c Every M1 table family in a generated kit: report

Draft, written as the work goes; the verdict, the gates and the review come
at the end. Branch: `track/gen`. Choices: docs/decisions/ADR-048.md and its
amendment of 2026-12-10 (P3 on the layers of SME-85).

## Scope

The part changes `specfirst.gen` (design, subjects, probes, gold, kits,
verify, the gates gen-1b and gen-2c) and its tests. Beyond the brief, on
base's instruction and approved by base (2026-12-11), three files of other
tracks, for the refusal of a kit of m1 (section "What reads one output
refuses a kit of m1"):

- `src/specfirst/edit/rebuild.py` (std-2b, std-3): `m1_refusal`, called
  by `rebuild.study`;
- `src/specfirst/gen/layoutcheck.py` (std-2c): `m1_refusal`, called by
  `check`;
- `standard/BACKLOG.yaml`: the record `i45.per-output-events`. Nothing
  else under standard/ changes.

## The slice kits keep their bytes

ADR-048 says a kit of the slice keeps its data (decision 8), and its
amendment says slice kits are not checked by P3 and their bytes do not
change. Base asked that this be shown by a compare of whole kits before the
gates, and that the work stop if a slice kit changed (a change of a kit's
files is a remake of read-2a's kept dry run).

The compare writes the kits 1 to 10 of the seed gen-2a, each by a process of
its own (`kits.generate_apart`, as the gate gen-2a writes them), once with
the code of main and once with the code of the branch, each from a tree of
`git archive`, and compares every file of the two folders by SHA-256. It ran
under `python -m specfirst.resources hold` (slot 3). The scripts are
scratch files of the session: `slicecmp.py` writes the ten kits of one tree,
`slicecmp_diff.py` compares two folders.

### First compare: main 40d4b1d against track/gen a4e8a09 (2026-12-11)

```
$ python slicecmp_diff.py /root/gen-rest/cmp/kits-main /root/gen-rest/cmp/kits-branch
files: 1326 and 1326; only in one: 0; differ: 34
```

The 34 files: kit.yaml, study.json and gold/probes.jsonl of every kit, and
gold/identifiability.json of kits 4, 6, 7 and 9. The other 1292 files were
equal, every SDTM, ADaM, results, grid and document among them. All 34
differences were text, from the checkpoint `f6dc328` of gen-1b:

1. `scope: ae-summary-first` in the manifest of a slice kit (kit.yaml) and
   of its study (study.json); kit.yaml names the hashes of study.json and
   of the log of probes, so it changed with them.
2. The note of the row of `pop.safety.rule` in `probes.REACHES` named the
   efficacy-evaluable set beside the safety set: the field `reaches` of
   the lines of `randomized_never_dosed` and `dosed_but_not_randomized` in
   gold/probes.jsonl.
3. `verify.NO_PROBE` added "and keep the premise its row names": the
   reasons of gold/identifiability.json.

The GENERATOR of the slice stayed `read-2b.1`: files that change under an
unchanged GENERATOR are a defect. The work stopped and base was told.

### The fix (base's choice A, 2026-12-11)

Base chose to put the slice bytes back rather than keep the texts, bump the
GENERATOR of the slice and make read-2a's dry run again. In `1bc14a5`:

- the manifest of a slice kit and of its study names no scope (every reader
  takes a missing scope for the slice: `design.scope`, `kits.check`,
  `gate2`, `gen.version`); a study of m1 names `scope: m1`;
- the slice keeps the texts of gen-2a: `verify.NO_PROBE` and the note of
  `pop.safety.rule` in `probes.REACHES`;
- m1 has its own: `verify.NO_PROBE_M1`, and in `reaches.REACHES_M1` a row
  of `pop.safety.rule` with the condition of the slice and the note that
  names the efficacy-evaluable set;
- a unit test pins the slice texts word for word and the SHA-256 of
  study.json and gold/probes.jsonl of the study of kit 4 of gen-2a as main
  wrote them (tests/unit/test_gen_scopes.py), so an edit of the m1 texts
  cannot reach a slice kit. The earlier pin of that study left study.json
  and the log of probes out, which is how the three changes got through.

### Second compare: main 40d4b1d against track/gen 1bc14a5 (2026-12-11)

The kits of main are those of the first compare; the branch's were written
again from a tree of `1bc14a5` (slot 1).

```
$ python slicecmp_diff.py /root/gen-rest/cmp/kits-main /root/gen-rest/cmp/kits-branch2
files: 1326 and 1326; only in one: 0; differ: 0
```

Every file of the ten slice kits is the same bytes as main's.

### Third compare: main a9f80b1 against track/gen after its merge (2026-12-11)

Main moved by code to a9f80b1 (catalog-4a: the draft version 4, and
changes of `specfirst.compile` and `specfirst.machine`, no change of
`specfirst.gen` or the harness). Base asked that the compare run again
against it after the merge. Both trees written again from `git archive`:
main a9f80b1 and the branch at 62c81e6 (the merge 5369103, P4's coverage
44f40f8 and the report); slot 0.

```
$ python slicecmp_diff.py /root/gen-rest/cmp3/kits-main /root/gen-rest/cmp3/kits-branch
files: 1326 and 1326; only in one: 0; differ: 0
```

Main's own slice kits did not move with catalog-4a either: the kits of
main 40d4b1d (first compare) against those of main a9f80b1:

```
$ python slicecmp_diff.py /root/gen-rest/cmp/kits-main /root/gen-rest/cmp3/kits-main
files: 1326 and 1326; only in one: 0; differ: 0
```

Main moved again, to c3ecbfc (read-1b and read-1c of track/score, base's
SME-54 to SME-56), merged here as 21fe30e with no conflict. Its change of
`specfirst.gen` is in `separate.pilot_matrix` only (the pilot's features
from its kit, issue #38). No module that writes a kit (gen.kits, verify,
gold, display, design, subjects, probes, documents, natural) imports
`gen.separate`, `specfirst.kit` or a module of `specfirst.score` that
changed (`score.candidate` and `score.reading` did not), so the slice kits
of the merge are those of the third compare; the fourth compare runs on the
main that carries gen-3b.

### Compare after the parts of gen-1b's J1: main cf80a27 against track/gen bdd2965 (2026-12-12)

The parts that put a mean at a rounding half in the demographics and vital
signs tables (gen-1b's report, finding J1) changed `probes`, `present`,
`plant_demog`, `plant_vitals` and `terms`, which a slice kit's study goes
through. Both trees written again from `git archive`: cf80a27, the main last
merged here, and the branch at bdd2965; slot 1.

```
$ python slicecmp_diff.py /root/gen-rest/cmp4/kits-main /root/gen-rest/cmp4/kits-branch
files: 1326 and 1326; only in one: 0; differ: 0
```

Again after the answers to gen-1b's second review (379d35d: the parts
compare their own cell, a move is checked against every line planted
before); the kits of main are those above; slot 1.

```
$ python slicecmp_diff.py /root/gen-rest/cmp4/kits-main /root/gen-rest/cmp5/kits-branch
files: 1326 and 1326; only in one: 0; differ: 0
```

### Fourth compare: after gen-3b is on main

gen-3b lands first, changes the documents of every kit and bumps the
GENERATOR to `gen-1b.1`. Once it is on main and merged here, the compare
runs again against that main; the slice kits of the branch must equal
main's byte for byte, and then no second remake of read-2a's dry run is
needed for gen-1b. (to come)

## The m1 kit: two defects of the first build

Kit 1 of the seed gen-1b (scope m1: tfl-demographics, tfl-ae-summary,
tfl-ae-soc-pt, tfl-vitals-by-visit), built with both engines on the visible
data and on the twin through `kits._attempt_m1`, by a scratch script of the
session (`m1kit.py`; it states the visits of mod-bds-visits in the SAP, as
gen-3b's `documents.home_of` will) under `python -m specfirst.resources
hold`. The kit is written to /root/gen-rest/m1/k1, outside every checkout.

### First build: the tree of a4e8a09 (2026-12-11)

```
$ python -m specfirst.resources hold gen-rest-m1-kit -- python -B m1kit.py 1 /root/gen-rest/m1/k1
seconds 96
defects 6
  D visible: P2 of tfl-ae-soc-pt: columns: the grid ['MVK-861 25 mg once daily', 'MVK-861 50 mg once daily', 'Placebo'], the reference ['Placebo', 'MVK-861 25 mg once daily', 'MVK-861 50 mg once daily']
  D visible: P2 of tfl-ae-summary: columns: the grid ['MVK-861 25 mg once daily', 'MVK-861 50 mg once daily', 'Placebo'], the reference ['Placebo', 'MVK-861 25 mg once daily', 'MVK-861 50 mg once daily']
  D visible: Out_AESOCPT.shell.json: the mock shell has other cells than the grid
  D twin: (the same three)
visible: tfl-ae-soc-pt 65 of 66 cells equal to the reference, tfl-ae-summary 20 of 21, tfl-demographics 150 of 150, tfl-vitals-by-visit 213 of 213; engines agree
twin: tfl-ae-soc-pt 65 of 66, tfl-ae-summary 20 of 21, tfl-demographics 155 of 155, tfl-vitals-by-visit 213 of 213; engines agree
```

1. Column order. `gold.resolve_groupings` keys the order of a grouping's
   groups by grouping ID. The four layouts of m1 share the grouping
   `Grp_TRT01P`, and each has its own `tfl.columns.arms`: the AE tables
   `ascending_dose_placebo_first`, demographics and vitals
   `protocol_order`. One order (the last resolved) served every grid and
   shell, so the two AE grids put Placebo last. The cell that differed in
   each was the column header row.
2. The shell check. The mock shell of the SOC/PT table has placeholder
   rows ("<System organ class>", "<Preferred term>") where the grid has
   one row per organ class and term that occurs; `verify.shell_problems`
   asked for the same cells in both.

### The fix: 116dd74, each with a plant first

- `gold.ordered_for(event, layout, arms)` gives the event with the group
  order of the layout's own column grouping (`order_values` on the
  layout's `tfl.columns.arms`), and `gold.show` builds each grid and its
  shell from it (`Shown.events`, `Shown.event_of`). When the order is
  already that of the layout, as in every slice kit, it returns the event
  itself, so the slice's bytes do not move. Test:
  tests/unit/test_gen_gold.py `test_each_grid_takes_the_column_order_of_its_own_layout`,
  two layouts of one grouping with two orders; its plant puts the old
  behaviour back (`ordered_for` returns the event unchanged) and the AE
  grid falls back to Placebo last.
- `verify.shell_problems`: a shell with placeholder rows is held to the
  grid row by row. A fixed row matches the next grid row by label, indent,
  section, cell columns and ARD IDs; a run of placeholders takes the grid
  rows up to the next fixed label, each of the shape of a placeholder of
  the run, made from data (every ARD ID has a `/=` value) and from one
  analysis per placeholder. A shell without placeholders keeps the exact
  check of before. Test: tests/unit/test_gen_shells.py; the m1 case failed
  under the old check, and six plants are caught: a number in the shell, a
  fixed row missing, a row after the levels, a row at an indent of no
  level, other columns, a level of two analyses.

### Second build: the tree of 116dd74 (2026-12-11)

```
$ python -m specfirst.resources hold gen-rest-m1-kit-2 -- python -B m1kit.py 1 /root/gen-rest/m1/k1
seconds 95
defects 0
unfit []
visible: tfl-ae-soc-pt 66 of 66, tfl-ae-summary 21 of 21, tfl-demographics 150 of 150, tfl-vitals-by-visit 213 of 213; engines agree; R 4.6.2
twin: tfl-ae-soc-pt 66 of 66, tfl-ae-summary 21 of 21, tfl-demographics 155 of 155, tfl-vitals-by-visit 213 of 213; engines agree
```

The second build's line of P4 was all zeros (`"decisions": 0, "read": 0,
"builds": 0`): the scratch script limits the mutation to the decisions
named on its command line (`only`, a test's option of
`verify.mutate_outputs`), and none were named. Nothing failed on it. That
is the next section.

## P4 covers every decision of a kit (base, 2026-12-11)

Base: the check must fail when P4 checks zero decisions, or fewer than the
kit's read decisions, with a plant of the empty set; and this report gives
the count of decisions P4 checked on each kit, not only "pass".

In 44f40f8:

- `verify.p4_coverage(matrix, records, read)`: a matrix of no decision; a
  decision of the kit with a value that the matrix leaves out; a decision
  an output reads that the matrix does not hold as read; a summary that
  counts other decisions than the matrix holds. `kits._attempt_m1` calls
  it with the decisions the gold's reach says an output reads, and a kit
  with a finding is not written; `kits._check_m1` calls it on the new
  mutation with the decisions the kit's matrix says an output reads, and
  its line of P4 now says how many decisions of the kit's decisions with a
  value P4 checked and how many an output reads.
- The gate gen-2c plants, on kit 1, its matrix with no decision and its
  matrix without a decision an output reads (`gate2c.planted_coverage`);
  the kit's own matrix must pass.
- The check of the probes of gen-1a and gen-1b (`gate.probes_check`)
  fails a study with no decision that applies or no pair of alternatives
  (`gate.nothing_to_check`); `gate.planted_probe_defects` plants it first,
  with no unit.

Each check fails on its plant (rule R5): the unit tests, then the same tests
with both checks planted away by a pytest plugin of the session
(`plant_cov.py`: `verify.p4_coverage` and `gate.nothing_to_check` return
nothing).

```
$ pytest tests/unit/test_gen_mutate_outputs.py tests/unit/test_gen_gate2c.py tests/unit/test_gen_gate.py::test_a_study_with_no_decision_or_no_pair_to_check_fails_the_probe_check -q
13 passed in 8.57s
$ pytest -p plant_cov (the same tests)
FAILED tests/unit/test_gen_mutate_outputs.py::test_p4_fails_when_it_checks_no_decision_or_fewer_than_the_kit_reads
FAILED tests/unit/test_gen_gate2c.py::test_the_plant_of_the_coverage_of_p4_needs_a_check_that_sees_it
FAILED tests/unit/test_gen_gate.py::test_a_study_with_no_decision_or_no_pair_to_check_fails_the_probe_check
3 failed, 10 passed in 8.07s
```

The first of them runs `verify.mutate_outputs` with the empty set of
decisions, as the scratch run did (the vector of kit 1 of gen-1b; the
test names one decision read by an output), and the matrix it gives is
one finding: "checked no decision; the kit has 62 with a value, 1 of them
read by an output".

The plants of the probe check on the study of the m1 kit of the second
build (a scratch script, `plantprobe.py`, reading /root/gen-rest/m1/k1):

```
planted defect: no unit, so no decision of the study to check: nothing to check: 0 decisions apply, 0 pairs of alternatives
planted defect: the records of a logged probe are removed from the data: 2 problems, for example: ae.teae.start: at_or_after_first_dose_time and by_time_when_collected: every probe that should separate them is missing from the data (...)
planted defect: a probe is left out of the log: probe two_disposition_events: the twin does not carry it
planted defect: one serious event less in the calibrated column: probe statistic_at_rounding_half: column 'Placebo': the data give 16, 9 and 0 subjects, the log says 'Placebo' with 16, 9 and 1
planted defect: the events of the term at the display threshold are removed: probe term_at_display_threshold: Palpitations: 0 subjects in 'MVK-861 50 mg once daily', not 8
plants hold: True
```

### P4 on six decisions of the m1 kit

The m1 kit of the second build again, on the tree of 62c81e6 (44f40f8 with
the merge of main a9f80b1), with P4 limited to six decisions: the column
order of the AE summary and the order of the SOC/PT table (the two decisions
of the defects of the first build), the end of treatment emergence, the age
groups, the baseline rule and the safety population. The kit is written to
/root/gen-rest/m1/k1p4; slot 1.

```
$ python -m specfirst.resources hold gen-rest-m1-p4 -- python -B m1kit.py 1 /root/gen-rest/m1/k1p4 \
    tfl.columns.arms@tfl-ae-summary tfl.ae.socpt.sort@tfl-ae-soc-pt ae.teae.end@mod-ae-emergence \
    demo.age.groups@mod-demographics bds.baseline.rule@mod-bds-visits pop.safety.rule@mod-populations
seconds 133
defects 2
  D twin: P4: checked 6 of the kit's 62 decisions with a value; not checked: ae.related.values@mod-ae-emergence, ae.start.imputation@mod-ae-emergence, ae.teae.no_start@mod-ae-emergence, ae.teae.start@mod-ae-emergence, bds.eot.record@mod-bds-visits, (...)
  D twin: P4: checked 6 of the 58 decisions an output reads as read; not: ae.related.values@mod-ae-emergence, ae.start.imputation@mod-ae-emergence, ae.teae.no_start@mod-ae-emergence, ae.teae.start@mod-ae-emergence, bds.eot.record@mod-bds-visits, (...)
unfit []
visible: tfl-ae-soc-pt 66 of 66, tfl-ae-summary 21 of 21, tfl-demographics 150 of 150, tfl-vitals-by-visit 213 of 213
twin: tfl-ae-soc-pt 66 of 66, tfl-ae-summary 21 of 21, tfl-demographics 155 of 155, tfl-vitals-by-visit 213 of 213
P4 {"decisions": 6, "read": 6, "applicable": 5, "separated": ["ae.teae.end@mod-ae-emergence", "bds.baseline.rule@mod-bds-visits", "demo.age.groups@mod-demographics", "tfl.ae.socpt.sort@tfl-ae-soc-pt", "tfl.columns.arms@tfl-ae-summary"], "unseparated_not_read": [], "unseparated_read": ["pop.safety.rule@mod-populations"], "no_alternative": [], "applicable_and_unseparated": [], "pairs": 12, "pairs_separated": 11, "pairs_claimed": 11, "pairs_refused": 0, "refusals": {}, "separated_by_refusal": [], "builds": 15, "runs_of_yamaa": 7}
M pop.safety.rule@mod-populations read [all four outputs] unseparated pairs 0/1 separated
M demo.age.groups@mod-demographics read ['tfl-demographics'] separated applicable pairs 3/3 separated
M ae.teae.end@mod-ae-emergence read ['tfl-ae-soc-pt', 'tfl-ae-summary'] separated applicable pairs 1/1 separated
M bds.baseline.rule@mod-bds-visits read ['tfl-vitals-by-visit'] separated applicable pairs 3/3 separated
M tfl.columns.arms@tfl-ae-summary read ['tfl-ae-summary'] separated applicable pairs 1/1 separated
M tfl.ae.socpt.sort@tfl-ae-soc-pt read ['tfl-ae-soc-pt'] separated applicable pairs 3/3 separated
```

(The scratch script cuts each line of a defect at 400 characters.)

- The only defects are the two of the coverage check, as they must be on
  a run that checks six decisions: 6 of the kit's 62 decisions with a
  value, and 6 of the 58 an output reads. The kit is not written by
  `kits._attempt_m1` on such a run, which is the point of the check.
- The five applicable decisions are separated on the twin, every pair of
  each (11 of 11 claimed pairs), among them the two of the first build's
  defects: the column order separates on the AE summary and the order of
  the terms on the SOC/PT table.
- `pop.safety.rule` is read by all four outputs and not separated (0 of 1
  pairs), and it is not applicable: `probes.REACHES` names it, with the
  premise of its row (a randomization recorded for every subject with an
  arm), so its alternatives give the same output on any data of this
  design (ADR-023). `applicable_and_unseparated` is empty.
- Time: 133 s for the kit and 15 builds of P4 (7 runs of yamaa); the build
  without P4 took 95 s, so about 2.5 s a build. The full matrix of the ten
  kits is timed with the gate gen-2c.

### The count of decisions P4 checked, by kit

(to come with the gate gen-2c: for each of the ten kits, the decisions with
a value, the decisions P4 checked, those an output reads, separated,
applicable, and the builds)

## What reads one output refuses a kit of m1 (base, 2026-12-11)

The column order of the first m1 build was fixed in `gold.show`
(`gold.ordered_for`), but two other places build every grid of a study
from one reporting event: `edit/rebuild.py` (`Rebuilder._tables`) and the
full build a rebuild is held to, `score/candidate.py` (`Machine._tables`).
On a kit of m1, whose four outputs share the treatment grouping and may
order its columns by rules of their own, a rebuild would give a table the
order of another. Base: m1 kits come with this part, so this defect is
this part's to close, by a refusal with its plant, or by the real fix if
it is small.

The choice: the refusal. The fix is a few lines in each of the two
`_tables` (each grid and its cell paths from `gold.ordered_for(event,
layout, arms)`), and the two have to change together, since `--full` holds
a rebuild to the full build of `score.candidate`. But a change of the
scorer's grids may move what it finds on a study whose outputs share the
grouping (the pilot's tables): the plants S9-sort and S9-sort-build of the
scorer, and edits of `tfl.columns.arms` of one output in std-3's random
edits. Those are scores other gates hold, so the fix waits for its own
check.

- `rebuild.m1_refusal(folder)`: `rebuild.study` refuses the folder of a
  generated kit whose manifest names the scope m1, before anything is
  built; `specfirst rebuild` and `specfirst edit` both open a study
  through it and print the line (`rebuild: FAIL (...)`, `edit: FAIL
  (...)`). Before this, such a folder failed in the scorer's reader
  (`score.kit.load`: "not a kit of the slice"), a line that did not say
  why.
- `layoutcheck.m1_refusal(kit_dir, number)`: the check "layout v0" of the
  gate catalog-3 compares the AE summary of the slice kits of gen-2a,
  built on catalog@2 and open-default@2, with its layout v0. It writes
  those kits itself; nothing calls it with a folder of m1 kits. A kit of m1
  in its folder is now refused all the same, since checked there it would
  pass or fail on one output of four.
- standard/BACKLOG.yaml: `i45.per-output-events` (issue #45, the edit
  loop; layer code; open; ADR-048) for the fix of both `_tables`, with
  what to check when it is made.
- The scorer reads kits of the slice only (`score.kit.load`), so
  `specfirst score kit` does not reach an m1 kit.

Each refusal fails its test when planted away (rule R5): a pytest plugin
of the session (`plant_rb.py`) makes both `m1_refusal` return None.

```
$ pytest tests/unit/test_m1_refusals.py -q
5 passed in 5.09s
$ PYTHONPATH=<scratchpad> pytest -p plant_rb tests/unit/test_m1_refusals.py -q
FAILED tests/unit/test_m1_refusals.py::test_the_refusal_names_the_scope_and_the_record_of_the_fix
FAILED tests/unit/test_m1_refusals.py::test_rebuild_refuses_a_kit_of_m1_with_a_clear_line
FAILED tests/unit/test_m1_refusals.py::test_edit_refuses_a_kit_of_m1_with_a_clear_line
FAILED tests/unit/test_m1_refusals.py::test_the_layout_check_refuses_a_kit_of_m1_in_its_folder
4 failed, 1 passed in 4.96s
$ pytest tests/unit/test_rebuild.py tests/unit/test_edit.py -q
54 passed in 9.43s
$ python -c "... backlog.problems(Path('.'))"
[]
$ pytest tests/unit/test_versions.py tests/unit/test_catalog4.py tests/unit/test_progress.py -q
148 passed in 261.21s (0:04:21)
```

Each test also plants within itself: without the refusal, the same
folder fails in the reader after it with a line that names no scope.

## The table by organ class and term and the order of its columns (2970530)

`reaches.REACHES_M1` gave the table by organ class and term the rows of the
summary's table without those of `tfl.*`, `tfl.columns.arms` among them. Its
row says that by the treatment of the first exposure record the active arms
share one column, and with the placebo arm first in the protocol the two
orders of the columns are one; that holds for every table with a column per
arm, and demographics and vital signs had it. A kit that draws the table by
organ class and term on the safety set by actual treatment, from the first
exposure record, placebo first, would have claimed a pair no data separate:
P4 would find it unfit and the kit would not be written. Found while
listing the rows for SME-98, not by a run.

None of the kits 1 to 10 of the seeds gen-2c and gen-1b draws it (a script of
the session draws their designs and vectors, `kits.sample_design` and
`kits.draw_vector`, without a build, and evaluates the row on each family's
view: placebo first in kits 5 and 10 of gen-2c and 2, 3, 6, 8 and 10 of
gen-1b, and in none of them the table by organ class and term on the safety
set by actual treatment from the first exposure record). So no gate kit
changes. The log of the probes repeats `probes.REACHES`, not this table, so
no study changes either. `reaches.table_of`, unused, whose docstring said the
log repeats this table, is gone.

```text
$ pytest -q tests/unit/test_gen_reaches.py
11 passed in 4.20s
with the plant (the old table):
E           AssertionError: tfl-ae-soc-pt
1 failed, 10 passed in 4.53s
$ pytest -q tests/unit/test_gen_reaches.py tests/unit/test_gen_reference_vitals.py tests/unit/test_gen_scopes.py tests/unit/test_gen_smefacts.py tests/unit/test_gen_mutate_outputs.py
57 passed in 22.09s
```

## The columns kept for conformance alone (ADR-048, decision 6)

Each of the twelve columns of `conformance.COLUMNS` names pharmaverseadam
v1.4.0 as its source (third_party/SOURCES.md, commit
`c7d3881173b01504286cf6784622420401ddaa41`). Checked once with R on the
fetch cache, base R only (`load` of the package's data files), by this
script of the session:

```r
cols <- list(adae = c("AEBODSYS", "AEOUT", "AESEV", "AETERM"),
             adsl = c("ACTARM", "AGEU", "ARM", "ETHNIC", "RANDDT", "RFSTDTC", "SITEID", "SUBJID"))
for (d in names(cols)) {
  e <- new.env()
  load(file.path(Sys.getenv("SPECFIRST_CACHE"), "pharmaverseadam", "data", paste0(d, ".rda")), envir = e)
  x <- get(d, envir = e)
  for (v in cols[[d]]) {
    if (v %in% names(x)) {
      s <- as.character(x[[v]])
      cat(toupper(d), v, "present,", sum(!is.na(s) & s != ""), "of", nrow(x), "rows with a value\n")
    } else {
      cat(toupper(d), v, "ABSENT\n")
    }
  }
}
```

```text
$ git -C $SPECFIRST_CACHE/pharmaverseadam rev-parse HEAD
c7d3881173b01504286cf6784622420401ddaa41
$ Rscript --vanilla pva.R
ADAE AEBODSYS present, 1191 of 1191 rows with a value
ADAE AEOUT present, 1191 of 1191 rows with a value
ADAE AESEV present, 1191 of 1191 rows with a value
ADAE AETERM present, 1191 of 1191 rows with a value
ADSL ACTARM present, 306 of 306 rows with a value
ADSL AGEU present, 306 of 306 rows with a value
ADSL ARM present, 306 of 306 rows with a value
ADSL ETHNIC present, 306 of 306 rows with a value
ADSL RANDDT present, 254 of 306 rows with a value
ADSL RFSTDTC present, 254 of 306 rows with a value
ADSL SITEID present, 306 of 306 rows with a value
ADSL SUBJID present, 306 of 306 rows with a value
R version 4.6.2 (2026-10-29) -- "Diversified Portfolio"
```

All twelve stand in pharmaverseadam's ADAE and ADSL at the pinned commit;
RANDDT and RFSTDTC are empty for 52 of its 306 subjects. On the m1 kit of the second build
(/root/gen-rest/m1/k1, kit 1 of the set gen-1b, 116dd74), the layers of
SME-85 put exactly these twelve in the layer conformance, on both datasets:

```text
$ python -m specfirst.gen.conformance /root/gen-rest/m1/k1 twin
kit /root/gen-rest/m1/k1 (twin)
ADaM columns: 87
decision 6 as first written (on the way of a cell or set by a decision): 52; names it needed: 35
of those 35: printed or used under SME-85: 23; in its layer conformance: 12
printed or used under SME-85: 75; layer conformance: 12: ADAE.AEBODSYS, ADAE.AEOUT, ADAE.AESEV, ADAE.AETERM, ADSL.ACTARM, ADSL.AGEU, ADSL.ARM, ADSL.ETHNIC, ADSL.RANDDT, ADSL.RFSTDTC, ADSL.SITEID, ADSL.SUBJID
named by conformance.COLUMNS (12): 12 of the layer; unused (P3 as amended): 0
named but used here: 0
```

(the visible data give the same lines). In a kit whose demographics table
shows ETHNIC, ADSL.ETHNIC is used and counts as "named but used"; the gate's
ten kits give those counts.

## A design over the bound of the exact Fisher test is drawn again (proposed)

The robustness run of gen-1b (docs/reports/gen-1b.md, under J1: 70 m1
designs on `3e4ec01`) found 6 demographics tables whose exact Fisher test
(`tfl.tests.include` anova_fisher) walks more than `exact.MAX_TABLES`
partial tables, one of them kit 2 of the seed gen-2c (Race, 5.2 million).
Such a kit was not written (P2: "the reference cannot be calculated"), so
the gate gen-2c, which writes all ten kits, would fail on it. Base was asked
(2026-12-12) to choose between drawing such a design again (A,
recommended) and raising the bound to the engines' 10 million tables (B,
which saves kit 2 and none of the larger tables). No answer yet; A is on
the branch as the amendment of gen-2c of ADR-048, proposed for base's
approval, and comes out if base chooses otherwise.

The change: `kits.m1_design` draws the design and vector of a kit of m1;
`kits.too_large` simulates both datasets of the design in memory and
calculates the demographics table by hand when it shows the tests of
anova_fisher; a refusal for the size of a table (`reference.TooLarge`, a
kind of `CannotCalculate` that `reference_demog.fisher_p` now raises) draws
the next design of `kits.sample_design` (its new argument `start`), any
other refusal is left to P2. A slice kit is not touched (it has no
demographics table), nor is the study of a seed of the gate gen-1b
(`gate.design_of` calls `kits.sample_design` as before).

Tests (tests/unit/test_gen_fisher_redraw.py): kit 2 of gen-2c, whose first
design refuses, gets a later one that does not; kit 1 keeps its design; a
refusal of another kind draws no design again. The plants (pytest plugins
of the session's scratch folder): `m1_design` without the loop, and the old
refusal as a plain `CannotCalculate`.

```text
$ ruff check src/specfirst/gen tests/unit
All checks passed!
$ pytest -q tests/unit/test_gen_fisher_redraw.py
3 passed in 34.86s
$ pytest -q -p plant_noloop tests/unit/test_gen_fisher_redraw.py::test_a_design_over_the_fisher_bound_is_drawn_again
tests/unit/test_gen_fisher_redraw.py:40: assert 2 > 2
1 failed in 7.69s
$ pytest -q -p plant_anyrefusal tests/unit/test_gen_fisher_redraw.py::test_a_design_over_the_fisher_bound_is_drawn_again
tests/unit/test_gen_fisher_redraw.py:37: assert (None is not None)
1 failed in 8.80s
$ pytest -q tests/unit/test_gen_reference_demog.py tests/unit/test_gen_exact.py tests/unit/test_gen_decisions.py tests/unit/test_gen_gate2c.py tests/unit/test_gen_mutate_outputs.py
56 passed in 28.77s
```

## Numbers for SME-93, SME-98 and SME-99

ADR-048, decision 10, per recommendation, pending SME review. SME-94 to
SME-97 (the data) are in docs/reports/gen-1b.md.

- SME-93, the columns kept for conformance alone, taken with SME-85: the
  twelve above, each in pharmaverseadam v1.4.0, none judged; on the m1 kit
  of the second build they are the layer conformance, 12 of 87 ADaM
  columns, and 75 are printed or used.
- SME-98, the premises of the rows of `reaches.REACHES_M1`, taken with
  SME-34 (whose premise, the row of `pop.safety.rule`, is of the same
  form): 15 entries have a row that limits a claim in some table. From
  `python -m specfirst.gen.smefacts`, the entry, its tables and the note:

```text
SME-98: 15 entries whose claim a row of REACHES_M1 limits
SME-98 ae.related.values (tfl-ae-summary, tfl-ae-soc-pt): a table without a row of related events does not read the causality | the table of adverse events by organ class and term has no row of related events; it does not read the causality
SME-98 bds.eot.record (tfl-vitals-by-visit): the end-of-treatment record stands in the visit End of Treatment only; a table that does not show that visit does not read the rule
SME-98 bds.unscheduled.use (tfl-vitals-by-visit): a record of an unscheduled visit is no baseline under a scheduled baseline visit, has no analysis visit under nominal visits, and is repeated at End of Treatment only by the last value on treatment, in a table that shows that visit
SME-98 date.studyday.origin (tfl-ae-summary, tfl-ae-soc-pt): no row of the adverse event summary reads a study day; ASTDY and AENDY of ADAE differ
SME-98 disp.status.record (tfl-ae-summary, tfl-ae-soc-pt): the table reads the end-of-study date only where it stands in for a missing exposure end date, and only through an emergence window
SME-98 pop.efficacy.rule (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): only a table on the efficacy-evaluable set reads it
SME-98 pop.randomized.rule (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): only a table on the randomized set reads it
SME-98 pop.safety.grouping (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): only a table on the safety set reads it, and with actual treatment the same as planned the two groupings are one
SME-98 pop.safety.rule (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): the two rules differ in the subjects dosed without being randomized; such a subject has no planned arm (in a randomized design the arm is assigned at randomization: DM.ARMCD empty, ARMNRS NOT ASSIGNED, SDTMIG v3.4 DM; per recommendation, pending SME review), so it stands in a column only by actual treatment, and only a table on the safety set or on a part of it (the efficacy-evaluable set) reads the rule
SME-98 tfl.columns.arms (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): by the treatment of the first exposure record the active arms share one column, and where the protocol lists the placebo arm first the two orders of the columns are one
SME-98 tfl.pvalue.format (tfl-demographics): a table without tests shows no p-value
SME-98 tfl.quantile.definition (tfl-demographics): the median of a group is the same by both definitions; only a table that shows the quartiles reads the definition
SME-98 trt.actual.source (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): only a table on the safety set grouped by actual treatment reads it
SME-98 trt.end.source (tfl-ae-summary, tfl-ae-soc-pt): only an emergence window reads the treatment end date
SME-98 trt.planned.source (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): a table grouped by actual treatment does not read planned treatment
```

  Four rows are new in m1 (`bds.eot.record`, `bds.unscheduled.use`,
  `tfl.pvalue.format`, `tfl.quantile.definition`); the others are the
  slice's rows of `probes.REACHES`, and the table by organ class and term
  takes their notes as they are, so three of them name "the adverse event
  summary" or "the table" where they hold for it too (`date.studyday.origin`,
  `disp.status.record`, `ae.related.values` beside its own note). The texts
  stay, since a slice kit keeps its bytes (base, 2026-12-11). How many
  pairs each row leaves unclaimed in the gate's kits comes with the gate.
- SME-99, the readings of the references: 17 marked READING in a comment,
  5 in `reference` (gen-2a, the adverse event summary; SME-29 is about one
  of them, the time of the first dose), 2 in `reference_demog` and 10 in
  `reference_vitals` (new in gen-2c). A unit test holds the count, so a new
  reading changes it. The twelve new ones, in short:
  - demographics: the decimals of a value of more places than the stated
    ones (a body mass index at full precision) are those of the value
    rounded to them (the machine's convention, DATA_DECIMALS); the
    categories of a row are those a member of the table has, A to Z by code
    point;
  - vital signs: a value without a full date is neither baseline nor
    post-baseline; a visit is its VISITNUM; the study days of windows and
    target days are those of `date.studyday.origin`; the time of the first
    dose counts as collected after 00:00 (as for `ae.teae.start`); a record
    of an unscheduled visit has AVISITN its VISITNUM; under study day
    windows AVISITN is the window's target day; a record without a study
    day is farther than every record with one; a post-baseline value is one
    whatever its analysis visit (one outside every window counts, an
    unscheduled one only where unscheduled records are used); a parameter of
    `tfl.vs.scope` is the test code, and a cell counts one value per time
    point under `per_timepoint`; side by side, a row's decimals are the
    largest of its values and changes, stacked each block its own.

  The full texts stand in the comments (`grep -n READING
  src/specfirst/gen/reference_demog.py src/specfirst/gen/reference_vitals.py`).
  Each was held to the machine on a build (the demographics grid of an
  earlier m1 build, 31 rows, and the vital signs grid, 71 rows, cell for
  cell; docs/state/gen.md), so where a reading is the machine's reading it
  agrees; whether either is the statistician's reading is the question.
