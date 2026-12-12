# gen-1b The data and the probes of every M1 table family: report

Draft, written as the work goes; the verdict, the gate on a clean clone and
the review come at the end. Branch: `track/gen`. Choices:
docs/decisions/ADR-048.md, decision 4 (the data and the probes), with
decisions 1 (two scopes), 8 (the versions of the generator), 9 (parts and
gates) and 10 (domain points). The part gen-2c (kits, P1 to P4 over every
output) has its own report, docs/reports/gen-2c.md.

## Scope

The part changes `specfirst.gen`: the design model and its sampler for the
scope `m1` (`pgfix.extend_m1`), the subject process (`subjects`), the SDTM
writers (`sdtm`, VS with time points, positions and keys of its own), the
recipes and finders of the probes of catalog@3 that had none
(`plant_demog`, `plant_vitals`, `plant_socpt`), the gate gen-1b
(`gate.M1_SEEDS`, `gates.GATES["gen-1b"]`) and `specfirst.gen.smefacts`
(the numbers of the SME points below), with their tests.
`src/specfirst/gen/core_findings.yaml` is unchanged: no finding of CORE on
the m1 data needed a new entry (below).

## The checks of the gate run by hand (c0eca9d, 2026-12-11)

Before the gate on a clean clone, the four checks of `gates.GATES["gen-1b"]`
that need no unit suite ran in place on the tree of `c0eca9d`, by a script
in the session's scratchpad that calls `gate.determinism_check`,
`gate.core_check`, `gate.terms_check` and `gate.probes_check` on
`gate.M1_SEEDS` (`gen-1b-1` to `gen-1b-10`), under
`python -m specfirst.resources hold gen-rest-g1b-dry`. It took slot 1 after
55 minutes of waiting and ended at 21:05:45Z with exit 0. The studies of the
run and the reports of CORE were kept outside the checkout
(/root/gen-rest/g1b/scratch/first, /root/gen-rest/g1b/core).

```text
== identical hashes
planted defect: a build with another time stamp differs in 25 files, for example inputs/data/sdtm/ae.json: the hashes differ
planted defect: a study whose manifest alone differs: study.json: the hashes differ
planted defect: a build that depends on the hash seed of its process, made by two processes: differs in 25 files
10 seeds, each generated twice, by this process and by a process of its own (hash seed 1, time zone Pacific/Kiritimati, locale C, its own working folder): 510 files and 3623 subjects per build, the manifests included, catalog specfirst-m1 3
identical hashes: 0 problems
== CDISC CORE
CDISC CORE v1.0.0 at f3282a0d870b, SDTMIG V3.4, Define-XML 2.1.0, terminology sdtmct-2025-09-26; explained findings: core_findings.yaml, 18 entries
planted defect: two events of one subject with the same AESEQ: reported by CORE and unexplained: CORE-000544 AE (...)
planted defect: an actual arm that no probe planted: reported by CORE and unexplained: CORE-000655 DM (...)
seed gen-1b-1 visible: 562 rules (323 passed, 191 not applicable, 10 with issues, 38 not executable); 86 findings, 0 unexplained
seed gen-1b-1 twin   : 562 rules (315 passed, 191 not applicable, 18 with issues, 38 not executable); 94 findings, 0 unexplained
(... the other 18 datasets: 86 to 94 findings each, 0 unexplained)
findings by explanation, over all runs:
    660  engine-invalid-operator (cannot_run)
    280  engine-unknown-rule-type (cannot_run)
    120  engine-unknown-operation (cannot_run)
     40  engine-unsupported-attribute (cannot_run)
    180  engine-join-type (cannot_run)
     40  engine-list-startswith (cannot_run)
    220  split-dataset-name (dataset)
     20  sv-has-no-sequence-number (repeated_key)
     20  no-findings-about-domain (every_record)
     20  treatment-emergence-is-a-decision (every_record)
     20  trial-design-domains-not-in-the-study (every_record)
     20  define-xml-not-seen-by-the-rule (every_record)
     40  invented-drug-has-no-code (study)
     16  probe-randomized-never-dosed (probe)
     56  probe-dosed-but-not-randomized (probe)
     16  probe-first-exposure-date-differs (probe)
     34  probe-actual-arm-differs (probe)
     30  probe-event-after-end-of-study (probe)
CORE on 20 datasets (10 seeds, visible and twin): no unexplained finding; the pinned source is unchanged
== controlled terms
planted defect: SEX = X and AESEV = TERRIBLE are reported: DM.SEX = 'X' SFRUYQ7X-101-001: not a term of SEX
planted defect: a milestone term in a disposition event, COUNTRY = XXX and AEREL = MAYBE are reported: (...)
planted defect: another code for SEX F in the package: SEX: 'F' is C00000 in the package, C16576 here
101 terms of 22 codelists and the trial summary parameters agree with the package; 1074721 values of controlled variables in 20 datasets checked, the country codes and the codelists of each study included: 0 problems
== probes
planted defect: no unit, so no decision of the study to check: nothing to check: 0 decisions apply, 0 pairs of alternatives
planted defect: the records of a logged probe are removed from the data: 2 problems, (...)
planted defect: a probe is left out of the log: probe two_disposition_events: the twin does not carry it
planted defect: one serious event less in the calibrated column: probe statistic_at_rounding_half: column 'Placebo': the data give 32, 25 and 0 subjects, the log says 'Placebo' with 32, 25 and 1
planted defect: the events of the term at the display threshold are removed: probe term_at_display_threshold: Slow heart rate: 0 subjects in 'High Dose', not 8
seed gen-1b-1: 44 decisions apply, 76 pairs of alternatives; twin: 57 of 55 probes logged and found in the data; visible: 27 probes logged and found; 0 problems
(... seeds 2 to 10: 44 or 45 decisions apply, 76 or 79 pairs; 0 problems each)
units: mod-treatment, mod-populations, mod-demographics, mod-ae-emergence, mod-bds-visits, tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit
not plantable: two_positions_at_one_time_point_in_one_visit: refused by the verifications of both alternatives of bds.timepoint.handling (catalog@3: one-position-per-parameter-and-visit, one-position-per-parameter-time-point-and-visit)
results {'identical hashes': True, 'CDISC CORE': True, 'controlled terms': True, 'probes': True}
```

