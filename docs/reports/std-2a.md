# std-2a: the pilot's decision records, checked by result (ADR-025)

Work package std-2 (PLAN.md section 13.4), track std, part std-2a of four
(ADR-025, decision 1). The pilot's gold as decision records over
`catalog@2` and `open-default@2` where the catalog covers it, checked by
result (PLAN.md section 5.2, rule 2), and what stays custom counted. The
owner's answers of 2026-12-04, relayed by the base session: question 2, A
(the gold stays as built, with evidence per record for SME-01 to SME-19);
the others shape the later parts. PLAN.md, `standard/schemas/`,
`catalog@2`, `open-default@2` and the method registry are not changed;
no model was called.

Commits on track/std, from main `6d44688`: `d6fb19a` (the part), the
fixes of the review's first pass (`eebc994`) and of its second
(`ea42e2d`), and the commits of documents after them (this report, its
gate logs, the review, docs/state/std.md).

## What changed

- `specfirst check <kit> --by-result [--others] [--out FILE]`
  (`src/specfirst/machine/byresult.py`). For each group of the kit's
  catalog records whose fragment writes into ADaM, one yamaa child spec is
  written beside each Pilot 7 specification the group writes into, with
  that specification as its `parent`; the project is built in memory and
  all ten ADaM datasets are compared with the reference build cell by cell
  (`compare.compare_tables`). Then all groups at once. Each record of a
  group is probed: the group is built again with every column its
  fragment writes as a missing value, and at least one cell must change;
  a record whose probe changes nothing is `inert`, not covered. With
  `--others`, every other value of every covered record is swapped in
  with its group, and the cells that change are counted. The report is
  build/byresult/<kit>.json.
- The sockets file, `kits/cdiscpilot01/gold/sockets.yaml`
  (`build.sockets` in kit.yaml, `Kit.sockets`): where Pilot 7 and the
  house differ in form only, how the reference takes what a fragment
  computes (`bring`; `take` with `from`, `missing: "''"` or the
  reference's `type`; a `derivation` only with the custom record whose
  rule it carries; `give` for a custom record; `outside`, with the
  elements of the ARS file that take the record). Each entry gives its
  reason. `byresult.problems` and `byresult.outside_problems` refuse a
  record no variable takes, a socket that reads no fragment column, a
  given column that hides a fragment, an `outside` record that a checked
  fragment or socket reads or that the ARS file does not bear out, and
  the rest of ADR-025, decision 4.
- `kits/cdiscpilot01/gold/decisions/safety.jsonl`: 49 records become 55.
  `trt.end.source` becomes `custom:trt-end-last-record` (below);
  `custom:pop-efficacy-scales`, `custom:demog-bmi-rounded`,
  `custom:teae-no-start-date`, `custom:advs-baseline-visit`,
  `custom:advs-nominal-visits` and `custom:advs-eot-last-visit` are added
  (ADR-025, decision 7). Every quote is found in its document (the
  decisions check of ADR-022).
- `python -m specfirst.machine.smefacts`: the pilot's data facts for the
  SME points and the new records, from the reference ADaM and the SDTM.
- standard/BACKLOG.yaml, open, for version 3 (ADR-024):
  `i24.last-record-fallback`, `i28.efficacy-scales`,
  `i12.bmi-stored-rounded`, `i04.no-start-choice`.
- The gate `std-2a` (`src/specfirst/gates.py`); tests/unit/test_byresult.py,
  tests/byresult/test_byresult_pilot.py (8 planted defects, one through
  the check itself), tests/unit/test_safety_records.py,
  tests/unit/test_gates.py and tests/unit/test_kit.py follow.

## The result

From the gate's log on the clean clone of `ea42e2d`
(docs/reports/std-2a.gate.log, check 6), the command
`specfirst check cdiscpilot01 --by-result --others`, twice:

```
by result: group 1 (trt.planned.source (mod-treatment)): every cell of every dataset unchanged
by result: probe trt.planned.source (its columns missing): 211130 cells change
by result: group 2 (trt.actual.source (mod-treatment)): every cell of every dataset unchanged
by result: probe trt.actual.source (its columns missing): 167988 cells change
by result: group 3 (trt.start.source (mod-treatment), trt.date.imputation (mod-treatment)): every cell of every dataset unchanged
by result: probe trt.start.source (its columns missing): 2751068 cells change
by result: probe trt.date.imputation (its columns missing): 2950200 cells change
by result: group 4 (date.studyday.origin (mod-treatment)): every cell of every dataset unchanged
by result: probe date.studyday.origin (its columns missing): 34037 cells change
by result: group 5 (pop.randomized.rule (mod-populations)): every cell of every dataset unchanged
by result: probe pop.randomized.rule (its columns missing): 256088 cells change
by result: group 6 (pop.safety.rule (mod-populations)): every cell of every dataset unchanged
by result: probe pop.safety.rule (its columns missing): 211501 cells change
by result: group 7 (disp.status.record (mod-populations)): every cell of every dataset unchanged
by result: probe disp.status.record (its columns missing): 36730 cells change
by result: group 8 (demo.age.groups (mod-demographics)): every cell of every dataset unchanged
by result: probe demo.age.groups (its columns missing): 424642 cells change
by result: group 9 (ae.start.imputation (mod-ae-emergence), ae.teae.start (mod-ae-emergence), ae.teae.end (mod-ae-emergence)): every cell of every dataset unchanged
by result: probe ae.start.imputation (its columns missing): 7701 cells change
by result: probe ae.teae.start (its columns missing): 3898 cells change
by result: probe ae.teae.end (its columns missing): 3898 cells change
by result: all 12 decisions at once: every cell of every dataset unchanged
...
by result on cdiscpilot01 (catalog@2, open-default@2): 73 records
  adam_covered       12
  adam_not_covered   0
  outside            2
  no_adam            1
  table              28
  custom             30
  datasets no record reaches: ADLBC, ADLBH, ADLBHY, ADQSADAS, ADQSCIBC, ADQSNPIX, ADTTE
  probes             12: 12 changed, 0 same, 0 fails
  other values       23: 8 changed, 6 same, 9 fails
by result: PASS (report: /tmp/specfirst-clean-TbTeiu/specfirst/build/byresult/cdiscpilot01.json)
by result: a second check gives the same problems, counts, decisions, groups, joint, others: yes
```

