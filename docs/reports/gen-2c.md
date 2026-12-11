# gen-2c Every M1 table family in a generated kit: report

Draft, written as the work goes; the verdict, the gates and the review come
at the end. Branch: `track/gen`. Choices: docs/decisions/ADR-048.md and its
amendment of 2026-12-10 (P3 on the layers of SME-85).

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

(to come: the m1 kit of the second build with P4 limited to six
decisions, two of them those of the two defects; the coverage check must
report the other decisions as not checked)

### The count of decisions P4 checked, by kit

(to come with the gate gen-2c: for each of the ten kits, the decisions with
a value, the decisions P4 checked, those an output reads, separated,
applicable, and the builds)