What it means. Every check saw its planted defects and passed on the ten
seeds. Every entry of `core_findings.yaml` was needed (none spare) and none
was missing, so the 18 entries written for the slice explain the m1 data
too.

### CDISC CORE on the new domain VS

Which entry explained each finding, by dataset, over the 20 reports (a
scratch script that calls `gate._holds` per finding on the kept reports and
studies; the gate itself prints only the totals above):

```text
VS   engine-invalid-operator                  20
VS   engine-join-type                         20
VS   engine-unknown-operation                 20
VS   engine-unknown-rule-type                 20
VS   split-dataset-name                       20
```

and the rules behind them, on the same reports:

```text
20 ('CORE-000510', 'ISSUE REPORTED', 'Split dataset name is not 3 or 4 characters in length.')
20 ('CORE-002061', 'EXECUTION ERROR', 'rule execution error - An unknown exception has occurred')
20 ('CORE-002101', 'EXECUTION ERROR', 'rule evaluation error - preprocessing failed - Error occurred during dataset preprocessing')
20 ('CORE-002120', 'EXECUTION ERROR', 'rule evaluation error - operation failed - Error occurred during operation execution')
20 ('CORE-002121', 'EXECUTION ERROR', 'rule execution error - Rule format error')
```

VS (9193 records in the visible data of gen-1b-1, 11322 in its twin) has no
finding about its records: every VS rule that CORE executed passed or did
not apply. Four VS rules could not be executed by CORE 1.0.0 (a limit,
below). The other domains have the findings of the slice, explained by the
same entries.

### The line of the probe check counted parts as probes

The run printed "twin: 57 of 55 probes logged": in a study of the scope m1
the twin logs the 55 needed probes and two parts of a probe for the table by
organ class and term (`<probe>@tfl-ae-soc-pt`, `present.part_name`), and the
count was of lines. The line now counts the probes and gives the parts apart
(`gate.probes_line`): "twin: 55 of 55 probes logged and found in the data,
and 2 parts of a probe for one table". Nothing the check decides changed.
Planted first: the test
`test_the_line_of_a_seed_counts_the_parts_of_a_probe_apart` fails on the old
count of lines.

```text
$ pytest -q tests/unit/test_gen_gate.py::test_the_line_of_a_seed_counts_the_parts_of_a_probe_apart
1 passed in 8.17s
with the plant (the old count):
E       AssertionError: assert 'seed gen-1b-...e; 0 problems' == 'seed gen-1b-...e; 0 problems'
1 failed in 5.29s
$ pytest -q tests/unit/test_gen_gate.py
27 passed in 82.04s (0:01:22)
```

### `specfirst gen check` held an m1 study to the slice's decisions

`specfirst gen check FOLDER` called `present.coverage` without units, so it
took those of the slice whatever the scope: on an m1 study, or the folder of
an m1 kit, it checked the probes of the slice's decisions alone and could say
"study: ok" with the probes of the other families missing. It now takes the
units of the scope the design names (`command.check_units`), and counts the
parts of a probe apart as the gate's line does (3b11d00). Planted first: the
test `test_the_check_of_a_study_takes_the_units_of_its_scope` fails when
`check_units` gives the slice's units.

```text
$ specfirst gen check /root/gen-rest/g1b/scratch/first/gen-1b-2 --no-core
50 files against the hashes of study.json: 0 differ
visible: 43 probes and 1 parts of a probe for one table logged, 79 pairs of alternatives, 0 problems
twin: 57 probes and 2 parts of a probe for one table logged, 79 pairs of alternatives, 0 problems
study: ok
$ pytest -q tests/unit/test_gen_gate.py
28 passed in 80.83s (0:01:20)
```

The gate gen-1b was not affected: its probe check passes the units of the
scope itself (`gate.units_of`).

## The findings of the first review (J1 to J10)

The first review (docs/reports/gen-1b.review.md, pass 1) found three
points that block (J1 to J3) and seven that do not. Each is answered here;
the code is at `bdd2965`.

### J1: the parts for the demographics and vital signs tables

Decision 4 asks the probes that serve the adverse event summary to serve
every table the kit includes, each for that table's own analysis set,
grouping, rounding rule and decimals. The parts now planted
(`probes.PER_TABLE` names the table the probe itself serves):

- `statistic_at_rounding_half@tfl-demographics` (`plant_demog._rounding_half`)
  and `statistic_at_rounding_half@tfl-vitals-by-visit`
  (`plant_vitals._rounding_half`): the mean of an integer measurement (the
  age; a parameter of whole units at a visit after day 1) in one column, at
  a rounding half exact in binary at the decimals of its row, so that the
  two rules of `tfl.rounding.rule` print it apart. A mean of n whole
  numbers lies at such a half at d decimals only when 2^(d+1) divides n
  (`probes.at_half`). Both are planted last (`plant_demog.LATE`,
  `plant_vitals.LATE`): a subject added after them would move the mean.
  They move values of subjects whose values no line holds (a year of age, a
  unit of a pressure or a pulse, two at most each) until the sum lies at
  the half. Where no column or cell has a fitting size, the part gives one:
  subjects who withdraw on day 3 to 5, before any visit after day 1, added
  to a column of the safety or randomized set (`plant_demog._resize`,
  "withdrawn"); free subjects of a column of the efficacy-evaluable set
  that lose their values of the rule's test after day 1 or the rule's
  visit ("not_evaluable"); values of a cell left out, a test not done at a
  visit the subject attends (`plant_vitals._drop_values`). A size is kept
  only when every line planted before is still found in the data
  (`probes.lines_hold`, which runs `present.find` on each); the line names
  the subjects added or changed and its finder checks them.
- `category_with_zero_count@tfl-demographics` (`plant_demog._zero_count`):
  a category of the table with a count of zero in one column, UNKNOWN of
  RACE or ETHNIC (C17998, now in `terms`).
- `data_decimals_differ_from_stated@tfl-demographics`
  (`plant_demog._more_decimals`): a baseline weight or height with one
  decimal more than the test's, on the row the vital signs probe does not
  take (when the table shows the weight alone, the vital signs table's
  Baseline weight row gets the decimal too, and the test says so).

