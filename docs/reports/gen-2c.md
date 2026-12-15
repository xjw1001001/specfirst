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

### Fourth compare: main 2327578 (gen-3b) against track/gen e3896bd (2026-12-13)

gen-3b landed first, changed the documents of every kit and bumped the
GENERATOR to `gen-1b.1`. After its merge here (`3d59980`) and the m1
lines of e3896bd ("The merge of main 2327578 (gen-3b)", below), both
trees written again from `git archive`: main `2327578` and the branch at
`e3896bd`, under `python -m specfirst.resources hold gen-kits14` (slot 3;
scratch `k14/run.sh`):

```text
$ python slicecmp_diff.py slice-main slice-branch
files: 1326 and 1326; only in one: 0; differ: 10
   kit-1/kit.yaml
   (kit-10/kit.yaml, kit-2/kit.yaml to kit-9/kit.yaml the same)
$ diff slice-main/kit-4/kit.yaml slice-branch/kit-4/kit.yaml
19c19
<   registry_sha256: 6e0b3af7c3f4d9c1255a6da929c25adbeb296c3d8483ec3184149683543def9b
---
>   registry_sha256: c803841ee369f1903a317c21e3e17d3ae9980a1be74a67c3f4f7709b507110b6
$ diff of every kit.yaml, the lines alone:
     10 <   registry_sha256: <sha256>
     10 >   registry_sha256: <sha256>
```

Every file of the ten slice kits is main's, byte for byte, but the line
`registry_sha256` under `pins` of each kit.yaml: count.records is a new
entry of the method registry (section (1), below). That line is what the
binding of read-2a's kept dry run leaves unbound (`binding.UNBOUND =
("pins",)`), and the kept run binds the registry by the entries the slice
reaches, of which count.records is none. So no second remake of read-2a's
dry run is needed for gen-1b and gen-2c; the gate read-2a on a clean
clone of the final commit is the proof (under "Gates").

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

From the matrices of the ten kits of the sixth writing (`3a185c5`, below;
scratch `k12/p4count.py`, which reads `gold/identifiability.json` and
`gold/decisions.jsonl` of each kit): the decisions with a value, those P4
checked, those an output reads, separated, applicable, the builds, the
pairs and the pairs claimed, and the decisions an output reads only
through what another value sets (decision 3 of the amendment, below):

```text
$ python p4count.py k12/kits/kit-1 ... kit-10
kit | with a value | P4 checked | read | separated | applicable | builds | pairs | claimed | read through a variant
kit-1 | 63 | 63 | 60 | 58 | 58 | 155 | 128 | 119 | -
kit-2 | 63 | 63 | 61 | 59 | 59 | 154 | 125 | 119 | -
kit-3 | 62 | 62 | 59 | 56 | 56 | 148 | 116 | 110 | -
kit-4 | 63 | 63 | 59 | 56 | 56 | 152 | 122 | 116 | -
kit-5 | 63 | 63 | 58 | 53 | 53 | 152 | 122 | 100 | -
kit-6 | 62 | 62 | 58 | 56 | 56 | 149 | 119 | 111 | -
kit-7 | 62 | 62 | 43 | 43 | 42 | 149 | 119 | 78 | -
kit-8 | 63 | 63 | 62 | 62 | 62 | 155 | 128 | 127 | -
kit-9 | 63 | 63 | 59 | 58 | 58 | 154 | 125 | 118 | -
kit-10 | 63 | 63 | 61 | 61 | 61 | 154 | 125 | 123 | bds.eot.record@mod-bds-visits: tfl-vitals-by-visit
```

P4 checks every decision with a value in every kit. Kit 7 reads the
fewest (43) and claims the fewest pairs (78 of 119): it leaves out the
vital signs table (`tfl.output.include` of that table `not_included`:
three outputs, 165 files), so no output reads the decisions of the visits
module or of that table, and its demographics table has no tests
(`tfl.tests.include` `none`), so none reads `tfl.pvalue.format`. Its one
decision separated and not applicable is `bds.timepoint.handling`: no
output reads it, and its other value `one_per_visit` is refused on the
twin (`one-time-point-per-parameter-and-visit`), a pair P4 counts as
separated. The gate gen-2c, on the merge of gen-3b, gives the matrix
again.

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

## The third writing of the m1 kits (2026-12-12) and what stopped it

The ten kits of the seed gen-2c in two trees of `98dbab2` (the three
parts of the amendment and GENERATOR_M1 `gen-2c.1`), each with the
stand-in for gen-3b's `documents.home_of`: B as it is, A without the
redraw of a design over Fisher's bound (to show what the redraw changes),
under `python -m specfirst.resources hold gen-kits7`, in
/root/gen-rest/k7. Kits 4 and 7 are written in both trees, byte for byte
the same (177 and 165 files, 0 differ); the redraw changes no written
kit. From the scratch script `facts.py` on tree B:

```text
kit 4: written; study SFMHUW6F; generator gen-2c.1; designs_drawn_before 2; redrawn []
  tfl.ae.socpt.counts ['subjects']; P4: 63 decisions, 56 separated, 0 applicable and unseparated; pairs 122, not computed 2 {'test.fisher.exact': 2}, decisions ['tfl.tests.include@tfl-demographics']
  P2 cells at an exact half {'visible': {}, 'twin': {}}; P4 variants at a half 2
kit 7: written; study SFTUQZ4N; generator gen-2c.1; designs_drawn_before 0; redrawn []
  tfl.ae.socpt.counts ['subjects']; P4: 62 decisions, 43 separated, 0 applicable and unseparated; pairs 119, not computed 2 {'test.fisher.exact': 2}, decisions ['tfl.tests.include@tfl-demographics']
  P2 cells at an exact half {'visible': {}, 'twin': {}}; P4 variants at a half 0
```

(2) and the half rule work as approved: in each written kit P4 counts
two variants of `tfl.tests.include` apart as not computed (Fisher's
bound), and kit 4's P4 met two variants at an exact half. The other
eight kits are not written, for four causes:

```text
kit   tree B (98dbab2)
1     SFEF69JK: date.studyday.origin unseparated in tfl-vitals-by-visit (dm_rfstdtc, treatment_start)
2     SFS3W4WL: demo.race.pooling claimed, and no value the engines computed separates it (not_pooled not computed: test.fisher.exact)
3     SFCE5TJ7: Out_AESOCPT.shell.json: the mock shell has other cells than the grid (visible and twin)
5     SFQVKN6N: trt.end.source (4 pairs) and date.studyday.origin unseparated in tfl-vitals-by-visit
6     SFSDBH3W: as kit 3
8     SFKGCYF5: trt.end.source (2 pairs: ds_date_when_ex_missing with last_ex_end_date, last_ex_record_end) and disp.status.record unseparated in tfl-vitals-by-visit
9     SFNY62S2: as kit 3
10    SF4B2JJ2: as kit 3, and P3: ADVS.ASEQ, AVALU, DTYPE, PARAM, VISITNUM unused (visible and twin)
```

Tree A refuses kit 2 with the raw MethodError of the kit's own vector;
tree B passes over that design and refuses the next by rule (2). Kit
10's full list and kits 5 and 8 in full come from a second run in
process (`full.py`, under `hold gen-kits8`), whose last lines are these:

```text
kit 10: study SF4B2JJ2: 12 defects: visible: Out_AESOCPT.shell.json: the mock shell has other cells than the grid; visible: P3: adam:ADVS.ASEQ: an ADaM column in the layer conformance of SME-85 (no analysis reads it, no decision reaches it, nothing used is made from it) that the conformance list does not name; visible: P3: adam:ADVS.AVALU: ...; visible: P3: adam:ADVS.DTYPE: ...; visible: P3: adam:ADVS.PARAM: ...; visible: P3: adam:ADVS.VISITNUM: ...
kit 1: study SFEF69JK: the twin does not separate 1 pairs of alternatives that an output reads and that no other decision makes equal: date.studyday.origin@mod-treatment: dm_rfstdtc and treatment_start can differ in tfl-vitals-by-visit under these decisions; the two builds on the twin give the same outputs there (decisions: date.studyday.origin@mod-treatment)
kit 5: study SFQVKN6N: the twin does not separate 5 pairs ...: trt.end.source@mod-treatment: last_ex_record_end_else_disposition and last_ex_end_date ...; ... and last_ex_start_date ...; ... and ds_date_when_ex_missing ...; ... and last_ex_record_end ...; date.studyday.origin@mod-treatment: treatment_start and dm_rfstdtc ...
kit 8: study SFKGCYF5: the twin does not separate 3 pairs ...: trt.end.source@mod-treatment: ds_date_when_ex_missing and last_ex_end_date ...; ... and last_ex_record_end ...; disp.status.record@mod-populations: disposition_event and disposition_event_by_subcategory ...
```

(The twin repeats kit 10's six defects; "..." stands for the same text.)
The slice kits of gen-2a in tree B against main `cf80a27`: 1326 files
each, 10 differ, each a kit.yaml; kit 4's diff is line 19,
`registry_sha256` (`6e0b3af7...` to `c803841e...`). The fourth writing
shows the line of all ten.

### The shell check under subjects_and_events (f53a7e8 plants, ce7fa8a the fix)

Under `tfl.ae.socpt.counts` `subjects_and_events` (kits 3, 6 and 9) a row
of a level names the ARD rows of two analyses, the subjects and the
events of the level (`An_AESOCPT_Soc`, `An_AESOCPT_Soc_Events`); the
check held a level's row to one analysis and found "other cells". The
plants, in tests/unit/test_gen_shells.py, before the fix:

```text
$ python -m pytest -q tests/unit/test_gen_shells.py
FAILED tests/unit/test_gen_shells.py::test_the_rows_of_a_level_with_its_events_pass
1 failed, 11 passed
```

After `ce7fa8a` (`verify._level_of` gives the sorted analyses of such a
row; the rows of one placeholder are those of the same analyses): 12
passed, ruff clean. Three planted check bodies, each the fix undone in
one way, fail the tests they should (scratch `sh/plant_*.py`): one
analysis per row fails the pass test; the first analysis only fails
`events_of_no_value`; the first analysis by place fails
`events_on_one_row_only` and `events_of_the_other_level`.

### Kit 10: five columns of ADVS for conformance

A kit without an end-of-treatment record (kit 10: `bds.eot.record` none)
leaves ADVS.ASEQ, AVALU, DTYPE, PARAM and VISITNUM in the layer
conformance. `conformance.COLUMNS` names them under decision 6's kinds:
four stand in pharmaverseadam's advs; AVALU does not, and is judged as
the unit of an analysis value (the class decision 6 names), under SME-93.
The R check on the fetch cache (scratch `k9/pva4.R`):

```text
$ git -C $SPECFIRST_CACHE/pharmaverseadam rev-parse HEAD
c7d3881173b01504286cf6784622420401ddaa41
$ Rscript --vanilla pva4.R
ADVS ASEQ present, 65032 of 65032 rows with a value
ADVS AVALU ABSENT
ADVS DTYPE present, 23084 of 65032 rows with a value
ADVS PARAM present, 65032 of 65032 rows with a value
ADVS VISITNUM present, 44972 of 65032 rows with a value
datasets of pharmaverseadam with AVALU:
  adab : AVALU, 340 of 6430 rows with a value; PARAM TRUE
  adapet_neuro : AVALU, 34 of 83 rows with a value; PARAM TRUE
  adbcva_ophtha : AVALU, 7672 of 7672 rows with a value; PARAM TRUE
  adis_vaccine : AVALU, 56 of 64 rows with a value; PARAM TRUE
  adoe_ophtha : AVALU, 11420 of 19136 rows with a value; PARAM TRUE
  adpc : AVALU, 4479 of 4479 rows with a value; PARAM TRUE
  adpp : AVALU, 2688 of 2688 rows with a value; PARAM FALSE
  adppk : AVALU, 3024 of 3522 rows with a value; PARAM TRUE
