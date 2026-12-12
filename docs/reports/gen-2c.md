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

## A design over a bound of the exact Fisher test is drawn again

The robustness run of gen-1b (docs/reports/gen-1b.md, under J1) found
demographics tables, with the tests of anova_fisher, whose exact Fisher
walk is above `exact.MAX_TABLES`: 6 of 70 m1 designs on `3e4ec01` (4 of
the first 50, on `379d35d`). One is kit 2 of the seed gen-2c, the gate's,
which was not written (P2: "the reference cannot be calculated"), so the
gate gen-2c, which writes all ten kits, would fail on it.

| design | table | partial tables of the walk |
|---|---|---|
| gate gen-1b, seed 7 (a study of the gate, not a kit) | Race | 31,229,288 |
| gen-1b-v3, kit 2 | Race | 2.8 billion |
| gen-1b-v3, kit 5 | Age group | 88 million |
| gen-rob, kit 12 | Age group | 1,016,902,128 |
| gen-rob, kit 14 | Age group | 94,361,619 |
| gen-2c, kit 2 | Race | 5,214,434 |

Base chose (2026-12-12, for the owner) to draw such a design again (A)
over raising the bound (B), with conditions; the amendment of gen-2c of
ADR-048 states it, and standard/BACKLOG.yaml records the bias
(`pv.fisher-large-tables`: m1 kits do not cover such designs; a test for
large tables is for later).

The change (`8e9cbef`):

- `kits.fisher_refusal(counts)`: two bounds refuse an exact Fisher test,
  each held with the count and the constant of the step that refuses. The
  hand calculation's walk, `exact.walk_size` against `exact.MAX_TABLES`
  (2,000,000); then the engines' own walk,
  `specfirst.machine.methods.fisher_exact_p`, which refuses more than
  `FISHER_MAX_TABLES` (10,000,000) tables with the margins
  (test.fisher.exact, statement 6; R's `fisher_sum` counts the same
  tables). The two counts differ, so a table may pass one and not the
  other. A table at a bound is kept.
- `kits.fisher_walk(catalog, design, seed, vector)`: when the m1 kit plans
  the demographics table with the tests of anova_fisher, it simulates the
  visible data and the twin in memory (`study.simulate`, as
  `study.generate` does), forms the tables the table compares
  (`reference_demog.fisher_tables`, factored out of
  `reference_demog.table`, whose output does not change) and gives the
  first refusal. Another refusal of the hand calculation is left to P2.
- `kits.m1_design`: draws the next design of `kits.sample_design` (its
  argument `start`; seeds `<kit seed>/design-<n>`, `MAX_DESIGNS`) until
  none is refused; when the draws run out it raises KitError, which names
  `fisher_walk`, and `kits.generate` leaves no folder.
- kit.yaml, `study`: `designs_drawn_before` counts every design passed
  over; `designs_redrawn` lists each one passed over for its data,
  `{design: <n>, reason: fisher_walk}`, and only when there is one, so
  every other kit keeps its bytes. `reference.TooLarge` of `82df2f4` is
  gone.