The probe check counts by (entry, table): a pair of an entry that several
tables read is met for a table only by a line planted for that table, or by
a structural or design line (`present.keys`, `present.serves`), and a
problem names both ("tfl.rounding.rule (tfl-demographics): ..."). Planted
first: `gate.planted_probe_defects` leaves the parts out of the log of an m1
study and requires that problem; the unit tests of tests/unit/test_gen_parts.py
undo each part per subject and per table (R5) and hold the m1 log's rows of
REACHES to the m1 table (J3).

The unit tests of the parts are those of tests/unit/test_gen_parts.py (32
passed, in the section of the second review below). The plant of J3 puts
the slice's rows back into an m1 log (a pytest plugin of the session's
scratch folder):

```text
$ pytest -q tests/unit/test_gen_parts.py::test_an_m1_log_names_the_rows_of_its_tables
1 passed in 28.04s
$ pytest -q -p plant_j3 tests/unit/test_gen_parts.py::test_an_m1_log_names_the_rows_of_its_tables
FAILED tests/unit/test_gen_parts.py::test_an_m1_log_names_the_rows_of_its_tables
1 failed in 45.82s
```

Robustness: a script of the session's scratch folder (`robust3.py`) plants
the m1 data of 70 designs on `3e4ec01` (the ten seeds of the gate, visible
and twin; the twins of kits 1 to 10 of the seeds gen-1b, gen-1b-v3 and
gen-2c and of kits 1 to 30 of the seed gen-rob), runs the probe check by
table (`present.coverage`) on each twin and calculates the four tables by
hand (`verify.reference_of`) under the twin's own vector. A recipe that
raises is FAILED, a problem of the probe check PROBLEMS, a table the hand
calculation refuses REFUSED; at the end it counts the parts planted. For
the gate's seeds it also writes the log of the probes (visible, then twin,
as `study.generate` writes probes.jsonl) and compares it byte for byte with
the probes.jsonl of the study of the gate run of `379d35d`
(/root/gen-rest/g1b/scratch2/first). It ran under `python -m
specfirst.resources hold gen-robust3`. (The run on `379d35d` stopped at its
51st case on an error of the script itself, which took the scenario by the
kit's number, not modulo the ten scenarios; finding J19.)

```text
$ grep -E '^(log of|REFUSED|FAILED|PROBLEMS|cases|parts planted|gate logs|robust3 exit)' robust3.out  (REFUSED cut at 150 characters)
log of gen-1b-1 the same as in the gate run of 379d35d
log of gen-1b-2 the same as in the gate run of 379d35d
log of gen-1b-3 the same as in the gate run of 379d35d
log of gen-1b-4 the same as in the gate run of 379d35d
log of gen-1b-5 the same as in the gate run of 379d35d
log of gen-1b-6 the same as in the gate run of 379d35d
REFUSED gate gen-1b-7 tfl-demographics Race: Fisher's exact test: the table [[0, 1, 0, 0], [1, 6, 6, 4], [5, 10, 6, 4], [1, 0, 0, 0], [4, 1, 1, 2], [4
log of gen-1b-7 the same as in the gate run of 379d35d
log of gen-1b-8 the same as in the gate run of 379d35d
log of gen-1b-9 the same as in the gate run of 379d35d
log of gen-1b-10 the same as in the gate run of 379d35d
REFUSED gen-1b-v3 2 tfl-demographics Race: Fisher's exact test: the table [[2, 1, 1, 3], [7, 7, 7, 5], [5, 9, 11, 15], [1, 1, 1, 0], [2, 2, 2, 2], [31
REFUSED gen-1b-v3 5 tfl-demographics Age group: Fisher's exact test: the table [[13, 24, 30, 12], [3, 8, 4, 0], [13, 11, 21, 43], [3, 5, 4, 1]] is too
REFUSED gen-2c 2 tfl-demographics Race: Fisher's exact test: the table [[8, 6, 9, 18], [10, 12, 13, 9], [30, 50, 45, 53]] is too large for an exact su
REFUSED gen-rob 12 tfl-demographics Age group: Fisher's exact test: the table [[33, 10, 40, 22], [7, 3, 15, 7], [24, 54, 21, 15], [7, 1, 3, 4]] is too
REFUSED gen-rob 14 tfl-demographics Age group: Fisher's exact test: the table [[17, 27, 16, 19], [3, 5, 2, 8], [11, 15, 40, 17], [1, 5, 3, 1]] is too 
cases 70 failed 0 with problems 0 references refused 6
parts planted: {'category_with_zero_count@tfl-ae-soc-pt': 79, 'category_with_zero_count@tfl-demographics': 79, 'data_decimals_differ_from_stated@tfl-demographics': 75, 'statistic_at_rounding_half@tfl-ae-soc-pt': 75, 'statistic_at_rounding_half@tfl-demographics': 75, 'statistic_at_rounding_half@tfl-vitals-by-visit': 75}
gate logs the same: 10 of 10
robust3 exit 0
```

No recipe failed and no probe check found a problem. The parts counted are
458: 6 in each of the 70 twins (420) and the 38 of the visible data of the
gate's seeds (5, 2, 3, 3, 5, 6, 5, 6, 3 and 0 by seed, the run below); a
twin carries one line of a part at most, so each twin has all six. The 6
refusals are the exact Fisher test of the demographics table above
`exact.MAX_TABLES` (a line of the Limits; for the gate gen-2c,
docs/reports/gen-2c.md). The logs of the ten studies
of the gate are those of the run of `379d35d`, so the J17 change moves no
probe of them and the checks of that run below stand for `3e4ec01`.

The choices of the parts (an age a year or two from the drawn one, a pressure
a few units from it, a subject who withdraws before day 2, a test not done
at one visit) are per recommendation, pending SME review (decision 10).
They have no SME point of their own: the block SME-93 to SME-99 is full,
and base decides whether one is needed.

### J2: a total of the SME numbers

"ETHNIC NOT REPORTED: 6; 16" summed the twins wrongly; the section "Numbers
for SME-94 to SME-97" gives the counts again on the studies of `379d35d`,
all of them recomputed, with the output of the script that sums them.

### J3: the rows of REACHES in an m1 log

`probes.log` writes, for a study of the scope m1, per entry the row of
every table of REACHES_M1 that has one (entry, then table, then row;
`probes._reach_rows`), as the amendment of ADR-048 says, so the note of
pop.safety.rule is the m1 row's; a slice study keeps the slice's rows. The
test `test_an_m1_log_names_the_rows_of_its_tables`
(tests/unit/test_gen_parts.py) fails with the slice's rows in an m1 log.

### J4: ADR-048 and base's choice A

ADR-048 now ends with an amendment, proposed for base's approval: a slice
kit keeps its files byte for byte (decisions 1, 3 and 8 as amended);
`GENERATOR` stays "read-2b.1"; `GENERATOR_M1` is "gen-1b.1"; the one bump
of `GENERATOR` at the merge is gen-3b's.

### J5 to J10

- J5 (a logged probe found where it cannot separate its pair) and J8 (the
  bound of `plant_vitals._delta`): lines of the Limits below.
- J6: `_find_after_end` now checks that the last value lies inside the
  window of the follow-up visit under every window table that has it; the
  other weak finders are lines of the Limits.
- J7: plants for the two other roles of `only_unscheduled_predose_value`
  (`test_each_role_of_the_unscheduled_probe_is_missed_when_undone`) and the
  m1 branch of `gate.planted_probe_defects`
  (`test_the_gate_sees_a_log_without_the_parts`); the table-level checks
  that never decide are a line of the Limits.
- J9: `python -m specfirst.gen.smefacts --pilot` gives the pilot's facts
  for SME-94 to SME-96 (below), with the public source of each point or
  "no public source".
- J10: a line of the Limits.

## The findings of the second review (J11 to J16)

Pass 2 (docs/reports/gen-1b.review.md, on `ff13ecf`) found J1 and J3 to
J10 settled in the code, did not sign, and found:

- J11 (blocks): after a resized cell of the vital signs table that takes
  no half, the undo of `plant_vitals._rounding_half` rebound the set of
  problems `before` to a list of records, and the next cell raised a
  TypeError. The loop variable has its own name; the test
  `test_a_cell_given_a_size_that_takes_no_half_gets_its_values_back`
  refuses the first cell given a size (kit 3 of the set gen-1b-v3) and
  holds that its values come back and a later cell carries the half. With
  the old undo planted it fails with the TypeError.
- J12 (blocks) and J2: the numbers of SME-94 to SME-97 and the pilot's
  facts, from the commands themselves, below.
- J13: the hand calculation of a demographics table whose Fisher test is
  too large for an exact sum, a line of the Limits.
- J14: the recipe and the finder of the vital signs part compare the
  part's own cell, the mean of the table cut to its parameter and visit
  under both rules (`plant_vitals.mean_texts`), no longer the whole table.
  `test_a_cell_that_prints_alike_is_missed` gives a value of another
  column of the row one decimal more (relative_to_data), so that the
  part's cell prints alike; the finder reports it. With the finder planted
  not to compare the cell, the test fails.
- J15: a move of ages is kept only when no line planted before loses what
  it planted (`probes.lines_hold` after the move, in `_half_in_columns`,
  with the line of pvalue_below_display_limit put back when not).
  `test_a_move_that_loses_a_line_planted_before_is_passed_over` makes
  every check after the first report a lost line: no move is kept.
- J16: the "withdrawn" lever is not tried for a randomized set under
  randomized_with_postbaseline; `test_each_lever_is_taken_where_it_is_needed`
  holds which lever each resized kit takes (kit 9 of gen-1b: withdrawn;
  kits 3 and 10 of gen-1b-v3: a value left out, not evaluable). The
  wording of J3 above follows `probes._reach_rows`. (Kit 2 of gen-1b was
  taken out of the resized kits here for a wrong reason; see J17.)

Each plant is a pytest plugin of the session's scratch folder (not
committed) that puts the old code back in memory: the old undo of J11, a
`mean_texts` that never gives two equal texts (J14), no check after a move
(J15).

