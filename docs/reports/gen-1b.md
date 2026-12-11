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

## Numbers for SME-94 to SME-97

ADR-048, decision 10: where catalog@3 and SDTMIG v3.4 leave a choice to the
generator, it takes the recommended option, pending SME review. The counts
come from `specfirst.gen.smefacts` on the ten studies of the gate (those of
the run above, written by `gate.generate_all` at `c0eca9d`; the generator
has not changed since):

```text
$ python -m specfirst.gen.smefacts --gen-1b /root/gen-rest/g1b/scratch/first
SME-94 gen-1b-1 twin: at a time point: 1 AFTER LYING DOWN FOR 5 MINUTES SUPINE: 6580; 2 AFTER STANDING FOR 1 MINUTE STANDING: 2; 0 in another position than their time point's; 1 subjects measured at a later time point; the other tests: 4740 without a position
SME-95 gen-1b-1 twin: 3 unscheduled visits of 3 subjects (VISITNUM 1.1, 2.1, 13.1), 0 named otherwise than UNSCHEDULED and the number, 3 VS records; the probes that planted their subjects: only_unscheduled_predose_value 2, unscheduled_record_inside_window 1
SME-96 gen-1b-1 twin: collected at V1; 175 records, 174 equal to the weight over the square of the height at the visit, 1 not (the probes that planted their subjects: collected_bmi_differs_from_derived 1), 0 without a weight or a height at the visit (none); values 14.5 to 46.5 kg/m2
SME-97 gen-1b-1 twin: 175 subjects; without a race 1 (1 planted by missing_characteristic_value); ETHNIC NOT REPORTED 0; without a sex 0
(... one line per point, seed and dataset: 80 lines)
```

Totals over the ten seeds (visible; twin), summed from the 80 lines:

- SME-94, time points and positions (`terms.VS_TIMEPOINTS`: 1 "AFTER
  LYING DOWN FOR 5 MINUTES", SUPINE; 2 "AFTER STANDING FOR 1 MINUTE",
  STANDING; the names and positions of CDISC's public pilot study). Records
  of blood pressure and pulse at time point 1: 35821; 46176. At time point
  2: 6; 15, one subject per dataset where a probe planted it (the twin in
  every seed, the visible data in 4 of 10). In another position than their
  time point's: 0; 0. The other tests (weight, height, temperature, BMI)
  have no position.
- SME-95, unscheduled visits (VISITNUM the planned visit before it plus
  0.1, VISIT "UNSCHEDULED" and that number, SVUPDES "Unscheduled visit", no
  VISITDY; `plant_vitals._unscheduled`). Visits: 23; 36 (0 to 4 a dataset),
  numbers 1.1, 2.1, 3.1, 5.1, 7.1 and 13.1; named otherwise: 0; 0; VS
  records at them: 38; 58. Only probes write them
  (`only_unscheduled_predose_value`, `unscheduled_record_inside_window`,
  `postbaseline_value_but_visit_missed`); the base process has none.
- SME-96, the body mass index (collected at screening in every m1 design,
  the weight over the square of the height of that visit at one decimal).
  Records: 1604; 2019, one per subject. Equal to the weight and height of
  the visit: 1596; 2003. Not equal: 5; 10, each a subject of
  `collected_bmi_differs_from_derived`, which plants the difference. No
  weight or height at the visit: 3; 6, each a subject of
  `baseline_value_of_other_test_only`. Values from 7.8 to 60.5 kg/m2
  (below).
- SME-97, a categorical characteristic without a value (`plant_demog.
  _missing_value`: RACE null, an Expected variable of DM, rather than NOT
  REPORTED or UNKNOWN). Subjects without a race: 6; 13, every one planted
  by `missing_characteristic_value` (0 to 3 a dataset). ETHNIC NOT
  REPORTED: 6; 16, the value of the sparse row (`plant_demog._SPARSE_VALUES`),
  not a missing value. Without a sex: 0; 0.

The unit tests of `specfirst.gen.smefacts` hold each count on rows made by
hand and plant what it counts (a record in another time point's position,
an unscheduled visit named otherwise, a body mass index that is not the
weight over the square of the height, a subject without a race that no probe
planted):

```text
$ pytest -q tests/unit/test_gen_smefacts.py
8 passed in 4.27s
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

## Still to come

The gate gen-1b on a clean clone after the merge of gen-3b (one
`GENERATOR`, "gen-1b.1"), with the counts above again on its studies; the
gates that use kits of the seed `gen-2a`; the review (R7).
