# std-2d: the identifiability matrix of the pilot on the frozen version 3 (ADR-027)

Work package std-2 (PLAN.md section 13.4), track std, its last part
(ADR-025, decision 1: "std-2d, the matrix on the frozen version 3, whose
report carries the gate statement of PLAN.md"). std-2a held the pilot's
records by result, std-2b rebuilt an edit from a gold build, std-2c moved
the standard and the pilot to version 3 and froze it. std-2d makes the
identifiability matrix of the pilot's own vector on its SDTM, writes the
class of every catalog record into the record (`separation`, ADR-024
decision 2g, with `identifiable`), and gives std-2 its gate.

No frozen version changed. The changes of `standard/schemas/` are two
sentences of the record schema, each approved by the owner: the
record-level description of `evidence` (2026-12-06, "The owner's sentence
and the kept dry run") and, after the merge, the description of
`separation` (2026-12-07, "The owner's second sentence").

## The gate statement of PLAN.md

PLAN.md section 13.4, std-2: "for every pilot decision the catalog
covers, the compiled fragment leaves the ADaM unchanged. The matrix is
reproducible. The report states how many decisions are separated and how
many are unseparated on the pilot data, with one worked example of each."

- By result: every catalog record of the pilot whose fragment writes into
  ADaM (17 records, in 12 groups) leaves every ADaM dataset unchanged,
  group by group and all 17 at once, over version 3; a second check gives
  the same report (the check "by result" of the gate, below). The other 31
  catalog records of the pilot write no ADaM: 28 are table records, 2 lie
  outside the ADaM the build makes and 1 has no ADaM (std-2a's classes).
- Reproducible: the matrix made with every other value rebuilt from the
  gold build, and made again by a new machine with every value built in
  full (137 builds), are the same bytes: SHA-256
  `c9de2262198d600eeafc215e7058e2b27df712765d4622732934f15d98db6b45`
  (the checks "matrix" and "reproducible" of the gate on a clean clone
  of `7c9de22`, below).
- How many: of the pilot's 48 catalog records, **28 are separated and 20
  are not** (PLAN.md section 4.7: a decision of any class other than
  separated is not counted as proven): 12 unseparated, 2 separated at
  dataset level only, 6 inert. Of the 28, 25 are separated by a value
  that changes a printed output and 3 only by values that cannot be built
  on the pilot (below, "Separated by a value that cannot be built"). Over
  the whole vector (56 decisions: the 48 records and 8 house defaults
  that fill it), 29 are separated, 12 unseparated, 3 separated at dataset
  level only and 12 inert.
- One worked example of each: `demo.age.groups` (separated) and
  `ae.teae.end` (unseparated), below.

## The matrix

`specfirst gen separate cdiscpilot01 --vector own` (ADR-027): the pilot's
own vector (ADR-026, decision 1) over the pair of its manifest
(`catalog@3`, `open-default@3`, frozen) on the pilot's SDTM; every other
value of every decision tried, rebuilt from the gold build; the outputs
the vector builds are Out_DM, Out_AESUM and Out_AESOCPT. The matrix is
build/separation/cdiscpilot01-own.json (not committed: it is made again by
every gate; its SHA-256 is above). Per value it keeps the level (ADR-019:
fails, outputs, results, adam, none), the counts, which outputs read it,
and, new in std-2d, the changed ADaM columns and printed cells by name
(`changed`, PLAN.md section 6.5's "with the cells that change").

| | separated | unseparated | dataset only | inert | all |
| --- | --- | --- | --- | --- | --- |
| the pilot's catalog records | 28 | 12 | 2 | 6 | 48 |
| the house defaults of the vector | 1 | 0 | 1 | 6 | 8 |
| the vector | 29 | 12 | 3 | 12 | 56 |

`identifiable` (ADR-019, decision 4): `separated` for 28 records,
`unseparated` for 20. The values tried, 136 in all (137 builds with
gold), by level: fails 4,
outputs 79, results 2, adam 31, none 20. Problems of the matrix: 0. The 8
custom records of the pilot's safety records and the 18 of its efficacy
records have no other value in the catalog and are not in the matrix; they
carry neither field (the gate holds that too).

The 8 house defaults: `demo.baseline.record` (mod-demographics, dataset
only), `tfl.decimals.rule` (tfl-demographics, separated), and inert
`bds.baseline.rule`, `bds.window.table`, `bds.window.tiebreak`,
`bds.unscheduled.use`, `bds.eot.record` (mod-bds-visits) and
`tfl.output.include` (tfl-vitals-by-visit).

### The records by class

Separated (28; every value tried changes an output or cannot be built):

| Record | Unit | Gold | Values | Levels |
| --- | --- | --- | --- | --- |
| `trt.planned.source` | mod-treatment | dm_arm | 2 | fails 2 |
| `trt.actual.source` | mod-treatment | same_as_planned | 2 | outputs 2 |
| `demo.age.groups` | mod-demographics | lt65_65to80_gt80 | 4 | outputs 4 |
| `demo.race.pooling` | mod-demographics | not_pooled | 2 | outputs 2 |
| `ae.teae.no_start` | mod-ae-emergence | not_emergent | 1 | outputs 1 |
| `ae.related.values` | mod-ae-emergence | stated_list | 4 | outputs 4 |
| `bds.timepoint.handling` | mod-bds-visits | per_timepoint | 1 | fails 1 |
| `tfl.output.include` x3 | tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt | included | 1 each | outputs |
| `tfl.population` x3 | the same three | safety | 2 each | outputs |
| `tfl.columns.total` x3 | the same three | none | 3 each | outputs |
| `tfl.percent.format` x3 | the same three | one_decimal_always | 4 each | outputs |
| `tfl.quantile.definition` | tfl-demographics | sas5 | 1 | outputs 1 |
| `tfl.pvalue.format` | tfl-demographics | four_decimals | 1 | outputs 1 |
| `tfl.demog.rows` | tfl-demographics | stated_list | 9 | outputs 9 |
| `tfl.demog.stats` | tfl-demographics | with_quartiles | 1 | outputs 1 |
| `tfl.tests.include` | tfl-demographics | anova_chisq | 2 | outputs 2 |
| `tfl.ae.summary.rows` | tfl-ae-summary | stated_rows | 12 | outputs 12 |
| `tfl.ae.socpt.sort` | tfl-ae-soc-pt | alphabetical | 3 | outputs 3 |
| `tfl.ae.socpt.threshold` | tfl-ae-soc-pt | none | 2 | outputs 2 |
| `tfl.ae.socpt.counts` | tfl-ae-soc-pt | subjects | 1 | fails 1 |

Unseparated (12; a value gives the same ADaM, results and outputs as
gold on the pilot's data):

| Record | Unit | Gold | Reproduced by |
| --- | --- | --- | --- |
| `trt.start.source` | mod-treatment | first_ex_record | dm_rfxstdtc, first_ex_with_dose |
| `trt.date.imputation` | mod-treatment | first_day_of_month | not_completed |
| `pop.safety.rule` | mod-populations | randomized_and_dosed | at_least_one_dose |
| `ae.start.imputation` | mod-ae-emergence | first_of_month | first_of_month_not_before_first_dose |
| `ae.teae.start` | mod-ae-emergence | on_or_after_first_dose_date | at_or_after_first_dose_time, by_time_when_collected |
| `ae.teae.end` | mod-ae-emergence | no_end | last_dose_plus_days(days=30) |
| `tfl.columns.arms` x3 | tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt | ascending_dose_placebo_first | protocol_order |
| `tfl.rounding.rule` x3 | the same three | half_away_from_zero | half_even |

Separated at dataset level only (2; a value changes the results, not the
printed outputs): `pop.safety.grouping` (mod-populations, gold `actual`,
the value `planned`) and `tfl.denominator` (tfl-demographics, gold
`analysis_set_per_column`, the value `subjects_with_data`).

Inert (6; no output reads what the decision sets, under any value tried):
`trt.end.source`, `date.studyday.origin` (mod-treatment),
`pop.randomized.rule`, `pop.efficacy.rule`, `disp.status.record`
(mod-populations), `demo.bmi.rule` (mod-demographics). Their values change
ADaM (level adam) except `date.studyday.origin`'s `dm_rfstdtc` (none): the
three tables of the vector do not read the treatment end, the randomized
or efficacy flags, the disposition status or BMI.

### Separated by a value that cannot be built

ADR-019 counts a value that cannot be built (level `fails`) as one that
the outputs tell apart: the build stops. Three records are separated only
by such values:

- `trt.planned.source`: both other values are `dm_armcd_map` with the
  catalog's example maps (codes A and B; PBO, LOW and HIGH); the pilot's
  ARMCD has other codes, so no subject gets a planned arm and the grouping
  of the tables has no value. A map with the pilot's own codes was not
  tried; it may reproduce gold.
- `bds.timepoint.handling`: `one_per_visit` is refused by the fragment's
  own range check on the pilot's ADVS, which has several time points a
  visit.
- `tfl.ae.socpt.counts`: `subjects_and_events` needs the operation
  `Mth_EventCount_n`, which the method registry does not bind.

The gate counts them as separated (ADR-019, unchanged); the count without
them is 25. The matrix's reason says so (after the review, F4): "no value
tried can be built: each stops the build" for these three, and "every
value tried changes the outputs or cannot be built" for a decision where
some values fail. For `bds.timepoint.handling` the failure is a fact of
the data; for the other two it is the tool's (the catalog's example maps,
a gap of the registry). Whether a scorer credits a separation by values
that fail alone is a question for std-3 and the reader's track, not for
this part. The follow-ups are under "What it does not do".

## Worked examples

### Separated: `demo.age.groups`

The pilot's record (mod-demographics): "Age groups are below 65, 65 to 80
(80 included), and above 80 years." (gold `lt65_65to80_gt80`). The
matrix tries the four other values of the catalog; each changes ADSL's
AGEGR1 and the printed demographics table:

| Value | Level | ADaM cells | Results | Printed cells | Changed (named) |
| --- | --- | --- | --- | --- | --- |
| lt65_ge65 | outputs | 264 | 19 | 56 | ADSL.AGEGR1; Out_DM/rows and 55 cells |
| stated_cuts(cuts=[18, 65, 75]) | outputs | 306 | 19 | 11 | ADSL.AGEGR1; Out_DM/rows and r7 to r9 |
| stated_cuts(cuts=[18, 65]) | outputs | 306 | 19 | 56 | ADSL.AGEGR1; Out_DM/rows and 55 cells |
| stated_cuts(cuts=[40]) | outputs | 306 | 19 | 55 | ADSL.AGEGR1; Out_DM/rows and 54 cells |

So it is `separated` and `identifiable: separated`. One value rebuilt and
diffed (a run outside the gate, on the tree committed with this report):

```
$ specfirst rebuild cdiscpilot01 --set demo.age.groups mod-demographics '{"rule":"stated_cuts","cuts":[18,65,75]}' --diff --out <scratch>/ex_age
rebuild cdiscpilot01: the old vector (56 decisions) built in full on cdiscpilot01/sdtm in 23.0 seconds
rebuild --diff edit on cdiscpilot01/sdtm:
  demo.age.groups (mod-demographics): 'Age groups are below 65, 65 to 80 (80 included), and above 80 years.' -> 'Age groups start at the ages 18, 65, 75 years, with one more group below the first of them.'
  predicted: 1 spec elements; 1 ADaM columns (ADSL.AGEGR1); 2 analyses; outputs Out_DM (whole: Out_DM); 84 cells
  rebuilt: ADaM ADSL (kept: ADAE, ADVS); 2 analyses run again; groupings listed otherwise: Grp_AGEGR1
  changed: ADaM ADSL.AGEGR1 306; 19 results; 10 cells; output parts {'Out_DM': ['rows']}
  ...
rebuild: PASS
```

The ten cells of its diff (the row axis changes too):

| Cell | Row before -> after | Column | Before | After |
| --- | --- | --- | --- | --- |
| Out_DM/r7/c1 | 65-80 -> 18-<65 | Placebo | 42 ( 48.8) | 14 ( 16.3) |
| Out_DM/r7/c2 | 65-80 -> 18-<65 | Xanomeline Low Dose | 47 ( 56.0) | 8 (  9.5) |
| Out_DM/r7/c3 | 65-80 -> 18-<65 | Xanomeline High Dose | 55 ( 65.5) | 11 ( 13.1) |
| Out_DM/r7/c4 | 65-80 -> 18-<65 | p-value | 0.1439 | 0.7321 |
| Out_DM/r8/c1 | <65 -> 65-<75 | Placebo | 14 ( 16.3) | 24 ( 27.9) |
| Out_DM/r8/c2 | <65 -> 65-<75 | Xanomeline Low Dose | 8 (  9.5) | 23 ( 27.4) |
| Out_DM/r8/c3 | <65 -> 65-<75 | Xanomeline High Dose | 11 ( 13.1) | 25 ( 29.8) |
| Out_DM/r9/c1 | >80 -> >=75 | Placebo | 30 ( 34.9) | 48 ( 55.8) |
| Out_DM/r9/c2 | >80 -> >=75 | Xanomeline Low Dose | 29 ( 34.5) | 53 ( 63.1) |
| Out_DM/r9/c3 | >80 -> >=75 | Xanomeline High Dose | 18 ( 21.4) | 48 ( 57.1) |

### Unseparated: `ae.teae.end`

The pilot's record (mod-ae-emergence): "Treatment emergence has no end
date." (gold `no_end`). The matrix tries the catalog's two other values:

| Value | Level | ADaM cells | Results | Printed cells | Changed (named) |
| --- | --- | --- | --- | --- | --- |
| last_dose_plus_days(days=30) | none | 0 | 0 | 0 | nothing |
| last_dose_plus_days(days=7) | outputs | 11 | 24 | 419 | ADAE.AOCCFL, AOCCPFL, AOCCSFL, TRTEMFL; Out_AESOCPT/rows and 418 cells |

The pilot's data cannot tell `no_end` from an end 30 days after the last
dose: the same ADAE, the same results, the same tables. The record is
`unseparated`, `identifiable: unseparated`, with `reproduce:
last_dose_plus_days(days=30)` in the matrix's review list; PLAN.md
section 4.7 does not count it as proven. Seven days does change the
tables, so the decision is read; the data just do not reach 30 days.

```
$ specfirst rebuild cdiscpilot01 --set ae.teae.end mod-ae-emergence '{"rule":"last_dose_plus_days","days":30}' --diff --out <scratch>/ex_teae30
rebuild --diff edit on cdiscpilot01/sdtm:
  ae.teae.end (mod-ae-emergence): 'Treatment emergence has no end date.' -> 'Treatment emergence ends 30 days after the treatment end date, that day included.'
  predicted: 2 spec elements; 4 ADaM columns (ADAE.AOCCFL, ADAE.AOCCPFL, ADAE.AOCCSFL, ADAE.TRTEMFL); 11 analyses; outputs Out_AESOCPT, Out_AESUM; 786 cells
  rebuilt: ADaM ADAE (kept: ADSL, ADVS); 11 analyses run again
  changed: ADaM none; 0 results; 0 cells
rebuild: PASS

$ specfirst rebuild cdiscpilot01 --set ae.teae.end mod-ae-emergence '{"rule":"last_dose_plus_days","days":7}' --diff --out <scratch>/ex_teae7
  changed: ADaM ADAE.AOCCFL 1, ADAE.AOCCPFL 3, ADAE.AOCCSFL 3, ADAE.TRTEMFL 4; 24 results; 418 cells; output parts {'Out_AESOCPT': ['rows']}
    Out_AESOCPT [Any treatment-emergent adverse event | Xanomeline High Dose]: '76 ( 90.5)' -> '75 ( 89.3)'
    Out_AESOCPT [CARDIAC DISORDERS | Xanomeline High Dose]: '15 ( 17.9)' -> '14 ( 16.7)'
    Out_AESOCPT [SINUS BRADYCARDIA | Xanomeline High Dose]: '8 (  9.5)' -> '7 (  8.3)'
    ...
rebuild: PASS
```

With 7 days four adverse events stop being emergent: the high dose
column of "any adverse event" goes from 76 to 75 in both tables
(Out_AESUM r2/c3, Out_AESOCPT r2/c3), and two preferred terms
(GASTROINTESTINAL HAEMORRHAGE, INFLAMMATION) leave the organ class table,
so every row below them moves up: most of the 418 cells are cells that
moved.

## The records

`specfirst gen separate cdiscpilot01 --vector own --write-records` wrote
`separation` and `identifiable` into the 48 catalog records of
kits/cdiscpilot01/gold/decisions/safety.jsonl (ADR-024 decision 2g;
ADR-027 decision 4). Its end (in place, 2026-12-06, on the tree of
`06df926`):

```
$ specfirst gen separate cdiscpilot01 --vector own --write-records
...
  problems: 0
records written: kits/cdiscpilot01/gold/decisions/safety.jsonl
the pilot's records against the matrix: 0 problems
matrix written to /mnt/d/trial_work/specfirst-std/build/separation/cdiscpilot01-own.json
```

The 8 custom records carry neither field; no other field of a record
changed (checked: each line read as JSON, the two fields taken out, equal
to the line before; the review found each changed line to be the old line
with the two fields added before its closing brace). The efficacy records
(18, all custom) did not change. The gate's check "matrix" holds every
record to a new matrix: "the pilot's records against the matrix: 0
problems". After the review (F8) `--write-records` writes nothing when
the matrix has a problem, and `--full` and `--write-records` are refused
for SEP01 and the house vector.

## The owner's sentence and the kept dry run

The owner's answer of 2026-12-06, relayed by the base session: the
record-level `description` of `evidence` in
standard/schemas/decision-record.v1.schema.json becomes, word for word,
"Pointers into the reference (the CSR, the reference ADaM, the reporting
event): what the reference does. Not a reader's input, so not a citation
(ADR-024, decision 2c)." and ADR-024 records it in its section "The
owner's answer of 2026-12-05 on `evidence.in`" (`aee12d5`). Nothing else
of `standard/schemas/` changed; `catalog@3` and `open-default@3` did not
change.

read-2a's kept dry run is bound to every file of the task folder, the
schema included (ADR-017), so the sentence needed the dry run made again
(pre-approved: USD 5 a run, the spend reported after). Made with `--keep`
on 2026-12-06: `R-task-00509c1d51c5`, PASS, USD 0.8353 (budget: 100
turns, 2700 seconds, USD 5.0); scored, 22 of 23 values (`disp.status.record`
wrong, as before) and 21 of 21 cells on the visible study and on the twin
(`69c8e8d`, which also holds the test of the cap to a run of arm R by
`gate.kept_runs()`). The spend was reported to the base session. The run
and its check, in place:

```
$ specfirst run arm <kit-4 of gen-2a> --arm R --seed gen-2a/kit-4 --tasks <scratch> --runs <scratch> --keep
run R-task-00509c1d51c5: arm R, stage C, condition notes, kit sfrrl2uh (train), task task-00509c1d51c5 (23 decisions)
  reader: claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  cost: 20 turns, 82.4 s wall, 66.3 s API, tokens in 24 out 8480 cache write 70603 cache read 504063, USD 0.8353 (CLI: 0.8353326)
  budget: {'turns': 100, 'seconds': 2700, 'usd': 5.0}: within
  ...
  RUN R-task-00509c1d51c5: PASS

$ specfirst run check src/specfirst/harness/kept/R-task-00509c1d51c5 --kit <kit-4> --tasks <scratch> --seed gen-2a/kit-4 --score
kept run R-task-00509c1d51c5: PASS
  ...
  decisions a reviewer would have to change: 1
    disp.status.record (mod-populations), house_default: gold {"rule": "disposition_event"}; ...
  visible: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
  twin: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)

$ pytest tests/unit/test_harness.py -k cap
2 passed, 33 deselected in 97.43s (0:01:37)
```

The gate read-2a holds the kept run on a clean clone (below).

## The owner's second sentence (2026-12-07)

After the merge (`2fb0bd2`), the owner's answer of 2026-12-07 to the
review's F3, relayed by the base session ("approve this sentence
(Recommended)", in translation): the last sentence of the description of
`separation` in standard/schemas/decision-record.v1.schema.json, "inert:
no value of the decision changes any element.", becomes "inert: no value
tried changes an element that an output reads."; ADR-027 records it in
its section "The owner's answer of 2026-12-07" (`6f390be`). The rest of
the description, the enum and the rest of the schema did not change;
`catalog@3` and `open-default@3` did not change; no record changed (the
sentence now says what the matrix computes).

The schema is a file of every task folder, so the kept dry run was made
again under its pre-approval (USD 5 a run, set by `--keep`, the spend
reported to the base session after it). The run and its check, in place,
2026-12-07:

```
$ specfirst run arm <kit-4 of gen-2a> --arm R --seed gen-2a/kit-4 --tasks <scratch> --runs <scratch> --keep
run R-task-aa55fc6174d0: arm R, stage C, condition notes, kit sfrrl2uh (train), task task-aa55fc6174d0 (23 decisions)
  reader: claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  cost: 25 turns, 80.1 s wall, 63.7 s API, tokens in 24 out 8683 cache write 67569 cache read 529207, USD 0.8201 (CLI: 0.8201494)
  budget: {'turns': 100, 'seconds': 2700, 'usd': 5.0}: within
  ...
  RUN R-task-aa55fc6174d0: PASS

$ specfirst run check src/specfirst/harness/kept/R-task-aa55fc6174d0 --kit <kit-4> --tasks <scratch> --seed gen-2a/kit-4 --score
kept run R-task-aa55fc6174d0: PASS
  ...
  decisions a reviewer would have to change: 1
    disp.status.record (mod-populations), house_default: gold {"rule": "disposition_event"}; ...
  visible: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
  twin: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)

$ pytest tests/unit/test_harness.py -k cap
2 passed, 33 deselected in 105.66s (0:01:45)
```

`R-task-00509c1d51c5` is removed. The gates on clean clones of the
amendment are under "The gate", "The amendment on clean clones"; the
review's third pass is at the end.

## Planted defects (rule R5)

tests/separation, run by the gate with `SPECFIRST_STRICT=1`, on SEP01 and
on a copy of the pilot's records (output of the gate, in place):

```
--- C1-sep01
window of 34 days: {'adam': ['ADAE.AOCCFL', 'ADAE.AOCCPFL', 'ADAE.AOCCSFL', 'ADAE.TRTEMFL'], 'cells': ['cell:Out_AESUM/r2/c1']}
--- S1-rebuild
ae.teae.end (mod-ae-emergence): reproduce is ["last_dose_plus_days(days=36)", ...] in the written matrix and ["last_dose_plus_days(days=10)", ...
ae.teae.end (mod-ae-emergence): intervals is [...] in the written matrix and [...]
ae.teae.end (mod-ae-emergence): the levels of its values differ: ...
--- S2-record
safety.jsonl:1 trt.planned.source (mod-treatment): separation is "unseparated", the matrix gives "separated"
safety.jsonl:2 trt.actual.source (mod-treatment): identifiable is null, the matrix gives "unseparated"
safety.jsonl:20 custom:advs-baseline-visit (mod-bds-visits): separation is "separated", the matrix gives null
safety.jsonl:56 bds.timepoint.handling (mod-bds-visits): no decision of the matrix
--- S3-reach
ae.teae.end (mod-ae-emergence): inert, yet last_dose_plus_days(days=30) changes the outputs
...
4 passed in 283.97s (0:04:43)
```

C1 is the control: SEP01's matrix rebuilt is its matrix built in full,
byte for byte, and a value names what it changes; the window of 36 days
changes nothing. S1 makes the rebuild lose the elements an edit changes:
the rebuilt matrix differs from the full one. S2 plants four record
problems, each named. S3 empties the static reach: a decision called inert
whose values change the table.

## What it does not do

- The pilot's vector has records for the tables of demographics, the
  adverse event summary and adverse events by organ class and term; the
  vital signs tables of the ARS example have none, so their family is
  `not_included` and no output reads ADVS. The decisions of ADVS are
  inert under the pilot's vector unless a value cannot be built
  (`bds.timepoint.handling`). Follow-up: records for the vital signs
  tables (a scope for the owner).
- Three records are separated only by values that cannot be built on the
  pilot (above). Follow-ups: a value of `trt.planned.source` with the
  pilot's own codes; `Mth_EventCount_n` bound in the registry (a change of
  standard/methods/, with its own gates).
- The vector's decision `tfl.output.include` of the vital signs family
  (`not_included`, a house default) is inert, and its value `included`
  "reproduces" gold: the vector holds no other decision of that family, so
  the pending compile leaves the table out and nothing changes. That is a
  property of the vector, not of the data (review F6); it is one of the 12
  inert decisions of the vector and in none of the counts of records.
- The schema's description of `separation` said "inert: no value of the
  decision changes any element". ADR-019 (and the code) mean "no element
  that an output reads": five of the six inert records have values that
  change ADaM (level adam; `trt.end.source`, `pop.randomized.rule`,
  `pop.efficacy.rule`, `disp.status.record`, `demo.bmi.rule`), as the
  table above says. The sentence predates std-2d; changing it is the
  owner's (standard/schemas/), so it went to the owner through the base
  session with a proposed text: "inert: no value tried changes
  an element that an output reads." The owner approved it on 2026-12-07
  and it is in the schema ("The owner's second sentence", above); the
  records did not change (review F3).
- A stored failure keeps the build's temporary folder out (`<work>`), but
  `rebuild.unpath` also takes the quote before the path:
  `'file': <work>/spec/...yaml'` (review F8). The same in every run;
  cosmetic; left as it is, since std-2b's diffs share the function.
- The custom records are not mutated: they have no alternative.
- Integer slots are scanned up to 30 steps from gold on each side, as in
  ADR-019. On the pilot two decisions have a gold value with an integer
  slot: `demo.bmi.rule` (`decimals`, scanned to the slot's own bounds 0
  and 4; the other decimals change ADaM only) and `tfl.percent.format`
  (`decimals`, gold's 1 alone gives gold's outputs); no interval ends at
  `scan_limit`.
- What an output reads is static (the compile and the trace); what the
  data do not tell apart is shown by the builds.

## The gate

`specfirst gate std-2d` (gates.py, ADR-027 decision 8): environment,
pins, lint, unit tests, kit, by result, matrix, reproducible, planted
defects, cache untouched, ASCII.

In place, on the uncommitted tree before the report and before the
review's fixes (2026-12-06; the matrix's SHA-256 here is of the matrix
before F4 changed three reasons, below; the gate on clean clones of the
fixed commit is the next section), every check but the unit tests (those
ran on their own: the separation and gate tests, 38 passed; then the
planted defects with the unit files, 64 passed):

```
PASS  environment          0.8 s
PASS  pins                 0.4 s
PASS  lint                 0.4 s
PASS  kit                 18.6 s
PASS  by result         2160.3 s
PASS  matrix             952.8 s
PASS  reproducible      3036.7 s
PASS  planted defects    284.5 s
PASS  cache untouched      0.3 s
PASS  ASCII               12.6 s
GATE std-2d: PASS
```

The check "by result" ends:

```
by result on cdiscpilot01 (catalog@3, open-default@3): 74 records
  adam_covered       17
  adam_not_covered   0
  outside            2
  no_adam            1
  table              28
  custom             26
  datasets no record reaches: ADLBC, ADLBH, ADLBHY, ADQSADAS, ADQSCIBC, ADQSNPIX, ADTTE
  probes             17: 16 changed, 1 same, 0 fails
  held by an other value 1: ae.teae.no_start
  other values       39: 21 changed, 6 same, 12 fails
by result: PASS (report: build/byresult/cdiscpilot01.json)
by result: a second check gives the same problems, counts, decisions, groups, joint, others, held_by_others: yes
```

The checks "matrix" and "reproducible":

```
P4 by class on cdiscpilot01/sdtm (cdiscpilot01, its own vector over catalog@3 and open-default@3): 56 decisions ...
  unseparated: 12: ...
  separated_at_dataset_only: 3: ...
  separated: 29: ...
  inert: 12: ...
  no_alternative: 0
  values tried, by level: fails 4, outputs 79, results 2, adam 31, none 20
  ...
  problems: 0
matrix written to build/separation/cdiscpilot01-own.json, sha256 affdfd9ea328f0e698a4d77c81d2c76ff2374af5d6b123b4677590b0bec35fc2
the pilot's records against the matrix: 0 problems
every value built in full: 137 builds, sha256 affdfd9ea328f0e698a4d77c81d2c76ff2374af5d6b123b4677590b0bec35fc2; the same bytes as the rebuilt matrix
```

### On clean clones

Ten gates ran on clean clones of `7c9de22` (the review's fixes), one
after the other under the lock (`flock /run/lock/specfirst-heavy.lock
taskset -c 0-3 scripts/clean_clone_gate.sh <wp>`), on 2026-12-07: std-2d
and the gates the part reaches (gen.separate, gates.py, the kept run, the
records of the pilot, the schema's description). All ten passed; each
ran the full unit suite, `1807 passed, 60 deselected`:

| Gate | Time (UTC) | Checks | What it holds here |
| --- | --- | --- | --- |
| std-2d | 00:02 to 01:56 | 11 | by result, the matrix, reproducible, the planted defects |
| std-2b | 01:56 to 02:19 | 9 | the rebuild of an edit; P1 of the diff |
| std-2a | 02:19 to 03:23 | 11 | the pilot's records by result; its decisions |
| read-2a | 03:23 to 03:40 | 19 | arm R on the kept run `R-task-00509c1d51c5` |
| read-1a | 03:40 to 04:18 | 14 | the scorer, HAND01, the pilot report |
| gen-2a | 04:18 to 04:42 | 13 | the ten kits; their separation matrix |
| gen-3a | 04:42 to 05:00 | 15 | the natural form; the tiers |
| issue-31 | 05:00 to 05:22 | 14 | the review page |
| issue-29 | 05:22 to 05:41 | 12 | the recomputation scripts |
| real-5b | 05:41 to 06:03 | 19 | the efficacy methods on the pilot |

Their logs are docs/reports/std-2d.<gate>.gate.log, as each clean clone
wrote them (`gate <wp> at commit
7c9de22f7e887308a039ab431fa1783541f89c0f (clean)` on the first line).
std-2d's, docs/reports/std-2d.std-2d.gate.log, ends:

```
P4 by class on cdiscpilot01/sdtm (cdiscpilot01, its own vector over catalog@3 and open-default@3): 56 decisions ...
  unseparated: 12: ...
  separated_at_dataset_only: 3: ...
  separated: 29: ...
  inert: 12: ...
  no_alternative: 0
  values tried, by level: fails 4, outputs 79, results 2, adam 31, none 20
  ...
    trt.planned.source (mod-treatment) = dm_arm: separated, identifiable separated; no value tried can be built: each stops the build
  ...
  problems: 0
matrix written to build/separation/cdiscpilot01-own.json, sha256 c9de2262198d600eeafc215e7058e2b27df712765d4622732934f15d98db6b45
the pilot's records against the matrix: 0 problems
...
every value built in full: 137 builds, sha256 c9de2262198d600eeafc215e7058e2b27df712765d4622732934f15d98db6b45; the same bytes as the rebuilt matrix
...
4 passed in 189.04s (0:03:09)
...
PASS  environment          0.4 s
PASS  pins                 0.8 s
PASS  lint                 0.1 s
PASS  unit tests         689.3 s
PASS  kit                  0.2 s
PASS  by result         2014.9 s
PASS  matrix             812.1 s
PASS  reproducible      2891.2 s
PASS  planted defects    189.3 s
PASS  cache untouched      0.3 s
PASS  ASCII                0.1 s
GATE std-2d: PASS
```

The check "by result" gives the counts of the in-place run above (17
`adam_covered`, 0 `adam_not_covered`, 2 `outside`, 1 `no_adam`, 28
`table`, 26 `custom`), and a second check the same. The gate read-2a
holds the kept run made again for the owner's sentence
(docs/reports/std-2d.read-2a.gate.log):

```
== [16/19] arm R, kept dry run: specfirst run check src/specfirst/harness/kept/R-... --kit KIT --score
kept run R-task-00509c1d51c5: arm R, reader claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  task task-00509c1d51c5, built again now: task-00509c1d51c5, the same on every bound part (ADR-017)
  cost: 20 turns, 82.4 s, tokens {'cache_read': 504063, 'cache_write': 70603, 'input': 24, 'output': 8480}, USD 0.8353 (CLI 0.8353326); budget {'seconds': 2700, 'turns': 100, 'usd': 5.0}
...
-- PASS arm R, kept dry run (3.5 s)
...
GATE read-2a: PASS
```

The SHA-256 is the
one the review's second pass recomputed (below): F4 changed the reasons
of the three decisions separated only by failing values, nothing else.

### The amendment on clean clones

The owner's second sentence (`6f390be`) and the kept dry run made again
for it (`46194d7`) changed a schema sentence and the kept run, nothing
the matrix reads: two gates ran on clean clones of `46194d7`, under the
lock, on 2026-12-07, and both passed, each with the full unit suite
(`1807 passed, 60 deselected`):

| Gate | Time (UTC) | Checks | What it holds here |
| --- | --- | --- | --- |
| read-2a | 17:27 to 17:47 | 19 | arm R on the kept run `R-task-aa55fc6174d0`, bound to the new schema |
| std-2c1 | 17:47 to 18:05 | 19 | version 3; "frozen": the six frozen versions unchanged |

Their logs are docs/reports/std-2d.read-2a.46194d7.gate.log and
docs/reports/std-2d.std-2c1.46194d7.gate.log (`gate <wp> at commit
46194d705eb289ac1057172fc06fa43dd2e3bbbb (clean)` on the first line);
docs/reports/std-2d.read-2a.gate.log stays the log of `7c9de22`, quoted
above for `R-task-00509c1d51c5`. From them:

```
read-2a:
== [16/19] arm R, kept dry run: specfirst run check src/specfirst/harness/kept/R-... --kit KIT --score
kept run R-task-aa55fc6174d0: arm R, reader claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  task task-aa55fc6174d0, built again now: task-aa55fc6174d0, the same on every bound part (ADR-017)
  cost: 25 turns, 80.1 s, tokens {'cache_read': 529207, 'cache_write': 67569, 'input': 24, 'output': 8683}, USD 0.8201 (CLI 0.8201494); budget {'seconds': 2700, 'turns': 100, 'usd': 5.0}
...
-- PASS arm R, kept dry run (3.6 s)
...
GATE read-2a: PASS

std-2c1:
catalog@3: frozen 2026-12-05, tree 4e3a7bd1e61b2d0646d93b49d08093b985891832 (frozen as 4e3a7bd1e61b2d0646d93b49d08093b985891832)
open-default@3: frozen 2026-12-05, tree c2f4f54558cf046792a3297e5f281f36360153bf (frozen as c2f4f54558cf046792a3297e5f281f36360153bf)
frozen versions: 0 problems
...
GATE std-2c1: PASS
```

## The review and the fixes

docs/reports/std-2d.review.md (a fresh context, on `aee12d5`, `69c8e8d`
and `06df926`): SIGNED on conditions: F1 and F2 fixed in the docs before
the merge, F3 named here and handed to the base session for the owner;
F4 to F8 notes. What changed after it (`7c9de22`):

- F1: "136 values tried (137 builds with gold)".
- F2: docs/state/std.md names the kept run `R-task-00509c1d51c5` for other
  tracks and carries std-2d's follow-ups in its Next.
- F3: under "What it does not do" and in ADR-027; the proposed sentence
  goes to the owner through the base session; schema and records
  unchanged.
- F4: the reason of a separated decision says when its values cannot be
  built (`separate.reason`, a unit test); the matrix's bytes change for
  the three decisions, so its SHA-256 is the clean clone's (below).
- F5: S1 compares like with like: the planted rebuild against the same
  decision and study text rebuilt without the plant.
- F6: under "What it does not do" and in ADR-027.
- F7: the commands and their output are shown above (the records, the
  kept run); the full unit suite runs in every gate on a clean clone, and
  ran in place on the fixed tree:

```
$ make test
1807 passed, 60 deselected in 2843.50s (0:47:23)
$ SPECFIRST_STRICT=1 pytest tests/separation -s -q
4 passed in 302.39s (0:05:02)
$ specfirst gen separate sep01 --full
--full and --write-records take the pilot's own vector: cdiscpilot01 --vector own
```
- F8: "reproducible" compares with the matrix the check "matrix" made in
  the same run (`Context.made`), never a file an earlier run left;
  `--write-records` writes nothing when the matrix has a problem, and
  `--full` and `--write-records` are refused outside the pilot's own
  vector; ADR-027 says the part changed one schema sentence and that the
  columns are named by position; the quote `unpath` takes is left (above).

The review's second pass (the same file, a fresh context, on `7c9de22`):
SIGNED on conditions: G1, the SHA-256 of the gate statement is the clean
clone's; the placeholders filled from clean-clone gates that pass. It
recomputed the matrix of the first in-place run with the new reasons:
exactly the three decisions change, SHA-256
`c9de2262198d600eeafc215e7058e2b27df712765d4622732934f15d98db6b45`,
what the clean clone should print. Its notes: G2, the Next of
docs/state/std.md (fixed with the merge); G6, the proposed sentence keeps
ADR-019's "tried": "inert: no value tried changes an element that an
output reads." (taken, here, in ADR-027, the state and the hand-over to
the base session); G3 (the command's two new branches have no test), G4
(a comment of S1 says "byte for byte" of a comparison of dicts), G5 (in
the gate test only the last line tells the new code from the old) and G7
(`reason`'s `levels` could be required): left, as notes; each is a change
of code that would need the gates again, and none changes what the gate
shows.

G1 is met: the gate statement quotes the clean clone's SHA-256, which is
the one the second pass recomputed, and the ten gates on clean clones of
`7c9de22` passed ("On clean clones", above). The commit of documents
after them: this report, the logs, the review's second pass, ADR-027's
"tried", docs/state/std.md. The merge into main follows it;
docs/state/std.md records the merge and its CI run.

The review's third pass (the same file, a fresh context, on `6f390be` and
`46194d7`, the owner's second sentence): SIGNED on conditions: H1 and H2,
ADR-027's status and this report's opening still spoke of one change of
the schema (fixed: both name the two sentences, each approved); H3, the
gates of the amendment on clean clones, filled from gates that pass ("The
amendment on clean clones", above, read-2a holding `R-task-aa55fc6174d0`).
Its notes: H4, "says" and "goes" of the old sentence under "What it does
not do" (now "said" and "went", here and in ADR-027); H5, an ambiguous
"the rest of the description, the enum and nothing else" in ADR-027
(reworded); H6, docs/state/std.md gave the amendment as passed before its
gates and merge (it now names them).