```text
$ pytest -q tests/unit/test_gen_parts.py
32 passed in 77.43s (0:01:17)
$ pytest -q -p plant_j11 tests/unit/test_gen_parts.py::test_a_cell_given_a_size_that_takes_no_half_gets_its_values_back
E   TypeError: unsupported operand type(s) for -: 'set' and 'list'
1 failed in 10.86s
$ pytest -q -p plant_j14 tests/unit/test_gen_parts.py::test_a_cell_that_prints_alike_is_missed
1 failed in 39.10s
$ pytest -q -p plant_j15 tests/unit/test_gen_parts.py::test_a_move_that_loses_a_line_planted_before_is_passed_over
1 failed in 9.43s
$ pytest -q tests/unit/test_gen_parts.py tests/unit/test_gen_plant_demog.py tests/unit/test_gen_plant_vitals.py tests/unit/test_gen_reference_vitals.py tests/unit/test_gen_reference_demog.py tests/unit/test_gen_probes.py tests/unit/test_gen_plant_socpt.py tests/unit/test_gen_scopes.py tests/unit/test_gen_reaches.py tests/unit/test_gen_smefacts.py tests/unit/test_gen_gate.py tests/unit/test_gen_gate2c.py tests/unit/test_gen_exact.py tests/unit/test_gen_conformance.py
370 passed in 690.47s (0:11:30)
```

## The findings of the third review (J17 to J19)

Pass 3 (docs/reports/gen-1b.review.md, on `67d9f0d`) found J11 to J16 and
J2 settled, J3 to J10 still settled, and did not sign:

- J17 (blocks): the change made for J14 let the vital signs part take a
  cell the planned table does not show as it stands before it gave a cell
  the table shows a size (`plant_vitals._rounding_half` tried
  `_resizable` only after every cell as it is), and the part's own cell
  printed apart where the kit's table did not. Kit 2 of gen-1b planted
  DIABP FOLLOW-UP, a visit the table does not show; its table prints alike
  under both rules of tfl.rounding.rule, while the probe check counted the
  pair met. At `ff13ecf` the kit left one value of DIABP WEEK 4 out. The
  report's reason for taking the kit out of the resized kits (the sparse
  row) was wrong: the sparse row lies on ETHNIC either way. The fix
  (`3e4ec01`): the part tries the cells the table shows, as they are and
  then given a size, before any cell it does not show; a cell a planned
  table does not show is taken only when that table prints apart under the
  two rules all the same (`plant_vitals.table_apart`, as `ff13ecf` held such
  a cell), and the finder reports a part there otherwise. When the study
  does not plan the table every cell is one it does not show, and the part
  sits in its own cell as before. Tests: kit 2 of gen-1b back among the
  resized kits, with the lever "dropped"
  (`test_each_lever_is_taken_where_it_is_needed`);
  `test_a_shown_cell_is_given_a_size_before_a_hidden_cell_is_taken`
  (its part in a cell the table shows, given a size); and
  `test_a_hidden_cell_of_a_table_that_prints_alike_is_missed` (planted as
  before the fix, the finder reports it). The plant `plant_j17` executes
  plant_vitals.py of `379d35d` over the module in memory; each of the three
  fails on it.
- J18: the reason given for 3669 subjects a build; corrected in "The
  checks of the gate run again" below (no line of the ten studies carries
  `resized`: `grep -c '"resized"'` gives 0 for each probes.jsonl of
  /root/gen-rest/g1b/scratch2/first).
- J19: the walk sizes of kits 2 and 5 of gen-1b-v3 were swapped in the
  Limits (corrected); the output of test_gen_smefacts.py was an old one
  (run again below); the robustness run had stopped at its 51st case
  (run again on `3e4ec01`, all 70 designs, under J1 above).

```text
$ pytest -q tests/unit/test_gen_parts.py
34 passed in 215.71s (0:03:35)
$ pytest -q -p plant_j17 tests/unit/test_gen_parts.py::test_a_shown_cell_is_given_a_size_before_a_hidden_cell_is_taken
tests/unit/test_gen_parts.py:551: assert (False)
1 failed in 68.82s (0:01:08)
$ pytest -q -p plant_j17 tests/unit/test_gen_parts.py::test_a_hidden_cell_of_a_table_that_prints_alike_is_missed
tests/unit/test_gen_parts.py:565: assert False
1 failed in 51.14s
$ pytest -q -p plant_j17 tests/unit/test_gen_parts.py::test_each_lever_is_taken_where_it_is_needed
tests/unit/test_gen_parts.py:480: AssertionError: assert {('gen-1b', 9...ot_evaluable'} == {('gen-1b', 2...ot_evaluable'}
1 failed in 58.36s
```

The unit tests of the gen files that the parts reach, on `3e4ec01`:

```text
$ ruff check src/specfirst/gen tests/unit
All checks passed!
$ pytest -q tests/unit/test_gen_parts.py tests/unit/test_gen_plant_demog.py tests/unit/test_gen_plant_vitals.py tests/unit/test_gen_reference_vitals.py tests/unit/test_gen_reference_demog.py tests/unit/test_gen_probes.py tests/unit/test_gen_plant_socpt.py tests/unit/test_gen_scopes.py tests/unit/test_gen_reaches.py tests/unit/test_gen_smefacts.py tests/unit/test_gen_gate.py tests/unit/test_gen_gate2c.py tests/unit/test_gen_exact.py tests/unit/test_gen_conformance.py
372 passed in 915.32s (0:15:15)
```

## The fourth review: signed (J20, J21)

Pass 4 (docs/reports/gen-1b.review.md, on `a3b28cf`) signed: J17 to J19
settled, nothing J1 to J16 settled moved. Its two findings do not block
and are answered as it asks: J20, the docstring of
`plant_vitals.table_apart` says that nothing compares a cell a planned
table does not show when that table cannot be calculated (not met with
catalog@3; P2 refuses such a kit); J21, the robustness block under J1 is
in the order its command prints the lines of robust3.out.

## The checks of the gate run again (379d35d, 2026-12-12)

The same script as at `c0eca9d` (`gate.determinism_check`,
`gate.core_check`, `gate.terms_check`, `gate.probes_check` on
`gate.M1_SEEDS`), on the tree of `379d35d`, after the robustness run in
the same hold (`python -m specfirst.resources hold gen-robust-dry`, slot 1
after 14 minutes of waiting), exit 0. The studies and the reports of CORE
are kept outside the checkout (/root/gen-rest/g1b/scratch2,
/root/gen-rest/g1b/core2). Below each seed's line the script also prints
the columns each part was planted for; those lines are left out here.