```

So the house's AVALU (issue #17) stands in eight public BDS datasets,
not in their vital signs; SME-93 gets its first judged row. The plants
first (tests/unit/test_gen_conformance.py: the list of 19 with one judged
column; kit 10's five columns off the list are orphans): 2 failed, 9
passed; after: 11 passed, ruff clean.

### Three rows of REACHES_M1 for the vital signs table

The table read `trt.end.source`, `disp.status.record` and
`date.studyday.origin` with no row, so they were claimed always. What
ADVS of open-default@3 reads of them:

- the treatment end date only in `_EOTCAND` ("ADT <= TRTEDT"), the
  candidates of `bds.eot.record` `last_on_treatment_value`, whose record
  stands in the visit End of Treatment only;
- the end-of-study record only as the treatment end date
  `ds_date_when_ex_missing` gives a subject without an exposure end date;
- the study day (ADY) only in the windows of `bds.window.table` and in
  `_AWDIFF`, the distance the closest rules of `bds.window.tiebreak` sort
  by; under `nominal_visit` a record takes its visit, and `last_record`
  keeps the latest by date.

The rows (kind (a), per recommendation, pending SME review, SME-98):
`trt.end.source` when End of Treatment is shown and the record is the
last value on treatment; `disp.status.record` when, besides, the
treatment end is `ds_date_when_ex_missing`; `date.studyday.origin` unless
nominal visits and `last_record`. Kit 5 (End of Treatment not shown)
then claims neither treatment end nor end-of-study record. Plants first
(tests/unit/test_gen_reaches.py, vectors made by hand): 8 failed, 17
passed; after: 25 passed, ruff clean.

### The parts of three probes for the vital signs table

Where a row claims them, the twin carries no subject that separates them
in this table: the slice's probes are built around the adverse event
tables. Three parts, keys "<probe>@tfl-vitals-by-visit" of
`plant_vitals.RECIPES`, planted where the probe is and only where the
row claims the decision; each adds subjects who complete the study
without adverse events (docstrings of `plant_vitals._origin`,
`_treatment_end`, `_end_of_study`):

- `reference_start_before_first_dose`: one subject, DM.RFSTDTC two days
  before the first dose; two records of SYSBP at a treatment visit the
  table shows, the later higher. Under a closest rule two days before
  the target day and a day after it (each origin keeps another); under
  `last_record` on the target day and the last day of the window (the
  later leaves the window under dm_rfstdtc).
- `no_exposure_end_date`: two subjects, the value at the last treatment
  visit above the visit before, the follow-up value above that. One has
  no exposure end date and one disposition event, of the kind the kit's
  end-of-study record takes, on the date of the last treatment visit;
  the other (an active arm) an exposure record of dose zero from the last
  treatment visit. Every two of the five sources give one of them
  another value in the cell End of Treatment; the second's steps are
  twice the first's, so the two do not cancel in one column.
- `two_disposition_events`: two subjects without an exposure end date,
  the follow-up value above that of the last treatment visit: one with a
  treatment-level disposition event on the date of the last treatment
  visit and a study-level one at the end of the study, the other with the
  treatment-level one only, still in the study. Every two values of the
  decision give one of them another value.

Per recommendation, pending SME review (SME-98's premises, taken with
the slice's recipes): a subject still in the study after a
treatment-level disposition event; where the end-of-study record is the
study record, a study-level event at the last treatment visit with the
follow-up visit after it.

The plants, tests/unit/test_gen_vitals_parts.py on the twins of kits 1, 5
and 8 of gen-2c (each part planted where its row claims it and only
there; found again; each pair of alternatives separated in a column, by
a calculation by hand of the templates; seven planted defects, each part
undone in the data, missed by its check). Before, in a copy of HEAD with
the new test file:

```text
$ cd <copy of HEAD>; python -m pytest -q tests/unit/test_gen_vitals_parts.py
FAILED tests/unit/test_gen_vitals_parts.py::test_every_part_has_a_recipe_and_a_check
FAILED tests/unit/test_gen_vitals_parts.py::test_a_part_is_planted_where_the_table_can_show_its_decision_and_only_there
FAILED tests/unit/test_gen_vitals_parts.py::test_the_two_origins_keep_different_values_at_the_planted_visit
FAILED tests/unit/test_gen_vitals_parts.py::test_every_two_sources_of_the_treatment_end_differ_in_a_column
FAILED tests/unit/test_gen_vitals_parts.py::test_every_two_end_of_study_records_differ_in_a_column
5 failed, 8 passed in 20.15s
```

(The eight that pass find nothing to check: no part is planted.) After:
13 passed in 25.94s, the seven planted defects each missed; ruff clean.

The related suites (19 files, under `python -m specfirst.resources hold
gen-rel3`) found two failures the parts bring out:

```text
FAILED tests/unit/test_gen_reference_vitals.py::test_every_pair_a_probe_separates_gives_two_tables
FAILED tests/unit/test_gen_plant_demog.py::test_the_weight_probe_is_the_heaviest_subject_under_both_records
2 failed, 323 passed in 2048.71s (0:34:08)
```

- The first counted every key of `plant_vitals.RECIPES` in each log
  (`assert 12 == 14`); a part is planted only where its row claims the
  decision, so the test now holds the probes of the table and leaves the
  parts to tests/unit/test_gen_vitals_parts.py.
- The second is a defect of the planting that the parts bring out: in
  gen-1b-5 a subject of `term_at_display_threshold` (one of the slice's
  count probes, planted after plant_vitals; it sizes columns the parts
  have grown, so it adds one subject more) has a weight of 121.9 kg, above
  the 116.2 kg at screening of the subject of
  `weight_at_screening_and_day_1`, which must be the heaviest. No subject
  added after the weight probe had its weight held. The fix,
  `plant_demog._Lighter`: once the weight probe is planted, every subject a
  later recipe adds (`probes.Planter.on_fresh`) has its weights moved down
  by as much, the largest at most 3 kg below the probe's screening weight
  (the margin `_weight_cap` keeps for the recipes of the body mass index),
  and its collected body mass index derived again. No such recipe reads a
  weight. The failing test is its plant.

```text
$ ruff check src/specfirst/gen/plant_demog.py tests/unit/test_gen_reference_vitals.py
All checks passed!
$ python -m pytest -q tests/unit/test_gen_plant_demog.py tests/unit/test_gen_reference_vitals.py
44 passed in 121.74s (0:02:01)
```

### Kit 2: a decision whose every other value is refused (base, 2026-12-12)

Kit 2's second design passes its own vector, and rule (2) leaves it
unfit: `demo.race.pooling` has two values, and the other, `not_pooled`,
gives a race table over a bound, so no computed variant separates the
decision. Base's answer (for the owner, 2026-12-12; option (a),
narrowed): draw the design again only when refusals leave P4 nothing to
compute. A decision with one refused value and another computed (kits
4 and 7: `tfl.tests.include`, whose anova_fisher is refused and
anova_chisq or none computed) stays with rule (2).

The change (`kits.fisher_variants`, `kits.m1_design`):

- after the kit's own vector passes `fisher_walk`, `fisher_variants`
  takes each decision of the demographics view that the condition of
  `reaches.REACHES_M1` claims (under `probes.Parameters.of_kit`, the
  parameters P4 and the log of the probes take), and each value
  `verify.options` gives but the first (the kit's own), its slots
  fitted (`decisions.fit_slots`), as P4 builds them. A value is refused
  when a table `reference_demog.fisher_tables` forms under it is
  refused by `fisher_refusal` on the visible data or the twin, as the
  kit's own vector is held. The first computed value ends the decision;
  a decision whose every other value is refused is the reason. A value
  that gives the table no test of Fisher's is computed without a
  simulation; otherwise each dataset of the design is simulated once,
  shared with `fisher_walk` (`memo`).
- kit.yaml, `designs_redrawn`: each entry names its reason,
  `fisher_walk` or `fisher_walk_variant`; the error when the draws run
  out counts the two apart.
- ADR-048, the amendment of gen-2c on the redraw: the paragraph after "a
  design over a bound ... drawn again" (text below, sent to base with
  "ready").

The plants (tests/unit/test_gen_fisher_redraw.py), first, on a copy of
HEAD `ce7fa8a` with the new tests:

```text
$ cd <copy of HEAD ce7fa8a>; python -m pytest -q tests/unit/test_gen_fisher_redraw.py
E       assert (2, 'visible:...than 2000000') == (2, 'fisher_w...than 2000000')
E       ValueError: not enough values to unpack (expected 3, got 2)
E       AttributeError: module 'specfirst.gen.kits' has no attribute 'fisher_variants'
E       AssertionError: Regex pattern did not match.
E         Expected regex: 'passed over for their data \\(fisher_walk: '
E         Actual message: 'no design for the scenario after 50 draws: 29 passed over for their data (fisher_walk), the last: design 49, twin: Race: planted'
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_design_over_the_bound_is_drawn_again
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_decision_whose_every_other_value_is_refused_draws_again
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_decision_with_one_refused_value_and_one_computed_is_kept
FAILED tests/unit/test_gen_fisher_redraw.py::test_the_draws_run_out_with_a_refusal_and_no_kit
4 failed, 4 passed in 108.71s (0:01:48)
$ cd <copy of HEAD ce7fa8a>; python -m pytest -q tests/unit/test_gen_fisher_redraw.py::test_a_value_refused_on_the_visible_data_alone_counts
E       AttributeError: module 'specfirst.gen.kits' has no attribute 'fisher_variants'
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_value_refused_on_the_visible_data_alone_counts
1 failed in 0.85s
```

(The visible-data test was added after the first run; the four that pass
on HEAD are those of the first amendment, unchanged in what they hold.)

After, and each planted defect (pytest plugins of the session's scratch
folder: `plant_novariants`, the variants not checked; `plant_anyvalue`,
any refused value a reason; `plant_walkreason`, the kit's own vector over
a bound recorded as a variant; `plant_twinonly`, a value held to the twin
only):

```text
$ ruff check src/specfirst/gen/kits.py tests/unit/test_gen_fisher_redraw.py
All checks passed!
$ python -m pytest -q --durations=8 tests/unit/test_gen_fisher_redraw.py   (before the visible-data test was added)
8 passed in 350.82s (0:05:50)
$ python -m pytest -q tests/unit/test_gen_fisher_redraw.py::test_a_value_refused_on_the_visible_data_alone_counts
1 passed in 5.22s
$ pytest -q -p plant_novariants tests/unit/test_gen_fisher_redraw.py::test_a_decision_whose_every_other_value_is_refused_draws_again tests/unit/test_gen_fisher_redraw.py::test_a_value_refused_on_the_visible_data_alone_counts
tests/unit/test_gen_fisher_redraw.py:109: AssertionError
tests/unit/test_gen_fisher_redraw.py:127: IndexError
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_decision_whose_every_other_value_is_refused_draws_again
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_value_refused_on_the_visible_data_alone_counts
2 failed in 20.52s
$ pytest -q -p plant_novariants tests/unit/test_gen_fisher_redraw.py::test_a_value_refused_on_the_visible_data_alone_counts   (after it draws kit 2's second design itself, not through m1_design)
tests/unit/test_gen_fisher_redraw.py:140: AssertionError
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_value_refused_on_the_visible_data_alone_counts
1 failed in 4.27s
$ pytest -q -p plant_anyvalue tests/unit/test_gen_fisher_redraw.py::test_a_decision_with_one_refused_value_and_one_computed_is_kept
tests/unit/test_gen_fisher_redraw.py:158: AssertionError
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_decision_with_one_refused_value_and_one_computed_is_kept
1 failed in 20.28s
$ pytest -q -p plant_walkreason tests/unit/test_gen_fisher_redraw.py::test_a_design_over_the_bound_is_drawn_again
tests/unit/test_gen_fisher_redraw.py:96: AssertionError
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_design_over_the_bound_is_drawn_again
1 failed in 211.61s (0:03:31)
$ pytest -q -p plant_twinonly tests/unit/test_gen_fisher_redraw.py::test_a_value_refused_on_the_visible_data_alone_counts
tests/unit/test_gen_fisher_redraw.py:140: AssertionError
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_value_refused_on_the_visible_data_alone_counts
1 failed in 4.72s
```

The three cases base listed: kit 2's shape (`demo.race.pooling`, two
values, the other refused) redraws as `fisher_walk_variant`; kit 7's
`tfl.tests.include` (three values, anova_fisher refused, anova_chisq
computed) keeps its first design; kit 2's first design, its own vector
over a bound, still redraws as `fisher_walk`. The kit 2 tests share one
`m1_design` (`_kit_2`, cached), which takes most of the file's time on a
loaded machine.

The two reasons on the robustness run's 70 m1 designs (gen-1b's,
docs/reports/gen-1b.md under J1: the ten studies of the gate gen-1b,
kits 1 to 10 of gen-1b, gen-1b-v3 and gen-2c and kits 1 to 30 of
gen-rob, the first design of each under its own vector; `robust4.py` of
the session's scratch folder, under `python -m specfirst.resources hold
gen-robust4`):

```text
$ python robust4.py   # on the working tree of 922b470 with the change   18:56:19
gate gen-1b-1: kept   1s
gate gen-1b-2: kept   196s
gate gen-1b-3: kept   196s
gate gen-1b-4: kept   196s
gate gen-1b-5: kept   410s
gate gen-1b-6: kept   410s
gate gen-1b-7: fisher_walk: visible: Race: the hand calculation's walk has a size of 122345200 partial tables, more than 2000000   415s
gate gen-1b-8: kept   415s
gate gen-1b-9: kept   415s
gate gen-1b-10: fisher_walk: twin: Race: the hand calculation's walk has a size of 2089305 partial tables, more than 2000000   432s
gen-1b 1: kept   432s
gen-1b 2: fisher_walk: visible: Race: the engines: test.fisher.exact: more than 10000000 tables to sum; the method does not approximate   457s
gen-1b 3: kept   457s
gen-1b 4: kept   457s
gen-1b 5: kept   457s
gen-1b 6: kept   457s
gen-1b 7: kept   457s
gen-1b 8: kept   457s
gen-1b 9: kept   457s
gen-1b 10: kept   457s
gen-1b-v3 1: kept   457s
gen-1b-v3 2: fisher_walk: visible: Race: the hand calculation's walk has a size of 665133384 partial tables, more than 2000000   458s
gen-1b-v3 3: kept   458s
gen-1b-v3 4: kept   458s
gen-1b-v3 5: fisher_walk: visible: Age group: the hand calculation's walk has a size of 90580628 partial tables, more than 2000000   478s
gen-1b-v3 6: kept   797s
gen-1b-v3 7: kept   797s
gen-1b-v3 8: kept   797s
gen-1b-v3 9: kept   797s
gen-1b-v3 10: kept   973s
gen-2c 1: kept   973s
gen-2c 2: fisher_walk: visible: Race: the hand calculation's walk has a size of 2415322 partial tables, more than 2000000   978s
gen-2c 3: kept   978s
gen-2c 4: kept   978s
gen-2c 5: kept   978s
gen-2c 6: kept   978s
gen-2c 7: kept   978s
gen-2c 8: kept   978s
gen-2c 9: kept   978s
gen-2c 10: kept   978s
gen-rob 1: kept   978s
gen-rob 2: fisher_walk_variant: demo.race.pooling@mod-demographics: every other value is refused: not_pooled: visible: Race: the hand calculation's walk has a size of 266900694 partial tables, more than 2000000   1135s
gen-rob 3: kept   1224s
gen-rob 4: kept   1224s
gen-rob 5: kept   1224s
gen-rob 6: fisher_walk: visible: Race: the engines: test.fisher.exact: more than 10000000 tables to sum; the method does not approximate   1232s
gen-rob 7: kept   1483s
gen-rob 8: kept   1483s
gen-rob 9: kept   1483s
gen-rob 10: kept   1484s
gen-rob 11: kept   1484s
gen-rob 12: fisher_walk: visible: Age group: the hand calculation's walk has a size of 142744980 partial tables, more than 2000000   1484s
gen-rob 13: kept   1484s
gen-rob 14: fisher_walk: visible: Age group: the hand calculation's walk has a size of 38619588 partial tables, more than 2000000   1485s
gen-rob 15: kept   1485s
gen-rob 16: kept   1485s
gen-rob 17: kept   1485s
gen-rob 18: kept   1485s
gen-rob 19: kept   1485s
gen-rob 20: fisher_walk: visible: Race: the engines: test.fisher.exact: more than 10000000 tables to sum; the method does not approximate   1519s
gen-rob 21: kept   1519s
gen-rob 22: fisher_walk: visible: Race: the engines: test.fisher.exact: more than 10000000 tables to sum; the method does not approximate   1532s
gen-rob 23: kept   1532s
gen-rob 24: kept   1532s
gen-rob 25: kept   1532s
gen-rob 26: kept   1532s
gen-rob 27: kept   1532s
gen-rob 28: kept   1532s
gen-rob 29: kept   1532s
gen-rob 30: kept   1532s
designs 70 {'fisher_walk': 11, 'fisher_walk_variant': 1, 'kept': 58}
robust4 exit 0
```

(`with the change`: the working tree was `922b470` itself, clean.) Of the
70 first designs, 12 are drawn again and 58 kept:

- `fisher_walk`, 11: the hand calculation's walk in 7 and the engines'
  bound in 4. The 7 are the six robust3 found on `3e4ec01` (the study of
  seed 7 of the gate gen-1b, kits 2 and 5 of gen-1b-v3, kit 2 of gen-2c,
  kits 12 and 14 of gen-rob) and the twin of seed 10 of the gate gen-1b
  (2,089,305 partial tables, just above the bound). robust3 calculated
  the twin only; `kits.fisher_walk` looks at the visible data first and
  names the first bound it meets, so the six are named here by their
  visible data. robust3 found the twin of seed 10 under the bound on
  `3e4ec01`: the planting has changed since. The engines' bound (more
  than 10,000,000 tables, `test.fisher.exact`) refuses kit 2 of gen-1b
  and kits 6, 20 and 22 of gen-rob; robust3 ran no engine.
- `fisher_walk_variant`, 1: kit 2 of gen-rob, whose demographics table
  claims `demo.race.pooling`, and its other value `not_pooled` is refused
  (the hand calculation's walk on the visible data, 266,900,694 partial
  tables).

Two of the twelve are studies of the gate gen-1b (seeds 7 and 10). They
are not kits and are never drawn again, and the gate gen-1b calculates no
table (its checks: determinism, CDISC CORE, controlled terms, probe
coverage), so neither moves a gate. Of the ten kits of gen-2c only kit 2
has a first design drawn again (`fisher_walk`; its later designs are in
its kit.yaml, above). standard/BACKLOG.yaml `pv.fisher-large-tables`
holds the counts.

## The fourth writing of the m1 kits (2026-12-12)

On the merge `b8fc151` (every fix above, main `449dcaf` merged), with the
stand-in for gen-3b's `documents.home_of` (scratch `m1patch.py`, until
gen-3b is merged), under `python -m specfirst.resources hold gen-kits10`
(scratch `k10/run.sh`): nine of the ten kits are written.

```text
$ python m1cmp.py
written /root/gen-rest/k10/kits failed ['kit 10: a build in a process of its own failed: cannot write the kit: study SF4B2JJ2: 2 defects: twin: P4: bds.eot.record@mod-bds-visits: tfl-vitals-by-visit does not read what the decision sets, and yet last_on_treatment_value changes it; twin: P4: bds.eot.record@mod-bds-visits: tfl-vitals-by-visit does not read what the decision sets, and yet last_analysis_visit changes it']
$ python facts.py kits
kit 1: written; study SFEF69JK; generator gen-2c.1; designs_drawn_before 0; redrawn []
  tfl.ae.socpt.counts ['subjects']; P4: 63 decisions, 58 separated, 0 applicable and unseparated; pairs 128, not computed 2 {'test.fisher.exact': 2}, decisions ['tfl.tests.include@tfl-demographics']
  P2 cells at an exact half {'visible': {}, 'twin': {}}; P4 variants at a half 1
  SME-120: 0 cells of events in the gold ARD, 0 above their subjects, 0 unpaired; ADAE 145 records, 129 treatment-emergent, 129 distinct by subject, term and start date, 0 without AESEQ
kit 2: written; study SFHEBKKQ; generator gen-2c.1; designs_drawn_before 12; redrawn [{'design': 2, 'reason': 'fisher_walk'}, {'design': 3, 'reason': 'fisher_walk_variant'}, {'design': 4, 'reason': 'fisher_walk'}, {'design': 7, 'reason': 'fisher_walk'}, {'design': 10, 'reason': 'fisher_walk'}, {'design': 11, 'reason': 'fisher_walk'}]
  tfl.ae.socpt.counts ['subjects_and_events']; P4: 63 decisions, 59 separated, 0 applicable and unseparated; pairs 125, not computed 0 {}, decisions []
  P2 cells at an exact half {'visible': {}, 'twin': {'tfl-vitals-by-visit': 1}}; P4 variants at a half 140
  SME-120: 123 cells of events in the gold ARD, 31 above their subjects, 0 unpaired; ADAE 308 records, 296 treatment-emergent, 295 distinct by subject, term and start date, 0 without AESEQ
kit 3: written; study SFCE5TJ7; generator gen-2c.1; designs_drawn_before 0; redrawn []
  tfl.ae.socpt.counts ['subjects_and_events']; P4: 62 decisions, 56 separated, 0 applicable and unseparated; pairs 116, not computed 2 {'test.fisher.exact': 2}, decisions ['tfl.tests.include@tfl-demographics']
  P2 cells at an exact half {'visible': {}, 'twin': {}}; P4 variants at a half 3
  SME-120: 205 cells of events in the gold ARD, 47 above their subjects, 0 unpaired; ADAE 280 records, 264 treatment-emergent, 263 distinct by subject, term and start date, 0 without AESEQ
kit 4: written; study SFMHUW6F; generator gen-2c.1; designs_drawn_before 2; redrawn []
  tfl.ae.socpt.counts ['subjects']; P4: 63 decisions, 56 separated, 0 applicable and unseparated; pairs 122, not computed 2 {'test.fisher.exact': 2}, decisions ['tfl.tests.include@tfl-demographics']
  P2 cells at an exact half {'visible': {}, 'twin': {}}; P4 variants at a half 2
  SME-120: 0 cells of events in the gold ARD, 0 above their subjects, 0 unpaired; ADAE 191 records, 181 treatment-emergent, 181 distinct by subject, term and start date, 0 without AESEQ
kit 5: written; study SFQVKN6N; generator gen-2c.1; designs_drawn_before 0; redrawn []
  tfl.ae.socpt.counts ['subjects']; P4: 63 decisions, 53 separated, 0 applicable and unseparated; pairs 122, not computed 0 {}, decisions []
  P2 cells at an exact half {'visible': {'tfl-vitals-by-visit': 1}, 'twin': {'tfl-vitals-by-visit': 1}}; P4 variants at a half 160
  SME-120: 0 cells of events in the gold ARD, 0 above their subjects, 0 unpaired; ADAE 151 records, 143 treatment-emergent, 143 distinct by subject, term and start date, 0 without AESEQ
kit 6: written; study SFSDBH3W; generator gen-2c.1; designs_drawn_before 1; redrawn []
  tfl.ae.socpt.counts ['subjects_and_events']; P4: 62 decisions, 56 separated, 0 applicable and unseparated; pairs 119, not computed 2 {'test.fisher.exact': 2}, decisions ['tfl.tests.include@tfl-demographics']
  P2 cells at an exact half {'visible': {}, 'twin': {}}; P4 variants at a half 6
  SME-120: 123 cells of events in the gold ARD, 27 above their subjects, 0 unpaired; ADAE 273 records, 255 treatment-emergent, 255 distinct by subject, term and start date, 0 without AESEQ
kit 7: written; study SFTUQZ4N; generator gen-2c.1; designs_drawn_before 0; redrawn []
  tfl.ae.socpt.counts ['subjects']; P4: 62 decisions, 43 separated, 0 applicable and unseparated; pairs 119, not computed 2 {'test.fisher.exact': 2}, decisions ['tfl.tests.include@tfl-demographics']
  P2 cells at an exact half {'visible': {}, 'twin': {}}; P4 variants at a half 0
  SME-120: 0 cells of events in the gold ARD, 0 above their subjects, 0 unpaired; ADAE 173 records, 160 treatment-emergent, 159 distinct by subject, term and start date, 0 without AESEQ
kit 8: written; study SFKGCYF5; generator gen-2c.1; designs_drawn_before 0; redrawn []
  tfl.ae.socpt.counts ['subjects']; P4: 63 decisions, 62 separated, 0 applicable and unseparated; pairs 128, not computed 2 {'test.fisher.exact': 2}, decisions ['tfl.tests.include@tfl-demographics']
  P2 cells at an exact half {'visible': {}, 'twin': {}}; P4 variants at a half 1
  SME-120: 0 cells of events in the gold ARD, 0 above their subjects, 0 unpaired; ADAE 389 records, 372 treatment-emergent, 372 distinct by subject, term and start date, 0 without AESEQ
kit 9: written; study SFNY62S2; generator gen-2c.1; designs_drawn_before 0; redrawn []
  tfl.ae.socpt.counts ['subjects_and_events']; P4: 63 decisions, 58 separated, 0 applicable and unseparated; pairs 125, not computed 0 {}, decisions []
  P2 cells at an exact half {'visible': {}, 'twin': {}}; P4 variants at a half 3
  SME-120: 68 cells of events in the gold ARD, 5 above their subjects, 0 unpaired; ADAE 68 records, 65 treatment-emergent, 65 distinct by subject, term and start date, 0 without AESEQ
kit 10: not written
```

Kit 2 passed over six designs for their data, five as `fisher_walk` and
one, design 3 (its second design of the scenario), as
`fisher_walk_variant` (base's rule above); it is written from design 12,
study SFHEBKKQ.

### Kit 10: an output that reads only what the other value sets

Kit 10's own value of `bds.eot.record` is `none`, and its vital signs
table states the visit End of Treatment (`tfl.vs.scope`), so the row of
REACHES_M1 claims the decision there. The template of `none` sets
nothing (catalog@3, templates/bds.eot.record.yaml: `none: {}`), so the
gold build's reach (`gold.reach_by_output`) has the table read nothing
the decision sets, and P4 took the change the other two values make (the
record of End of Treatment, the row template `eot`) for a defect of the
reach. ADR-048, decision 3, names this very claim ("`bds.eot.record`
against none only where `tfl.vs.scope` lists the visit End of
Treatment"); the code could never claim it when the kit's own value is
none. The fix (`23a6d04` the plant, `181d2a8` the code): for a pair with
the kit's own value, an output that the gold build does not read and that
the other value changes reads the decision where it reads an element that
value sets in its own build (`gold.reads`, `reach_by_output` for one
decision and output; a variant is built on a copy of the kit's SDTM at
the same path). Otherwise the change stays a defect. Only such a pair
asks it, so a kit with none keeps its matrix and its bytes. A pair that
the variant does not change is not asked, as before: a claim that rests
only on a variant's build and is not separated is not seen (a limit;
from `18bd37f` every pair asks, D2 of the second review, below).

```text
$ cd <copy of b8fc151>; python -m pytest -q tests/unit/test_gen_mutate_outputs.py
(every test: TypeError: mutate_outputs() got an unexpected keyword argument 'variant_reads')
12 failed, 2 passed in 1.40s
$ ruff check src/specfirst/gen/gold.py src/specfirst/gen/verify.py tests/unit/test_gen_mutate_outputs.py
All checks passed!
$ python -m pytest -q tests/unit/test_gen_mutate_outputs.py tests/unit/test_gen_m1_defects.py
19 passed in 9.00s
$ pytest -q -p plant_novariantread tests/unit/test_gen_mutate_outputs.py
tests/unit/test_gen_mutate_outputs.py:123: AssertionError
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_reads_only_what_the_other_value_sets_reads_the_decision
1 failed, 13 passed in 6.01s
$ pytest -q -p plant_alwaysread tests/unit/test_gen_mutate_outputs.py
tests/unit/test_gen_mutate_outputs.py:101: AssertionError
tests/unit/test_gen_mutate_outputs.py:124: AssertionError
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_does_not_read_the_decision_and_changes_is_a_defect
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_reads_only_what_the_other_value_sets_reads_the_decision
2 failed, 12 passed in 6.41s
```

(`plant_novariantread`: the variant's build never asked, the code before;
`plant_alwaysread`: every variant's build read, the reach check lost.)

The first review (C1 of its final report) found that `181d2a8` would
write kit 10 and fail its check. The matrix's `outputs` held the readers
through a variant as well, and the check of a written kit
(`kits._check_m1`) rebuilds the gold build's reach from them. So in the
check the pair of kit 10's two other values (last_on_treatment_value
against last_analysis_visit) was read and claimed, while in the writing,
which asked a variant's build only for a pair with the kit's own value,
it was not: "identifiability.json is not the matrix a new mutation
gives", and the gate gen-2c fails. `gold.reads` ran in no test (the
tests stub `variant_reads`). The fix (`87c6704` the tests, `bbcce1a` the
code): the matrix's `outputs` are the gold build's readers again, which
the check takes (`kits.kept_reach`, the check's code moved into a
function the test calls). The outputs read only through a variant are
named apart (`read_through_variants`, written only where there are any,
so a kit without them keeps its bytes). A separated pair asks the build
of either of its values other than the kit's own.

```text
$ ruff check src/specfirst/gen/verify.py src/specfirst/gen/kits.py src/specfirst/gen/gold.py tests/unit/test_gen_mutate_outputs.py tests/unit/test_gen_gold_reads.py
All checks passed!
$ python -m pytest -q tests/unit/test_gen_mutate_outputs.py tests/unit/test_gen_gold_reads.py tests/unit/test_gen_m1_defects.py
24 passed in 13.41s
$ python -m pytest -q -p plant_firstonly tests/unit/test_gen_mutate_outputs.py
tests/unit/test_gen_mutate_outputs.py:262: AssertionError
FAILED tests/unit/test_gen_mutate_outputs.py::test_the_check_of_a_written_kit_gives_the_matrix_read_through_variants
1 failed, 14 passed in 6.33s
$ python -m pytest -q -p plant_outputsunion tests/unit/test_gen_mutate_outputs.py
tests/unit/test_gen_mutate_outputs.py:127: AssertionError
tests/unit/test_gen_mutate_outputs.py:260: AssertionError
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_reads_only_what_the_other_value_sets_reads_the_decision
FAILED tests/unit/test_gen_mutate_outputs.py::test_the_check_of_a_written_kit_gives_the_matrix_read_through_variants
2 failed, 13 passed in 6.28s
$ python -m pytest -q -p plant_readsnothing tests/unit/test_gen_gold_reads.py
tests/unit/test_gen_gold_reads.py:45: AssertionError
tests/unit/test_gen_gold_reads.py:52: AssertionError
FAILED tests/unit/test_gen_gold_reads.py::test_an_output_that_reads_a_column_the_decision_sets_reads_it
FAILED tests/unit/test_gen_gold_reads.py::test_an_output_whose_layout_the_decision_sets_reads_it
2 failed, 2 passed in 3.63s
$ python -m pytest -q -p plant_nolayout tests/unit/test_gen_gold_reads.py
tests/unit/test_gen_gold_reads.py:52: AssertionError
FAILED tests/unit/test_gen_gold_reads.py::test_an_output_whose_layout_the_decision_sets_reads_it
1 failed, 3 passed in 3.51s
```

(`plant_firstonly`: only a pair with the kit's own value asks, as in
`181d2a8`, so the pair of the two other values is a defect;
`plant_outputsunion`: `outputs` holds the readers through a variant, as
in `181d2a8`; `plant_readsnothing`: `gold.reads` always false;
`plant_nolayout`: the layout binds left out of what an output reads.)

The same run compared the slice kits gen-2a 1 to 10 of `b8fc151` with
those of main `449dcaf` (scratch `slicecmp.py`; the three outputs and their
files):

```text
$ python slicecmp_diff.py slice-main slice
files: 1326 and 1326; only in one: 0; differ: 10
   kit-1/kit.yaml
   (kit-2/kit.yaml to kit-10/kit.yaml, the same)
$ diff slice-main/kit-1/kit.yaml slice/kit-1/kit.yaml
19c19
<   registry_sha256: 6e0b3af7c3f4d9c1255a6da929c25adbeb296c3d8483ec3184149683543def9b
---
>   registry_sha256: c803841ee369f1903a317c21e3e17d3ae9980a1be74a67c3f4f7709b507110b6
```

Each of the ten kit.yaml differs in that one line, the same two hashes
(the method `count.records`), and in nothing else: the slice's
`GENERATOR` is unchanged by the commits of gen-2c up to `b8fc151`, and
read-2a's kept dry run (kit 4) is bound to no line that changed
(`binding.UNBOUND` holds `pins`).

The run also wrote "B0", the same tree with `kits.fisher_variants` giving
None, to show that a kit passing over no design for the new reason keeps
its bytes. That compare is void: it found kit 2 the same as well, with
`fisher_walk_variant` still in its `designs_redrawn`. The writer runs
`kits.py` as `__main__` in a process of its own
(`kits.generate_apart`), and the stub was appended after the
`if __name__ == "__main__"` block, so it was defined only after the kit
was written. The fifth writing does it again with the stub before that
block (scratch `k11/b0patch.py`).

### The fifth writing, on `181d2a8`

Under `python -m specfirst.resources hold gen-kits11` (scratch
`k11/run.sh`), with the stand-in for gen-3b's `documents.home_of`, all ten
kits are written:

```text
$ python m1cmp.py   16:58:17
written /root/gen-rest/k11/kits failed []
$ python facts.py kits
kit 1: written; study SFEF69JK; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 2: written; study SFHEBKKQ; generator gen-2c.1; designs_drawn_before 12; redrawn [{'design': 2, 'reason': 'fisher_walk'}, {'design': 3, 'reason': 'fisher_walk_variant'}, {'design': 4, 'reason': 'fisher_walk'}, {'design': 7, 'reason': 'fisher_walk'}, {'design': 10, 'reason': 'fisher_walk'}, {'design': 11, 'reason': 'fisher_walk'}]
kit 3: written; study SFCE5TJ7; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 4: written; study SFMHUW6F; generator gen-2c.1; designs_drawn_before 2; redrawn []
kit 5: written; study SFQVKN6N; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 6: written; study SFSDBH3W; generator gen-2c.1; designs_drawn_before 1; redrawn []
kit 7: written; study SFTUQZ4N; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 8: written; study SFKGCYF5; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 9: written; study SFNY62S2; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 10: written; study SF4B2JJ2; generator gen-2c.1; designs_drawn_before 0; redrawn []
```

Kits 1 to 9 are byte for byte those of the fourth writing on `b8fc151`
(the fix reaches no pair of theirs):

```text
$ python slicecmp_diff.py k10/kits/kit-1 k11/kits/kit-1
files: 177 and 177; only in one: 0; differ: 0
(kits 2 to 9 the same: differ 0 each, 165 to 177 files)
kit 10: written on 181d2a8 yes, on b8fc151 no
```

B0, the same tree with `kits.fisher_variants` giving None, defined before
the main block (scratch `k11/b0patch.py`): every kit but 2 is byte for
byte the same, kit 10 included, and kit 2 without the check keeps its
design 3 and is not written, for the reason the check exists:

```text
$ python m1cmp.py (B0)   17:13:19
written /root/gen-rest/k11/kits-B0 failed ['kit 2: a build in a process of its own failed: cannot write the kit: study SFS3W4WL: the twin does not separate 1 pairs of alternatives that an output reads and that no other decision makes equal: demo.race.pooling@mod-demographics: an output claims it, and no value the engines computed separates it on the twin (not_pooled not computed: test.fisher.exact) (decisions: demo.race.pooling@mod-demographics)']
$ python slicecmp_diff.py kits-B0/kit-1 kits/kit-1
files: 177 and 177; only in one: 0; differ: 0
kit 2: written with the check yes, without it no
(kits 3 to 10 the same: differ 0 each)
```

So a kit that passes over no design for the reason `fisher_walk_variant`
keeps its bytes (base's condition), and kit 2 is the only one of the ten
the reason reaches. The slice kits gen-2a 1 to 10 are unchanged from
`b8fc151`:

```text
$ python slicecmp_diff.py k10/slice k11/slice   # b8fc151 against 181d2a8
files: 1326 and 1326; only in one: 0; differ: 0
```

This writing does not check kit 10 again: the check of a written kit
(`kits.check`) would give it another matrix (C1 of the first review's
final report, fixed in `bbcce1a`). The sixth writing checks it.

### The sixth writing, on `3a185c5`

The fix of C1 (`87c6704` the tests, `bbcce1a` the code) and P3 through
`layers.mark` (`3a185c5`, below). Under `python -m specfirst.resources
hold gen-kits12` (scratch `k12/run.sh`), with the stand-in for gen-3b's
`documents.home_of`, all ten kits are written, with the studies and the
designs drawn again of the fifth writing:

```text
$ python m1cmp.py   17:30:33
written /root/gen-rest/k12/kits failed []
$ python facts.py kits
kit 1: written; study SFEF69JK; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 2: written; study SFHEBKKQ; generator gen-2c.1; designs_drawn_before 12; redrawn [{'design': 2, 'reason': 'fisher_walk'}, {'design': 3, 'reason': 'fisher_walk_variant'}, {'design': 4, 'reason': 'fisher_walk'}, {'design': 7, 'reason': 'fisher_walk'}, {'design': 10, 'reason': 'fisher_walk'}, {'design': 11, 'reason': 'fisher_walk'}]
kit 3: written; study SFCE5TJ7; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 4: written; study SFMHUW6F; generator gen-2c.1; designs_drawn_before 2; redrawn []
kit 5: written; study SFQVKN6N; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 6: written; study SFSDBH3W; generator gen-2c.1; designs_drawn_before 1; redrawn []
kit 7: written; study SFTUQZ4N; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 8: written; study SFKGCYF5; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 9: written; study SFNY62S2; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 10: written; study SF4B2JJ2; generator gen-2c.1; designs_drawn_before 0; redrawn []
```

Kits 1 to 9 are byte for byte those of the fifth writing on `181d2a8`:
P3 through `layers.mark` refuses none of them and changes no byte (its
marks are the stand-in's, below). Kit 10 differs in two
files, by the fix of C1 alone: decision `bds.eot.record` keeps the
outputs that read its own value (none) apart from those that read what
another value sets (`read_through_variants`), and the pair of its two
other values, which `181d2a8` did not ask, is read and claimed:

```text
$ python slicecmp_diff.py k11/kits/kit-1 k12/kits/kit-1
files: 177 and 177; only in one: 0; differ: 0
(kits 2 to 9 the same: differ 0 each)
$ python slicecmp_diff.py k11/kits/kit-10 k12/kits/kit-10
files: 176 and 176; only in one: 0; differ: 2
   gold/identifiability.json
   kit.yaml
$ diff k11/kits/kit-10/gold/identifiability.json k12/kits/kit-10/gold/identifiability.json   # both through python -m json.tool
2263,2265c2263
<             "outputs": [
<                 "tfl-vitals-by-visit"
<             ],
---
>             "outputs": [],
2338c2336
<                     "claimed": false,
---
>                     "claimed": true,
2363,2364c2361,2362
<                             "claimed": false,
<                             "read": false,
---
>                             "claimed": true,
>                             "read": true,
2373a2372,2374
>             "read_through_variants": [
>                 "tfl-vitals-by-visit"
>             ],
5289c5290
<         "pairs_claimed": 122,
---
>         "pairs_claimed": 123,
$ diff k11/kits/kit-10/kit.yaml k12/kits/kit-10/kit.yaml
326c326
<     pairs_claimed: 122
---
>     pairs_claimed: 123
358c358
<   gold/identifiability.json: 279ccbf327bdbb2deeca5d6bf5f5c2f444a26d7058e3c9ff92607704d031414d
---
>   gold/identifiability.json: b01f1e28a745a7263fa8cb0c16a1f70b5059bed0d864bda60086767f9cc57937
```

Then the check of a written kit, the gate's (`kits.check`: P2 to P4
decided again, scratch `k12/check.py`, which cuts each line at 400
characters), on kit 10 and kit 2, the kit drawn again:

```text
$ python check.py kits/kit-10 kits/kit-2   17:46:52
    kit sf4b2jj2 (test, scope m1): 175 files have the hashes of kit.yaml; 63 decision records; 4 outputs; documents: 63 of 63 decisions recovered
      visible: P2 cells equal to the hand calculation: tfl-demographics 125 of 125; tfl-ae-summary 28 of 28; tfl-ae-soc-pt 140 of 140; tfl-vitals-by-visit 810 of 810; ADaM columns unused: 0 (SME-85: 70 of 86 printed or used, 16 in the layer conformance; the conformance list names 19 columns, 3 of them used here); engines: 1728 results in both, 0 disagree; largest relative difference 2.2e-16 (allowed 1
      twin: P2 cells equal to the hand calculation: tfl-demographics 130 of 130; tfl-ae-summary 28 of 28; tfl-ae-soc-pt 140 of 140; tfl-vitals-by-visit 810 of 810; ADaM columns unused: 0 (SME-85: 70 of 86 printed or used, 16 in the layer conformance; the conformance list names 19 columns, 3 of them used here); engines: 1738 results in both, 0 disagree; largest relative difference 2.2e-16 (allowed 1e-0
      twin: P4 154 builds of 63 decisions (of the kit's 63 with a value; 61 read by an output) over 4 outputs: 61 separated (0 only by a refusal), 61 applicable, 0 applicable and unseparated, 0 pairs refused, 0 pairs not computed
/root/gen-rest/k12/kits/kit-10: 45 problems
  documents, readback: sap#3/p1 (demo.bmi.rule): the store has no accepted text for its statement
  documents, readback: sap#3/p1 (demo.bmi.rule): read-back: no read-back of this text in the store
(42 more lines "documents, readback", two for each of 21 more paragraphs)
  documents, summary: the summary has 89 lines, more than 60
    kit sfhebkkq (train, scope m1): 176 files have the hashes of kit.yaml; 63 decision records; 4 outputs; documents: 63 of 63 decisions recovered
      visible: P2 cells equal to the hand calculation: tfl-demographics 130 of 130; tfl-ae-summary 21 of 21; tfl-ae-soc-pt 63 of 63; tfl-vitals-by-visit 304 of 304; ADaM columns unused: 0 (SME-85: 75 of 86 printed or used, 11 in the layer conformance; the conformance list names 19 columns, 8 of them used here); engines: 1034 results in both, 0 disagree; largest relative difference 1.4e-13 (allowed 1e-
      twin: P2 cells equal to the hand calculation: tfl-demographics 125 of 125; tfl-ae-summary 21 of 21; tfl-ae-soc-pt 63 of 63; tfl-vitals-by-visit 303 of 304 (1 at an exact half); ADaM columns unused: 0 (SME-85: 75 of 86 printed or used, 11 in the layer conformance; the conformance list names 19 columns, 8 of them used here); engines: 1026 results in both, 0 disagree; largest relative difference 3.
      twin: P4 154 builds of 63 decisions (of the kit's 63 with a value; 61 read by an output) over 4 outputs: 59 separated (0 only by a refusal), 59 applicable, 0 applicable and unseparated, 0 pairs refused, 0 pairs not computed
/root/gen-rest/k12/kits/kit-2: 42 problems
  documents, slots: sap#5/p1 (demo.age.groups): slot check: 'years' is out of the order of the statement
  documents, readback: sap#5/p1 (demo.age.groups): the store has no accepted text for its statement
  documents, readback: sap#5/p1 (demo.age.groups): read-back: no read-back of this text in the store
(38 more lines "documents, readback", two for each of 19 more paragraphs)
  documents, summary: the summary has 91 lines, more than 60
```

P2, P3 and P4 hold on both kits: every cell equals the hand calculation on
the visible data and the twin (kit 2's one cell at an exact half is the
count its kit.yaml holds), no column of the ADaM is unused, and no
applicable decision is unseparated. The check decides P4 again from the
kit's own `outputs` (`kits.kept_reach`) and compares the matrix with the
kit's: it reports no difference, so C1 holds on a written kit 10.

Every problem the check reports is one of the documents
(`documents.problems`): 44 and 40 lines "readback", two for each
paragraph of a statement that src/specfirst/gen/rewrites on this branch
has no accepted text for (the statements m1 adds: 22 paragraphs of kit
10, 20 of kit 2); "summary", the summary longer than `documents.MAX_LINES`
(60); and in kit 2 "slots", the phrasing template of `demo.age.groups`
with the cut points `[50]`, for which the store here has no text ("An age
group starts at each of the following ages in years, ...: 50."). These
are gen-3b's (ADR-049): its store holds the statements of m1 (19 lines
name `bds.eot.record` under src/specfirst/gen/rewrites on
`origin/track/gen3` at `ff9dac6`, none here), its summary takes
`max_lines(records)` in place of 60, and it draws a paragraph from the
phrasing families of the template store. The writing wrote both kits
with these problems (it refuses a kit on P1 to P4); the check counts
them, and the gate's check `kits` runs the check. So the gate gen-2c can
pass only on the merge of gen-3b, as the gate gen-1b, which needs its
`documents.home_of`; the writing on that merge shows whether these lines
go, and whether the slot check of `demo.age.groups` holds there.

The summary line does not go with gen-3b alone (D1 of the second
review): gen-3b gives a kit of several table families 80 lines (ADR-049,
decision 9), and the pages of the ten kits hold 86 to 91 (scratch
`k12/summ.sh` over gold/summary.md of each kit: 13 or 14 lines of
header, 62 or 63 rows, 10 to 14 lines of visible probes; 75 to 77
without them), and gen-3b's `documents.summary` makes as many lines (the
function differs only in the text of a row). Base, for the owner
(2026-12-12): option (a), a kit of several families may hold 100 lines
of 110 characters, a slice kit keeps 60 by 100; the change is made in
the merge of gen-3b, with its plant first and an amendment of ADR-049's
decision 9, and the gate gen-3b runs on the merge too.

```text
$ python (k12/summ.sh: the lines of gold/summary.md of each kit, by part)
kit 1: gold/summary.md: 87 lines; table rows 63; probe lines 11; header and the rest 13; records 63
kit 2: gold/summary.md: 91 lines; table rows 63; probe lines 14; header and the rest 14; records 63
kit 3: gold/summary.md: 90 lines; table rows 62; probe lines 14; header and the rest 14; records 62
kit 4: gold/summary.md: 89 lines; table rows 63; probe lines 12; header and the rest 14; records 63
kit 5: gold/summary.md: 89 lines; table rows 63; probe lines 12; header and the rest 14; records 63
kit 6: gold/summary.md: 86 lines; table rows 62; probe lines 10; header and the rest 14; records 62
kit 7: gold/summary.md: 87 lines; table rows 62; probe lines 11; header and the rest 14; records 62
kit 8: gold/summary.md: 88 lines; table rows 63; probe lines 11; header and the rest 14; records 63
kit 9: gold/summary.md: 89 lines; table rows 63; probe lines 13; header and the rest 13; records 63
kit 10: gold/summary.md: 89 lines; table rows 63; probe lines 12; header and the rest 14; records 63
```

## D2 of the second review: a variant's build is asked for every pair

The limit of the fix of decision 3 above blocks (D2 of the second review,
on `a3fdfbb`): take a kit whose own value sets nothing, and a twin where a
value whose build reads the table gives the table of the kit's own. That
pair is claimed and not separated, and the kit should be unfit; P4 asked
a variant's build only for a separated pair, so it wrote the decision
"unseparated" and the kit passed, and one build could answer "reads" for
one pair and "does not read" for another. No kit of the sixth writing
has such a pair (the seventh writing, below, shows it). The fix
(`27fc9a8` the plants, `18bd37f` the code): an output the gold build
does not read reads the decision for a pair where the build of a value
of the pair other than the kit's own reads an element that value sets,
separated or not; each build answers once, for every pair of its value.
The two new tests fail on the parent:

```text
$ python -m pytest -q tests/unit/test_gen_mutate_outputs.py   (before the fix)
E       assert [False, True, True] == [True, True, True]
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_claimed_pair_read_only_through_the_other_value_that_does_not_separate_is_unfit
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_value_s_build_reads_the_decision_for_every_pair_of_it
2 failed, 15 passed in 12.66s
```

and pass on the fix, with the plants of the first fix failing tests again
(`plant_firstonly`: only pairs with the kit's own value ask;
`plant_novariantread`: no variant asks; `plant_alwaysread`: every output
reads; `plant_outputsunion`: the variant readers under `outputs`):

```text
$ ruff check src/specfirst/gen/verify.py tests/unit/test_gen_mutate_outputs.py
All checks passed!
$ python -m pytest -q tests/unit/test_gen_mutate_outputs.py tests/unit/test_gen_gold_reads.py
.....................                                                    [100%]
21 passed in 6.60s
$ PYTHONPATH=k9/plants python -m pytest -q -p plant_firstonly tests/unit/test_gen_mutate_outputs.py
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_value_s_build_reads_the_decision_for_every_pair_of_it
FAILED tests/unit/test_gen_mutate_outputs.py::test_the_check_of_a_written_kit_gives_the_matrix_read_through_variants
2 failed, 15 passed in 5.26s
$ PYTHONPATH=k9/plants python -m pytest -q -p plant_novariantread tests/unit/test_gen_mutate_outputs.py
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_reads_only_what_the_other_value_sets_reads_the_decision
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_claimed_pair_read_only_through_the_other_value_that_does_not_separate_is_unfit
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_value_s_build_reads_the_decision_for_every_pair_of_it
FAILED tests/unit/test_gen_mutate_outputs.py::test_the_check_of_a_written_kit_gives_the_matrix_read_through_variants
4 failed, 13 passed in 5.33s
$ PYTHONPATH=k9/plants python -m pytest -q -p plant_alwaysread tests/unit/test_gen_mutate_outputs.py
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_decision_its_output_separates_is_separated
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_does_not_read_the_decision_and_changes_is_a_defect
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_reads_only_what_the_other_value_sets_reads_the_decision
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_claimed_pair_read_only_through_the_other_value_that_does_not_separate_is_unfit
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_value_s_build_reads_the_decision_for_every_pair_of_it
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_whose_condition_says_it_cannot_differ_and_differs_is_a_defect
6 failed, 11 passed in 5.44s
$ PYTHONPATH=k9/plants python -m pytest -q -p plant_outputsunion tests/unit/test_gen_mutate_outputs.py
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_reads_only_what_the_other_value_sets_reads_the_decision
FAILED tests/unit/test_gen_mutate_outputs.py::test_a_claimed_pair_read_only_through_the_other_value_that_does_not_separate_is_unfit
FAILED tests/unit/test_gen_mutate_outputs.py::test_the_check_of_a_written_kit_gives_the_matrix_read_through_variants
3 failed, 14 passed in 5.30s
```

(The coverage helper of the test file gives P4 the stand-in reads of
`_run`: its stand-in build has grids only, and `gold.reads` is now asked
for it.) ADR-048's paragraph on decision 3 says so, without the limit.

### The seventh writing, on `18bd37f`

Under `python -m specfirst.resources hold gen-kits13` (scratch
`k13/run.sh`), with the stand-in for gen-3b's `documents.home_of`: all
ten kits are written, each byte for byte the kit of the sixth writing,
so no kit has a pair that the fix reads anew, and none is unfit:

```text
$ python m1cmp.py   20:04:34
written /root/gen-rest/k13/kits failed []
written at 20:17:25
$ python facts.py kits
kit 1: written; study SFEF69JK; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 2: written; study SFHEBKKQ; generator gen-2c.1; designs_drawn_before 12; redrawn [{'design': 2, 'reason': 'fisher_walk'}, {'design': 3, 'reason': 'fisher_walk_variant'}, {'design': 4, 'reason': 'fisher_walk'}, {'design': 7, 'reason': 'fisher_walk'}, {'design': 10, 'reason': 'fisher_walk'}, {'design': 11, 'reason': 'fisher_walk'}]
kit 3: written; study SFCE5TJ7; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 4: written; study SFMHUW6F; generator gen-2c.1; designs_drawn_before 2; redrawn []
kit 5: written; study SFQVKN6N; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 6: written; study SFSDBH3W; generator gen-2c.1; designs_drawn_before 1; redrawn []
kit 7: written; study SFTUQZ4N; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 8: written; study SFKGCYF5; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 9: written; study SFNY62S2; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 10: written; study SF4B2JJ2; generator gen-2c.1; designs_drawn_before 0; redrawn []
$ python slicecmp_diff.py k12/kits/kit-1 k13/kits/kit-1
files: 177 and 177; only in one: 0; differ: 0
(kits 2 to 10 the same: differ 0 each, 165 to 177 files)
kits that differ from the sixth writing: none
$ python check.py /root/gen-rest/k13/kits/kit-10   20:17:28
    kit sf4b2jj2 (test, scope m1): 175 files have the hashes of kit.yaml; 63 decision records; 4 outputs; documents: 63 of 63 decisions recovered
      visible: P2 cells equal to the hand calculation: tfl-demographics 125 of 125; tfl-ae-summary 28 of 28; tfl-ae-soc-pt 140 of 140; tfl-vitals-by-visit 810 of 810; ADaM columns unused: 0 (SME-85: 70 of 86 printed or used, 16 in the layer conformance; the conformance list names 19 columns, 3 of them used here); engines: 1728 results in both, 0 disagree; largest relative difference 2.2e-16 (allow
      twin: P2 cells equal to the hand calculation: tfl-demographics 130 of 130; tfl-ae-summary 28 of 28; tfl-ae-soc-pt 140 of 140; tfl-vitals-by-visit 810 of 810; ADaM columns unused: 0 (SME-85: 70 of 86 printed or used, 16 in the layer conformance; the conformance list names 19 columns, 3 of them used here); engines: 1738 results in both, 0 disagree; largest relative difference 2.2e-16 (allowed
      twin: P4 154 builds of 63 decisions (of the kit's 63 with a value; 61 read by an output) over 4 outputs: 61 separated (0 only by a refusal), 61 applicable, 0 applicable and unseparated, 0 pairs refused, 0 pairs not computed
/root/gen-rest/k13/kits/kit-10: 45 problems
  documents, summary: the summary has 89 lines, more than 60
(the lines "documents, readback" left out)
```

The writing took 12 min 51 s, the sixth 16 min 19 s on another load of
the machine: asking a value's build for every pair costs no time that
shows. The check of kit 10 gives what the sixth writing's gave: P2, P3
and P4 hold, its matrix decided again equals the kit's, and its 45
problems are the documents' (the 44 lines "readback" left out above).

## The merge of main b9ff762 (read-1e) and P3 through `layers.mark`

read-1e of the track rounds landed on main as `b9ff762`, merged here as
`dc581f9` (CHANGELOG.md: both decision records kept; docs/lessons.md:
main's 191 to 195 kept, gen-2c's row renumbered 196). Main brings the
gate read-1e, whose check "layers on kits" writes five slice kits, so the
registry change reaches it too (below).

```text
$ python -m specfirst.lessons --against origin/main
lessons: 196 rows, numbered 1 to 196, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ ruff check .
All checks passed!
```

Base's rule of 2026-12-10: once read-1e is on main, P3 calls
`specfirst.score.layers.mark` and the stand-in goes, inside gen-2c if
rounds lands first. `conformance.printed_or_used` (`f167ef1` the tests,
`3a185c5` the code) marks one dataset of a kit with `layers.mark`: the
column names of its ADaM, its ARS file (the analyses and what each reads,
`ars.reads`), the `derives_from` edges of its graph, its working columns
and the elements its decisions set. It holds no cell paths, which only
split printed from used. The stand-in read what an analysis reads from
the graph's `reads` edges, and P3 already holds those to the ARS file
(`verify.p3`: "its reads edges are not the columns the ARS file names"),
so the two should mark a kit alike. A kit holds no marks of P3, so equal
bytes cannot show it (D4 of the second review); the marks of both, on
the visible data and the twin of the ten kits of the sixth writing
(scratch `k13/marks.py`, which loads conformance.py of `4bf5ba5`, the
stand-in, as a module of its own):

```text
$ python marks.py k12/kits conformance_4bf5ba5.py
kit 1 visible: columns 86; printed or used: stand-in 75, layers.mark 75; only one of them []
kit 1 twin: columns 86; printed or used: stand-in 75, layers.mark 75; only one of them []
(kits 2 to 10 the same on both data: 70 to 77 of 86 to 88 columns each, the same for both, none in only one)
exit 0
```

```text
$ ruff check src/specfirst/gen/conformance.py src/specfirst/gen/verify.py tests/unit/test_gen_conformance.py tests/unit/test_gen_m1_defects.py
All checks passed!
$ python -m pytest -q tests/unit/test_gen_conformance.py tests/unit/test_gen_m1_defects.py tests/unit/test_layers.py
60 passed in 10.70s
$ python -m pytest -q -p plant_markall tests/unit/test_gen_conformance.py tests/unit/test_gen_m1_defects.py
(eight AssertionError lines)
FAILED tests/unit/test_gen_conformance.py::test_an_orphan_column_is_reported
FAILED tests/unit/test_gen_conformance.py::test_a_conformance_rule_taken_away_or_a_decision_missing_is_reported
FAILED tests/unit/test_gen_conformance.py::test_an_analysis_no_cell_shows_makes_what_it_reads_used
FAILED tests/unit/test_gen_conformance.py::test_the_columns_of_advs_that_kit_10_of_gen_2c_left_unused_are_named
FAILED tests/unit/test_gen_conformance.py::test_a_conformance_column_left_off_the_list_fails_and_a_decided_one_passes
FAILED tests/unit/test_gen_conformance.py::test_the_report_counts_both_rules
FAILED tests/unit/test_gen_conformance.py::test_p3_marks_the_layers_of_read_1e
FAILED tests/unit/test_gen_m1_defects.py::test_the_columns_of_rows_an_ae_summary_leaves_out_are_named
8 failed, 8 passed in 7.76s
```

(`plant_markall`: the layers P3 takes mark every column used.
`test_p3_marks_the_layers_of_read_1e` holds the call to read-1e's own
case of tests/unit/test_layers.py, and plants the working column and the
ARS file away inside it.)

## The findings of the first review (pass 1, on `b8fc151` to `4bf5ba5`)

docs/reports/gen-2c.review.md, pass 1: not signed; C1 and C2 block.

- C1, kit 10 not written, and then (in the final report) the check of
  kit 10 under `181d2a8`: both fixes and the writings above ("Kit 10: an
  output that reads only what the other value sets"); the paragraph on
  decision 3 of ADR-048's amendment "what stopped the m1 kits",
  rewritten after D2 of the second review, approved by base for the owner
  (2026-12-12).
- C2, the report not complete: filled in this report: the fourth, fifth
  and sixth writings and their compares, SME-120 with kit 10, the P4
  count by kit and the unclaimed pairs of SME-98's rows; after D3 of the
  second review, the robustness count and with it the count of each
  reason in standard/BACKLOG.yaml `pv.fisher-large-tables`. Still to
  come: the gates, on the merge of gen-3b.
- C3, a variant only the hand calculation refuses: the sentence of
  ADR-048 ("rule (2) handles it") was wrong for that case. It now says
  that rule (2) handles a value the engines refuse, and that a value only
  the hand calculation refuses is computed by the engines while P2 cannot
  check its grid, so the kit is not written (it fails closed). No code
  changed; whether such a value should rather count as not computed, or
  draw again, goes to base with the text. Recommended: keep it failing
  closed and record it in `pv.fisher-large-tables`, since the gate's kits
  are all written without meeting it (the fifth writing). Base, for the
  owner (2026-12-12): approved; the record names the case.
- C4, `fisher_variants` draws again where P4 would not need it: (a) the
  visible data is base's rule ("on the visible data or the twin"); (b)
  the claim without the gold build's reach makes it draw again more
  often, never less. Both go to base with the text; the robustness count
  shows the size (1 of 70 designs). Base, for the owner (2026-12-12):
  `fisher_variants` stays as written.
- C5, the claim filter without a plant:
  `test_a_decision_no_output_claims_is_no_reason_to_draw_again` (the
  commit after `181d2a8`):

```text
$ ruff check tests/unit/test_gen_fisher_redraw.py
All checks passed!
$ python -m pytest -q tests/unit/test_gen_fisher_redraw.py::test_a_decision_no_output_claims_is_no_reason_to_draw_again
1 passed in 11.21s
$ python -m pytest -q -p plant_noclaim tests/unit/test_gen_fisher_redraw.py::test_a_decision_no_output_claims_is_no_reason_to_draw_again
tests/unit/test_gen_fisher_redraw.py:168: AssertionError
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_decision_no_output_claims_is_no_reason_to_draw_again
1 failed in 5.28s
```

  (`plant_noclaim`: the filter dropped; line 168 is the assertion that
  the design is kept.)
- C6, the P2 half rule and a half the double holds exactly: the display
  methods are Python alone, and their vectors hold such halves: 0.125,
  0.5, 2.5 and negative halves under both rules, 6.25 and 18.75 under
  half_even too (tests/methods/display_round_half_even.json and
  display_round_half_away_from_zero.json; D5 of the second review). The other neighbour of such a
  half can come only from a display that fails its vectors first. A
  sentence of the P2 half rule in ADR-048 says so (proposed, for base).
- C7, `GENERATOR_M1` over later changes: the version names the bytes of
  what leaves the track. No m1 kit has left it (origin/main has no
  `GENERATOR_M1`), and the kits of earlier trees in /root/gen-rest are
  scratch kits, not kits of record. gen-2c.1 names the kits of the commit
  that merges.
- C8, the new SDTM shapes of the three parts and CORE: the gates gen-1b
  and gen-2c on the final commit run CORE on them (below).

## The merge of main 2327578 (gen-3b)

gen-3b of the session gen-docs landed on main as `2327578` (ADR-049),
with catalog-4b, exam-1, exam-2, read-1e and phmpt-1 merged before it.
Merged here as `3d59980`. Six conflicts:

- `gen/__init__.py`: main's `GENERATOR = "gen-1b.1"` (the one bump
  shared by gen-1b and gen-3b, made by the part that reached main first)
  with this track's `GENERATOR_M1 = "gen-2c.1"` and `version`;
- `gen/gold.py`: `compile_records` keeps the datasets of the view (m1)
  and takes catalog-4b's `allow_proposed=True` (the gold of a generated
  kit holds the provisional defaults, ADR-030 decision 1);
- CHANGELOG.md and standard/BACKLOG.yaml: both sides' lines;
- docs/lessons.md: main's 196 to 203 first, gen-2c's 196 and 197 now 204
  and 205;
- docs/state/gen.md: this track's section "Next", with gen-3b on main.

`gen/command.py` and `gen/kits.py` merged without a conflict.

### The m1 kits take the phrasing families (e3896bd)

As agreed with gen-docs, the second part to reach main writes the lines
of `kits._attempt_m1` and `_check_m1`:

- `_attempt_m1` hands the split to `documents.write`, as gen-3b's
  `_attempt` does: a kit of the scope m1 draws its natural form from the
  families of its split, a sealed kit from the held-out one alone.
- `kits.phrasing_problems`: gen-3b's three lines of the held-out
  phrasing family (none in an open kit, it alone in a sealed kit), now
  one function that `check` (slice) and `_check_m1` both call.

gen-3b's `documents.home_of` states the entries of mod-bds-visits in the
SAP section "Analysis visits and baseline values", which the stand-in of
the earlier writings (scratch `m1patch.py`) did by hand. The stand-in is
dropped. A unit test holds each line, and each fails first on a plant
(each plant edits a copy of the tree; tests/unit/test_gen_m1_phrasing.py):

```text
$ ruff check src/specfirst/gen/kits.py src/specfirst/gen/documents.py tests/unit/test_gen_m1_phrasing.py tests/unit/test_gen_summary_lines.py
All checks passed!
$ pytest -q tests/unit/test_gen_m1_phrasing.py tests/unit/test_gen_summary_lines.py
.......                                                                  [100%]
7 passed in 5.41s
$ plant: _check_m1 without the held-out check
FAILED tests/unit/test_gen_m1_phrasing.py::test_the_m1_check_holds_the_kit_to_the_held_out_family
1 failed, 3 passed in 0.80s
$ plant: _attempt_m1 without the split
FAILED tests/unit/test_gen_m1_phrasing.py::test_the_m1_attempt_hands_the_split_to_the_documents
1 failed, 3 passed in 0.57s
$ plant: a sealed kit may mix families
FAILED tests/unit/test_gen_m1_phrasing.py::test_a_sealed_kit_holds_the_held_out_family_alone
1 failed, 3 passed in 0.72s
$ pytest -q tests/unit/test_gen_kits.py -k held_out_phrasing
.                                                                        [100%]
1 passed, 11 deselected in 101.24s (0:01:41)
```

The last line is gen-3b's own test of the three lines on a slice kit,
which still passes through the shared function.

### The summary of a kit of several families: 100 lines (base's D1)

Base, for the owner (2026-12-12), D1 of the second review, option (a): a
summary page of a kit of several table families may hold 100 lines of
110 characters, a slice kit keeps 60 by 100. ADR-049's amendment of
decision 9 (the text base approved) is in `aa2e4e2`. The plant first
(R5): tests/unit/test_gen_summary_lines.py, run on a copy of the tree
with `documents.MAX_LINES_FAMILIES` at 80 (the value on main), 99, 101 and
100:

```text
$ (MAX_LINES_FAMILIES = 80) pytest tests/unit/test_gen_summary_lines.py
E       AssertionError: assert ['the summary...more than 80'] == []
FAILED tests/unit/test_gen_summary_lines.py::test_a_summary_of_several_families_holds_100_lines_and_not_101
1 failed, 2 passed in 0.21s
$ (MAX_LINES_FAMILIES = 99) pytest tests/unit/test_gen_summary_lines.py
E       AssertionError: assert ['the summary...more than 99'] == []
FAILED tests/unit/test_gen_summary_lines.py::test_a_summary_of_several_families_holds_100_lines_and_not_101
1 failed, 2 passed in 0.22s
$ (MAX_LINES_FAMILIES = 101) pytest tests/unit/test_gen_summary_lines.py
E       AssertionError: assert [] == ['the summary...ore than 100']
FAILED tests/unit/test_gen_summary_lines.py::test_a_summary_of_several_families_holds_100_lines_and_not_101
1 failed, 2 passed in 0.27s
$ (MAX_LINES_FAMILIES = 100) pytest tests/unit/test_gen_summary_lines.py
3 passed in 0.24s
```

and two plants on the slice side, each on a copy with the limit 100:

```text
$ plant: MAX_LINES 61
 1 file changed, 2 insertions(+), 2 deletions(-)
FAILED tests/unit/test_gen_summary_lines.py::test_a_slice_summary_keeps_60_lines
1 failed, 2 passed in 0.30s
$ plant: tfl.output.include counted as a family
 1 file changed, 2 insertions(+), 2 deletions(-)
FAILED tests/unit/test_gen_summary_lines.py::test_a_slice_summary_keeps_60_lines
1 failed, 2 passed in 0.33s
```

Then `MAX_LINES_FAMILIES = 100` in e3896bd. The probes line is not
wrapped at 110 (base: "Don't wrap the probes line at 110").

### The eighth writing, on `e3896bd` (2026-12-13)

In the same run (`k14/run.sh`, slot 3), the ten kits of the seed gen-2c
from the tree of `e3896bd`, with gen-3b's documents and no stand-in. All
ten are written; each draws the designs the seventh writing drew:

```text
$ python m1cmp.py   04:12:06
written /root/gen-rest/k14/kits failed []
written at 04:27:47
$ python facts.py kits
kit 1: written; study SFEF69JK; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 2: written; study SFHEBKKQ; generator gen-2c.1; designs_drawn_before 12; redrawn [{'design': 2, 'reason': 'fisher_walk'}, {'design': 3, 'reason': 'fisher_walk_variant'}, {'design': 4, 'reason': 'fisher_walk'}, {'design': 7, 'reason': 'fisher_walk'}, {'design': 10, 'reason': 'fisher_walk'}, {'design': 11, 'reason': 'fisher...
kit 3: written; study SFCE5TJ7; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 4: written; study SFMHUW6F; generator gen-2c.1; designs_drawn_before 2; redrawn []
kit 5: written; study SFQVKN6N; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 6: written; study SFSDBH3W; generator gen-2c.1; designs_drawn_before 1; redrawn []
kit 7: written; study SFTUQZ4N; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 8: written; study SFKGCYF5; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 9: written; study SFNY62S2; generator gen-2c.1; designs_drawn_before 0; redrawn []
kit 10: written; study SF4B2JJ2; generator gen-2c.1; designs_drawn_before 0; redrawn []
```

Against the seventh writing (`k13`), six files of each kit differ, the
same six in every kit: the documents (gold/docs/natural.json,
inputs/docs/protocol.md, inputs/docs/sap.md, gold/summary.md), the
decision records (their citations, which point into the documents) and
kit.yaml (the hashes of those files and the documents' counts). Every
other file keeps its bytes: the SDTM of both datasets, the ADaM, the
results, the grids and gold/identifiability.json, the matrix of P4. No
output of these kits is read only through a variant, so each keeps its
matrix, as base asked to see (2026-12-12).

```text
$ the files that differ from the seventh writing (k13), by kit:
kit-1: files 177 and 177; only in one 0; differ 6
  differ gold/decisions.jsonl
  differ gold/docs/natural.json
  differ gold/summary.md
  differ inputs/docs/protocol.md
  differ inputs/docs/sap.md
  differ kit.yaml
(kits 2 to 10: the same six files, 165 to 177 files each)
$ diff of kit 10 gold/decisions.jsonl (seventh, eighth): the fields that differ
63 63 records; fields that differ: {'citations': 28}
value, id, unit equal in every record: True
$ the phrasing families of each kit (gold/docs/natural.json)
kit-1 train {'m1': 34, 'm2': 29} test_only None
kit-2 train {'m1': 17, 'm2': 12} test_only None
kit-3 train {'m2': 35, 'm1': 27} test_only None
kit-4 train {'m2': 18, 'm1': 10} test_only None
kit-5 dev {'m2': 16, 'm1': 10} test_only None
kit-6 dev {'m2': 33, 'm1': 29} test_only None
kit-7 dev {'m2': 13, 'm1': 9} test_only None
kit-8 test {'m2': 10, 'm1': 15} test_only None
kit-9 test {'m2': 37, 'm1': 26} test_only None
kit-10 test {'m1': 19, 'm2': 9} test_only None
$ diff k13 k14 kit-10/kit.yaml, the lines
      1 <     missing: 22
      1 <     model: 6
      1 <   gold/decisions.jsonl: <sha256>
      1 <   gold/docs/natural.json: <sha256>
      1 <   gold/summary.md: <sha256>
      1 <   inputs/docs/protocol.md: <sha256>
      1 <   inputs/docs/sap.md: <sha256>
      1 >     h0-test: 0
      1 >     m1: 19
      1 >     m2: 9
      1 >     missing: 0
      1 >     model: 28
      1 >   families:
      1 >   gold/decisions.jsonl: <sha256>
      1 >   gold/docs/natural.json: <sha256>
      1 >   gold/summary.md: <sha256>
      1 >   inputs/docs/protocol.md: <sha256>
      1 >   inputs/docs/sap.md: <sha256>
```

Each open kit draws its paragraphs from m1 and m2 alone, none from the
held-out stand-in. The summary pages, under the limit of 100 by 110:

```text
$ wc -l kit-*/summary (the summary pages) and the widest line
kit 1: 87 lines, widest 108
kit 2: 91 lines, widest 99
kit 3: 90 lines, widest 108
kit 4: 89 lines, widest 101
kit 5: 89 lines, widest 99
kit 6: 86 lines, widest 108
kit 7: 87 lines, widest 97
kit 8: 88 lines, widest 99
kit 9: 89 lines, widest 105
kit 10: 89 lines, widest 99
```

`kits.check` of all ten (the check "kits" of the gate gen-2c; P1 aside,
P2 to P4 decided again, the documents, the held-out family, the person
inputs):

```text
$ python check.py kits 1 to 10   04:27:50
  twin: P4 155 builds of 63 decisions (of the kit's 63 with a value; 60 read by an output) over 4 outputs: 58 separated (0 only by a refusal), 58 applicable, 0 applicable and unseparated, 0 pairs refused, 2 pairs not computed
/root/gen-rest/k14/kits/kit-1: 0 problems
  twin: P4 154 builds of 63 decisions (of the kit's 63 with a value; 61 read by an output) over 4 outputs: 59 separated (0 only by a refusal), 59 applicable, 0 applicable and unseparated, 0 pairs refused, 0 pairs not computed
/root/gen-rest/k14/kits/kit-2: 0 problems
  twin: P4 148 builds of 62 decisions (of the kit's 62 with a value; 59 read by an output) over 4 outputs: 56 separated (1 only by a refusal), 56 applicable, 0 applicable and unseparated, 1 pairs refused, 2 pairs not computed
/root/gen-rest/k14/kits/kit-3: 0 problems
  twin: P4 152 builds of 63 decisions (of the kit's 63 with a value; 59 read by an output) over 4 outputs: 56 separated (0 only by a refusal), 56 applicable, 0 applicable and unseparated, 0 pairs refused, 2 pairs not computed
/root/gen-rest/k14/kits/kit-4: 0 problems
  twin: P4 152 builds of 63 decisions (of the kit's 63 with a value; 58 read by an output) over 4 outputs: 53 separated (1 only by a refusal), 53 applicable, 0 applicable and unseparated, 1 pairs refused, 0 pairs not computed
/root/gen-rest/k14/kits/kit-5: 0 problems
  twin: P4 149 builds of 62 decisions (of the kit's 62 with a value; 58 read by an output) over 4 outputs: 56 separated (1 only by a refusal), 56 applicable, 0 applicable and unseparated, 1 pairs refused, 2 pairs not computed
/root/gen-rest/k14/kits/kit-6: 0 problems
  twin: P4 149 builds of 62 decisions (of the kit's 62 with a value; 43 read by an output) over 3 outputs: 43 separated (1 only by a refusal), 42 applicable, 0 applicable and unseparated, 1 pairs refused, 2 pairs not computed
/root/gen-rest/k14/kits/kit-7: 0 problems
  twin: P4 155 builds of 63 decisions (of the kit's 63 with a value; 62 read by an output) over 4 outputs: 62 separated (0 only by a refusal), 62 applicable, 0 applicable and unseparated, 0 pairs refused, 2 pairs not computed
/root/gen-rest/k14/kits/kit-8: 0 problems
  twin: P4 154 builds of 63 decisions (of the kit's 63 with a value; 59 read by an output) over 4 outputs: 58 separated (0 only by a refusal), 58 applicable, 0 applicable and unseparated, 0 pairs refused, 0 pairs not computed
/root/gen-rest/k14/kits/kit-9: 0 problems
  twin: P4 154 builds of 63 decisions (of the kit's 63 with a value; 61 read by an output) over 4 outputs: 61 separated (0 only by a refusal), 61 applicable, 0 applicable and unseparated, 0 pairs refused, 0 pairs not computed
/root/gen-rest/k14/kits/kit-10: 0 problems
k14 done 04:59:33
```

0 problems in each kit. The 45 problems of the documents in the checks of
the sixth and seventh writings are gone: the read-back and slot texts
come from gen-3b's store, and the pages fit the limit of the amendment.
The writing took 15 min 41 s, the ten checks 31 min 43 s.

### SME-120 and the comment of GENERATOR_M1 (aa2e4e2)

- docs/state/sme-review.md: SME-120 (A, pending SME review, as base
  approved), the count of points 92 to 93, and the block SME-120 to
  SME-129 of gen-rest (SME-121 to SME-129 not used).
- `GENERATOR_M1` stays `gen-2c.1`. Its comment now says it takes in
  gen-3b's documents: no kit of the scope m1 has left the track, so no
  bump (the same reason as for the fixes of the third writing).

### Review pass 3 (on `0715a89`): D6 and D7

Pass 3 settles D1 to D5 and the merge, and agrees that gen-3b's document
changes ride on `GENERATOR_M1` `gen-2c.1`. It is not signed while the
gates run. Two findings block:

- D6: the read-2a bullet of "What the change reaches" showed the output
  of 59 commits and the kept run R-task-65d0aae26078. Rewritten for
  `0715a89` (89 commits; the kept run R-task-6cf99148646a), with fresh
  output.
- D7: gen-1a, std-2c1 and read-3a reach the change by the list's own
  rule and were left out with no reason. They run in a third chain on
  clean clones of `0715a89`; read-1d's checks are all read-1e's (in the
  list).

## The gates on `0715a89`: two failures, two fixes, and the merge of main `65f7022`

The 21 gates of the list below ran on clean clones of `0715a89` in three
chains (scratch `g3/chain.sh`), from 05:04 to 20:25 UTC on 2026-12-13.
Every one failed. The gen-2c log is docs/reports/gen-2c.0715a89.gate.log.

```text
GATE gen-2c: FAIL      (unit tests, kits)
GATE gen-1b: FAIL      (unit tests)
... and the 19 others: FAIL (unit tests)
```

Each gate's unit tests failed in the same test, and nothing else:

```text
FAILED tests/unit/test_gen_scopes.py::test_a_slice_study_keeps_its_sdtm_design_and_truth
1 failed, 3662 passed, 106 deselected in 3302.31s (0:55:02)
```

gen-2c failed its check "kits" too; its checks separation, engines and
splits passed:

```text
planted defect: a decision without a node: 2 problems, for example edge decides decision:ae.related.values -> adam:ADAE.RELGR1: decision:ae.related.values is not a node
RunnerError: the project file gold/spec/adam/project.yaml is not in the kit
-- FAIL kits (1758.1 s)
```

### The study of a slice kit names the generator (9b591f8)

The test pins the sha256 of the study of kit 4 of the seed gen-2a. Every
file of a study names `version(design)`, Parquet's metadata included.
gen-3b's bump of `GENERATOR` (read-2b.1 to gen-1b.1, main `2327578`)
came in with the merge `3d59980`, and after it only the new tests ran.
The study as `0715a89` writes it, hashed as the test does, and again with
the stamp read back as read-2b.1 (scratch `g4/stamp.py`):

```text
as written 27 3adb5b91145344ffa92fb7488139a770493c2bf488d93830d5cee0ea2d287041
   study.json f2f290ecb52d5787a09e2487b78ebf5bede3686c2843d2f6e9deac63b52c8add
   gold/probes.jsonl 8f6cff84343d47f5f30167c21394c0bfdcb8b92d4a63852ba1996d394fbb0730
gen-1b.1 -> read-2b.1 27 40c956dc7fe92760933167b640f362c99e93532680915b08e71d546a36379431
   study.json 838d761f4f20e47001b89450d070f9000e238508a490871c7fda73dc44cb13b7
   gold/probes.jsonl 5cb4d8648644452d27db01ef364d0c1fe967fa2e75569229494642786b816804
```

The 27 files and the log of probes are the pinned values. study.json
holds the hashes of the Parquet files, whose stamp a replacement of bytes
cannot undo (22 of them hold it). So the test now writes the study with
`GENERATOR` patched to read-2b.1 (`SLICE_STUDY_GENERATOR`, in
`specfirst.gen`, `study` and `pgfix`) and keeps its three pinned hashes:
all three hold, so the bump changed the stamp and nothing else of a slice
study. Plants (scratch `g4/scopes.sh`):

```text
== checkout: the whole file
11 passed in 14.47s
== plant nopatch
E       AssertionError: assert '3adb5b911453...ee0ea2d287041' == '40c956dc7fe9...d546a36379431'
1 failed, 10 deselected in 2.14s
== plant text
E       AssertionError: assert '369d274a336b...4305e098db996' == '40c956dc7fe9...d546a36379431'
1 failed, 10 deselected in 1.95s
```

(`nopatch`: the test without the patch; `text`: "Generated by specfirst"
written as "Generated by SpecFirst" in study.py.)

### The plant of an unused ADaM column copies the specs (6dba8fd)

P3 of a whole kit resolves the kit's project to find what each rule
passes through (`conformance.through_of`). `gate2c.planted_p3` copied
only the twin's build and SDTM, so the plant stopped before P3 could see
it. The copy now holds gold/spec too. The new unit test passes, and fails
with the old copy (scratch `g4/p3plant.sh`):

```text
== checkout
6 passed in 6.84s
== plant: the copy without the specs
tests/unit/test_gen_gate2c.py:117: RunnerError
FAILED tests/unit/test_gen_gate2c.py::test_the_plant_of_an_unused_adam_column_copies_what_p3_of_a_whole_kit_opens
```

The real plant on kit 1 of the eighth writing (scratch `g4/realp3.py`):

```text
planted defect: a decision without a node: 2 problems, for example edge decides decision:ae.related.values -> adam:ADAE.RELGR1: decision:ae.related.values is not a node
planted defect: an ADaM column that nothing uses: adam:ADSL.XORPHAN: an output column with no node or no coverage entry
planted_p3: True
```

### The merge of main `65f7022` (9c34807)

Main had moved by the merges of track/refcheck (issues #43 and #39,
ADR-032) and track/exam (the seen of a round line). They touch no file
of src/specfirst/gen, no gen test and nothing of standard/methods, so no
kit changes. One conflict, docs/lessons.md: main's rows run to 220, so
track/gen's 204 and 205 are now 221 and 222, and the lessons of the two
failures are 223 and 224 (224 to 227 after the merge of main
`27580f6`, below). The checks before the push:

```text
lessons: 224 rows, numbered 1 to 224, and none of the new ones is on origin/main
ASCII check: 2020 files checked, 0 with non-ASCII bytes
All checks passed!
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
49 passed in 12.59s        (test_gates.py, test_gen_gate2c.py, test_gen_scopes.py)
pushcheck: origin/track/gen..HEAD: 58 commits, 331 files, 21099 lines scanned; 0 findings
```

The 21 gates run again on clean clones of `9c34807` (scratch
`g5/chain.sh`, the same three chains).

### The merge of main `27580f6` (read-3a, dc43a5d)

Main moved again while the gates of `9c34807` ran: read-3a's canary scan
(ADR-038). It changes the harness (adapter, api, binding, canary,
command, gate, gate3a, outputs, record, runs), the description of one
check of read-3a in gates.py, four test files, docs/lessons.md,
CHANGELOG.md, ADR-038 and standard/BACKLOG.yaml, and no file of
src/specfirst/gen. Base (2026-12-13): the 21 gates on `9c34807` run to
their end; then by the queue rule only the gates that read a file
read-3a changed, or where the merge conflicts in src/ or tests/, run
again on a clean clone of the merge. The merge conflicts in
docs/lessons.md alone (main's rows to 223; track/gen's now 224 to 227):

```text
lessons: 227 rows, numbered 1 to 227, and none of the new ones is on origin/main
ASCII check: 2038 files checked, 0 with non-ASCII bytes
All checks passed!
32 passed in 6.22s        (test_gates.py)
```

Run again on `dc43a5d`, each for a file read-3a changed:

- gen-3b: `gate3b` scans the store with `canary.build` and
  `runs.store_prose`, both changed.
- read-2a: `harness/gate.py` (`canary_check`), binding.py, runs.py; its
  kept dry run's canary scan.
- read-2b: `harness/gate2b.py` reads adapter, binding, record and runs.
- read-2c: `harness/apigate.py` reads api, adapter and runs.
- read-3a: `harness/gate3a.py` itself.
- read-1e: its round record runs the stub reader on five kits; score's
  rounds.py, roundcheck.py and roundgate.py read record, runs, outputs
  and canary (read-3a ran read-1d again for the same reason).
- exam-2: `exam/job.py` runs planted rounds through api and the canary
  scan of `roundcheck`.
- repo-1: its checks "lessons" (docs/lessons.md) and "release"
  (CHANGELOG.md, docs/decisions/ADR-038.md).
- issue-32: its check "lessons" (docs/lessons.md).
- std-2c1: its check "backlog" (standard/BACKLOG.yaml).

Not run again; each reads no file read-3a changed (its unit tests aside,
which every gate above runs on the merge):

- gen-2c: gen/gate2c.py, gate2.py, kits and the engines; no harness.
- gen-1b: gen/gate.py, the m1 studies, CDISC CORE; no harness.
- gen-2a: gen/gate2.py and the slice kits; no harness.
- gen-2b: gen/separate.py; its one score call, `score.pilot.features`,
  reads kit.yaml of the pilot only.
- gen-3a: gen/gate3.py and `score.gate.write_kits`; no harness module
  read-3a changed.
- issue-29: the recomputation scripts (specfirst.recompute); no harness.
- exam-1: `harness.provenance` and the seen list, unchanged; its kit is
  scored by score.kit, which reads no harness module.
- read-1a: score's hand, pilot report and kits checks; no harness run.
- std-2b: `specfirst.edit.rebuild`; no harness.
- std-3: `specfirst.edit.loop`; no harness.
- gen-1a: gen/gate.py, the slice studies, CDISC CORE; no harness.

## The gates on `9c34807`: the plant of a twin without a family's probes, and the merge of main `730c041`

gen-2c failed again on `9c34807` (21:31 to 23:23 UTC, 2026-12-13), in
its check "kits" alone; every other check passed, the unit suite too
(4018 passed). The plant of P3 now passes; the next plant failed:

```text
planted defect: an ADaM column that nothing uses: adam:ADSL.XORPHAN: an output column with no node or no coverage entry
the build without the probes of tfl-demographics failed for another reason: a build in a process of its own failed: ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/tmp/specfirst-clean-JH1yod/specfirst/src/specfirst/gen/study.py", line 222, in generate
    people, planted = simulate(design, catalog, seed, which, visible_share, values, vector)
-- FAIL kits (2049.7 s)
```

The log is docs/reports/gen-2c.9c34807.gate.log.

### The plant of a twin without a family's probes

`gate2c.planted_without` builds kit 1 of the gate seed once per table
family beyond the slice, in a process of its own whose twin lacks that
family's probes; the generator must refuse to write the kit, naming a
decision of the family (ADR-048 decision 9). The gate keeps 400
characters of the error; the same build in this process (scratch
`g7/without.py`, all three families) gives the whole of it:

```text
  File "/mnt/d/trial_work/specfirst-gen/src/specfirst/gen/probes.py", line 1241, in chosen
    raise KeyError(f"no recipe for the probe '{probe}'")
KeyError: "no recipe for the probe 'age_at_cut_points'"
CRASH tfl-demographics
KeyError: "no recipe for the probe 'term_frequency_order_not_alphabetical'"
CRASH tfl-ae-soc-pt
KeyError: "no recipe for the probe 'last_visit_after_treatment_end'"
CRASH tfl-vitals-by-visit
```

The plant emptied the family's table of recipes (`module.RECIPES = {}`
in `kits.main`), and `probes.chosen` raises KeyError for a probe a
decision lists that has no recipe. That guard is older than the plant,
so the plant never worked; it had never run, since on `0715a89` the
check stopped at the plant before it, and no unit test ran it (lesson
229). The plant is now `kits.plant_without`: every recipe of the
family's module, its late parts (`LATE`) too, keeps its name and plants
nothing. The probes stay chosen and none of them is in the twin.

The new unit test passes, and fails on the old plant and on a plant that
keeps the late parts (scratch `g7/plant.sh`):

```text
== checkout
7 passed in 17.59s
planted empty
== plant empty
E             Left contains 12 more items, first extra item: 'age_at_cut_points'
1 failed, 6 deselected in 1.25s
planted nolate
== plant nolate
E             Left contains one more item: 'statistic_at_rounding_half@tfl-demographics'
1 failed, 6 deselected in 1.33s
```

The change reaches only that plant: `without:` is passed by
`gate2c.planted_without` alone, and no other build enters the branch of
`kits.main` (no kit's bytes change; GENERATOR and GENERATOR_M1 stay):

```text
$ grep -rn 'without:' src/specfirst --include=*.py
src/specfirst/gen/gate2c.py:184:                                planted=f"without:{family}", hash_seed="3", scope=scopes.M1)
src/specfirst/gen/kits.py:1170:    """A recipe that plants nothing (the planted build `without:<family>`)."""
src/specfirst/gen/kits.py:1206:    elif str(job.get("planted")).startswith("without:"):
src/specfirst/machine/grid.py:833:            if without:
```

### The organ class and term table without its probes

With the plant fixed, the generator still wrote one of the three kits.
P4 refused the twins without the probes of the demographics and of the
vital signs (each names a decision of the family it lacks), but kit 1
without the probes of the organ class and term table was written
(scratch `g7/realwo.py`: `gate2c.planted_without` on this checkout,
under `python -m specfirst.resources hold`):

```text
planted defect: kit 1 without the probes of tfl-demographics: not written: ...ves that an output reads and that no other decision makes equal: tfl.denominator@tfl-demographics: analysis_set_per_column and subjects_with_data can differ in tfl-demographics under these decisions; the two builds on the twin give the same outputs there (decisions: tfl.denominator@tfl-demographics)
the generator wrote kit 1 without the probes of tfl-ae-soc-pt
planted_without: False
```

The written kit carries no probe of that family: its probes.jsonl names
only probes of the slice whose lines mention the family. Its matrix of
P4 separates every decision of the table all the same (scratch
`g7/lookwo.py`, one line per decision, pairs cut):

```text
tfl.output.include True separated [('included', 'not_included', True, [...])]
tfl.population True separated [('safety', 'randomized', True, ...), ('safety', 'efficacy', True, ...), ('randomized', 'efficacy', True, ...)]
tfl.columns.arms True separated [('protocol_order', 'ascending_dose_placebo_first', True, [...])]
tfl.columns.total True separated [('none', 'all_arms', True, ...), ('none', 'active_arms', True, ...), ('all_arms', 'active_arms', True, ...)]
tfl.percent.format True separated [('one_decimal_always', 'one_decimal_zero_blank', True, [...])]
tfl.rounding.rule True separated [('half_away_from_zero', 'half_even', True, [...])]
tfl.ae.socpt.sort True separated [('alphabetical', 'descending_frequency_total', True, ...), ...]
tfl.ae.socpt.threshold True separated [('min_percent_any_arm', 'none', True, [...])]
tfl.ae.socpt.counts True separated [('subjects', 'subjects_and_events', True, [...])]
```

The adverse events the twin draws for every subject, and the probes of
the other tables, tell every pair of the table apart on this kit, so a
refusal by P4 alone cannot make the plan's plant hold ("a kit whose twin
lacks a probe of each new family is not written", ADR-048 decision 9).
The writer of an m1 kit now also holds the twin to the probe check of
gen-1b (`present.coverage` over every M1 unit, as `gen check` and the
gate gen-1b run it): after P4, `kits.twin_coverage` lists the probes the
applicable decisions name that the twin does not carry, and the pairs no
probe of the log separates, with the decisions they concern (D8,
below); any problem refuses the kit and names them. P4 still refuses the
other two plants first.

The new unit test builds the twin of kit 1 in memory: the honest twin
passes the check, and the twin of each family's plant fails it and is
named (scratch `g8/ut.sh`, on `9fe8a60`):

```text
All checks passed!
........                                                                 [100%]
8 passed in 21.28s
```

The ten kits of the gate seed, as the check "kits" wrote them on this
checkout (scratch `g7/kc2.py`, below), pass the probe check, so the
refusal changes no kit of the gate (scratch `g8/wo3.py`):

```text
kit 1 (kit-001): 0 problems, families []: []
kit 2 (kit-002): 0 problems, families []: []
kit 3 (kit-003): 0 problems, families []: []
kit 4 (kit-004): 0 problems, families []: []
kit 5 (kit-005): 0 problems, families []: []
kit 6 (kit-006): 0 problems, families []: []
kit 7 (kit-007): 0 problems, families []: []
kit 8 (kit-008): 0 problems, families []: []
kit 9 (kit-009): 0 problems, families []: []
kit 10 (kit-010): 0 problems, families []: []
```

and the plant now holds for the three families:

```text
planted defect: kit 1 without the probes of tfl-demographics: not written: ...ves that an output reads and that no other decision makes equal: tfl.denominator@tfl-demographics: analysis_set_per_column and subjects_with_data can differ in tfl-demographics under these decisions; the two builds on the twin give the same outputs there (decisions: tfl.denominator@tfl-demographics)
planted defect: kit 1 without the probes of tfl-ae-soc-pt: not written: ...c_frequency_order_not_alphabetical: the twin does not carry it; probe terms_with_equal_frequency: the twin does not carry it; probe term_at_display_threshold: the twin does not carry it; tfl.percent.format (tfl-ae-soc-pt): no probe in the twin separates one_decimal_zero_blank from one_decimal_always
planted defect: kit 1 without the probes of tfl-vitals-by-visit: not written: ...se decisions; the two builds on the twin give the same outputs there (decisions: bds.baseline.rule@mod-bds-visits, bds.timepoint.handling@mod-bds-visits, bds.unscheduled.use@mod-bds-visits, bds.window.tiebreak@mod-bds-visits, date.studyday.origin@mod-treatment, tfl.rounding.rule@tfl-vitals-by-visit)
planted_without: True
```

The rest of the check "kits", which no gate had reached since the plant
of P3 (scratch `g7/kc2.py`: `gate2c.kits_check` on this checkout, its
plant of a family's probes tried on the vital signs alone and not
stopping it), passes on the ten kits:

```text
planted defect: kit 1 without the probes of tfl-vitals-by-visit: not written: ...se decisions; the two builds on the twin give the same outputs there (decisions: bds.baseline.rule@mod-bds-visits, bds.timepoint.handling@mod-bds-visits, bds.unscheduled.use@mod-bds-visits, bds.window.tiebreak@mod-bds-visits, date.studyday.origin@mod-treatment, tfl.rounding.rule@tfl-vitals-by-visit)
planted defect: a matrix of P4 no decision: checked no decision; the kit has 63 with a value, 60 of them read by an output
planted defect: a matrix of P4 without trt.planned.source@mod-treatment: checked 62 of the kit's 63 decisions with a value; not checked: trt.planned.source@mod-treatment; checked 59 of the 60 decisions an output reads as read; not: trt.planned.source@mod-treatment
kit 1: study SFEF69JK, 3 arms, split train, scenario 1, outputs Out_DM, Out_AESUM, Out_AESOCPT, Out_VS
  P1: 177 files of two builds by two processes, the manifest included: 0 differ
  twin: P4 155 builds of 63 decisions (of the kit's 63 with a value; 60 read by an output) over 4 outputs: 58 separated (0 only by a refusal), 58 applicable, 0 applicable and unseparated, 0 pairs refused, 2 pairs not computed
...
kit 7: study SFTUQZ4N, 4 arms, split dev, scenario 7, outputs Out_DM, Out_AESUM, Out_AESOCPT
  twin: P4 149 builds of 62 decisions (of the kit's 62 with a value; 43 read by an output) over 3 outputs: 43 separated (1 only by a refusal), 42 applicable, 0 applicable and unseparated, 1 pairs refused, 2 pairs not computed
...
10 kits of the set 'gen-2c', scope m1: P1 to P4 hold for every kit
kits_check: True
```

The refusal reaches only m1 kits, and only the gate gen-2c writes them
(`gen kit` and every other gate write slice kits; no unit test writes a
whole m1 kit): no kit's bytes change, and GENERATOR and GENERATOR_M1
stay:

```text
$ grep -rn "twin_coverage\|scope=scopes.M1\|_generate_m1" src/specfirst --include=*.py
src/specfirst/gen/gate2c.py:184:                                planted=f"without:{family}", hash_seed="3", scope=scopes.M1)
src/specfirst/gen/gate2c.py:286:    failed = gate2.write_all(root, folder, numbers, seed, scope=scopes.M1)
src/specfirst/gen/gate2c.py:292:    if not (gate2.planted_p1(root, out, folder, seed, scope=scopes.M1)
src/specfirst/gen/kits.py:296:    make = _generate_m1 if scope == scopes.M1 else _generate
src/specfirst/gen/kits.py:696:def twin_coverage(catalog: catalogs.Catalog, design: dict, log: list[dict], tables: dict,
src/specfirst/gen/kits.py:721:def _generate_m1(root: Path, seed: str, out: Path, split: str, with_r: bool, say: Out,
src/specfirst/gen/kits.py:752:    missing, families = twin_coverage(catalog, design, log, study.read_tables(out, "twin"),
```

### Review pass 4: the decisions a refusal names (D8)

The reviewer's pass 4 (docs/reports/gen-2c.review.md) found that the
refusal of `9fe8a60` named the wrong tables: a line of a pair of an
entry that several tables read names one family, `tfl.rounding.rule
(tfl-ae-soc-pt)`, and `kits.twin_coverage` took every family of the
entry, so each of the three plants named all four tables, the slice's
adverse event summary too; the unit test only asked for the family in
the list. `kits.twin_coverage` now returns the decisions, `<entry>@<unit>`
as P4's refusal names them: a pair names its decision and the family its
line names; a probe the twin lacks names the decisions that list it (the
family of a part only) when no pair already names one of them. The
refusal ends with them, `(decisions: ...)`. The unit test holds each
plant to its own family and the modules: the tables of the decisions it
names are exactly the family's. It passes, and fails on the fault of
`9fe8a60` (`all`: a pair of a shared entry names every unit of the
entry) and on a probe that names every decision listing it although a
pair names one (`probe`; scratch `g8/plant8.sh`, the assertions cut):

```text
All checks passed!
ruff-ok
== checkout
8 passed in 21.22s
planted all
== plant all
E           AssertionError: ('tfl-demographics', ['probe age_at_cut_points: the twin does not carry it', 'probe race_value_the_map_regroups: the t...mo.race.pooling@mod-demographics', 'tfl.decimals.rule@tfl-demographics', 'tfl.decimals.rule
E             Extra items in the left set:
planted probe
== plant probe
E           AssertionError: ('tfl-vitals-by-visit', ['probe last_visit_after_treatment_end: the twin does not carry it', 'probe last_visit_early: ...', 'bds.unscheduled.use@mod-bds-visits', 'bds.window.table@mod-bds-visits', 'bds.window.tie
E             Extra items in the left set:
== done
```

The change is in the text of a refusal and in the test; it reaches what
`9fe8a60` reached (m1 kits, which only the gate gen-2c writes).

### The merge of main `730c041` (exam-testonly, 00d7809)

Main moved by the merge of track/gen3's exam-testonly (ADR-041, the
amendment of 2026-12-13): src/specfirst/exam/job.py, sealgate.py and
workflow.py with their tests, docs/lessons.md, CHANGELOG.md, ADR-041 and
standard/BACKLOG.yaml; no file of src/specfirst/gen. One conflict,
docs/lessons.md: main's rows run to 224, so track/gen's 224 to 227 are
now 225 to 228 (lesson 229 is the plant above):

```text
lessons: 228 rows, numbered 1 to 228, and none of the new ones is on origin/main
ASCII check: 2041 files checked, 0 with non-ASCII bytes
```

It adds no gate to the reruns of read-3a's merge: the gates that read a
file it changed are exam-2 (`exam/sealgate.py` and the job it runs),
repo-1 (CHANGELOG.md, docs/lessons.md, ADR-041), issue-32
(docs/lessons.md) and std-2c1 (standard/BACKLOG.yaml), all four already
on that list; exam-1 imports none of the three exam modules
(`exam/gate1.py`: versions, gen, harness.provenance, score).

### The ADR (06f7cdb) and the merge of main `57442fe` (catalog-4c)

Base approved the amendment of ADR-048 for D9 on 2026-12-14, for the
owner, with four edits; it is `06f7cdb`, docs only. Main then moved to
`57442fe`, the merge of track/catalog4 (catalog-4c, ADR-030): the stated
design of a kit (`specfirst.kitdesign`, the record `design` of
kits/cdiscpilot01/kit.yaml), the scoring of asks (`score.reading`,
`score.report`), population flags by meaning (the text of a reading task,
`harness.task`), the pilot's arms from its stated design
(`gen.separate`, `edit.rebuild`), its gate in `gates.py`, PLAN.md
sections 8 and 9.1, standard/BACKLOG.yaml. One conflict,
docs/lessons.md: main's row 225 comes first, so gen-2c's 225 to 229 are
now 226 to 230. On the merge (lessons, ASCII, ruff, and the unit test
files of gen-2c, the scopes, catalog-4c's kit design and the gates):

```text
lessons: 230 rows, numbered 1 to 230, and none of the new ones is on origin/main
ASCII check: 2058 files checked, 0 with non-ASCII bytes
All checks passed!
95 passed in 28.02s
```

By the queue rule a gate runs again when it reads a file the merge
changed. The import closure of each gate that was to keep its result on
`9c34807`, on a tree of `57442fe` (the reviewer's script of pass 4,
`closure.py`, module-level imports; then where a function imports one of
them, cut):

```text
gen-1a: 31 modules; changed among them: []
gen-1b: 31 modules; changed among them: []
gen-2a: 55 modules; changed among them: ['specfirst.kit', 'specfirst.kitdesign']
gen-2b: 55 modules; changed among them: ['specfirst.kit', 'specfirst.kitdesign']
gen-3a: 56 modules; changed among them: ['specfirst.kit', 'specfirst.kitdesign']
issue-29: 44 modules; changed among them: ['specfirst.kit', 'specfirst.kitdesign']
exam-1: 59 modules; changed among them: ['specfirst.kit', 'specfirst.kitdesign']
read-1a: 72 modules; changed among them: ['specfirst.kit', 'specfirst.kitdesign', 'specfirst.score.reading', 'specfirst.score.report']
std-2b: 44 modules; changed among them: ['specfirst.edit.rebuild', 'specfirst.kit', 'specfirst.kitdesign']
std-3: 46 modules; changed among them: ['specfirst.edit.rebuild', 'specfirst.kit', 'specfirst.kitdesign']
gen-2a: function-level imports of changed modules: ['specfirst.gen.documents.problems -> specfirst.score.reading', 'specfirst.kitdesign.run -> specfirst.kit']
issue-29: function-level imports of changed modules: ['specfirst.kitdesign.run -> specfirst.kit', 'specfirst.machine.build.kit_cells -> specfirst.edit.rebuild', 'specfirst.machine.build.review_stamp -> specfirst.edit.rebuild']
exam-1: function-level imports of changed modules: ['specfirst.exam.gate1.seen_column -> specfirst.score.report', 'specfirst.gen.documents.problems -> specfirst.score.reading', 'specfirst.kitdesign.run -> specfirst.kit']
```

`specfirst.kit` is imported at module level by `machine.build` and
`machine.graph`, so every gate that builds a kit loads it; the changes
that act are where a check calls them: the reading task's text in the
read and exam gates, `score.reading` in the documents check of a kit
(gen-2a, gen-2b, gen-3a, gen-2c, exam-1), the pilot's arms in std-2b,
std-3, read-1a and issue-29. gen-1a and gen-1b reach none of the eight
modules: they keep their result on `9c34807`.

### What runs on the final commit

Nineteen gates run on clean clones of the final commit (`8d21650`; gen-2a
and gen-2b on `ce837e9`, section "gen-2a on `8d21650`"): the eleven of
before (gen-2c, gen-3b, read-2a, read-2b, read-2c, read-3a, read-1e,
exam-2, repo-1, issue-32, std-2c1) and the eight the merge of `57442fe`
adds (gen-2a, gen-2b, gen-3a, issue-29, exam-1, read-1a, std-2b, std-3).
gen-1a and gen-1b keep their result on `9c34807`: neither reads a file
main `27580f6`, `730c041` or `57442fe` changed, and the probe check of
the writer runs only on m1 kits, which neither writes.

Nor do they reach the code `9fe8a60` and `80ca5e9` changed after
`9c34807` (base's condition): the only src file the two commits change
is src/specfirst/gen/kits.py, in the import of `present`, the new
`twin_coverage` before `_generate_m1`, its call in `_generate_m1`, the
new `_plants_nothing` and `plant_without`, and their branch of `main`,
and the gate of gen-1a and gen-1b (src/specfirst/gen/gate.py) calls two
other functions of kits.py, which neither commit changes:

```text
$ git diff -U0 9c34807 8d21650 -- src/specfirst/gen/kits.py | grep '^@@'
@@ -88,0 +89 @@ from specfirst.gen import (
@@ -694,0 +696,33 @@ def kept_reach(kept: dict, outputs: dict[str, str], records: list[dict],
@@ -722,0 +757,8 @@ def _generate_m1(root: Path, seed: str, out: Path, split: str, with_r: bool, say
@@ -727 +768,0 @@ def _generate_m1(root: Path, seed: str, out: Path, split: str, with_r: bool, say
@@ -1168,0 +1210,21 @@ def _planted_clock(people: list) -> str:
@@ -1188,6 +1250 @@ def main() -> int:
$ grep -n "kits\.[a-z_]*(" src/specfirst/gen/gate.py
123:    return kits.sample_design(seed, label, "train", scenario, scopes.M1)[0]
136:    return {"vector": kits.draw_vector(catalog, house, design, seed, "train",
```

(The diff between `9c34807` and `8d21650` also holds catalog-4c's
change of src/specfirst/gen/separate.py, which the closure above shows
neither gate reaches.)

`kitdesign.parse` runs where `specfirst.kit` loads a kit.yaml of real
data with a record `design` (`kit.py`, the loader's check of the
record), as base asked to check. No generated kit carries one: the
manifests `kits._generate` (slice) and `kits._generate_m1` write have no
key `design`, and the m1 kits of the check "kits" on this branch have
none either (kits 1 and 4 of both builds: 21 keys, `design` not among
them). The slice and m1 kits keep their bytes, and their checks do not
reach the new record.

The light set of the merge is above (lessons, ASCII, ruff, unit tests);
`make lint` and `make test` run on each clean clone as the gates' checks
"lint" and "unit tests".

The runs these reruns supersede were stopped on 2026-12-14 at 07:36 UTC
with base's yes: chains A and B on `9c34807` (gen-3a and issue-32 in
their unit tests, then issue-29, exam-1 and exam-2, and repo-1, std-2b
and std-3), chain D on `80ca5e9` (gen-2c in its unit tests), the two
chains that waited on `80ca5e9`, and the two log copiers. Each was this
checkout's own (its command, its folder, its parent checked); none held
the CORE lock, and none was past its last check. After the stop
`specfirst doctor` showed slots 0 to 2 free (slot 3 another checkout's)
and no clone left. The 19 gates on `8d21650` started at 07:37 UTC in
three chains, each gate in a slot of its own.

### gen-2a on `8d21650`: A5 and main's except clause (ce837e9)

gen-2a failed on its clean clone of `8d21650` in the check "pilot tests";
the other twelve passed (environment, pins, lint, registry, unit tests,
method vectors, kits, separation, engines, splits, cache untouched,
ASCII):

```text
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 369 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
F
...
E       AssertionError: src/specfirst/harness/api.py: shares 4 lines with cached sources, for example with yamaa:tools/validation/check_diagnostics.py, and is not in SOURCES.md
FAILED tests/pilot/test_pilot.py::test_pilot[A5-adapted] - AssertionError: sr...
1 failed, 5 passed in 73.66s (0:01:13)
tests/pilot: test_pilot[A5-adapted]: failure
-- FAIL pilot tests (74.0 s)
GATE gen-2a: FAIL
```

The cause is main's, not this branch's: the file is read-3a's, and
main's `67cfc6c` (read-3a, K28) added two except clauses to it between
`9c34807` (where gen-2a passed) and `8d21650`. The lines A5 counts, with
the same rule as the test (white space removed, more than 30 characters,
no comment or import), on the file of `8d21650` and on that of `9c34807`
(a5lines_probe.py, a copy of `_code_lines` over the files of p7, yamaa,
p6 and ars in the fetch cache):

```text
$ git show 9c34807:src/specfirst/harness/api.py > /tmp/api_9c34807.py
$ python a5lines_probe.py src/specfirst/harness/api.py /tmp/api_9c34807.py
src/specfirst/harness/api.py 4
    except(ValueError,RecursionError): <- ['yamaa:tools/validation/check_diagnostics.py']
    except(ValueError,RecursionError)aserror: <- ['yamaa:python/src/yamaa/_locked_functions.py']
    excepturllib.error.HTTPErroraserror: <- ['yamaa:tools/ci/check_pypi_release.py']
    request=urllib.request.Request( <- ['yamaa:tools/benchmark_docs/review_status.py']
/tmp/api_9c34807.py 2
    excepturllib.error.HTTPErroraserror: <- ['yamaa:tools/ci/check_pypi_release.py']
    request=urllib.request.Request( <- ['yamaa:tools/benchmark_docs/review_status.py']
```

origin/main (`57442fe`) fails the check the same way: it has the same
api.py as `ce837e9` and the same test as `8d21650`:

```text
$ git diff --quiet 57442fe ce837e9 -- src/specfirst/harness/api.py && echo "api.py: 57442fe = ce837e9"
api.py: 57442fe = ce837e9
$ git diff --quiet 57442fe 8d21650 -- tests/pilot/test_pilot.py && echo "test_pilot.py: 57442fe = 8d21650"
test_pilot.py: 57442fe = 8d21650
```

The gates that run
tests/pilot are gen-2a and gen-2b (`_gen2_checks`) and real-1, real-2,
real-3a, real-3, real-5a and real-5b; read-1a, read-1b and read-1c run
tests/score under the same check name:

```text
$ grep -n 'pytest tests/pilot' src/specfirst/gates.py
1605:        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
1687:        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -m evidence -s -q",
1705:        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
1728:        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
1761:        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
1791:        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
1824:        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
```

(line 1605 is `_gen2_checks`, which gen-2a and gen-2b take; the others are
real-1, real-2, real-3a, real-3, real-5a and real-5b.) Of the 19 gates of
`8d21650`, only gen-2a and gen-2b.

With base's yes (2026-12-14), one commit of the test file alone, `ce837e9`,
counts the except clause of the two builtins as an idiom; the limit (2)
and the rest of the check are as they were (lesson 231):

```text
$ git show ce837e9 -- tests/pilot/test_pilot.py
@@ -61,7 +61,9 @@ ENGINE_PIN = "cdiscpilot01/program/adam/python/requirements.txt"
 # lines an unrecorded file of ours may share with them (common idioms).
 COMPARED_SOURCES = ("p7", "yamaa", "p6", "ars")
 SHARED_LINES_ALLOWED = 2
-IDIOMS = (".mkdir(",)  # lines every Python program has; they are not counted
+# Lines every Python program has; they are not counted. The except clause of the two
+# builtins json.loads raises came with read-3a's K28 (harness/api.py, yamaa has it too).
+IDIOMS = (".mkdir(", "except(ValueError,RecursionError)")
 ADAPTED_ROW = re.compile(r"^\| `([^`|]+\.(?:py|R))` \| https://github\.com/", re.MULTILINE)
```

On the checkout at `ce837e9`:

```text
$ ruff check tests/pilot/test_pilot.py
All checks passed!
$ SPECFIRST_STRICT=1 nice -n 10 pytest tests/pilot -k A5-adapted -s -q -p no:cacheprovider

--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 369 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 9.57s
```

The planted defects of A5 are those of the review of real-1 (its S8): a
SOURCES.md without the row of runner.py, and six lines of a yamaa file in
a new file of ours. Neither is a committed test, so the gen-2a log does
not show them; they ran again on copies of src/, tests/, r/ and
third_party/ at `ce837e9`, with `a5_adapted` and IDIOMS of that commit,
and a third plant for the new idiom: api.py with one more line of the
yamaa file it shares the except clause with.

```text
$ python a5plant_probe.py
IDIOMS: ('.mkdir(', 'except(ValueError,RecursionError)')  allowed: 2
== the checkout as it is
   problems: []
== SOURCES.md without the row of runner.py
   problems: ['src/specfirst/machine/runner.py: shares 3 lines with cached sources, for example with p7:.github/scripts/resolved_specs.py, and is not in SOURCES.md']
== six lines of yamaa/evaluations/harbor/author.py in a new file of ours
   problems: ['src/specfirst/borrowed.py: shares 6 lines with cached sources, for example with yamaa:evaluations/harbor/author.py, and is not in SOURCES.md']
== harness/api.py with one more line of yamaa/tools/validation/check_diagnostics.py
   problems: ['src/specfirst/harness/api.py: shares 3 lines with cached sources, for example with yamaa:tools/validation/check_diagnostics.py, and is not in SOURCES.md']
```

(each case also printed the test's three summary lines, as above.) Each
plant fails A5, the last by one line over the limit.

gen-2a and gen-2b run again on clean clones of `ce837e9`; the other 17
stand on `8d21650`, since tests/pilot is read by no other gate of the 19
(`make test` and the check "unit tests" leave out the marker
`evidence`) and `ce837e9` changes nothing else. Chain F1's gen-2b on
`8d21650`, which `ce837e9` supersedes, was stopped as it started, by a
waiter of this checkout's that ran the cancel of the resources tool
(its output, then chain F1's lines):

```text
F1's gen-2b started: $ bash scripts/clean_clone_gate.sh gen-2b "" 8d216503ca05a8bf2cc21b74e8026d90f407d5b4   start 12-14 10:45:36
$ python3 -m specfirst.resources cancel "clean-clone gen-2b" --holder
SIGTERM sent to pid 1109876: clean-clone gen-2b, holding slot 1 (/run/lock/specfirst-heavy.1.lock), in specfirst-gen; and to every process under it
cancelled   12-14 10:45:40

$ bash scripts/clean_clone_gate.sh gen-2b "" 8d216503ca05a8bf2cc21b74e8026d90f407d5b4   start 12-14 10:45:36
gen-2b exit 143   end 12-14 10:45:40
$ bash scripts/clean_clone_gate.sh exam-1 "" 8d216503ca05a8bf2cc21b74e8026d90f407d5b4   start 12-14 10:45:40
```

The gen-2b of `ce837e9` waited for the line "gen-2b exit" of chain F1
and started at 11:26:24 UTC, after its gen-2a, so the two never ran at
once:

```text
chain G on ce837e926b77073a6c4333415ce46b6cac564f24: gen-2a gen-2b
$ bash scripts/clean_clone_gate.sh gen-2a "" ce837e926b77073a6c4333415ce46b6cac564f24   start 12-14 10:01:21
gen-2a exit 0   end 12-14 11:26:24
GATE gen-2a: PASS
waiting for chain F1's gen-2b to end   12-14 11:26:24
$ bash scripts/clean_clone_gate.sh gen-2b "" ce837e926b77073a6c4333415ce46b6cac564f24   start 12-14 11:26:24
gen-2b exit 0   end 12-14 12:33:46
GATE gen-2b: PASS
chain G done
```

After the last gate no clone was left and every slot was free:

```text
$ ls -d /tmp/specfirst-clean-*
ls: cannot access '/tmp/specfirst-clean-*': No such file or directory
$ python -m specfirst.resources report
993.0 GB free on the temporary folder; 433.7 GB free on the host drive C: of the WSL disk (registry); 15.9 GB of memory available
heavy lock slot 0 /run/lock/specfirst-heavy.lock (processors 0-3): free
heavy lock slot 1 /run/lock/specfirst-heavy.1.lock (processors 4-7): free
heavy lock slot 2 /run/lock/specfirst-heavy.2.lock (processors 8-11): free
heavy lock slot 3 /run/lock/specfirst-heavy.3.lock (processors 12-15): free
CORE lock /run/lock/specfirst-core.lock: free
```

## What the change reaches (base's impact list)

Base asked for a list of every artifact that names `registry_sha256` or
the rounding rule, before a merge slot is asked for. The rounding rule
does not change: (3) was dropped. count.records changes
standard/methods/registry.json, env/engines.json and two files of
src/specfirst/machine (methods.py, ard.py). The second and third parts
change `specfirst.gen` for kits of the scope m1 only (`GENERATOR_M1`
gen-2c.1).

- read-2a's kept dry run (src/specfirst/harness/kept/R-task-6cf99148646a,
  made again by gen-3b for its bump to `gen-1b.1`; kit 4 of the seed
  gen-2a, a slice kit). No remake. (Before the merge of gen-3b it was
  R-task-65d0aae26078; the same held for it.)
  - binding.json binds the registry by the entries the slice reaches,
    `registry.reached`: count.subjects, display.pattern,
    display.round.half_even and percent.subjects. count.records is not
    among them, and none of the four changes.
  - `registry_sha256` stands under kit.yaml's `pins`, which the binding
    leaves unbound (`binding.UNBOUND`). The change sets no slice
    `GENERATOR` of its own (below).
  - The task folder's registry.json is the one file of the task not bound
    by bytes (`binding`, decision 1).
  - Its `machine` hash changes with src/specfirst/machine. That is
    reported as not current and does not fail the check (ADR-031,
    decision 4).
  - The gate read-2a on a clean clone of the final commit is the proof.

  The change sets no slice `GENERATOR` of its own: each of its commits
  has main's value of the time, `read-2b.1` before the merge of gen-3b and
  `gen-1b.1` (gen-3b's bump) from it on, and the final commit's is
  main's. Only `GENERATOR_M1` changes (review pass 3, D6, refreshed for
  pass 5, D10: the output below is that of `8d21650`, the merge of main
  `57442fe` and the final code commit; it was first written for
  `0715a89`, then for `dc43a5d`):

  ```text
  $ git rev-list --count origin/main..8d21650
  101
  $ for c in $(git rev-list origin/main..8d21650); do git show $c:src/specfirst/gen/__init__.py | grep '^GENERATOR = '; done | sort | uniq -c
       16 GENERATOR = "gen-1b.1"
       85 GENERATOR = "read-2b.1"
  $ for c in $(git rev-list origin/main..8d21650); do git show $c:src/specfirst/gen/__init__.py | grep -q '^GENERATOR = "gen-1b.1"$' && git log -1 --format=%h $c; done
  8d21650 06f7cdb 80ca5e9 9fe8a60 00d7809 7d0928c dc43a5d b91c3dd 9c34807 9b591f8 6dba8fd 1372fd2 0715a89 aa2e4e2 e3896bd 3d59980
  $ git show origin/main:src/specfirst/gen/__init__.py | grep '^GENERATOR = '
  GENERATOR = "gen-1b.1"
  $ git diff origin/main 8d21650 -- src/specfirst/gen/__init__.py | grep -E '^[-+](GENERATOR|def version)'
  +GENERATOR_M1 = "gen-2c.1"
  +def version(design: dict) -> str:
  $ git log -p --format='commit %h' origin/main..8d21650 -- src/specfirst/gen/__init__.py | grep -E "^commit|^[-+]GENERATOR"
  commit aa2e4e2
  commit 3d59980
  commit 91ab717
  commit 4768f94
  -GENERATOR_M1 = "gen-1b.1"
  +GENERATOR_M1 = "gen-2c.1"
  commit f6dc328
  +GENERATOR_M1 = "gen-1b.1"
  ```

  The sixteen commits with `gen-1b.1` are the merge of main `2327578`
  and the fifteen after it, the merges of main `65f7022` (`9c34807`),
  `27580f6` (`dc43a5d`), `730c041` (`00d7809`) and `57442fe`
  (`8d21650`) among them;
  `git log -p` shows no diff of a merge, and aa2e4e2 and 91ab717 change
  comments only. `registry_sha256` is under `pins`
  (`kits._generate`), which `binding.UNBOUND = ("pins",)` leaves out of
  what binds the kept run.
- read-2b's binding: format 2 of binding.json holds the record's unit,
  `core` and `machine` hashes. The `machine` hash is no longer the
  checkout's: reported as not current, not failed. The gate read-2b on a
  clean clone shows it.
- exam. Its seeds are named by their SHA-256 (kits/seeds/seeds.yaml), and
  its seen list by split and the seed_sha256 of kit.yaml
  (kits/seen.yaml), which the change does not touch. But its dev and
  sealed kits are written anew from their seeds by `exam kits`, and
  their bytes change: `registry_sha256` in every kit.yaml, and in a kit
  of the scope m1 the generator and what the fixes reach. Exam's code is
  on main since `b3e7a87` (2026-12-12): there kits/seeds/seeds.yaml has
  `recipient: null` and no seed, and kits/seen.yaml has `seen: []`, so
  no dev, sealed or seen kit exists whose bytes could change. Base's
  condition (ask exam, local_753fe5ab, with base copied, if exam's
  sealed or seen kits would change bytes) does not arise. The gates
  exam-1 and exam-2 write slice kits of throwaway seeds
  (`exam.gate1`, `exam.job.write_kits`) and hold no bytes of them, so
  they run on the final commit too. The merge also changes paths a
  sealed exam holds (src/, standard/, env/engines.json), so exam's cost
  stands: after a freeze, the sealed exam runs before the next merge into
  main that changes a held path.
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

The gates the change reaches run whole on clean clones of the final
commit, in chains of one gate after another (scratch `g5/chain.sh`, as
`g3/chain.sh` on `0715a89`; each gate taking its own slot of the heavy
lock):

- gen-1b and gen-2c (this change), gen-3b (base's D1: the summary limit
  is in gen-3b's module);
- the eight of the seed gen-2a, which write slice kits: gen-2a, gen-2b,
  gen-3a, read-1a, read-2a, read-2b, read-2c, issue-29 (also the gate of
  the recomputation scripts, which `count.records` gives a template);
- exam-1 and exam-2, which write slice kits, and read-1e, whose check
  "layers on kits" writes five;
- issue-32 and repo-1: the check "registry" (`specfirst methods`: the
  registry written again and every vector in both engines) and the check
  of the engine manifest;
- std-2b and std-3: `specfirst.edit.rebuild` refuses a kit of the scope
  m1 (`rebuild.m1_refusal`), and these gates rebuild.

Review pass 3 (D7) found three more the list's own rule reaches, now a
third chain on the same commit:

- gen-1a: the change rewrites its check code in `gen/gate.py` (new
  plants, `nothing_to_check`, `design_of`, `decided`) and edits the slice
  study modules; CDISC CORE and the controlled terms on the ten slice
  seeds run only in this gate;
- std-2c1: its check "layout v0" writes the ten slice kits of gen-2a, and
  `gen/layoutcheck.py` was edited by this change (`m1_refusal`) and by
  catalog-4b, the two edits first meeting in the merge `3d59980`;
- read-3a: it writes slice kits 4 and 5 (`with_r=False`) through
  `gen/kits.py`, which the change edits.

read-1d needs no run of its own: its checks (the environment, pins,
lint, unit tests, content check, round record, rounds frozen, scratch
removed) are all read-1e's, and read-1e is in chain B.

The real-* gates (real-1 to real-6), issue-31 and phmpt-1 are left out,
though the first impact list named them; so are issue-43 and issue-39,
which main `65f7022` added (the texts of the pilot's outputs against the
CSR, and the records of its references): like the real-* gates they build
the pilot, and their unit tests are the suite every gate here runs. No real kit names count.records
(`grep -rl "count.records\|Mth_EventCount" kits/` finds none; only the
house ARS of the SOC/PT table names it, which no real kit builds), and
the machine's change is a branch taken for `count.records` alone
(`ard.Engine`, `methods.count_records`), so no build of theirs reaches
it. Their check "registry" is the one issue-32 and repo-1 run, and a real
kit pins only the version of yamaa (`pins.engines`), not the registry.

## Gates

Every gate on a clean clone (`scripts/clean_clone_gate.sh <gate> "" <sha>`),
on 2026-12-14, times in UTC. Each runs the full unit suite as its check
"unit tests": 4194 passed, 109 deselected (the marker `evidence`) on
`8d21650` and on `ce837e9`. `8d21650` is
8d216503ca05a8bf2cc21b74e8026d90f407d5b4, the merge of main `57442fe`;
`ce837e9` is ce837e926b77073a6c4333415ce46b6cac564f24, the fix of A5
above, whose only parent is `8d21650`. Each log names its commit in full
in its first line.

| Gate | Commit | Start | End | Checks | Result | Log |
| --- | --- | --- | --- | --- | --- | --- |
| gen-2c | `8d21650` | 07:37:09 | 09:40:04 | 12 of 12 | PASS | docs/reports/gen-2c.8d21650.gate.log |
| read-2c | `8d21650` | 09:40:04 | 10:45:36 | 18 of 18 | PASS | docs/reports/gen-2c.read-2c.8d21650.gate.log |
| exam-1 | `8d21650` | 10:45:40 | 11:45:02 | 11 of 11 | PASS | docs/reports/gen-2c.exam-1.8d21650.gate.log |
| issue-32 | `8d21650` | 11:45:02 | 12:47:21 | 11 of 11 | PASS | docs/reports/gen-2c.issue-32.8d21650.gate.log |
| std-2c1 | `8d21650` | 12:47:21 | 13:45:47 | 19 of 19 | PASS | docs/reports/gen-2c.std-2c1.8d21650.gate.log |
| read-3a | `8d21650` | 07:37:09 | 08:42:23 | 18 of 18 | PASS | docs/reports/gen-2c.read-3a.8d21650.gate.log |
| read-1a | `8d21650` | 09:51:43 | 11:20:24 | 14 of 14 | PASS | docs/reports/gen-2c.read-1a.8d21650.gate.log |
| exam-2 | `8d21650` | 11:20:24 | 12:35:06 | 12 of 12 | PASS | docs/reports/gen-2c.exam-2.8d21650.gate.log |
| repo-1 | `8d21650` | 12:35:06 | 13:34:32 | 12 of 12 | PASS | docs/reports/gen-2c.repo-1.8d21650.gate.log |
| gen-3b | `8d21650` | 13:34:32 | 14:28:53 | 20 of 20 | PASS | docs/reports/gen-2c.gen-3b.8d21650.gate.log |
| read-2a | `8d21650` | 07:37:09 | 08:42:05 | 19 of 19 | PASS | docs/reports/gen-2c.read-2a.8d21650.gate.log |
| read-2b | `8d21650` | 08:42:05 | 09:44:23 | 15 of 15 | PASS | docs/reports/gen-2c.read-2b.8d21650.gate.log |
| gen-3a | `8d21650` | 09:44:23 | 10:48:54 | 15 of 15 | PASS | docs/reports/gen-2c.gen-3a.8d21650.gate.log |
| issue-29 | `8d21650` | 10:48:54 | 13:36:13 | 12 of 12 | PASS | docs/reports/gen-2c.issue-29.8d21650.gate.log |
| read-1e | `8d21650` | 13:36:13 | 14:46:06 | 12 of 12 | PASS | docs/reports/gen-2c.read-1e.8d21650.gate.log |
| std-2b | `8d21650` | 14:46:06 | 15:40:18 | 9 of 9 | PASS | docs/reports/gen-2c.std-2b.8d21650.gate.log |
| std-3 | `8d21650` | 15:40:18 | 16:45:08 | 10 of 10 | PASS | docs/reports/gen-2c.std-3.8d21650.gate.log |
| gen-2a | `ce837e9` | 10:01:21 | 11:26:24 | 13 of 13 | PASS | docs/reports/gen-2c.gen-2a.ce837e9.gate.log |
| gen-2b | `ce837e9` | 11:26:24 | 12:33:46 | 13 of 13 | PASS | docs/reports/gen-2c.gen-2b.ce837e9.gate.log |

gen-1a and gen-1b keep their result on `9c34807` (section "What runs on
the final commit"): 4018 passed, 109 deselected in their unit tests.

| Gate | Commit | Checks | Result | Log |
| --- | --- | --- | --- | --- |
| gen-1a | `9c34807` | 8 of 8 | PASS | docs/reports/gen-2c.gen-1a.9c34807.gate.log |
| gen-1b | `9c34807` | 8 of 8 | PASS | docs/reports/gen-2c.gen-1b.9c34807.gate.log |

Superseded runs: gen-2a on `8d21650` FAILED in "pilot tests" alone (12
of 13 checks passed; docs/reports/gen-2c.gen-2a.8d21650.gate.log, section
"gen-2a on `8d21650`"), and chain F1's gen-2b on `8d21650` was stopped
as it started (no log). gen-2c on `9c34807` FAILED in "kits"
(docs/reports/gen-2c.9c34807.gate.log), on `0715a89` likewise
(docs/reports/gen-2c.0715a89.gate.log); both are fixed above.

## Numbers for SME-93, SME-98 and SME-99

ADR-048, decision 10, per recommendation, pending SME review. SME-94 to
SME-97 (the data) are in docs/reports/gen-1b.md.

- SME-93, the columns kept for conformance alone, taken with SME-85: the
  19 of `conformance.COLUMNS`: the twelve above, AEACN and AESER of ADAE
  (`a3105d6`) and five of ADVS (kit 10 of the third writing, above). 18
  stand in pharmaverseadam v1.4.0; one is judged, ADVS.AVALU (ADaMIG, the
  unit of an analysis value; absent from pharmaverseadam's advs, present
  in eight of its other BDS datasets). On the m1 kit of the second build
  the twelve were the layer conformance, 12 of 87 ADaM columns, and 75
  were printed or used.
- SME-98, the premises of the rows of `reaches.REACHES_M1`, taken with
  SME-34 (whose premise, the row of `pop.safety.rule`, is of the same
  form): 15 entries have a row that limits a claim in some table. From
  `python -m specfirst.gen.smefacts`, the entry, its tables and the note:

```text
SME-98: 15 entries whose claim a row of REACHES_M1 limits
SME-98 ae.related.values (tfl-ae-summary, tfl-ae-soc-pt): a table without a row of related events does not read the causality | the table of adverse events by organ class and term has no row of related events; it does not read the causality
SME-98 bds.eot.record (tfl-vitals-by-visit): the end-of-treatment record stands in the visit End of Treatment only; a table that does not show that visit does not read the rule
SME-98 bds.unscheduled.use (tfl-vitals-by-visit): a record of an unscheduled visit is no baseline under a scheduled baseline visit, has no analysis visit under nominal visits, and is repeated at End of Treatment only by the last value on treatment, in a table that shows that visit
SME-98 date.studyday.origin (tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): no row of the adverse event summary reads a study day; ASTDY and AENDY of ADAE differ | the study day (ADY) places a record in a window and gives its distance from the target day (_AWDIFF); under nominal visits a record takes its visit, and last_record keeps the latest by date
SME-98 disp.status.record (tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): the table reads the end-of-study date only where it stands in for a missing exposure end date, and only through an emergence window | the end-of-study date reaches the table only as the treatment end date of a subject without an exposure end date (ds_date_when_ex_missing), read by the last value on treatment in the visit End of Treatment
SME-98 pop.efficacy.rule (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): only a table on the efficacy-evaluable set reads it
SME-98 pop.randomized.rule (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): only a table on the randomized set reads it
SME-98 pop.safety.grouping (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): only a table on the safety set reads it, and with actual treatment the same as planned the two groupings are one
SME-98 pop.safety.rule (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): the two rules differ in the subjects dosed without being randomized; such a subject has no planned arm (in a randomized design the arm is assigned at randomization: DM.ARMCD empty, ARMNRS NOT ASSIGNED, SDTMIG v3.4 DM; per recommendation, pending SME review), so it stands in a column only by actual treatment, and only a table on the safety set or on a part of it (the efficacy-evaluable set) reads the rule
SME-98 tfl.columns.arms (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): by the treatment of the first exposure record the active arms share one column, and where the protocol lists the placebo arm first the two orders of the columns are one
SME-98 tfl.pvalue.format (tfl-demographics): a table without tests shows no p-value
SME-98 tfl.quantile.definition (tfl-demographics): the median of a group is the same by both definitions; only a table that shows the quartiles reads the definition
SME-98 trt.actual.source (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): only a table on the safety set grouped by actual treatment reads it
SME-98 trt.end.source (tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): only an emergence window reads the treatment end date | the treatment end date is read only by the end-of-treatment record last_on_treatment_value (ADVS _EOTCAND: on or before TRTEDT), which stands in the visit End of Treatment only
SME-98 trt.planned.source (tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit): a table grouped by actual treatment does not read planned treatment
```

  Seven rows are new in m1: those of four entries (`bds.eot.record`,
  `bds.unscheduled.use`, `tfl.pvalue.format`, `tfl.quantile.definition`)
  and the rows of the vital signs table for three entries of the slice
  (`date.studyday.origin`, `disp.status.record`, `trt.end.source`; their
  note after "|", from the third writing, above); the others are the
  slice's rows of `probes.REACHES`, and the table by organ class and term
  takes their notes as they are, so three of them name "the adverse event
  summary" or "the table" where they hold for it too (`date.studyday.origin`,
  `disp.status.record`, `ae.related.values` beside its own note). The texts
  stay, since a slice kit keeps its bytes (base, 2026-12-11). How many
  pairs each row leaves unclaimed, summed over the ten kits of the sixth
  writing (scratch `k12/p4count.py`: a pair an output reads and no row
  claims; an entry whose output reads no pair in any kit is not listed):

```text
entry | table | pairs read | of them not claimed
ae.related.values | tfl-ae-summary | 36 | 0
bds.eot.record | tfl-vitals-by-visit | 27 | 6
bds.unscheduled.use | tfl-vitals-by-visit | 9 | 0
date.studyday.origin | tfl-vitals-by-visit | 6 | 0
disp.status.record | tfl-ae-soc-pt | 1 | 0
disp.status.record | tfl-ae-summary | 1 | 0
disp.status.record | tfl-vitals-by-visit | 1 | 0
pop.efficacy.rule | tfl-ae-soc-pt | 1 | 0
pop.efficacy.rule | tfl-ae-summary | 2 | 0
pop.efficacy.rule | tfl-demographics | 3 | 0
pop.efficacy.rule | tfl-vitals-by-visit | 3 | 0
pop.randomized.rule | tfl-ae-soc-pt | 2 | 0
pop.randomized.rule | tfl-ae-summary | 3 | 0
pop.randomized.rule | tfl-demographics | 5 | 0
pop.randomized.rule | tfl-vitals-by-visit | 2 | 0
pop.safety.grouping | tfl-ae-soc-pt | 7 | 3
pop.safety.grouping | tfl-ae-summary | 5 | 2
pop.safety.grouping | tfl-demographics | 2 | 2
pop.safety.grouping | tfl-vitals-by-visit | 4 | 2
pop.safety.rule | tfl-ae-soc-pt | 8 | 7
pop.safety.rule | tfl-ae-summary | 7 | 6
pop.safety.rule | tfl-demographics | 5 | 5
pop.safety.rule | tfl-vitals-by-visit | 7 | 6
tfl.columns.arms | tfl-ae-soc-pt | 10 | 0
tfl.columns.arms | tfl-ae-summary | 10 | 0
tfl.columns.arms | tfl-demographics | 10 | 0
tfl.columns.arms | tfl-vitals-by-visit | 9 | 0
tfl.pvalue.format | tfl-demographics | 4 | 0
tfl.quantile.definition | tfl-demographics | 10 | 5
trt.actual.source | tfl-ae-soc-pt | 9 | 0
trt.actual.source | tfl-ae-summary | 6 | 0
trt.actual.source | tfl-demographics | 3 | 0
trt.actual.source | tfl-vitals-by-visit | 6 | 0
trt.end.source | tfl-ae-soc-pt | 70 | 0
trt.end.source | tfl-ae-summary | 70 | 0
trt.end.source | tfl-vitals-by-visit | 60 | 20
trt.planned.source | tfl-ae-soc-pt | 9 | 0
trt.planned.source | tfl-ae-summary | 9 | 0
trt.planned.source | tfl-demographics | 10 | 0
trt.planned.source | tfl-vitals-by-visit | 8 | 0
```

  Rows that leave pairs unclaimed, by their notes: `bds.eot.record` (6 of
  27: the record stands in the visit End of Treatment only),
  `pop.safety.rule` (the premise of SME-34), `pop.safety.grouping` (only
  a table on the safety set reads it), `tfl.quantile.definition` (5 of
  10: only a table that shows the quartiles reads it) and
  `trt.end.source` in the vital signs table (20 of 60: only the
  end-of-treatment record reads the treatment end date).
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

## SME-120: which records a number of events counts

Base numbered gen-rest's second block SME-120 to SME-129 (2026-12-12);
the semantics of `count.records` take SME-120. It is written like SME-93
to SME-99, per recommendation and pending SME review.

- Question: under `tfl.ae.socpt.counts` `subjects_and_events`, the
  number of events in a cell of the table by organ class and term. Is it
  every treatment-emergent ADAE record of the cell, or events told apart
  another way?
- Where: ADR-048, amendment of gen-2c, "A method for a count of
  records"; standard/methods/count.records.yaml, statements 1 to 4; the
  house open-default@3, ars/ae-soc-pt.yaml (`Mth_EventCount` on
  ADAE.AESEQ, data subset `Dss_TEAE`) and ars/common.yaml
  (`Mth_EventCount`: "Method registry: count.records").
- Options:
  - A: every record of the cell whose analysis variable (AESEQ) is not
    missing, one per ADAE record.
  - B: distinct events, records told apart by subject, preferred term and
    analysis start date, so a record repeated with the same term and
    start counts once.
  - C: every record of the cell, a missing analysis variable included.
- Recommended: A, per recommendation, pending SME review. Sources:
  - SDTMIG v3.4, AE: one record per adverse event per subject, AESEQ
    unique within a subject.
  - catalog@3, knowledge/tfl.ae.socpt.counts.md: a subject with several
    events of one term counts once as a subject and once per event in the
    number of events.
- Current state: A on track/gen (`ac6da2a`: the entry `count.records`,
  Python and R, with vectors and a recompute template). Base, for the
  owner (2026-12-12): A, pending SME review, as written; no house file
  changed (the line `Method registry: count.records` of the house is in
  open-default@1 to @3). The point goes into docs/state/sme-review.md
  at the merge.
- Numbers, from the kits of the fourth writing and kit 10 of the fifth
  (`facts.py`, above; kits 1 to 9 are the same bytes in both):

  | kit | count | cells of events | above their subjects | ADAE records | treatment-emergent | distinct by subject, term, start |
  |---|---|---|---|---|---|---|
  | 2 | subjects_and_events | 123 | 31 | 308 | 296 | 295 |
  | 3 | subjects_and_events | 205 | 47 | 280 | 264 | 263 |
  | 6 | subjects_and_events | 123 | 27 | 273 | 255 | 255 |
  | 9 | subjects_and_events | 68 | 5 | 68 | 65 | 65 |
  | 10 | subjects_and_events | 164 | 53 | 659 | 645 | 643 |

  The other five kits count subjects only (`tfl.ae.socpt.counts`
  `subjects`), so no cell of theirs counts events.

  In every kit, no event cell lacks a cell of subjects ("0 unpaired"),
  and no ADAE record lacks AESEQ. So C gives the same numbers as A in
  every kit. B can differ from A in kits 2, 3 and 10 only. Kits 2 and 3
  each have one treatment-emergent record with the subject, term and
  start date of another, and kit 10 has two; A counts them and B does
  not, wherever the cells of their term and class count them. Kit 7 has
  such a record too, but its table counts subjects only.