So, for PLAN.md's first gate clause on `catalog@2`:

- Every catalog record of the pilot whose fragment writes into ADaM (12)
  leaves every cell of the ten ADaM datasets unchanged, in its group (9
  groups) and all 12 at once, and its probe changes cells (from 3,898 for
  each record of the window of emergence to 2,950,200 for the imputation
  of the treatment dates). None is left uncovered; none is inert.
- The 73 records of the kit (55 safety, 18 efficacy), each counted once:
  12 catalog records held by result; 2 the reference takes outside ADaM
  (`ae.related.values`, `demo.race.pooling`: the ARS file's data subsets
  and grouping, held against the file); 1 module record with no ADaM
  part; 28 table records (`tfl.*`: ARS, layout and display, held by the
  build's grids and the decisions check of ADR-022, not by this check);
  30 custom.
- What stays custom: 30 of 73 records. 18 are the efficacy records of
  real-5 (all of efficacy.jsonl); 5 are issue #31's
  (`custom:demog-age-display`, `custom:demog-decimals`,
  `custom:socpt-fisher`, `custom:socpt-pvalue-format` for the tables,
  `custom:demog-baseline-visits` for ADSL's baseline height and weight);
  7 are std-2a's (below, and ADR-025, decisions 6 and 7).
- Not counted, because not written: the table records of the two vital
  signs grids (real-3: Out14-3-3-1a and 1b). Issue #31 wrote the table
  records of the demographics and AE tables before real-3 built the
  vital signs; std-2a writes the records of ADaM. The grids read the ADVS
  records of `custom:advs-baseline-visit` and
  `custom:advs-eot-last-visit` all the same (SME-36, SME-37).
- Seven datasets no fragment writes into: the laboratory, questionnaire
  and time-to-event datasets. They are compared all the same: what they
  carry from ADSL (TRTP, TRTA, SAFFL, ITTFL) is held with the records of
  ADSL, as the probes and the other values show.

### The finding: `trt.end.source` is not covered by `catalog@2`

The record of issue #31, `trt.end.source` with the value
`ds_date_when_ex_missing`, swapped in with the imputation of
`trt.date.imputation`, changes ADSL.TRTEDT for 4 subjects (and what
derives from it). Pilot 7 takes the end date of the subject's last
exposure record by sequence, and the date of the subject's first
disposition event when that record has no end date, even when an earlier
record has one. `ds_date_when_ex_missing` takes the latest complete end
date of the exposure records and falls back to the disposition date only
when no record has one. On the pilot the last record has no end date for
6 subjects; 4 of them have an earlier record with one, and those 4
differ (the facts below). The dose plays no part on the pilot. No
alternative of `catalog@2` falls back on the last record. The record is
now `custom:trt-end-last-record`, status `conflict` (the Define-XML falls
back to the disposition date only for a subject who discontinued after
visit 3). The imputation that reads its date text is still held by
result: the sockets give it Pilot 7's own text (`give`). For TRTEDT that
half holds only that a complete date text is that date: the pilot has no
partial exposure or disposition date, so the record's partial-date rule
is not separated on the pilot (SME-18). The planted
defect B2-catalog-gap keeps the finding: with the catalog value and
without the given text, TRTEDT changes for 4 subjects. For version 3:
`i24.last-record-fallback` (ADR-024).

### The finding: an event without a start date

The review's first pass (F1) found that the socket of ADAE.TRTEMFL
carried a rule of Pilot 7's own: the house's fixed rule (the catalog's
`ae.teae.start`, admiral's `derive_var_trtemfl`) makes an adverse event
without an analysis start date treatment-emergent; Pilot 7 does not. The
socket wrote N for such an event, so it hid the difference. It is now the
record `custom:teae-no-start-date` (status `conflict`: the Define-XML's
TRTEMFL is N; SAP 11.2 imputes a completely missing start date as the day
of first dose and compares a partial one by year and month), and the
socket names it (`record`). On the pilot 11 events have no analysis start
date (a start date of a year alone, not imputed), all N, each in a year
before the treatment start year; so SAP 11.2's rule also gives N here,
and only the house's fixed rule would flag them. For version 3:
`i04.no-start-choice` (ADR-024).

### Worked example: a record held by result

`ae.teae.end` (`no_end`: emergence has no end date), with
`ae.start.imputation` and `ae.teae.start` (group 9; they share working
columns). The child spec of ADAE writes the fragments' columns `_TESTART`
and `_TEEND`, and the socket of TRTEMFL reads them (Pilot 7 writes Y or
N, the house Y or no value; the branch of an event without a start date
is `custom:teae-no-start-date`). Every cell of the ten datasets is
unchanged, and the probe of `ae.teae.end` (`_TEEND` missing) changes
3,898 cells. The other value of 30 days after the last dose changes
no cell: on the pilot's ADaM, no end and 30 days are not separated. With
7 days, 11 cells change (ADAE TRTEMFL 4, AOCCFL 1, AOCCPFL 3, AOCCSFL 3):
the pilot's data separate that window at ADaM. The planted defect
B1-value is this swap; B8 runs it through the check itself.

## Other values (evidence, not judged)

Each other value of a covered record (its alternatives, with the
examples of their slots), swapped in with its group (ADR-025, decision
9). 23 values: 8 change cells, 6 change none, 9 the reference cannot
take. This is evidence for the SME points, not the matrix of std-2d: the
matrix reads the printed outputs (the owner's answer to question 3).

| Record | Other value | Cells changed |
| --- | --- | --- |
| trt.planned.source | `dm_armcd_map`, two example maps | 211,130 each: TRT01P and every TRTP (the labels differ) |
| trt.actual.source | `dm_actarm` | 2,521: TRT01A 12 subjects, TRTA |
| trt.actual.source | `first_ex_treatment` | 167,988: TRT01A 254, TRTA |
| trt.start.source | `first_ex_with_dose` | none |
| trt.start.source | `dm_rfxstdtc` | none |
| trt.date.imputation | `not_completed` | none |
| date.studyday.origin | `dm_rfstdtc` | fails: its fragment of ADAE reads `_RFSTDT`, which Pilot 7's ADAE does not hold (the house's ADAE takes it from ADSL) |
| pop.randomized.rule | `randomized_with_postbaseline`, SYSBP | 591: ITTFL and SAFFL of 4 subjects, carried into 8 datasets |
| pop.randomized.rule | `randomized_with_postbaseline`, WEIGHT | 749: ITTFL and SAFFL of 5 subjects |
| pop.safety.rule | `at_least_one_dose` | none |
| disp.status.record | `disposition_event_by_subcategory`, two examples | fails (2): the pilot's DS has no DSSCAT |
| demo.age.groups | `lt65_ge65`, `stated_cuts` with three examples | fails (4): Pilot 7 maps AGEGR1 to AGEGR1N by its own labels |
| ae.start.imputation | `first_of_month_not_before_first_dose` | none |
| ae.start.imputation | `not_completed` | 59 (ADAE ASTDT, ASTDTF, ASTDY 15 each, TRTEMFL 6, AOCCPFL 5, AOCCSFL 3) |
| ae.teae.start | `at_or_after_first_dose_time` | fails: Pilot 7's ADSL has no TRTSDTM |
| ae.teae.start | `by_time_when_collected` | fails: Pilot 7's ADSL has no TRTSTMF |
| ae.teae.end | `last_dose_plus_days`, 30 days | none (no end and 30 days are not separated on the pilot) |
| ae.teae.end | `last_dose_plus_days`, 7 days | 11 (ADAE TRTEMFL 4, AOCCFL 1, AOCCPFL 3, AOCCSFL 3) |

A value that fails is one Pilot 7's specifications cannot take, not one
the data cannot separate: the house's parents would hold the columns it
reads. (The first version brought `_RFSTDTC` and `_RFSTDT` into ADAE and
ADVS for `dm_rfstdtc`; yamaa refused the lookup all the same, and the
review's F11 found the brought names read by no fragment of the vector,
so they are gone.)

## Evidence for the SME points (the owner's answer to question 2)

Each point keeps the build's value. The facts are from the pilot's
reference ADaM and SDTM, and from the other values above. The command
(under the heavy lock, in the worktree's environment) and its output,
each line wrapped here at its semicolons:

```
$ python -m specfirst.machine.smefacts
SME-01: 254 subjects of ADSL have TRTSDT (the earliest exposure start);
  SV.SVSTDTC at VISITNUM 3 differs for 0 (0 earlier, 0 without it, the
  rest later):
SME-01: with the date of visit 3 as TRTSDT, the flag of treatment
  emergence (start on or after it) moves for 0 AE records of 0 subjects
SME-02: AE.AESTDTC by form: 1165 complete, 11 year, 15 year and month
SME-02: ADAE records with an imputed start (ASTDTF): 15, of which
  treatment-emergent: 6
SME-03: AE records that start before the first dose (ASTDT < TRTSDT): 54
  of 28 subjects; only these could the SAP's worsening or recurrence make
  treatment-emergent
SME-04: baseline height by the SAP's visit, rounded to one decimal as
  ADSL stores it, against ADSL.HEIGHTBL: 0 of 254 subjects differ
SME-04: baseline weight by the SAP's visit, rounded to one decimal as
  ADSL stores it, against ADSL.WEIGHTBL: 0 of 254 subjects differ
SME-18: EX.EXSTDTC by form: 591 complete
SME-18: EX.EXENDTC by form: 585 complete, 6 missing
SME-19: treatment-emergent AEs of the safety population by AE.AEREL:
  (missing) 4 records of 2 subjects, NONE 276 records of 103 subjects,
  POSSIBLE 333 records of 117 subjects, PROBABLE 357 records of 122
  subjects, REMOTE 156 records of 72 subjects
trt-end-last-record: the last exposure record has no end date for 6
  subjects; their first disposition event is at VISITNUM 4.0, 7.0, 11.0,
  12.0 (ADVERSE EVENT, LOST TO FOLLOW-UP, PROTOCOL VIOLATION, WITHDRAWAL
  BY SUBJECT); 4 of them have an earlier record with an end date
trt-end-last-record: TRTEDT by the Define-XML's rule (the last record's
  end date; else, for a subject who discontinued after visit 3, the date
  of discontinuation) against ADSL.TRTEDT: 0 of 254 subjects differ
teae-no-start-date: ADAE records without ASTDT: 11, 11 with TRTSDT;
  TRTEMFL N 11; the start year against the treatment start year: before 11
pop-efficacy-scales: EFFFL Y 234; by the statement (safety population,
  ADAS-Cog and CIBIC+ after visit 3) 234; 0 subjects differ; SAFFL Y 254
  of 254
demog-bmi-rounded: BMIBL equals WEIGHTBL / (HEIGHTBL / 100)^2 rounded to
  one decimal, half away from zero, for 253 of 253 subjects (half to
  even: 253); values on a half: 0
advs-baseline-visit: VS records with VSBLFL Y 2783, at the visit BASELINE
  2783, the same keys (USUBJID, VSTESTCD, VSTPT): yes; ADVS ABLFL Y 2783,
  at BASELINE 2783
advs-nominal-visits: collected VISIT (VISITNUM) -> AVISIT (AVISITN):
  SCREENING 1 (1) -> (none) () 3044; SCREENING 2 (2) -> (none) () 2496;
  BASELINE (3) -> Baseline (0) 2783; UNSCHEDULED 3.1 (3.1) -> (none) ()
  10; AMBUL ECG PLACEMENT (3.5) -> (none) () 2060; WEEK 2 (4) -> Week 2
  (2) 2736; WEEK 4 (5) -> Week 4 (4) 2495; AMBUL ECG REMOVAL (6) -> (none)
  () 1890; WEEK 6 (7) -> Week 6 (6) 2296; WEEK 8 (8) -> Week 8 (8) 2077;
  WEEK 12 (9) -> Week 12 (12) 1881; WEEK 16 (10) -> Week 16 (16) 1616;
  WEEK 20 (11) -> Week 20 (20) 1407; WEEK 24 (12) -> Week 24 (24) 1272;
  WEEK 26 (13) -> Week 26 (26) 1220; RETRIEVAL (201) -> (none) () 360
advs-eot-last-visit: End of Treatment records 2496; by the visit they
  repeat: WEEK 12 275, WEEK 16 208, WEEK 20 133, WEEK 24 56, WEEK 26 1220,
  WEEK 4 199, WEEK 6 218, WEEK 8 187
```

- SME-01 `trt.start.source`: the date of visit 3 equals TRTSDT for every
  subject, so taking visit 3 moves no flag. Both other values
  (`first_ex_with_dose`, `dm_rfxstdtc`) leave every cell unchanged: the
  pilot's data do not separate them.
- SME-02 `ae.start.imputation`: the other value
  `first_of_month_not_before_first_dose` changes nothing; `not_completed`
  changes 59 cells (ASTDT, ASTDTF and ASTDY 15 each, TRTEMFL 6, AOCCPFL 5,
  AOCCSFL 3). Those cells are counted under Pilot 7's rule for an event
  without a start date (the socket of TRTEMFL carries
  `custom:teae-no-start-date`): the 15 records the value leaves without a
  start date are N. Under the house's fixed rule they would be emergent
  unless they ended before the first dose (SME-41).
- SME-03 `ae.teae.start`: only the 54 records that start before the
  first dose could the SAP's worsening or recurrence make
  treatment-emergent. Both other values of the catalog
  (`at_or_after_first_dose_time`, `by_time_when_collected`) fail on the
  reference: Pilot 7's ADSL holds no TRTSDTM or TRTSTMF.
- SME-04 `custom:demog-baseline-visits`: the SAP's visits give ADSL's own
  baseline height and weight for every subject.
- SME-05 to SME-17 are table records (`tfl.*` and the custom table
  records): the check by result holds ADaM, so it adds nothing to them.
  Their numbers stand in docs/state/sme-review.md.
- SME-18 `trt.date.imputation`: the pilot has no partial exposure date,
  which answers the point's open "Numbers": the other value
  `not_completed` changes no cell.
- SME-19 `ae.related.values`: taken outside ADaM (the data subsets
  Dss02, Dss04 and Dss06 of the ARS file, held against the record's list
  by `outside_problems`). A list with REMOTE would add its 156 records to
  the related rows.
- The new records (ADR-025, point A): five conflicts and one stated on a
  reading, each keeping the build's value, per recommendation, pending
  SME review, under the number the base session gave it
  (docs/state/sme-review.md):
  - SME-35 `custom:trt-end-last-record` (ADSL.TRTEDT): the Define-XML falls back
    to the disposition date only for a subject who discontinued after
    visit 3; the build always does. The 6 subjects whose last record has
    no end date discontinued at visit 4 or later, so the Define-XML's rule
    gives the build's TRTEDT for all 254.
  - SME-41 `custom:teae-no-start-date` (ADAE.TRTEMFL): the Define-XML
    gives N; SAP 11.2 imputes a missing start date as the day of first
    dose and compares a partial one by year and month. The 11 events
    without an analysis start date are N either way on the pilot: each is
    a year alone, before the treatment start year, and no AE start date of
    the pilot is completely missing (1,165 complete, 11 a year, 15 a year
    and month: SME-02). All 11 subjects have TRTSDT. None of the 11
    years is the subject's treatment start year (smefacts: "before 11"),
    so SAP 11.2's rule for a year that is the same as the treatment
    start year makes none emergent, and its imputation to the day of
    first dose meets no event of the pilot.
  - SME-36 `custom:advs-baseline-visit` (ADVS.ABLFL, BASE): the Define-XML names
    VSBLFL, the build the scheduled visit BASELINE; the same 2,783
    records.
  - SME-42 `custom:advs-nominal-visits` (ADVS.AVISIT, AVISITN, ANL01FL),
    stated (review pass 2, G1): the Define-XML's comments of AVISIT and
    ANL01FL leave out screening, unscheduled and event related visits,
    e.g. "AMBUL ECG REMOVAL" (1,890 records). Its code lists hold the
    build's names and numbers and nothing else: AVISIT Baseline, Week 2 to
    Week 26, Weeks 4-24, End of Treatment; AVISITN 0 to 26, 98, 99. So
    the ambulatory ECG placement visit (2,060 records) and the retrieval
    visit (360), which the comment does not name, have no value there
    either. By ADR-022 decision 7 the documents state the build's rule;
    whether the closed code list states it is the SME's. Under the other
    reading (B: the two visits get analysis visits), the end-of-treatment
    record of SME-37 could move through the retrieval visit only: the
    placement visit (VISITNUM 3.5) lies before Week 2. The retrieval
    visit (VISITNUM 201: 360 records of 36 subjects, SYSBP, DIABP and
    PULSE 108 each, TEMP 36) is dated after the subject's present
    end-of-treatment record wherever there is one: if the rule took it,
    300 end-of-treatment records of 30 subjects (now Week 4 to Week 20)
    would take it, and 60 keys of 6 subjects without one would get one.
    A read of the public reference ADVS by a script of this session, not
    a build; the cells of the grids under B are not counted.
  - SME-37 `custom:advs-eot-last-visit` (ADVS.AVISIT, AVISITN): the SAP
    says the last visit on or before Week 24; the build takes the last
    visit after Week 2, Week 26 included: 1,220 of its 2,496
    end-of-treatment records repeat Week 26. The two vital signs grids of
    the kit (real-3: Out14-3-3-1a and 1b) read them in their End of
    Treatment rows (CDISC's `AnlsGrouping_09_Visit_11`). Under the SAP's
    reading the 1,220 records take the last visit on or before Week 24
    (every one has such a visit, so none is dropped and no n changes),
    and 69 cells change in each grid, all in End of Treatment rows Mean
    (SD), Median, Q1, Q3 and Min, Max; no row n changes. Evidence only;
    the build keeps the build's rule. The count is by a script of this
    session, kept outside the repository (with the base session's notes;
    review pass 2, G4): it builds both grids from the pilot's ADVS as
    built and from the ADVS with those 1,220 records replaced (the
    build's rule rebuilt first matches all 2,496 records, which differ
    from the record they repeat in AVISIT and AVISITN only). Its output
    as printed, but for the closing line of the row keys (each changed
    row: the number of its cells that change, then the row):

    ```
    key ('USUBJID', 'PARAMCD', 'ATPTN')
    EOT records 2496; the build's rule rebuilt matches 2496; columns where an EOT record differs from its source: {'AVISIT': 2496, 'AVISITN': 2496}
    under the SAP's reading: 1220 EOT records take an earlier visit, 0 have none on or before Week 24 and are dropped
    Out14-3-3-1a: 265 rows; cells in End of Treatment rows 24; changed cells 69
        6 {'id': 'r64', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        5 {'id': 'r65', 'label': 'Median', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        6 {'id': 'r66', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        5 {'id': 'r67', 'label': 'Min, Max', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        6 {'id': 'r130', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        2 {'id': 'r131', 'label': 'Median', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        4 {'id': 'r132', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        2 {'id': 'r133', 'label': 'Min, Max', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        6 {'id': 'r196', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        4 {'id': 'r197', 'label': 'Median', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        6 {'id': 'r198', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        5 {'id': 'r199', 'label': 'Min, Max', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        6 {'id': 'r262', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Temperature (C)'}
        1 {'id': 'r263', 'label': 'Median', 'indent': 1, 'section': 'Temperature (C)'}
        3 {'id': 'r264', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Temperature (C)'}
        2 {'id': 'r265', 'label': 'Min, Max', 'indent': 1, 'section': 'Temperature (C)'}
    Out14-3-3-1b: 505 rows; cells in End of Treatment rows 24; changed cells 69
        3 {'id': 'r118', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        2 {'id': 'r119', 'label': 'Median', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        3 {'id': 'r120', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        3 {'id': 'r121', 'label': 'Min, Max', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        3 {'id': 'r124', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        3 {'id': 'r125', 'label': 'Median', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        3 {'id': 'r126', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        2 {'id': 'r127', 'label': 'Min, Max', 'indent': 1, 'section': 'Systolic Blood Pressure (mmHg)'}
        3 {'id': 'r244', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        2 {'id': 'r245', 'label': 'Median', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        2 {'id': 'r246', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        1 {'id': 'r247', 'label': 'Min, Max', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        3 {'id': 'r250', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        2 {'id': 'r252', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        1 {'id': 'r253', 'label': 'Min, Max', 'indent': 1, 'section': 'Diastolic Blood Pressure (mmHg)'}
        3 {'id': 'r370', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        2 {'id': 'r371', 'label': 'Median', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        3 {'id': 'r372', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        2 {'id': 'r373', 'label': 'Min, Max', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        3 {'id': 'r376', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        2 {'id': 'r377', 'label': 'Median', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        3 {'id': 'r378', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        3 {'id': 'r379', 'label': 'Min, Max', 'indent': 1, 'section': 'Pulse Rate (beats/min)'}
        3 {'id': 'r496', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Temperature (C)'}
        1 {'id': 'r497', 'label': 'Median', 'indent': 1, 'section': 'Temperature (C)'}
        2 {'id': 'r498', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Temperature (C)'}
        1 {'id': 'r499', 'label': 'Min, Max', 'indent': 1, 'section': 'Temperature (C)'}
        3 {'id': 'r502', 'label': 'Mean (SD)', 'indent': 1, 'section': 'Temperature (C)'}
        1 {'id': 'r504', 'label': 'Q1, Q3', 'indent': 1, 'section': 'Temperature (C)'}
        1 {'id': 'r505', 'label': 'Min, Max', 'indent': 1, 'section': 'Temperature (C)'}
    ```

    "cells in End of Treatment rows" counts the cells of the rows whose
    own label or section names End of Treatment (the visit's heading
    rows), not those of the statistic rows under them: it is not a
    denominator of the 69 (review pass 3, H3). The rows of Out14-3-3-1b
    come in two blocks per parameter, the
    observed values and the changes from baseline (r118-r121 and
    r124-r127 for Systolic; r122 and r123, the heading of the change and
    its n, do not change). Where a block lists fewer than four rows (r251,
    r503), that row's cells are the same under both readings. Putting the
    count into `python -m specfirst.machine.smefacts` is for std-2c, which
    remakes this record over version 3.
  - SME-38 `custom:demog-bmi-rounded` (ADSL.BMIBL): the Define-XML's formula
    multiplies the height by 100; the build divides it. It stores the
    value rounded to one decimal, which the Define-XML's ItemDef gives
    (`SignificantDigits="1"`, now cited; review pass 2, G2), half away
    from zero, which only Pilot 7's specification of BMIBL states (no
    value on the pilot falls on a half, so half to even gives the same).
    Whether SignificantDigits states a stored rounding is the SME's.

### The lines of safety.jsonl the SME list cites

std-2a adds six records and moves one (49 lines become 55), so the line
numbers that docs/state/sme-review.md gives for the records of `main`
move. Each record by its ID and unit, from `main` to std-2a (SME-20 to
SME-22 cite efficacy.jsonl, which std-2a does not change; review pass 2,
G3):

| SME | Record | Line on `main` | Line now |
| --- | --- | --- | --- |
| SME-01 | trt.start.source | 3 | 3 |
| SME-02 | ae.start.imputation | 13 | 15 |
| SME-03 | ae.teae.start | 14 | 16 |
| SME-04 | custom:demog-baseline-visits | 46 | 52 |
| SME-05 | tfl.population (tfl-demographics) | 18 | 24 |
| SME-06 | tfl.columns.total (tfl-demographics) | 20 | 26 |
| SME-07 | tfl.percent.format (tfl-demographics) | 22 | 28 |
| SME-08 | tfl.pvalue.format (tfl-demographics) | 25 | 31 |
| SME-09 | tfl.demog.rows | 26 | 32 |
| SME-10 | tfl.demog.stats | 27 | 33 |
| SME-11 | custom:demog-age-display | 45 | 51 |
| SME-11 | demo.age.groups | 11 | 12 |
| SME-12 | custom:demog-decimals | 47 | 53 |
| SME-13 | tfl.output.include (tfl-ae-summary) | 29 | 35 |
| SME-14 | tfl.ae.summary.rows | 35 | 41 |
| SME-15 | tfl.percent.format (tfl-ae-soc-pt) | 40 | 46 |
| SME-16 | tfl.ae.socpt.counts | 44 | 50 |
| SME-17 | custom:socpt-pvalue-format | 49 | 55 |
| SME-18 | trt.date.imputation | 5 | 5 |
| SME-19 | ae.related.values | 16 | 19 |
| SME-35 | custom:trt-end-last-record | (new) | 4 |
| SME-38 | custom:demog-bmi-rounded | (new) | 14 |
| SME-41 | custom:teae-no-start-date | (new) | 18 |
| SME-36 | custom:advs-baseline-visit | (new) | 20 |
| SME-42 | custom:advs-nominal-visits | (new) | 21 |
| SME-37 | custom:advs-eot-last-visit | (new) | 22 |

## The gate

`scripts/clean_clone_gate.sh std-2a` on `ea42e2d`: a fresh clone with a
fresh install and fetch, under the heavy lock. Log:
docs/reports/std-2a.gate.log.

```
PASS  environment          0.4 s
PASS  pins                 1.3 s
PASS  lint                 0.1 s
PASS  unit tests         599.2 s
PASS  kit                  0.1 s
PASS  by result         1313.3 s
PASS  build               23.9 s
PASS  decisions            0.8 s
PASS  planted defects    523.8 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE std-2a: PASS
```

The decisions check (ADR-022) on the build: "73 records, 73 IDs; ... 117
quotes held against their documents; 0 problems"; by status 3 asked, 22
conflict, 12 default, 36 stated. Against `eebc994` (114 quotes; 23
conflict, 35 stated): the fix of the review's G1 made
`custom:advs-nominal-visits` stated, with two more quotes (the code lists AVISIT and AVISITN), and G2
gave `custom:demog-bmi-rounded` one more (the ItemDef of BMIBL). The
planted defects (rule R5), each named by the check:

| Defect | Planted | Found |
| --- | --- | --- |
| B1-value | `ae.teae.end` at 7 days | ADAE TRTEMFL 4, AOCCFL 1, AOCCPFL 3, AOCCSFL 3 changed; the record's own value changes nothing |
| B2-catalog-gap | `trt.end.source` as `catalog@2` has it | refused while the sockets give `_TRTEDTC` and `_TRTEDTCM` ("a fragment of the vector writes it"); without the gives, ADSL TRTEDT 4, TRTDUR 4, CUMDOSE 3, AVGDD 3; ADAE TRTEDT 5; ADTTE TRTEDT 4, TRTDUR 4; TRTEDT in ADVS 498, ADLBC 1,080, ADLBH 714, ADLBHY 156, ADQSADAS 170, ADQSCIBC 8, ADQSNPIX 449 |
| B3-untaken | the socket of TRTEMFL removed | refused: `ae.teae.start`, `ae.teae.end` "its fragment writes into ADaM, and no variable of the reference takes it" |
| B4-hiding | TRTEMFL by a rule of the socket's own | refused: "socket ADAE.TRTEMFL: reads nothing a fragment of the vector writes", and the two fragments untaken |
| B5-missing | the empty text of ASTDTF removed | ADAE ASTDTF 1,176, ADURN and ADURU 714 changed |
| B6-inert | the review's dead-branch socket of TRTEMFL | no problem and no cell changed, but the probes of `ae.teae.start` and `ae.teae.end` change no cell: "inert, not held"; neither is covered |
| B7-outside | `ae.teae.end`, then `trt.date.imputation`, listed `outside` | refused: "a checked fragment or a socket reads ADAE ['_TEEND']", "Dss01_TEAE reads none of the variables its fragment reads (TRTEMFL)"; "its fragment writes ADSL ['TRTEDT', 'TRTSDT'], variables of the reference", "it reads ADSL ['_TRTSDTCM'], which a checked fragment writes" |
| B8-end-to-end | the kit's records with `ae.teae.end` at 7 days, through `byresult.check` | group 9 and the joint build change 11 cells; the report does not pass; `adam_not_covered` 12 (the joint build changes, so no record is covered) |

The problems and lines quoted are printed by the tests into the gate's
log (check "planted defects").

Clean clones. Each run of `scripts/clean_clone_gate.sh`, one after
another under the heavy lock; the logs are in build/gates/<wp>/clone/
(not in git; std-2a's is docs/reports/std-2a.gate.log):

| Gate | Commit | Checks | Unit tests | Result |
| --- | --- | --- | --- | --- |
| std-2a | `ea42e2d` | 11 | 1589 passed | PASS |
| issue-31 | `ea42e2d` | 14 | 1589 passed | PASS |
| real-3 | `ea42e2d` | 19 | 1589 passed | PASS |
| issue-29 | `ea42e2d` | 12 | 1589 passed | PASS |
| catalog-2a | `eebc994` | 17 | 1585 passed | PASS |

issue-31 and real-3 read safety.jsonl through their decisions and review
checks; both print the decisions line above (117 quotes; 22 conflict, 36
stated). catalog-2a reads `standard/`, the pins, the unit tests and the
ASCII check; from `eebc994` to `ea42e2d` none of `standard/` or the pins
changed, and std-2a ran the unit tests and the ASCII check on `ea42e2d`.
The commits after `ea42e2d` change documents only.

## The review's first pass

docs/reports/std-2a.review.md, pass 1 on `d6fb19a`: not signed, one
blocking finding. What changed for each:

| Finding | Fix |
| --- | --- |
| F1 the socket of TRTEMFL hid a rule of Pilot 7's | `custom:teae-no-start-date` (conflict); a socket with a derivation names its custom record (`record`), held by `problems` |
| F2 a socket's reads are words | the probe per record (inert, not covered); B6-inert plants the review's dead-branch socket |
| F3 `outside` unchecked, and it fed `reached` | `outside` names its ARS elements, held against the ARS file (`outside_problems`); an outside record may not write a variable of the reference, be read by a checked fragment or socket, or read a checked working column; `reached` over checked records only; B7-outside |
| F4 a child spec that cannot be placed was dropped | the build fails, naming the dataset |
| F5 no defect ran through the check | B8-end-to-end through `byresult.check`; unit tests of `judge`, `Report.passed`, `classify` and the gate's `_by_result` |
| F6 the cause of the `trt.end.source` gap | the fallback condition, in ADR-025, ADR-024, the record's statement and `i24.last-record-fallback` |
| F7 the report's numbers | `ae.teae.end` is `no_end`; B2's row; B3 and B4 print their problems; the smefacts output with its command; the clean clones |
| F8 `custom:advs-nominal-visits` | every visit left without an analysis visit named; status `conflict` (stated after pass 2, G1) |
| F9 the quotes of `custom:pop-efficacy-scales` | the SAP's population and the Define-XML's visit condition |
| F10 the BMI statement | the height in cm, the rounding half away from zero |
| F11 the sockets' loose rules | DCDECOD's reason; unused brings removed and refused; `missing` the empty text only; `type` the reference's; two writers of one name refused |
| F12 `reached` crossed datasets | per dataset |
| F13 loose ends | the second check compares the other values too; `i28.efficacy-scales`; a test of `build.sockets` |

## The review's second pass

docs/reports/std-2a.review.md, pass 2 on `eebc994` and `7013d98`: signed,
on the condition of the clean clones; G1 to G5 to fix or leave open with a
line in docs/state/std.md, G6 to G8 notes. What changed for each (`ea42e2d`
and the documents after it):

| Finding | Fix |
| --- | --- |
| G1 the Define-XML names AMBUL ECG REMOVAL | `custom:advs-nominal-visits` quotes the comment to its example and cites the code lists AVISIT and AVISITN; stated, `document_rule` (ADR-022 decision 7), per recommendation, pending SME review; SME-42 above and ADR-025 point A corrected; the base session told |
| G2 the Define-XML gives BMIBL one decimal | `custom:demog-bmi-rounded` cites `SignificantDigits="1"` (still a conflict: the formula); SME-38 above, ADR-024 decision 7 and ADR-025 point A say only the tie rule rests on Pilot 7's specification; the base session told |
| G3 two rows of the line table | removed: SME-20 to SME-22 cite efficacy.jsonl |
| G4 the SME-37 block | the script's output as printed; the script stays outside the repository; into smefacts with std-2c (docs/state/std.md, "Open") |
| G5 a socket's record not held to its variable | `problems`: a socket's custom record binds `adam:<dataset>.<variable>`, a given column's a variable of its dataset; unit tests plant both |
| G6 the probe shows reach | left open (docs/state/std.md, "Open"); ADR-025's words claim reach only |
| G7 `outside_problems` reads no comparator or pooling | left open (docs/state/std.md, "Open"): on the pilot every element is IN or EQ and each race group one EQ value (pass 2's reads) |
| G8 an `outside` that is not a mapping | a problem, not an error, for `outside` and `datasets`; unit tests plant both |

Pass 3, on `ea42e2d` and `9a2695d`: signed, on the condition of the clean
clones of `ea42e2d` and of their results in this report (H1). The clean
clones passed; their results are above ("The result", "The gate", the
table of clean clones) and docs/reports/std-2a.gate.log is the log of
`ea42e2d`. H2, the count of ADR-024 decision 2d (11 of the pilot's 22
conflicts), and H3, a sentence under the SME-37 output, are fixed; H4 (a
list under a dataset's `give` or `take` raises) is left open in
docs/state/std.md.

## Incident

On 2026-12-04, while locating an installed Python package under WSL, one
`find /` was started. It walked /mnt, which holds the Windows drives and
with them the folder `reference/`. It was stopped at its time limit and
printed nothing: no file there was read or listed into the session, and
nothing entered the repository. Packages are now found by Python's import
paths only.