```text
== identical hashes
planted defect: a build with another time stamp differs in 25 files, for example inputs/data/sdtm/ae.json: the hashes differ
planted defect: a study whose manifest alone differs: study.json: the hashes differ
planted defect: a build that depends on the hash seed of its process, made by two processes: differs in 25 files
10 seeds, each generated twice, by this process and by a process of its own (hash seed 1, time zone Pacific/Kiritimati, locale C, its own working folder): 510 files and 3669 subjects per build, the manifests included, catalog specfirst-m1 3
identical hashes: 0 problems
== identical hashes: pass
== CDISC CORE
CORE lock /run/lock/specfirst-core.lock: taken
CDISC CORE v1.0.0 at f3282a0d870b, SDTMIG V3.4, Define-XML 2.1.0, terminology sdtmct-2025-09-26; explained findings: core_findings.yaml, 18 entries
planted defect: two events of one subject with the same AESEQ: reported by CORE and unexplained: CORE-000544 AE (issue reported, 2 issues, SFRUYQ7X-10 (...)
planted defect: an actual arm that no probe planted: reported by CORE and unexplained: CORE-000655 DM (issue reported, 2 issues, SFRUYQ7X-101-032, SFR (...)
21 reports of CORE are kept in core2/ beside this log
seed gen-1b-1 visible: 562 rules (323 passed, 191 not applicable, 10 with issues, 38 not executable); 86 findings, 0 unexplained
seed gen-1b-1 twin   : 562 rules (315 passed, 191 not applicable, 18 with issues, 38 not executable); 94 findings, 0 unexplained
(... the other 18 datasets: 86 to 94 findings each, 0 unexplained)
findings by explanation, over all runs:
    660  engine-invalid-operator (cannot_run)
    280  engine-unknown-rule-type (cannot_run)
    120  engine-unknown-operation (cannot_run)
     40  engine-unsupported-attribute (cannot_run)
    180  engine-join-type (cannot_run)
     40  engine-list-startswith (cannot_run)
    220  split-dataset-name (dataset)
     20  sv-has-no-sequence-number (repeated_key)
     20  no-findings-about-domain (every_record)
     20  treatment-emergence-is-a-decision (every_record)
     20  trial-design-domains-not-in-the-study (every_record)
     20  define-xml-not-seen-by-the-rule (every_record)
     40  invented-drug-has-no-code (study)
     16  probe-randomized-never-dosed (probe)
     56  probe-dosed-but-not-randomized (probe)
     16  probe-first-exposure-date-differs (probe)
     34  probe-actual-arm-differs (probe)
     30  probe-event-after-end-of-study (probe)
every report names the datasets handed over with their numbers of records, Define-XML 2.1.0 and the terminology sdtmct-2025-09-26
CORE on 20 datasets (10 seeds, visible and twin): no unexplained finding; the pinned source is unchanged
== CDISC CORE: pass
== controlled terms
CT package sdtmct-2025-09-26 of the pinned CORE: 1181 codelists
planted defect: SEX = X and AESEV = TERRIBLE are reported: DM.SEX = 'X' SFRUYQ7X-101-001: not a term of SEX
planted defect: a milestone term in a disposition event, COUNTRY = XXX and AEREL = MAYBE are reported: DS.DSDECOD = 'RANDOMIZED' SFRUYQ7X-101-001 of a (...)
planted defect: another code for SEX F in the package: SEX: 'F' is C00000 in the package, C16576 here
103 terms of 22 codelists and the trial summary parameters agree with the package; 1088203 values of controlled variables in 20 datasets checked, the country codes and the codelists of each study included: 0 problems
== controlled terms: pass
== probes
planted defect: no unit, so no decision of the study to check: nothing to check: 0 decisions apply, 0 pairs of alternatives
planted defect: the records of a logged probe are removed from the data: 2 problems, for example: ae.teae.start: at_or_after_first_dose_time and by_ti (...)
planted defect: a probe is left out of the log: probe two_disposition_events: the twin does not carry it
planted defect: one serious event less in the calibrated column: probe statistic_at_rounding_half: column 'Placebo': the data give 32, 25 and 0 subjec (...)
planted defect: the events of the term at the display threshold are removed: probe term_at_display_threshold: Slow heart rate: 0 subjects in 'High Dos (...)
planted defect: the parts of the probes for one table are left out of the log: 6 problems, for example: tfl.rounding.rule (tfl-demographics): no probe (...)
seed gen-1b-1: 62 decisions apply, 100 pairs of alternatives; twin: 55 of 55 probes logged and found in the data, and 6 parts of a probe for one table; visible: 25 probes logged and found, and 5 parts of a probe for one table; 0 problems
(... seeds 2 to 10: 62 or 63 decisions apply, 100 or 109 pairs; twin 55 of 55 or 57 of 57 probes and 6 parts; 0 problems each)
units: mod-treatment, mod-populations, mod-demographics, mod-ae-emergence, mod-bds-visits, tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit
not plantable: two_positions_at_one_time_point_in_one_visit: refused by the verifications of both alternatives of bds.timepoint.handling (catalog@3: one-position-per-parameter-and-visit, one-position-per-parameter-time-point-and-visit)
== probes: pass
results {'identical hashes': True, 'CDISC CORE': True, 'controlled terms': True, 'probes': True}
```

What changed since `c0eca9d`: the probe check counts by (entry, table), so
62 or 63 decisions apply with 100 or 109 pairs (44 or 45 and 76 or 79
before), and each twin carries the 6 parts of a probe for one table; the
log of the twin no longer counts 57 of 55 probes. The 46 subjects more a
build (3669, 3623 before) came with the parts of `bdd2965` and the choices
of the recipes that moved with them, not with the levers: no line of the
ten studies carries `resized` (finding J18); the levers are reached by the
unit tests and the robustness run. UNKNOWN (C17998) in the codelists of
RACE and of ETHNIC are the two terms more (103). A new planted defect of
the probe check leaves the parts out of an m1 log and is seen. CORE needs
the same 18 entries of `core_findings.yaml`, none spare and none missing.

## Numbers for SME-94 to SME-97

ADR-048, decision 10: where catalog@3 and SDTMIG v3.4 leave a choice to the
generator, it takes the recommended option, pending SME review. The counts
come from `specfirst.gen.smefacts` on the ten studies of the gate written
by the run of the gate's checks on `379d35d` (above, in "The checks of the
gate run again"), all recomputed (findings J2 and J12):

```text
$ python -m specfirst.gen.smefacts --gen-1b /root/gen-rest/g1b/scratch2/first
SME-94 gen-1b-1 twin: at a time point: 1 AFTER LYING DOWN FOR 5 MINUTES SUPINE: 6625; 2 AFTER STANDING FOR 1 MINUTE STANDING: 2; 0 in another position than their time point's; 1 subjects measured at a later time point; the other tests: 4772 without a position
SME-95 gen-1b-1 twin: 3 unscheduled visits of 3 subjects (VISITNUM 1.1, 2.1, 13.1), 0 named otherwise than UNSCHEDULED and the number, 3 VS records; the probes that planted their subjects: only_unscheduled_predose_value 2, unscheduled_record_inside_window 1
SME-96 gen-1b-1 twin: collected at V1; 176 records, 175 equal to the weight over the square of the height at the visit, 1 not (the probes that planted their subjects: collected_bmi_differs_from_derived 1), 0 without a weight or a height at the visit (none); values 14.5 to 46.5 kg/m2
SME-97 gen-1b-1 twin: 176 subjects; without a race 1 (1 planted by missing_characteristic_value); ETHNIC NOT REPORTED 0; without a sex 0
(... one line per point, seed and dataset: 80 lines; then SME-98 and SME-99)
```

Totals over the ten seeds (visible; twin), summed from the 80 lines by a
script of the session's scratch folder (`smetotals.py`, not committed) on a
copy of the output above (/root/gen-rest/g1b/sme2.txt):

