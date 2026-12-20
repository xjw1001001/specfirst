# real-4d The laboratory tables (14-6.01 to 14-6.04): report

Date: 2026-12-16. Branch: `track/real4d`, cut from `track/real4` `3ba519f`.
Part real-4d of work package real-4 (ADR-044; docs/reports/real-4.md, "Plan:
the fan-out").

## Status

- Built: the reporting event gold/events/csr-real-4d.json (33 analyses, 17
  groupings, 20 data subsets, 4 methods); the layouts
  gold/layout/Out14-6-01.yaml to Out14-6-04.yaml; 13 decision records
  (gold/decisions/csr-real-4d.jsonl); the results entry `csr-real-4d` of
  kit.yaml with its decision file; the exceptions
  gold/exceptions/csr-real-4d.yaml; the reference records of the four tables
  (`specfirst kit lock --references`), each parsed grid signed off by a
  reviewer against the images of its pages (gold/signoffs.jsonl);
  tests/unit/test_real4_real-4d.py.
- No spec of our own: every table reads the reference ADSL, ADLBC and ADLBH.
  14-6.03 stays in D1 (ADR-044's amendment of 2026-12-16, E28 after real-4d).
- 14-6.04 equals the CSR in every cell. 14-6.02 and 14-6.03: every count
  and every p-value equals the CSR's but the counts of 0, each classed (45 a
  table). 14-6.01: every differing cell is classed with a proof that holds
  (182 by display.pattern.signed, 1 by half_in_floating_error). The results
  of both engines agree; one mean that is 0 up to floating error agrees
  within the scale of its cell (S-lab3).
- The final check, of `2806d19` (S-lab1 to S-lab3 merged): results, grids
  (22 outputs) and references (17 of 17 signed off) pass; exit 0.
- The review (R7): docs/reports/real-4d.review.md. Pass 1's findings F1 to
  F8 are done (F9 is real-4's); pass 2 signs with only S-lab3, the final
  check, the final test run and `make test` open, all now done. Its note
  F10 (the order sentence of r4d-lab-order) is done; F11: the final check
  logs the check's own exit status.
- `make test` on `2806d19`: 4966 passed, 109 deselected. Pushcheck of the
  commits a push sends: 0 findings.

## What was read

CLAUDE.md; docs/reports/real-4.md (the fan-out, the briefs of real-4c and
real-4d); ADR-044 with its amendments; ADR-032 decisions 2, 3, 7 and 8; PLAN.md
decision 17 and sections 4.5 and 4.8; kit.yaml; the layout spec v0
(specfirst.machine.layout); the modules csr, grid, ard and decisions; real-4b's
event, layouts, records, exceptions and tests as the model. The SAP in
poppler's text (sections 8, 8.3, 8.4.1, 11.5; templates 15 to 18); the
Define-XML of the ADaM data (the analysis results metadata of Tables 14-6.02
to 14-6.04, the comments of AENTMTFL, ABLFL, ANRIND and ALBTRVAL); the CSR's
pages 80 to 131 through the wide reader, into a scratch folder outside every
checkout. No CSR text is in git but the `csr:` texts of the exceptions file.

Not read: the folder reference/ of the parent folder of the checkouts. No
listing or search went above this checkout.

## The four tables

| Table | Pages | Rows by | Columns | Kinds |
|---|---|---|---|---|
| 14-6.01 | 80-94 | parameter, visit (baseline, Weeks 2 to 26, end of treatment) | per arm N, mean (SD) of the value and of the change | K2, K4, K9 |
| 14-6.02 | 95-96 | parameter | per arm low, normal, high; p-value | K6, K8, K9 |
| 14-6.03 | 97-98 | parameter (change from the previous visit) | as 14-6.02 | K6, K8, K9 |
| 14-6.04 | 99-131 | parameter, week, n and the categories that occur | per arm normal and high at baseline | K2, K7, K9 |

Chemistry from ADLBC, then hematology from ADLBH, each a section (K9): 18 and
12 parameters. The five hematology parameters of cell morphology are not
shown.

## 14-6.03 from the reference ADaM (E28)

E28 held that Table 14-6.03 reads data outside the reference ADaM. In this kit
it does not. ADLBC and ADLBH carry, for each laboratory parameter, a parameter
of the change from the previous visit (`_<PARAMCD>`). Taken as the analysis
results metadata take them (the record of each subject and parameter flagged
ANL01FL at Weeks 2 to 24) and counted by ANRIND, they give 270 of the 270
counts the CSR prints (measured in scratch on 2026-12-16), and Fisher's exact
test on those counts gives its 30 p-values. 14-6.03 is built like 14-6.02,
with no spec of our own, and stays in D1 (ADR-044's amendment of 2026-12-16).

## The end of treatment (a cross-check after real-4c)

real-4c found that ADVS's records of the end of treatment also take Week 26
values. The same check on ADLBC and ADLBH, the safety set, the 30 parameters
shown:

- Every record at AVISITN 99 is a copy of the record flagged AENTMTFL, and
  every flagged record lies at Weeks 2 to 24: 4428 pairs of a subject and a
  parameter in ADLBC, 2961 in ADLBH, none a value of Week 26.
- The SAP (8.3, template 15's footnote) speaks of the last value observed on
  treatment, prior to or at Week 24; the Define-XML's AENTMTFL flags the
  record of Visit 12 (Week 24) whatever its value. Read as the last
  scheduled visit of Weeks 2 to 24 with a value, ADLBH agrees in every pair.
  ADLBC differs in 3 pairs, all bilirubin: the flagged record of Week 24 has
  no value, so the end of treatment has none, where the last value observed
  is that of Week 20. One more pair has no value on treatment at all.
- 14-6.01's end-of-treatment rows, built from the ADaM's records, equal the
  CSR in every cell. The other reading would add those 3 values to
  bilirubin's N (2 placebo, 1 low dose) and differ from the CSR. 14-6.01
  needs no spec of our own. custom:r4d-lab-end is a conflict (gold builds
  the ADaM's record; a person decides), with an SME candidate.
- real-4c read SAP 11.6's end of treatment of the vital signs as the last
  scheduled visit with a value and built a spec of its own (ADR-044's
  amendment of 2026-12-16). This part reads the laboratory wording the other
  way, as the CSR counts it. The final review should see both side by side.

## The reporting event

Our own file, written from the SAP and the analysis results metadata; it
embeds no result. The safety set (ADSL.SAFFL), the actual arm (ADSL.TRT01A).
Per dataset:

- 14-6.01: the summary of AVAL and of CHG by arm, parameter (A to Z by the
  CSR's label) and analysis visit (AVISITN 0 to 26 and 99).
- 14-6.04: the subjects normal and high at baseline (data subsets on BNRIND,
  with a category ANRIND that week), counted by arm, parameter and week (the
  row n), and by category (count and percent of the row n).
- 14-6.02 and 14-6.03: the record flagged ANL01FL at Weeks 2 to 24, with a
  category of the normal range (LBNRIND) or of the change from the previous
  visit (ANRIND of the parameters `_<PARAMCD>`); per category a data subset
  and an analysis (count and percent of the subjects with a category, by arm
  and parameter in the order of the test codes); Fisher's exact test per
  parameter, the arm by the category.

## The decisions

13 records, unit `tfl-lab`, each "(Recommended, pending SME review)".

| Record | Status | Scoring | What it decides |
|---|---|---|---|
| custom:r4d-lab-records | stated | scored | safety set, actual arm, ADLBC and ADLBH, the parameters shown |
| custom:r4d-lab-baseline | stated | scored | baseline at Week -2 (ABLFL); CHG; BNRIND |
| custom:r4d-lab-visits | stated | scored | scheduled visits only; the visits of 14-6.01 and weeks of 14-6.04 |
| custom:r4d-lab-end | conflict | scored | the end of treatment: AVISITN 99, the copy of the AENTMTFL record, against the SAP's last value observed |
| custom:r4d-lab-shift | stated | scored | 14-6.04: baseline normal or high, ANRIND by week, the row n |
| custom:r4d-lab-display | stated | scored | 14-6.01: template 15's decimals, the sign of zero dropped |
| custom:r4d-shift-display | asked | rule_choice | 14-6.04: count and percent, a count of 0 alone |
| custom:r4d-lab-order | asked | rule_choice | sections, parameter orders, category orders, as the CSR |
| custom:r4d-lab-texts | asked | rule_choice | labels, stubs, footnotes as the CSR; no column low at baseline |
| custom:r4d-freq-normal | conflict | scored | 14-6.02: the flagged record's LBNRIND (the Define-XML's ANL01FL: largest ALBTRVAL), against the SAP's "any" rule |
| custom:r4d-freq-previous | stated | scored | 14-6.03: the flagged record's ANRIND of `_<PARAMCD>` (the Define-XML's ANL01FL: largest absolute change) |
| custom:r4d-freq-test | stated | scored | Fisher's exact test of the 3x3 table per parameter |
| custom:r4d-freq-display | stated | scored | 14-6.02/03: count and percent also for 0; p-values with 3 decimals |

Every quote is found in its document by the kit's own reader
(decisions.Quotes): 37 citations, of the SAP and the Define-XML, in the
test `test_every_quote_stands_in_its_document` (its run is in "The tests").
The records against the event (decisions.problems, the function of the
gates' decision check) are held by
`test_the_decision_records_fit_their_schema_and_bind_the_event`: no problem,
every element of the event bound. `specfirst build` and `check` do not run
the decision check; real-4's gate does.

## The layouts

Layout spec v0, each file with a header that names its records.

- Out14-6-01: `columns.within` N, mean (SD), change (K2); two `group_rows`
  blocks, chemistry and hematology (K9), by parameter and visit (K4), the
  change skipped at baseline; mean "XX.X", SD "XX.XX", rounded half away from
  zero.
- Out14-6-02 and Out14-6-03: `columns.within` low, normal, high and the
  column of the p-values in `columns.extra` (K10, real-4's S-lab1); two
  `groups` blocks (K6), one analysis per item, the p-value from the block's
  `extra` (Fisher's exact test, split by the block's parameters, "X.XXX"); a
  header row of the arms' N.
- Out14-6-04: `columns.within` normal and high at baseline (K2); two
  `group_rows` blocks by parameter, week and category, a lead row n, the
  categories that occur (K7), a count of 0 alone (`zero`).

## The tests

The final run, on `2806d19` (S-lab1 to S-lab3 merged):

```text
$ ruff check tests/unit/test_real4_real-4d.py tests/unit/test_kit.py
All checks passed!
$ python -m pytest -q --no-header -p no:cacheprovider tests/unit/test_real4_real-4d.py tests/unit/test_kit.py
100 passed in 242.06s (0:04:02)
```

57 of them are this part's (tests/unit/test_real4_real-4d.py), none skipped
with the fetch cache present: the event and layouts on invented data with
the grids and p-values worked out by hand, the records against the event
and their quotes, the exceptions, the references, the pilot's four grids
against the CSR, and the planted defects of each.

The full unit suite, once, on `2806d19`, under a slot of the heavy lock:

```text
$ python -m specfirst.resources hold real4d-maketest -- make test
4966 passed, 109 deselected in 8805.42s (2:26:45)
make test exit 0
```

Before the push, the scan of the commits it sends (on `2806d19`; the
pre-push hook runs it again on the tip):

```text
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 109 commits, 385 files, 41928 lines scanned; 0 findings
```

## The build and the comparison with the CSR

The final check, of `2806d19` (S-lab1 to S-lab3 merged), its lines for this
part; each log ends with the command's own exit status (review, F11):

```text
$ specfirst build cdiscpilot01
build cdiscpilot01: 11 datasets, 36034 nodes, 48317 edges, 131 files in <checkout>/build/kits/cdiscpilot01
build exit 0
$ python -m specfirst.resources hold real4d-check -- specfirst check cdiscpilot01
results csr-real-4d, engines: 18603 results in both, 0 disagree; largest relative difference 7.0e-13 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 3.8e-20 of it)
results: pass
grid Out14-6-01 against CSR Table 14-6.01: 3249 cells, 2880 of them printed in the CSR; 3066 equal the CSR, 183 differ, 183 of them with one class and a proof that holds
  counted apart: 1 cells at a half in floating error (half_in_floating_error): the value is ours, the CSR's text that of the value at 12 significant digits
grid Out14-6-02 against CSR Table 14-6.02: 310 cells, 302 of them printed in the CSR; 265 equal the CSR, 45 differ, 45 of them with one class and a proof that holds
grid Out14-6-03 against CSR Table 14-6.03: 310 cells, 303 of them printed in the CSR; 265 equal the CSR, 45 differ, 45 of them with one class and a proof that holds
grid Out14-6-04 against CSR Table 14-6.04: 5418 cells, 3615 of them printed in the CSR; 5418 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grids: 22 outputs, pass
references: 17 records for 17 outputs with a reference; 17 of them signed off at their present grid (grid sign-offs by role: reviewer 17; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0
```

Each of the four grids: "the R engine's rows give the same grid; the mock
shell and the two pages hold; 0 problems"; their texts 0 differ; paths to
SDTM complete (2880 of 2880, 303 of 303, 303 of 303, 3615 of 3615). The one
result near zero is S-lab3's case: the mean of the change of creatinine,
placebo, Week 8, within 1e-9 of its cell's SD.

The check before S-lab3, of `5a4b958`, gave the same grids and references;
results failed only on that mean.

## References and sign-offs

The four reference records were locked from a parse of the fetch cache, then
each parsed grid was compared with images of its pages (pdftoppm 24.02.0,
-png -r 110) by fresh-context reviewers, read as images: 14-6.01 (15 pages,
362 lines), 14-6.02 and 14-6.03 (2 pages, 43 lines each), 14-6.04 (33 pages,
611 lines, in two halves that each named the grid lines of every page; the
halves join at line 324/325 with no gap). No discrepancy. Four lines with the
role `reviewer` were appended to gold/signoffs.jsonl.

## real-4's shared pieces

- S-lab1 (asked 2026-12-16; real-4's K10, ADR-003 point 14; merged at
  `c0da64e`): `columns.extra`, a column after the arms filled per row by a
  block's `extra`; the p-values of 14-6.02 and 14-6.03.
- S-lab2 (asked 2026-12-16; approved by base as a cell proof): the proof
  `half_in_floating_error` of csr.PROOFS, built on real-3's check
  (grid.half_problem, SME-26), for the one cell of 14-6.01 whose mean is a
  half in exact arithmetic but a little under it in floating point, which the
  CSR rounds up. One entry, custom:r4d-lab-display (merged at `692854c`).
- S-lab3 (asked 2026-12-16; approved by base in a scaled shape): the
  agreement of the engines (rule R11) for summary.continuous also within 1e-9
  times the largest absolute non-count result of the same cell, for the one
  mean of the change that is 0 up to floating error (an ADR-002 amendment,
  real-4's).

## Lessons (rows 261 to 266 of docs/lessons.md, numbered at the merge)

- A mean that is 0 in exact arithmetic carries floating noise that differs
  between the engines in relative terms; R11's relative tolerance fails on it.
- A value at an exact half that floating point stores a little under it
  rounds down in Python and up in SAS, whose ROUND allows for that error.
- The kit refuses `reading: {}` over pages (pages already mean the wide
  reader), though the reader takes it.
- In the pilot the frequency tables count the record flagged ANL01FL; its
  copies at the end of treatment (AVISITN 99) are flagged too, so the window
  of Weeks 2 to 24 (the Define-XML's Visits 4 to 12) is part of the
  selection. The Define-XML's value-level comments on ANL01FL state the
  window and the pick; read them before calling a rule undocumented.
- A sign-off of a long table can be split over reviewers if each names the
  grid lines of every page, so the parts join without a gap.
- A planted defect must change the invented grid: one plant of 14-6.04 (the
  categories of the normal range) changed nothing on the data and was
  replaced by one that does.

## SME candidates (SME-117, joined with real-4c's, and SME-121 to SME-129 of real-4's
list, numbered at the merge)

- SME-121: 14-6.02 counts the category of the record flagged ANL01FL (the
  Define-XML's analysis results metadata and derivation, and the CSR), where
  the SAP counts a subject low or high if any scheduled value during
  treatment is. The flag takes the record furthest beyond the threshold
  range (ALBTRVAL), the table counts the normal range, so 48 pairs of a
  subject and a parameter differ: each flagged record is normal, with a high
  value (47) or a low value (1) at another week (custom:r4d-freq-normal).
- SME-117 (with real-4c's reading): 14-6.01's end of treatment has no value
  where the flagged record of Week 24 has none (3 pairs, bilirubin), as the
  Define-XML's AENTMTFL and the CSR have it; the SAP's "last observed value"
  reads as the value of Week 20 (custom:r4d-lab-end, a conflict). real-4c
  read the vital signs' wording the other way.
- SME-122: The one cell of 14-6.01 at a half in floating error, which the
  CSR rounds up: a rule_choice under SME-26 (custom:r4d-lab-display).
- SME-123: 14-6.03: for 126 pairs of a subject and a parameter with both a
  low and a high change, the SAP is silent on the category; the Define-XML's
  flag takes the largest absolute change, the first on a tie
  (custom:r4d-freq-previous).
- SME-124: 14-6.04 shows a count of 0 alone, as the CSR, where template 18
  shows a count and percent; 14-6.02 and 14-6.03 show a count of 0 with its
  percent (SME-106) (custom:r4d-shift-display, custom:r4d-freq-display).
- SME-125: 14-6.01 drops the sign of a mean change that rounds to zero; the
  CSR keeps it (custom:r4d-lab-display).
- SME-126: The percents of 14-6.02 and 14-6.03 are of the subjects with a
  category, as the CSR's footnote says; the templates do not say.
- SME-127: The order of the parameters: A to Z by label in 14-6.01 and
  14-6.04, by test code in 14-6.02 and 14-6.03, copied from the CSR
  (custom:r4d-lab-order).
- SME-128: The footnotes of 14-6.02 and 14-6.03 are the CSR's note on the
  percents, not the templates' notes; the label of the p-values names a
  footnote the CSR does not print (custom:r4d-lab-texts).
- SME-129: 14-6.04 has no column of the subjects low at baseline, which
  template 18 has; no subject of the pilot is (custom:r4d-lab-texts).

## Process notes

- `make install` ran once in this worktree. `specfirst build` took its own
  slot; `specfirst check` ran under `python -m specfirst.resources hold
  real4d-check`. Test runs of this part's file (about 3 minutes) and the
  scratch runs of the engine on the pilot (about 1 minute) ran without a
  slot.