Tests (tests/unit/test_gen_fisher_redraw.py) and their plants (pytest
plugins of the session's scratch folder, R5), run on `8e9cbef`:

- over the bound: the first design of kit 2 of gen-2c is refused (Race,
  the hand calculation's walk) and a later design is kept; plant
  `plant_noloop` (`m1_design` without the loop);
- within the bounds: kit 1 of gen-2c keeps its first design;
- at the bound, a design: with `exact.MAX_TABLES` set to the largest walk
  of the first design of kit 2 of gen-2c it is kept, one below it is
  refused; plant `plant_atbound` (>= for >);
- at a bound, a table: a 2 x 3 table at each bound (its walk size; its
  tables with the margins counted by brute force in the test) is kept, one
  above is refused; plants `plant_atbound` and `plant_noengines` (the
  engines' bound not held);
- the draws run out: every design refused gives KitError naming
  `fisher_walk`, and `kits.generate` writes no folder; plant
  `plant_runout` (sample_design's error passed on as it is);
- another refusal of the hand calculation draws no design again.

```text
$ ruff check src/specfirst/gen tests/unit
All checks passed!
$ pytest -q tests/unit/test_gen_fisher_redraw.py
......                                                                   [100%]
6 passed in 82.41s (0:01:22)
$ pytest -q -p plant_noloop tests/unit/test_gen_fisher_redraw.py::test_a_design_over_the_bound_is_drawn_again
tests/unit/test_gen_fisher_redraw.py:88: assert 2 > 2
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_design_over_the_bound_is_drawn_again
1 failed in 8.35s
$ pytest -q -p plant_atbound tests/unit/test_gen_fisher_redraw.py::test_a_design_at_the_bound_is_kept
tests/unit/test_gen_fisher_redraw.py:110: assert "twin: Race: the hand calculation's walk has a size of 5214434 partial tables (planted)" is None
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_design_at_the_bound_is_kept
1 failed in 32.93s
$ pytest -q -p plant_atbound tests/unit/test_gen_fisher_redraw.py::test_a_table_at_a_bound_is_kept_and_one_above_is_refused
tests/unit/test_gen_fisher_redraw.py:123: assert "the hand calculation's walk has a size of 36 partial tables (planted)" is None
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_table_at_a_bound_is_kept_and_one_above_is_refused
1 failed in 2.40s
$ pytest -q -p plant_noengines tests/unit/test_gen_fisher_redraw.py::test_a_table_at_a_bound_is_kept_and_one_above_is_refused
tests/unit/test_gen_fisher_redraw.py:130: TypeError: argument of type 'NoneType' is not iterable
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_table_at_a_bound_is_kept_and_one_above_is_refused
1 failed in 2.41s
$ pytest -q -p plant_runout tests/unit/test_gen_fisher_redraw.py::test_the_draws_run_out_with_a_refusal_and_no_kit
tests/unit/test_gen_fisher_redraw.py:139: AssertionError: Regex pattern did not match.
FAILED tests/unit/test_gen_fisher_redraw.py::test_the_draws_run_out_with_a_refusal_and_no_kit
1 failed in 2.79s
$ pytest -q tests/unit/test_gen_reference_demog.py tests/unit/test_gen_exact.py tests/unit/test_gen_decisions.py tests/unit/test_gen_gate2c.py tests/unit/test_gen_mutate_outputs.py
........................................................                 [100%]
56 passed in 28.78s
```

A kit under the bounds keeps its bytes. The slice kits of gen-2a, 1 to 10
(kit 4 is the kit of read-2a's kept dry run), written on `8e9cbef` and
compared with those of main `cf80a27`:

```text
$ python slicecmp_diff.py /root/gen-rest/cmp4/kits-main /root/gen-rest/cmp6/kits-branch
files: 1326 and 1326; only in one: 0; differ: 0
```

The m1 kits of gen-2c, 1 to 10, before the change and with it: no kit can
be written yet in either tree, so their bytes cannot be compared; kits 1
and 3 to 10 draw the same study and fail alike in both, and kit 2 draws
another design with the change. The next section.

## The m1 kits of gen-2c: the first writing (2026-12-12)

The gate gen-2c writes kits 1 to 10 of the seed `gen-2c` (`gate2.write_all`,
scope m1). They were first written for the before/after compare of the
redraw: on `fc12005` (before it) and on `8e9cbef` (with it), each tree with
the stand-in for gen-3b's `documents.home_of` (the entries of
mod-bds-visits stated in the SAP section "visits"), under `python -m
specfirst.resources hold gen-m1cmp2`, in /root/gen-rest/m1cmp2. No kit was
written in either tree. Kits 1 and 3 to 10 drew the same study in both and
failed in the same way; kit 2 drew another design with the redraw (study
SFHHK36V before, SFS3W4WL with it), as it should. The failures, by kit
(the tree of `8e9cbef`; the messages cut):

```text
kit 1: study SFEF69JK: visible: cannot be built: grouping 'Grp_TRT01P' is used with the analysis sets ['AnalysisSet_ITT', 'AnalysisSet_SAF']; its groups can be listed for one
kit 2: study SFS3W4WL: visible: cannot be built: grouping 'Grp_TRT01P' is used with the analysis sets ['AnalysisSet_EFF', 'AnalysisSet_ITT']; its groups can be listed for one
kit 3: study SFCE5TJ7: visible: cannot be built: operation 'Mth_EventCount_n' ('Count of records') of method 'Mth_EventCount' is not bound to the method registry
kit 4: W6F: 4 defects: visible: P3: adam:ADAE.AEACN: an ADaM column in the layer conformance of SME-85 (no analysis reads it, no decision reaches it, nothing used is made from it) that the conformance list does not name; visible: P3: adam:ADAE.AESER: (the same); twin: (the same two)
kit 5: study SFQVKN6N: 3 defects: visible: P2 of tfl-vitals-by-visit: row 'Mean (SD)', column 'Change from baseline': the grid '- 0.387 ( 1.0396)', the reference '- 0.388 ( 1.0396)'; (two more of the same kind, one on the twin)
kit 6: study SFSDBH3W: (as kit 1)
kit 7: StandardFormError: tfl.vs.scope/stated_lists: slot 'visits': an item is listed twice
kit 8: study SFKGCYF5: (as kit 2)
kit 9: study SFNY62S2: (as kit 2)
kit 10: study SF4B2JJ2: (as kit 2)
```

Before the redraw kit 2 (study SFHHK36V) failed as kit 3 does.

Five defects. Three are in the generator and are fixed in `a3105d6`, each
held by a test of tests/unit/test_gen_m1_defects.py that fails under its
plant (rule R5):

1. One treatment grouping, several analysis sets (kits 1, 2, 6, 8, 9,
   10). The four tables of m1 share `Grp_TRT01P`; the demographics are on
   one analysis set, the adverse events on another, and
   `gold.resolve_groupings` listed the groups of a grouping for one set
   only. It now lists them from the records of any of the sets of the
   analyses that use the grouping. A grouping of one set keeps its groups,
   so no slice kit moves. Plant `plant_oneset` (the old refusal).
2. One treatment visit, listed twice (kit 7). The option "baseline, the
   first and the last treatment visit, end of treatment" of the visits of
   tfl.vs.scope named WEEK 4 twice in a study whose one treatment visit it
   is. It now names it once; the study keeps three options. Plant
   `plant_twice` (the old option).
3. Two conformance columns (kit 4). An AE summary without the rows of
   serious events and of the action taken leaves ADAE.AESER and ADAE.AEACN
   in the layer conformance of SME-85. `conformance.COLUMNS` names both,
   pharmaverseadam v1.4.0, dataset adae (SME-93, pending SME review).
   Plant `plant_twelve` (the list of twelve). Checked on the fetch cache
   as the twelve were:

```text
$ git -C $SPECFIRST_CACHE/pharmaverseadam rev-parse HEAD
c7d3881173b01504286cf6784622420401ddaa41
$ Rscript --vanilla pva2.R
ADAE AEACN present, 0 of 1191 rows with a value
ADAE AESER present, 1191 of 1191 rows with a value
R version 4.6.2 (2026-10-29)
```

AEACN stands in pharmaverseadam's ADAE with no value in any of its 1191
rows.

```text
$ ruff check src/specfirst/gen tests/unit
All checks passed!
$ pytest -q tests/unit/test_gen_m1_defects.py
.....                                                                    [100%]
5 passed in 4.56s
$ pytest -q -p plant_oneset tests/unit/test_gen_m1_defects.py::test_a_grouping_of_two_analysis_sets_lists_the_groups_of_both
plant_oneset.py:17: specfirst.gen.gold.GoldError: grouping 'ARM' is used with the analysis sets ['ALL', 'SAF']; its groups can be listed for one
FAILED tests/unit/test_gen_m1_defects.py::test_a_grouping_of_two_analysis_sets_lists_the_groups_of_both
1 failed in 2.37s
$ pytest -q -p plant_twice tests/unit/test_gen_m1_defects.py::test_a_study_with_one_treatment_visit_lists_it_once
tests/unit/test_gen_m1_defects.py:80: AssertionError: assert [['Baseline',...f Treatment']] == []
FAILED tests/unit/test_gen_m1_defects.py::test_a_study_with_one_treatment_visit_lists_it_once
1 failed in 3.52s
$ pytest -q -p plant_twelve tests/unit/test_gen_m1_defects.py::test_the_columns_of_rows_an_ae_summary_leaves_out_are_named
tests/unit/test_gen_m1_defects.py:96: AssertionError: assert ['adam:ADAE.A...m:ADAE.AESER'] == []
FAILED tests/unit/test_gen_m1_defects.py::test_the_columns_of_rows_an_ae_summary_leaves_out_are_named
1 failed in 3.25s
$ pytest -q tests/unit/test_gen_conformance.py tests/unit/test_gen_gold.py tests/unit/test_soc_pt_pairs.py tests/unit/test_gen_decisions.py tests/unit/test_gen_reference_vitals.py tests/unit/test_gen_scopes.py
...........................................................              [100%]
59 passed in 223.47s (0:03:43)
```

### Second writing, with the three fixes (2026-12-12)

The same ten kits, with `a3105d6`'s three files in both trees (`fc12005`
with them, and `a3105d6`), the same stand-in, under `python -m
specfirst.resources hold gen-m1cmp3`, in /root/gen-rest/m1cmp3. Still no
kit is written in either tree; kits 1 and 3 to 10 fail alike in both, and
kit 2 changes as the redraw changes it. The last line of each failure:

```text
kit   before the redraw (fc12005 + the fixes)       with it (a3105d6)
1     test.fisher.exact: more than 10000000 tables   the same
2     SFHHK36V: Mth_EventCount_n not bound           test.fisher.exact: more than 10000000 tables
3     SFCE5TJ7: Mth_EventCount_n not bound           the same
4     test.fisher.exact: more than 10000000 tables   the same
5     SFQVKN6N: P2 of tfl-vitals-by-visit (3 cells)  the same
6     SFSDBH3W: Mth_EventCount_n not bound           the same
7     test.fisher.exact: more than 10000000 tables   the same
8     SFKGCYF5: P2 of tfl-demographics, Q1           the same
9     SFNY62S2: Mth_EventCount_n not bound           the same
10    SF4B2JJ2: Mth_EventCount_n not bound           the same
```

Three causes are left, none in the generator's files. They went to base
on 2026-12-12 with a recommendation each (below); base's answers are in
the next section.

1. No method for a count of records (kits 3, 6, 9, 10). The house
   open-default@3 binds `Mth_EventCount` ("Method registry:
   count.records") for the alternative `subjects_and_events` of
   tfl.ae.socpt.counts, and the method registry has no entry
   `count.records`. P4 builds every alternative of a decision
   (`verify.options`), so no kit with the table by organ class and term
   can be written, whichever alternative it draws. Recommended: the entry
   `count.records`, Python and R, with vectors, a statement and a
   recompute template.
2. The engines' bound of Fisher's test in P4 (kits 1, 2, 4, 7). The kit's
   own vector passes the redraw; a variant of P4 does not. Kit 1, by a
   scratch script that wraps `methods.fisher_exact_p`:

```text
REFUSED margins rows [32, 64, 60] cols [25, 14, 2, 6, 1, 108] via kits.py:594:_generate_m1 > kits.py:553:_attempt_m1 > verify.py:524:mutate_outputs > gold.py:419:show > gold.py:342:show > gold.py:284:python_results > ard.py:723:run > ard.py:596:results
MethodError: test.fisher.exact: more than 10000000 tables to sum; the method does not approximate
```

   `verify.mutate_outputs` counts a GoldError of a verification of
   `REFUSALS` as an outcome and any other GoldError as a defect; the
   engines' MethodError is neither, and it stops the kit. Recommended: the
   engines' refusal of statement 6 counted as a refusal of a verification
   (ADR-048 decision 7), apart, as the others are.
3. A statistic at an exact half, in doubles (kits 5 and 8). P2 is right;
   the engines break the rule half away from zero. Kit 5: the mean change
   from baseline of WEIGHT at WEEK 4, Low Dose (n = 24), is exactly
   -31/80 = -0.3875; CHG is AVAL - BASE in doubles and carries noise, and
   the mean of the doubles is -0.38749999999999957, printed -0.387. Kit 8:
   Q1 of BMIBL, High Dose, intent-to-treat set (n = 64), sas5, is the
   average of 21.5 and 21.6, exactly 431/20 = 21.55, and in doubles
   21.549999999999997, printed 21.5; here the inputs are clean. From the
   scratch scripts:

```text
('WEIGHT', 'WEEK 4', 'Low Dose', 'Low Dose') n=24 d=3: double mean -0.38749999999999957 -> -0.387; exact -31/80 = -0.3875 -> -0.388
('WEIGHT', 'WEEK 16', 'Placebo', 'Placebo') n=16 d=3: double mean -0.587499999999999 -> -0.587; exact -47/80 = -0.5875 -> -0.588
twin ('WEIGHT', 'WEEK 16', 'Low Dose', 'Low Dose') n=32 d=3: double mean -0.03749999999999831 -> -0.037; exact -3/80 = -0.0375 -> -0.038
ITTFL n=64 q1: double 21.549999999999997 -> 21.5; exact 431/20 = 21.55 -> 21.6
```

   The ADVS of kit 5 holds 1022 values of CHG with such noise on the
   visible data and 1454 on the twin. Recommended: the display rounding
   takes a double to 12 significant digits before it rounds, with a
   statement and vectors (Python only; the engines' values do not change).

(1) changes the method registry, and with it `registry_sha256` of every
kit; (3), as recommended, would have changed the rounding rule that
read-2a's kept dry run is bound to. Base's answers follow: (3) was
dropped, and neither of the others reaches the dry run's binding.

## The approvals of 2026-12-12: what stopped the m1 kits

Base, for the owner, answered the three causes above on 2026-12-12:

- (1) count.records: approved.
- (2) the engines' refusal under the bound of Fisher's test, of a variant
  P4 builds: approved, on the condition that a refusal never separates,
  that separation comes from computed outputs only, and that ADR-023
  decision 5 applies when none separates.
- (3) the rounding at a half: dropped. SME-26's answer A stands (below).

In place of (3), base approved a rule of P2 at an exact half, with
conditions (below). Each part lands in its own commits, plants first.
The amendment of ADR-048 ("What stopped the m1 kits of gen-2c",
`98dbab2`) holds the three parts.

### (1) count.records (a9e858f plants, ac6da2a the entry)

The entry `count.records` (descriptive, operation `n`, ARS name "Count of
records", four statements: the records of the cell whose analysis
variable is not missing; the empty text is missing; an empty cell gives 0;
two records with one value count twice), in Python
(`methods.count_records`, `ard`) and R (`m_count_records`, `engine.R`,
`vectors.R`), with six vectors whose expected values
`tests/methods/oracle.py` computes, and a recomputation template
(`pywrite.PyWriter.count_records`). tests/unit/test_count_records.py holds
the binding by rule B2, both engines on a toy event with two records of
one subject in a cell (R11: the same rows) and the recomputation script.
test_ars and test_registry used `count.records` as the name of a missing
method; they now use `count.nothing`. Before the implementation (the YAML
entry written, nothing else):

```text
$ pytest -q tests/unit/test_count_records.py (before the implementation)
specfirst.machine.rengine.REngineError: the R engine exited 1: Error: operation M_EV_n: no method count.records
specfirst.recompute.reading.NotCovered: method M_Rec names 'count.records', not in the registry
FAILED tests/unit/test_count_records.py::test_the_python_engine_counts_every_record_of_a_cell
FAILED tests/unit/test_count_records.py::test_the_r_engine_gives_the_same_rows
FAILED tests/unit/test_count_records.py::test_the_recomputation_script_counts_records
3 failed, 1 passed in 4.21s
$ pytest -q tests/methods/test_methods.py -k 'python-vectors or exact-arithmetic' (before)
tests/methods/test_methods.py:94: AssertionError: no Python implementation of count.records
1 failed, 1 passed, 6 deselected in 6.85s
```

After it, on the tree of ac6da2a:

```text
$ specfirst methods
methods: 20 entries
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ ruff check src/specfirst/machine src/specfirst/recompute tests/unit/test_count_records.py tests/methods
All checks passed!
$ pytest -q tests/unit/test_count_records.py
4 passed in 5.62s
$ pytest -q tests/methods/test_methods.py -k 'python-vectors or r-vectors or exact-arithmetic or every_operation'
4 passed, 4 deselected in 15.44s
$ pytest -q tests/unit/test_registry.py tests/unit/test_recompute.py tests/unit/test_ard.py tests/unit/test_rengine.py tests/unit/test_method_functions.py tests/unit/test_ars.py
131 passed in 28.00s
```

The plants (R5), in a copy of the tree in /root/gen-rest/cr, each as a
pytest plugin or an edit of the copy; every one fails:

```text
plant: the entry removed (count.records.yaml deleted)
  test_the_registry_binds_count_of_records_by_its_description: RegistryError: no method 'count.records' in the registry; 1 failed
plant_distinct: methods.count_records = methods.count_subjects (Python counts distinct values)
  test_the_python_engine_counts_every_record_of_a_cell: 1 failed
  python-vectors: count.records, every record is counted: n: 3, expected 4
    count.records, a missing value and the empty text are not counted: n: 1, expected 2
    count.records, case and blanks do not matter: n: 3, expected 4
    count.records, numbers as values: n: 2, expected 3
plant R: m_count_records <- length(unique(present(values)))
  test_the_r_engine_gives_the_same_rows: 1 failed
  r-vectors: the same four cases differ
plant_redistinct: the template counts distinct values (PyWriter.count)
  test_the_recomputation_script_counts_records: 1 failed
plant_reempty: the template counts a record with the empty text
  test_the_recomputation_script_counts_records: 1 failed
```

What it reaches: registry.json, and with it `registry_sha256` in every
generated kit.yaml and the registry.json of every reader task folder.
read-2a's kept dry run is bound only to the entries its slice reaches
(count.subjects, display.pattern, display.round.half_even,
percent.subjects; its binding.json); an added entry is not among them.
Which records a count of events counts is a domain point, per
recommendation, pending SME review: SME-120 (below, "SME-120").

### (2) A variant the engines do not compute (7fae3e8 plants, 5487a6a the rule)

The rule is in `verify.mutate_outputs` (ADR-048, decision 7 as amended).
When the engines refuse a variant's build under test.fisher.exact,
statement 6, the error text starts with
`verify.NOT_COMPUTED_BOUND` ("test.fisher.exact: more than 10000000
tables"). The variant is then not computed, with the reason
`test.fisher.exact`:

- It never separates. Its pairs are neither separated nor unfit.
- The decision is separated when it has at least one gold pair with a
  computed variant, and every such pair is separated.
- A decision that an output claims, with no computed variant that
  separates it, is unfit, once (ADR-023, decision 5). An unclaimed
  decision with no computed variant is unseparated, not unfit.
- A refusal of the kit's own vector (the gold, index 0) is a defect:
  decision 5's redraw should have passed that design over.
- Any other MethodError still raises.

The summary of P4 in kit.yaml gives `pairs_not_computed`,
`not_computed` (by reason) and `decisions_not_computed`. The say-line of
P4 adds "N pairs not computed", and gate2c's line adds "N not computed".
The plants are six tests in tests/unit/test_gen_mutate_outputs.py. They
take kit 2's table by organ class and term, and a third variant whose
build the test makes refuse as the engines do:

```text
$ pytest -q tests/unit/test_gen_mutate_outputs.py (before the implementation)
E   specfirst.machine.methods.MethodError: test.fisher.exact: more than 10000000 tables to sum; the method does not approximate
E   AttributeError: module 'specfirst.gen.verify' has no attribute 'not_computed_by'
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_variant_the_engines_refuse_never_separates_and_a_claimed_decision_is_unfit
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_unclaimed_decision_with_no_computed_variant_is_unseparated_and_not_unfit
FAILED tests/unit/test_gen_mutate_outputs.py::test_separation_is_decided_from_the_computed_variants_only
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_computed_variant_that_does_not_separate_is_unfit_once
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_refusal_of_the_kits_own_vector_is_a_defect
FAILED tests/unit/test_gen_mutate_outputs.py::test_another_error_of_a_method_is_not_a_variant_not_computed
6 failed, 7 passed in 4.44s
$ ruff check src/specfirst/gen/verify.py src/specfirst/gen/kits.py src/specfirst/gen/gate2c.py tests/unit/test_gen_mutate_outputs.py
All checks passed!
$ pytest -q tests/unit/test_gen_mutate_outputs.py
13 passed in 4.47s
```

Five mutations of the rule, each in a copy of the tree, each fail a
test:

```text
plant: a pair not computed separates when its views differ
  FAILED tests/unit/test_gen_mutate_outputs.py::test_a_variant_the_engines_refuse_never_separates_and_a_claimed_decision_is_unfit
  FAILED tests/unit/test_gen_mutate_outputs.py::test_separation_is_decided_from_the_computed_variants_only
  2 failed, 11 passed in 0.59s
plant: no unfit for a claimed decision no computed value separates
  FAILED tests/unit/test_gen_mutate_outputs.py::test_a_variant_the_engines_refuse_never_separates_and_a_claimed_decision_is_unfit
  1 failed, 12 passed in 0.61s
plant: separation from every gold pair, computed or not
  FAILED tests/unit/test_gen_mutate_outputs.py::test_separation_is_decided_from_the_computed_variants_only
  1 failed, 12 passed in 0.68s
plant: the kit's own vector not computed like any other
  FAILED tests/unit/test_gen_mutate_outputs.py::test_a_refusal_of_the_kits_own_vector_is_a_defect
  1 failed, 12 passed in 0.64s
plant: every error of a method taken for the bound of Fisher
  FAILED tests/unit/test_gen_mutate_outputs.py::test_another_error_of_a_method_is_not_a_variant_not_computed
  1 failed, 12 passed in 0.63s
```

The related suites, on the tree of 5487a6a:

```text
$ pytest -q tests/unit/test_gen_gate2c.py tests/unit/test_gen_gold.py tests/unit/test_gen_mutate_outputs.py tests/unit/test_gen_plant_demog.py tests/unit/test_gen_plant_vitals.py tests/unit/test_gen_probes.py tests/unit/test_gen_reference_demog.py tests/unit/test_gen_reference_socpt.py tests/unit/test_gen_reference_vitals.py tests/unit/test_gen_scopes.py tests/unit/test_gen_shells.py
276 passed in 608.85s (0:10:08)
```

### (3) dropped: the registry's rounding stays (SME-26, answer A)

The change of (3) was built in the working tree and never committed:
`_rounded` took a double to 12 significant digits before it rounded,
with a statement and vectors for each display rounding. Its vectors
passed and its four plants failed. The change was SME-26's option B,
which the owner turned down on 2026-11-23 (answer A: round the value as
computed, and record the four cells as `rule_choice` with the proof
`half_in_floating_error`). Under it, four medians of the change of
temperature in cdiscpilot01 would have moved:

```text
AVAL 36.94 - BASE 36.89 = 0.04999999999999716
XX.X old ' 0.0' new ' 0.1'
```

So the work stopped and went to base with a recommendation. Base, for
the owner, dropped (3): an owner's answer is not reversed. The working
tree was restored to HEAD (methods.py, the two display.round entries and
their vectors, test_grid, registry.json, env/engines.json). The queued
compare of two builds of cdiscpilot01 was cancelled before it got a
slot:

```text
$ python -m specfirst.resources cancel gen-rnd
SIGTERM sent to pid 1291550: gen-rnd, waiting for a slot
```

So no value of a real kit moves, test_grid is unchanged, and the
registry's rounding rule, which read-2a's kept dry run is bound to, does
not change.

### P2 at an exact half (6cd429a plants, 2fb295f the rule)

Base's rule, for the owner, with four conditions:

1. "On a half" is decided in exact arithmetic, never from the double.
2. P2 accepts only the neighbour the engines printed, and only if it is
   one of the two neighbours of that exact half.
3. Each such cell is counted per kit and in the report, under
   grid.half_problem's proof name.
4. Plants: kit 5's mean and kit 8's Q1 are accepted; a cell whose exact
   value is not a half, printed as the wrong neighbour, is refused; a
   value off by a whole unit at a half is refused.

The hand calculation of a generated kit is exact already: its
statistics are fractions from the exact inputs (`specfirst.gen.exact`,
`reference_demog`). The code:

- `reference_demog.on_half(value, decimals)` says whether the fraction
  times 10 to the decimals has the denominator 2. It is never applied to
  a double.
- Within `reference_demog.other_side_of_halves()`, `shown` gives a value
  on a half its other neighbour: -31/80 is shown "- 0.387" for "- 0.388",
  and 431/20 is shown "21.5" for "21.6". The tie of a square root (a
  standard deviation) is flipped too. Every other value is shown as
  before.
- When P2 finds cells that differ (`verify.p2_output`), it renders the
  hand calculation again within that context and passes each such cell
  to `verify.across_a_half`. A cell is accepted only when each of its
  numbers equals that of the hand calculation or that of the other side,
  and at least one equals the other side's; anything else is still a P2
  defect.
- The cells so accepted are counted under the name
  `verify.HALF_PROOF`, `half_in_floating_error`, the proof
  `grid.half_problem` checks on the pilot's four medians:
  - in kit.yaml per output of each dataset:
    `properties.<visible|twin>.outputs.<family>.half_in_floating_error`,
    with `cells_equal_to_the_reference` less by as many;
  - over the variants of P4: `properties.twin.p4_half_in_floating_error`.
- The check of a written kit holds both counts against the manifest.
- The say-line of P2 adds "(N at an exact half)".

The plants are tests/unit/test_gen_p2_halves.py (11 tests):

```text
$ ruff check tests/unit/test_gen_p2_halves.py
All checks passed!
$ pytest -q tests/unit/test_gen_p2_halves.py (before the implementation)
E   AttributeError: module 'specfirst.gen.reference_demog' has no attribute 'other_side_of_halves'
E   TypeError: p2_output() got an unexpected keyword argument 'halves'
FAILED tests/unit/test_gen_p2_halves.py::test_on_a_half_is_decided_on_the_fraction
FAILED tests/unit/test_gen_p2_halves.py::test_the_other_side_of_a_half_is_its_other_neighbour_and_nothing_else_changes
FAILED tests/unit/test_gen_p2_halves.py::test_kit_5s_mean_and_kit_8s_first_quartile_are_accepted
FAILED tests/unit/test_gen_p2_halves.py::test_the_farther_neighbour_of_a_value_that_is_not_a_half_is_refused
FAILED tests/unit/test_gen_p2_halves.py::test_a_value_a_whole_unit_off_at_a_half_or_otherwise_changed_is_refused[- 0.386]
FAILED tests/unit/test_gen_p2_halves.py::test_a_value_a_whole_unit_off_at_a_half_or_otherwise_changed_is_refused[- 0.389]
FAILED tests/unit/test_gen_p2_halves.py::test_a_value_a_whole_unit_off_at_a_half_or_otherwise_changed_is_refused[- 0.3875]
FAILED tests/unit/test_gen_p2_halves.py::test_a_value_a_whole_unit_off_at_a_half_or_otherwise_changed_is_refused[0.387]
FAILED tests/unit/test_gen_p2_halves.py::test_a_half_across_and_another_number_wrong_in_one_cell_is_refused
FAILED tests/unit/test_gen_p2_halves.py::test_p2_of_an_output_renders_the_other_side_and_counts_the_cell
10 failed, 1 passed in 2.98s
$ ruff check src/specfirst/gen/verify.py src/specfirst/gen/kits.py src/specfirst/gen/reference_demog.py tests/unit/test_gen_p2_halves.py
All checks passed!
$ pytest -q tests/unit/test_gen_p2_halves.py tests/unit/test_gen_mutate_outputs.py
24 passed in 5.83s
```

The one test that passed before is that the engines print -0.387 and
21.5 for kit 5's and kit 8's doubles: the premise of the rule.

Five mutations of the rule, each fail a test:

```text
plant: P2 compares with the hand calculation alone (no other side)
  FAILED tests/unit/test_gen_p2_halves.py::test_p2_of_an_output_renders_the_other_side_and_counts_the_cell
  1 failed, 10 passed in 0.46s
plant: any changed number of the same shape is taken for a half
  FAILED tests/unit/test_gen_p2_halves.py::test_the_farther_neighbour_of_a_value_that_is_not_a_half_is_refused
  FAILED tests/unit/test_gen_p2_halves.py::test_a_value_a_whole_unit_off_at_a_half_or_otherwise_changed_is_refused[- 0.386]
  FAILED tests/unit/test_gen_p2_halves.py::test_a_value_a_whole_unit_off_at_a_half_or_otherwise_changed_is_refused[- 0.389]
  FAILED tests/unit/test_gen_p2_halves.py::test_a_value_a_whole_unit_off_at_a_half_or_otherwise_changed_is_refused[- 0.3875]
  FAILED tests/unit/test_gen_p2_halves.py::test_a_value_a_whole_unit_off_at_a_half_or_otherwise_changed_is_refused[0.387]
  FAILED tests/unit/test_gen_p2_halves.py::test_a_half_across_and_another_number_wrong_in_one_cell_is_refused
  FAILED tests/unit/test_gen_p2_halves.py::test_p2_of_an_output_renders_the_other_side_and_counts_the_cell
  7 failed, 4 passed in 0.44s
plant: an accepted cell is not counted
  FAILED tests/unit/test_gen_p2_halves.py::test_kit_5s_mean_and_kit_8s_first_quartile_are_accepted
  FAILED tests/unit/test_gen_p2_halves.py::test_p2_of_an_output_renders_the_other_side_and_counts_the_cell
  2 failed, 9 passed in 0.44s
plant: the tie of a square root is not taken across
  FAILED tests/unit/test_gen_p2_halves.py::test_the_other_side_of_a_half_is_its_other_neighbour_and_nothing_else_changes
  1 failed, 10 passed in 0.42s
plant: a value a whole unit away is shown on the other side
  FAILED tests/unit/test_gen_p2_halves.py::test_the_other_side_of_a_half_is_its_other_neighbour_and_nothing_else_changes
  FAILED tests/unit/test_gen_p2_halves.py::test_kit_5s_mean_and_kit_8s_first_quartile_are_accepted
  FAILED tests/unit/test_gen_p2_halves.py::test_a_value_a_whole_unit_off_at_a_half_or_otherwise_changed_is_refused[- 0.386]
  FAILED tests/unit/test_gen_p2_halves.py::test_p2_of_an_output_renders_the_other_side_and_counts_the_cell
  4 failed, 7 passed in 0.44s
```

The related suites with test_gen_p2_halves.py, on the tree of 2fb295f
(the echo of the command left out the last file; the run took it: 276 +
11):

```text
$ pytest -q tests/unit/test_gen_gate2c.py tests/unit/test_gen_gold.py tests/unit/test_gen_mutate_outputs.py tests/unit/test_gen_plant_demog.py tests/unit/test_gen_plant_vitals.py tests/unit/test_gen_probes.py tests/unit/test_gen_reference_demog.py tests/unit/test_gen_reference_socpt.py tests/unit/test_gen_reference_vitals.py tests/unit/test_gen_scopes.py tests/unit/test_gen_shells.py tests/unit/test_gen_p2_halves.py
287 passed in 626.79s (0:10:26)
```

### GENERATOR_M1 gen-2c.1 (4768f94)

The fixes of `a3105d6` and the counts of (2) and of P2 at a half give a
kit of the scope m1 other bytes, so `GENERATOR_M1` is `gen-2c.1`. The
slice's `GENERATOR` stays `read-2b.1`. count.records changes the slice
kits' `registry_sha256` only, under `pins`, which the binding of
read-2a's kept dry run leaves unbound (`binding.UNBOUND`).

## What the change reaches (base's impact list)

Base asked for a list of every artifact that names `registry_sha256` or
the rounding rule, before a merge slot is asked for. The rounding rule
does not change: (3) was dropped. count.records changes
standard/methods/registry.json, env/engines.json and two files of
src/specfirst/machine (methods.py, ard.py). The second and third parts
change `specfirst.gen` for kits of the scope m1 only (`GENERATOR_M1`
gen-2c.1).

- read-2a's kept dry run (src/specfirst/harness/kept/R-task-65d0aae26078,
  kit 4 of the seed gen-2a, a slice kit). No remake.
  - binding.json binds the registry by the entries the slice reaches,
    `registry.reached`: count.subjects, display.pattern,
    display.round.half_even and percent.subjects. count.records is not
    among them, and none of the four changes.
  - `registry_sha256` stands under kit.yaml's `pins`, which the binding
    leaves unbound (`binding.UNBOUND`). The slice's `GENERATOR` stays.
  - The task folder's registry.json is the one file of the task not bound
    by bytes (`binding`, decision 1).
  - Its `machine` hash changes with src/specfirst/machine. That is
    reported as not current and does not fail the check (ADR-031,
    decision 4).
  - The gate read-2a on a clean clone of the final commit is the proof.
  After gen-3b is merged here, the kept run is gen-3b's
  R-task-6cf99148646a; the same holds for it.

  The slice's `GENERATOR` is `read-2b.1` in every commit of the change:

  ```text
  $ git rev-list --count origin/main..HEAD
  59
  $ for c in $(git rev-list origin/main..HEAD); do git show $c:src/specfirst/gen/__init__.py | grep -c '^GENERATOR = "read-2b.1"$'; done | sort | uniq -c
       59 1
  $ git log -p --format='commit %h' origin/main..HEAD -- src/specfirst/gen/__init__.py | grep -E "^commit|^[-+]GENERATOR"
  commit 4768f94
  -GENERATOR_M1 = "gen-1b.1"
  +GENERATOR_M1 = "gen-2c.1"
  commit f6dc328
  +GENERATOR_M1 = "gen-1b.1"
  ```

  and `registry_sha256` is under `pins` (`kits._generate`), which
  `binding.UNBOUND = ("pins",)` leaves out of what binds the kept run.
- read-2b's binding: format 2 of binding.json holds the record's unit,
  `core` and `machine` hashes. The `machine` hash is no longer the
  checkout's: reported as not current, not failed. The gate read-2b on a
  clean clone shows it.
- exam. Its seeds are named by their SHA-256 (kits/seeds/seeds.yaml), and
  its seen list by split and the seed_sha256 of kit.yaml
  (kits/seen.yaml), which the change does not touch. But its dev and
  sealed kits are written anew from their seeds by `exam kits`, and
  their bytes change: `registry_sha256` in every kit.yaml, and in a kit
  of the scope m1 the generator and what the fixes reach. As base asked,
  exam (local_753fe5ab) is asked before the merge, with base copied. The
  merge also changes paths a sealed exam holds (src/, standard/,
  env/engines.json), so exam's cost stands: after a freeze, the sealed
  exam runs before the next merge into main that changes a held path.
- rounds: a committed round record (docs/rounds/) is counts only and
  never changes. A run recorded after the merge is left out as
  `kit_differs` when its kit.yaml is not the one now written (its
  `registry_sha256`), and as `not_current` when its `machine` hash is not
  the checkout's (specfirst.score.rounds). So the runs of a round should
  be recorded before the merge, or the round run again.
- reader task folders: each holds a copy of standard/methods/registry.json
  (`task.STANDARD`), so a folder made before the merge differs from one
  made after. Task folders lie outside every checkout and are made again
  from their kits by `specfirst run task`.

- H8 of the gen-2b review: its two texts stand in the bytes of every slice
  kit, and the change does not bump the slice's `GENERATOR`. Base, for
  the owner (2026-12-12): H8 is taken at the next GENERATOR bump of the
  slice, with that bump's remake; the open record
  `pv.h8-safety-rule-texts` in standard/BACKLOG.yaml (`156a8a1`) says so.
  For m1 kits both texts are right already (`reaches.REACHES_M1`,
  `verify.NO_PROBE_M1`).

The gates a registry change reaches run whole on clean clones of the
final commit: methods (the gate of the method registry), recompute
(issue-29), the real-* checks (the real kits build and check), read-2a,
read-2b, and the gates of the gen track (gen-1b, gen-2c and the eight of
the seed gen-2a: gen-2a, gen-2b, gen-3a, read-1a, read-2a, read-2b,
read-2c, issue-29). Their results are under "Gates".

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