```text
$ python smetotals.py sme2.txt
tp1: 36103; 46956
other position: 0; 0
later tp subjects: 4; 10
no position: 21184; 28003
unscheduled visits: 23; 36
named otherwise: 0; 0
unscheduled VS: 38; 58
datasets with unscheduled 1+: 9; 10
max unscheduled a dataset: 4; 4
bmi records: 1615; 2054
bmi equal: 1607; 2038
bmi not: 5; 10
bmi without: 3; 6
subjects: 1615; 2054
without race: 6; 13
race planted: 6; 13
ethnic not reported: 6; 17
without sex: 0; 0
max without race a dataset: 2; 3
tp2: 6; 15
datasets with unscheduled 0: 1; 0
unscheduled numbers: ['1.1', '2.1', '3.1', '5.1', '7.1', '13.1'] ; ['1.1', '2.1', '3.1', '5.1', '7.1', '13.1']
bmi range: 10.5 to 60.5; 7.8 to 56.5
```

- SME-94, time points and positions (`terms.VS_TIMEPOINTS`: 1 "AFTER
  LYING DOWN FOR 5 MINUTES", SUPINE; 2 "AFTER STANDING FOR 1 MINUTE",
  STANDING; the names and positions of CDISC's public pilot study). Records
  of blood pressure and pulse at time point 1: 36103; 46956. At time point
  2: 6; 15, one subject per dataset where a probe planted it (the twin in
  every seed, the visible data in 4 of 10). In another position than their
  time point's: 0; 0. The other tests (weight, height, temperature, BMI)
  have no position. The pilot (below) numbers its time points 815, 816
  and 817 (the third "AFTER STANDING FOR 3 MINUTES", STANDING), with
  VSTPTREF "PATIENT SUPINE" or "PATIENT STANDING" and VSELTM PT5M, PT1M or
  PT3M; the generator numbers the two it writes 1 and 2 and writes neither
  VSTPTREF nor VSELTM (both permissible in SDTMIG v3.4 VS). Whether a study
  numbers its time points so, and whether it needs the reference and the
  elapsed time, is the question of SME-94.
- SME-95, unscheduled visits (VISITNUM the planned visit before it plus
  0.1, VISIT "UNSCHEDULED" and that number, SVUPDES "Unscheduled visit", no
  VISITDY; `plant_vitals._unscheduled`). Visits: 23; 36 (0 to 4 a dataset),
  numbers 1.1, 2.1, 3.1, 5.1, 7.1 and 13.1; named otherwise: 0; 0; VS
  records at them: 38; 58. Only probes write them
  (`only_unscheduled_predose_value`, `unscheduled_record_inside_window`,
  `postbaseline_value_but_visit_missed`); the base process has none. The
  pilot (below) has 863 visits of a fractional number, 122 of them named
  "UNSCHEDULED" and the number, with 16 numbers from 1.1 to 13.1 (the
  planned visit before it plus 0.1, 0.2 or 0.3), as the generator names
  them; the others are planned visits with a fractional number (3.5 AMBUL
  ECG PLACEMENT, 8.1 WEEK 10 (T), 9.1 WEEK 14 (T), 10.1 WEEK 18 (T), 11.1
  WEEK 22 (T)), and its SV has no SVUPDES (SDTMIG v3.4 SV makes it
  permissible: "Description of Unplanned Visit"). Of its 2070 VS records
  at fractional visits, 10 are at an unscheduled visit. No public source
  says how studies number unscheduled visits in general.
- SME-96, the body mass index (collected at screening in every m1 design,
  the weight over the square of the height of that visit at one decimal).
  Records: 1615; 2054, one per subject. Equal to the weight and height of
  the visit: 1607; 2038. Not equal: 5; 10, each a subject of
  `collected_bmi_differs_from_derived`, which plants the difference. No
  weight or height at the visit: 3; 6, each a subject of
  `baseline_value_of_other_test_only`. Values from 7.8 to 60.5 kg/m2
  (below). The pilot collects no body mass index (0 VS records of BMI;
  weight and height, the height at screening, and BMIBL derived in its
  ADSL); CDISC CT has the test (VSTESTCD BMI, C16358, in the pinned package
  sdtmct-2025-09-26), so a collected value follows SDTMIG v3.4. No public
  source says how often a study collects it rather than derives it; that
  is the question of SME-96, which the probe
  `collected_bmi_differs_from_derived` needs answered either way.
- SME-97, a categorical characteristic without a value (`plant_demog.
  _missing_value`: RACE null, an Expected variable of DM, rather than NOT
  REPORTED or UNKNOWN). Subjects without a race: 6; 13, every one planted
  by `missing_characteristic_value` (0 to 3 a dataset). ETHNIC NOT
  REPORTED: 6; 17, the value of the sparse row (`plant_demog._SPARSE_VALUES`,
  2 or 3 subjects where it is planted on ETHNIC: 8 twins of 10 now, as the
  row passes over a race table near the bound of the exact test), not a
  missing value. Without a sex: 0; 0.

The pilot's facts come from the public CDISC pilot kit (`cdiscpilot01`,
its SDTM from the fetch cache, read in place):

```text
$ python -m specfirst.gen.smefacts --pilot
SME-94 cdiscpilot01: at a time point: 815 AFTER LYING DOWN FOR 5 MINUTES SUPINE VSTPTREF PATIENT SUPINE VSELTM PT5M: 8208; 816 AFTER STANDING FOR 1 MINUTE STANDING VSTPTREF PATIENT STANDING VSELTM PT1M: 8204; 817 AFTER STANDING FOR 3 MINUTES STANDING VSTPTREF PATIENT STANDING VSELTM PT3M: 8207
SME-95 cdiscpilot01: 863 visits of a fractional number, 122 named UNSCHEDULED and the number (1.1, 1.2, 1.3, 3.1, 4.1, 4.2, 5.1, 6.1, 7.1, 8.2, 9.2, 9.3, 10.2, 11.2, 12.1, 13.1); the others: 3.5 AMBUL ECG PLACEMENT: 208; 8.1 WEEK 10 (T): 156; 9.1 WEEK 14 (T): 141; 10.1 WEEK 18 (T): 124; 11.1 WEEK 22 (T): 112; VS records at them: 2070, 10 at an unscheduled visit; SV has SVUPDES: no
SME-96 cdiscpilot01: 0 VS records of BMI
```

The unit tests of `specfirst.gen.smefacts` hold each count on rows made by
hand and plant what it counts (a record in another time point's position,
an unscheduled visit named otherwise, a body mass index that is not the
weight over the square of the height, a subject without a race that no probe
planted; and the pilot's lines of `--pilot`), run again on `3e4ec01`
(finding J19):

```text
$ pytest -q tests/unit/test_gen_smefacts.py
9 passed in 3.37s
```

## Limits

- CORE 1.0.0 cannot execute four of its rules on VS (CORE-002061,
  CORE-002101, CORE-002120, CORE-002121; the entries `engine-*` of
  `core_findings.yaml`, which hold for every domain). What they check is not
  checked on the generated VS.
- The body mass index is derived from a weight and a height that the subject
  process draws apart (`terms.VITAL_SIGNS`: weight 78 kg, SD 14; height 170
  cm, SD 9), so it spreads from 7.8 to 60.5 kg/m2, wider than an adult
  population. PLAN.md section 6.8 asks for decision coverage, not clinical
  realism, and the draws are those of the slice, whose kits keep their
  bytes (decision 1); a correlated draw would be a new child stream, for a
  later part.
- `two_positions_at_one_time_point_in_one_visit` cannot be planted
  (`probes.NOT_PLANTABLE`, decision 4): both alternatives of
  `bds.timepoint.handling` refuse such data. It goes to base for the std
  track.
- A logged probe can be found where its pair is not told apart by it in
  the kit's table (finding J5 of the first review): `sparse_categorical_row`
  planted on ETHNIC when the kit's rows leave ETHNIC out (the pair of
  `tfl.pvalue.method` is then told apart by the p-values of the rows the
  table shows, with or without the probe's subjects);
  `term_order_differs_between_columns` logged `separable: False` with no
  subjects when the sort column pools every treatment column (not met in
  the ten twins; `soc_frequency_order_not_alphabetical` claims the same
  pair); the structural probes (`output_shape`,
  `end_of_treatment_visit_shown`, `pvalue_column_shown`), found on any
  data, on which every pair of `tfl.pvalue.format` and the pair
  (last_on_treatment_value, none) of `bds.eot.record` rest. The gate gen-1b
  counts these as met; P4 of gen-2c checks each pair on the kit's own
  tables. Likewise `category_with_zero_count@tfl-demographics` planted on
  ETHNIC when the table shows neither ETHNIC nor unpooled races: the pair
  of `tfl.percent.format` then rests on the zeros the base data give.
- Finders weaker than the catalog text (finding J6): `_find_ages`,
  `_find_races`, `_find_weight` and `_find_collected` do not check that the
  subject stands in a column of the kit's analysis set (every one does in
  the ten twins); `term_frequency_order_not_alphabetical` holds the order
  in the highest dose's column, the sort column and the total, not in every
  arm; `category_with_zero_count@tfl-ae-soc-pt` plants no arm whose size
  makes the percentage a fraction (`varies: decimals`), nor does the part
  for the demographics table; the planted body mass index of
  `derived_bmi_with_more_decimals` is the largest when it is planted, and
  a later recipe may add a larger one (39.4965 behind 40.2 in gen-1b-5),
  so the finder holds its first dropped digit only (the docstring says
  so). `_find_after_end` now checks the window of the follow-up visit
  (below).
- Gaps of R5 (finding J7): the checks of the whole table in
  `_find_collected` and `_find_bmi_decimals` never decide on the ten twins
  (the table differs with the planted subject removed) and no plant
  covers them; `test_every_pair_a_probe_claims_shows_different_cells_by_hand`
  passes for 7 of its 8 probes with the probe's subjects removed (the base
  data separate those pairs), so the R5 of those recipes rests on the
  finders' plants per subject. The two other roles of
  `only_unscheduled_predose_value` and the m1 branch of
  `gate.planted_probe_defects` now have plants (below).
- `plant_vitals._delta` (finding J8) takes a fifth of the arm's size plus
  40 so that the mean of a column moves by at least 0.2; nothing holds
  that bound for the column the table shows (its analysis set and
  grouping, with subjects planted later), and the finders check the
  difference of the values, not the move of the mean. On the ten twins the
  smallest ratio is 0.229 by arm and 0.234 by the table's column, none
  below 0.2.
- The hand calculation of the demographics table stops where the exact
  Fisher test of a categorical row would walk more than
  `exact.MAX_TABLES` (2,000,000) partial tables (decision 5): gen-1b-7's
  race table (6 by 4) needs 31,229,288 (26,206,328 at `c0eca9d`, before
  the parts), and kit 2 of the set gen-1b would have needed 2,456,325 for
  RACEGR1 with the sparse row on it. A kit of such a design whose
  `tfl.tests.include` is anova_fisher is not written (P2: "the reference
  cannot be calculated"). The gate gen-1b does not calculate the tables;
  the finder of the demographics part compares its own cell, which needs
  no p-value (the second review cut gen-1b-7's table to the AGE row to
  see it apart). `sparse_categorical_row` passes over a row whose walk is
  above a quarter of the bound (`plant_demog._SPARSE_WALK`), so that the
  subjects later recipes add do not carry it over. The robustness run
  (above, under J1) finds such designs: besides gen-1b-7, kits 2 and 5 of
  the set gen-1b-v3 (Race, 2.8 billion partial tables; Age group, 88
  million), kits 12 and 14 of the set gen-rob (Age group, 1.0 billion and
  94 million) and kit 2 of gen-2c, the seed of the gate gen-2c (Race, 5.2
  million): 6 of 70 m1 designs on `3e4ec01` (4 of the first 50). The kit
  writer draws such a design again (ADR-048, the amendment of gen-2c,
  approved by base on 2026-12-12; docs/reports/gen-2c.md); the gate
  gen-1b's studies are not kits and keep theirs.
- EPOCH on the first dose date is decided by date (finding J10;
  `sdtm.epoch_of`, SE by date): untimed records of that date carry EPOCH
  TREATMENT and VSLOBXFL Y, while in m1 the flag compares times. The slice
  does the same; a point for the SME and std tracks, not a change here.

## Still to come

The gate gen-1b on a clean clone after the merge of gen-3b (one
`GENERATOR`, "gen-1b.1"), with the counts above again on its studies; the
gates that use kits of the seed `gen-2a`; the review (R7).
