# real-4 The 16 descriptive CSR tables (D1): report

Date: 2026-12-09. Branch: `track/real4`, cut from `main` `da974f5`.
Work package real-4 of PLAN.md section 13.3 (delivery D1, node N2). This
file holds the plan of the work package so far; the gate evidence, the
classes of the differences and the review follow in later sections.

## Status

- Step 1, the inventory: this section ("Plan: the inventory"). No code yet.
- Step 2, the fan-out: proposed to the base session ("Plan: the fan-out")
  and agreed on 2026-12-09, with its answers to the four questions
  ("The base session's answers").
- Shared piece 4, the three registry entries of ADR-044 decision 7, is
  built (section "Shared piece 4", 2026-12-10). Refcheck is on main
  (`f4086c6`, merged here as `f9a5189`, 2026-12-13). Shared piece 2 (the
  kit scaffolding) is built before piece 1 (the parser), so that the parts
  can start (section "Shared piece 2"); piece 3 (the layout kinds) follows
  the parts' needs.
- Shared piece 2b (a project of our own) and the cell proof `as_printed`
  are built; main `65f7022` is merged as `c53d633` (section "The merge of
  main 65f7022").
- Piece 1, the wide reader, is built (section "Piece 1: the wide reader";
  ADR-044's amendment of 2026-12-13 (2)): all 86 pages of the 13 tables
  refcheck's parse does not read are read whole; the five efficacy records
  are re-pinned with their grids unchanged. Main `27580f6` is merged as
  `a049401`, and the full `make test` on it passes (3923 passed; section
  "The merge of main 27580f6 and the full make test"). Main `57442fe`
  (exam-testonly and catalog-4c) is merged as `9629481`, and the full
  `make test` on it passes (3983 passed; section "The merge of main
  57442fe").
- Piece 3, the layout kinds, has begun: K5 and the first part of K4 are
  built (section "Piece 3: K5 and the first part of K4"; ADR-003, the
  amendment of real-4, points 4 and 5), then the first part of K6, K8
  and the second part of K4, for 14-1.03 (section "Piece 3: K6, K8 and
  the second part of K4"; points 6 to 8). The full `make test` on
  `91a8562`, which holds both, passes (4052 passed; same section).
- Main `27b8869` (gen-1b and gen-2c) is merged as `a9710a4`: main's
  `count.records` is taken whole, real-4's tests of its use kept beside
  it, and lesson 231's check of A5 passes on the merge; the full `make
  test` on it passes (4411 passed; section "The merge of main
  27b8869").
- Piece 3 goes on: the second half of K6 (no key), K5 for 14-5.0x, K1 and
  the third part of K4 are built (section "Piece 3: K6's second half, K5
  for 14-5.0x, K1 and K4's third part"; ADR-003, the amendment of real-4,
  points 9 to 11), and the full `make test` on `76e0883` passes (4473
  passed). With them the kinds of real-4c are in. Then K3, column sets,
  for 14-4.01, with three rules of the wide reader for real-4a; the five
  records are re-pinned with their grids unchanged (section "Piece 3: K3,
  column sets, and three rules of the reader"; point 12; ADR-044, the
  amendment of 2026-12-14); S3, display.pvalue in an other_build proof and
  statement 7 (section "Piece 3: S3, display.pvalue in an other_build
  proof, and statement 7"; ADR-032 and ADR-044, the amendments of
  2026-12-14); S2, rows in another order (section "Piece 3: S2, rows in
  another order"; ADR-032, the amendment of 2026-12-14); S4, the texts
  proof quoted (section "Piece 3: S4, footnotes worded as the documents
  word them"; ADR-032, the amendment of 2026-12-14); S5 and S6, two more
  proofs of a footnote (section "Piece 3: S5 and S6, two more proofs of a
  footnote"; ADR-032, the amendments of 2026-12-14); K2, K7 and K9, the
  kinds of real-4d's laboratory tables (section "Piece 3: K2, K7 and K9,
  the kinds of the laboratory tables"; ADR-003, the amendment of real-4,
  point 13).
- Main `cbe417c` (spike-csr and #37) is merged as `e352939` without a
  conflict; lesson 231's check of A5 passes on the merge, and the full
  `make test` on it, which holds K3, the reader rules, S3, S2 and S4,
  passes (4630 passed; section "The merge of main cbe417c").
- Main `eb99e42` (catalog-4c's freeze of version 4) is merged as
  `691c237` and main `3096574` (gen-f8) as `70aa1a5`, each with one
  conflict, docs/lessons.md (this work's row of piece 1 followed
  main's); lesson 231's check of A5 passes on each, and the full `make
  test` on `92682e7`, which holds S5, S6, both merges, K2, K7, K9 and
  real-4a, passes 4756 tests and fails 3, the pins of
  tests/unit/test_kit.py that real-4a's entry changed; with the pins of
  real-4a's entry the file passes (lesson 255; section "The merges of
  main eb99e42 and 3096574").
- Main `5c7bef6` (gen-f8b) is merged as `230b15e`, with one conflict,
  docs/lessons.md (this work's rows followed main's 234); lesson 231's
  check of A5 passes on it; its full `make test` was cancelled while it
  waited for a slot, and the one on the merge of real-4b holds it
  (section "The merge of main 5c7bef6").
- Main `5da260d` (fix-2, read-3b) is merged as `1898ed3`, with one
  conflict, docs/lessons.md (this work's rows were then 240 to 252); the
  counts of the eight tables built so far are pinned in the gate
  (`eb511a5`); the kit check on the tip gives every grid and cell line
  unchanged; empty markers in kit.yaml for real-4c and real-4d (section
  "The merge of main 5da260d").
- S7, a footnote whose flag marks nothing on its page: display_flag's
  second way, from a cell entry of another output of the same decision
  (section "Piece 3: S7, a footnote whose flag marks nothing on its
  page"; ADR-032, the amendment of 2026-12-15).
- real-4a is merged as `92682e7` (section "The merge of real-4a"): its
  five tables are built and compared with the CSR, each difference with
  one class and a proof that holds, and its five grids signed by its
  reviewer; the check on the merge gives the same lines.
- real-4b is merged as `6cbb3d9` (section "The merge of real-4b and the
  full make test"): its three tables are built and compared with the
  CSR, each difference with one class and a proof that holds, and its
  three grids signed by its reviewer; the check on the merge gives the
  same lines for all 18 grids, and the full `make test` on `6cbb3d9`,
  which holds S7, the merge of main `5c7bef6` and real-4b, passes in
  full (4825 passed). The other eight tables, real-4c's and real-4d's,
  are not built yet; the gate, the final review and the merge into main
  wait for them (the base session, 2026-12-16).
- real-4c and real-4d started on 2026-12-16 (the base session, for the
  owner), each in its own worktree from `3ba519f`. ADR-044's amendment of
  2026-12-16 (E28 after real-4d: 14-6.03 stays in D1 with no spec of our
  own; real-4c's spec of a reading of the SAP's end of treatment) and its
  PLAN.md edits are `11c5f16`. K10, extra columns beside columns.within,
  for 14-6.02 and 14-6.03 (S-lab1): its tests `88faed2`, its code
  `0ee6007` (section
  "Piece 3: K10, extra columns beside columns.within"; ADR-003, the
  amendment of real-4, point 14); the kit check on the tip gives every
  grid and the references unchanged. S-lab2, a cell proof
  half_in_floating_error for one mean of 14-6.01, with a gap of the judge
  closed on the way: `32c747b` to `2a29983` (section "Piece 3: S-lab2, a
  cell proof half_in_floating_error"; ADR-032, the amendment of
  2026-12-16 by real-4, S-lab2). Pushed as `692854c`. S-lab3, rule R11
  near zero for summary.continuous, in the build only: tests `378f147`,
  code `1360e4d` (section "Piece 3: S-lab3, rule R11 near zero for
  summary.continuous"; ADR-002, the amendment of 2026-12-16 by real-4;
  BACKLOG i32.engine-floor-generator). Pushed as `a99953d`. The plants of
  D13, D16 and D17 of tests/defects, which real-4's references and files
  of exceptions had broken, fixed in the tests alone: `c086701` (section
  "Piece 3: the planted defects D13, D16 and D17"; lesson 260). Pushed
  as `20bb112`. real-4c is merged as `54eeb22` (section "The merge of
  real-4c"); the counts of its four tables are pinned for the gate
  (`759fb35`, `b4cdaf1`). Pushed as `8f812ab`. real-4d is merged as
  `ccdf64d` (section "The merge of real-4d"); the counts of its four tables
  are pinned (`1531b65`, `aae1cda`), so the gate's check "descriptive" pins
  all 16 tables. Both parts are merged: the package end waits for the
  merge of main after catalog-4d2. Pushed as `c4bb552`; tests/defects
  passes on it, 116 passed (section "tests/defects on the merged tip").
  How each case of E28 ended: section "E28: what the reference ADaM lacks
  or derives otherwise". The gate real-4 passes as a dry run on a clean
  clone of `c4bb552`, 13 of 13 checks (section "The gate real-4 on a clean
  clone, a dry run"); all gates run again on the merged tip at the package
  end. The final fresh review's first pass read four areas at `26c236a5`;
  its findings are fixed tests first: the plants `5e90ee24`, the fixes
  `68ce6549` (section "The final review, first pass: the fixes"; ADR-032's
  amendment of 2026-12-20, and paragraphs in ADR-002, ADR-003 and
  ADR-044). The kit is re-locked for R1 with every grid unchanged; STRICT
  tests/defects (116) and the unit suite (5101) pass on it. The second
  pass (section "The final review, second pass"): M and R pass, C passes
  with one condition, C2-1, fixed failing closed (plant `1d2ad622`, fix
  `fa8d2c3a`, with the notes the base session approved); the scan of
  gold's decision records and layouts against the CSR for rule 4
  (scripts/real4_rule4_scan.py) rewords one statement (`1c40b509`). The
  lead review (docs/reports/real-4.review.md, `865755ea`): pass with
  conditions; I1 to I5 are fixed or ruled (section "The lead review and
  its fixes"): the recomputation keeps the pilot's three events and names
  those it leaves out (I5), the flag tests are in invented words (I2),
  SME-117 and the two end-of-treatment records say which half of the
  Define-XML's comment each reads (I3, I4), and two footnotes of
  csr-real-4d stand in gold as the CSR prints them, the one exception to
  rule 4's line for gold, with the owner's say before the merge into main
  (I1). The scan now reads every tracked text file. A fresh delta review
  follows. At the package end the gates real-3, issue-29 and issue-31 run
  with the others.
- Main `f5ccd41f` (catalog-4d2) is merged as `28dd692d` (section "The
  merge of main f5ccd41f"): four files conflicted, each keeps both
  sides. Over catalog@4 the pilot's records are proposed, real-4's 50
  among them: D18's pin holds the 126 the build lists, by name, and
  every build of the pilot passes `--allow-proposed`. This work's
  lessons are 247 to 276; real-4c's SME point on the rows of 14-3.10 is
  SME-145. The kit check on the merge gives every verdict line as
  before, and every grid as before but for the stamp. Strictly on
  `93af9f73`: tests/defects 117 passed; the unit suite 5300 passed and 1
  failed, main's guard test of issue #63 against real-4's
  test_count_records_house.py, which now calls `r_engine.need()` (lesson
  276; "The strict runs before the push"). Pushed as `53edd58f`; the
  final fresh review at `53edd58f` passed with conditions F1 and F2, both
  met ("The final review's findings").
- The package end: 40 of 40 gates passed on clean clones, catalog-4d2's
  38 with real-4 and real-2: 12 on `53edd58f`, 7 on `56a60487`, 21 on
  `9d300b97`, which adds ops-3's unit suite in parts ("The package end:
  40 gates on clean clones"). The code is on main since 2026-12-22
  (`f8482cf0`, `b3cb91f2`).

## What was read, and how

- PLAN.md sections 2.3, 3 (E22 to E28), 4.8, 7.3, 7.4, 13.3 and appendix D;
  docs/state/real.md (Next, the handovers of real-3, real-3a, real-5a,
  real-5b, issue #27); docs/lessons.md; ADR-003 with all its amendments,
  ADR-012, ADR-021, ADR-022; `kits/cdiscpilot01/kit.yaml`;
  `src/specfirst/machine/layout.py` (the docstring is the format) and the
  registry `standard/methods/`; the house templates of `open-default@3`.
- The work of the session refcheck as pushed on `origin/track/real`
  (`319dcae`, read only): ADR-032, `specfirst.machine.csrparse`,
  `references`, `accepted`, `standard/accepted@1/accepted.yaml`, and its
  sections of docs/state/real.md. real-4 plans against it; it is not on
  main yet.
- The CSR pages of the 16 tables, 89 pages in all, read as text with
  poppler 24.02.0 (`pdftotext -layout`, one page at a time) from the pinned
  `CSR.pdf` of Pilot 6 (SHA-256 `0cab016c...d842d`, the hash kit.yaml
  pins). The text was written to a scratch folder outside every checkout
  and is not committed (rule 4). This report describes the tables in its
  own words and quotes no footnote.
- The columns of the reference ADaM datasets ADSL, ADLBC, ADLBH, ADVS and
  ADQSADAS, and the file lists of the pinned ADaM and SDTM folders of Pilot
  7 (read only, from the fetch cache).

## Plan: the inventory

### Where the kit stands

`kits/cdiscpilot01/kit.yaml` lists 10 outputs. None of them is one of the
16 tables of appendix D.1:

- Five are outputs of CDISC's ARS example (`common-safety-displays`), with
  their own layouts: the demographics `Out14-1-1`, the adverse event
  summary `Out14-3-1-1`, adverse events by organ class and term
  `Out14-3-2-1`, and the vital signs `Out14-3-3-1a` and `Out14-3-3-1b`.
  Their reference is the example's formatted values, not the CSR. Three of
  them carry content close to CSR tables (14-2.01, 14-5.01, 14-7.01 and
  14-7.02), on other rows, columns and populations; their analyses are not
  the CSR's and are not reused as such.
- Five are D2 tables of the slice `efficacy-first` (real-5a, real-5b):
  14-3.01, 14-3.03, 14-3.05, 14-3.11 and 14-3.13, each with a CSR
  reference of one page (`reference: {csr, page, table}`).
- E24 (14-2.01) and E25 (14-5.01) reproduced two D1 tables with the
  evidence spikes, not with the machine (ADR-021, decision 2). They are the
  starting point of two families and give their targets: 244 and 1,175
  printed cells.

So all 16 tables are new to the kit: an ARS reporting event, layouts,
decision records, CSR references and, for two tables, ADaM specs of our
own.

### Per table

Pages are those of `CSR.pdf` (appendix D). "Exists" and "new" are measured
against `main` `da974f5` and refcheck's branch. The layout kinds and rules
named here (K1 to K9, P1 to P10, D1 to D6) are listed in the next
subsections.

| Table | Pages | Population (header N) | Datasets | Methods (registry) | Layout | Display | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 14-1.01 Populations | 43 (1) | all subjects; N by planned arm, total column | ADSL (ITTFL, SAFFL, EFFFL, COMP24FL; study completion from the disposition variables, to confirm) | count.subjects, percent.subjects: exist | analyses block, total column: exist | percent without decimals inside "( %)": a pattern, exists | One row per analysis set; one row has no flag of its own in ADSL. |
| 14-1.02 End of study | 44 (1) | ITT; total column | ADSL (COMP24FL, DCREASCD, DISCONFL) | count, percent, Fisher exact (any r x c, exact): exist | groups blocks with defined groups, a group of zero records kept (rule I8), total column: exist; p-values on chosen rows of a groups block: new (K5) | p-value at 4 decimals with a lower bound text without a leading zero: `below` exists; a count of zero shown with its zero percent here, not alone | Which rows carry a test, and on which table (all reasons, or one reason against the rest), is read from the SAP and the printed counts first. A footnote marker stands in a row label. |
| 14-1.03 Subjects by site | 45 (1) | all subjects; total group | ADSL (SITEID, SITEGR1, ITTFL, EFFFL, COMP24FL) | count.subjects: exists | three columns per arm and per total (`within`) with one row per site: new (K6); the pooled site as a second stub column: new (K4); a total row: new (K6) | counts only | `within` admits header and by_groups blocks only today. |
| 14-2.01 Demographics | 46 to 48 (3) | ITT; total column | ADSL (AGE, AGEGR1, SEX, RACE, ETHNIC, MMSETOT, DURDIS, DURDSGR1, EDUCLVL, WEIGHTBL, HEIGHTBL, BMIBL, BMIBLGR1) | summary.continuous (no quartiles), count, percent, ANOVA, chi-square: exist | statistics and groups blocks, total column, extra p-value column: exist; a characteristic's p-value on its "n" row as well as on its first group: new (K5) | fixed decimals per statistic: exist; percent below 1 shown with a bound: `below` exists, to confirm on a percent; a count of zero shown alone: `zero` exists | E24: 244 of 244. Race is shown as origin (E15), a custom grouping from RACE and ETHNIC. A block splits across a page break. |
| 14-3.10 ADAS-Cog over time | 58 (1) | efficacy | ADQSADAS (AVAL, BASE, CHG, AVISIT, DTYPE for LOCF, the window variables) | summary.continuous: exists | statistics as columns, arm and visit as rows: new (K1); the windowed and the LOCF visits as rows of one arm | minima and maxima without decimals, the rest fixed | The baseline mean and SD among the subjects with the visit are a second analysis per row (BASE). |
| 14-4.01 Exposure | 62 (1) | completers at week 24 and safety, side by side | ADSL (AVGDD, CUMDOSE, COMP24FL, SAFFL) | summary.continuous: exists | two column sets, each the arms of another analysis set under its spanner with its own header count: new (K3) | fixed decimals | No total column. |
| 14-5.01 TEAE by SOC and PT | 63 to 78 (16) | safety | ADAE (TRTEMFL, AEBODSYS, AEDECOD), ADSL | count.subjects, percent.subjects, Fisher exact 2 x 2 per row: exist; count of events: new (`count.records`, named by the house template but not in the registry) | terms block with nested terms, organ class A to Z, terms by the count of the high dose (`descending_in_column`), the cell of a zero, an overall row: exist; the events beside the subjects under each arm (one cell, or two columns per arm): to settle (K6) | p-values: bounds above 0.99, an asterisk below 0.15, trailing zeros dropped, rounded twice (E25): new (D1 to D4); terms cut at 38 or 40 characters: new (D5) | E25: 1,175 of 1,175 with the three display rules. A long label wraps onto a second line of the page. An empty p-value where both arms have no subject. |
| 14-5.02 Serious TEAE | 79 (1) | safety | ADAE (AESER), ADSL | as 14-5.01 | as 14-5.01 | as 14-5.01 | Two typing errors on the line of counts and the labels: a missing blank in an arm's label, which `accepted@1` accepts (`case_and_punctuation`); and a doubled bracket in a count, which refcheck compares as a cell of the header, where no proof fits (the amendment of ADR-044 after refcheck, item 3, open). |
| 14-6.01 Lab continuous by visit | 80 to 94 (15) | safety | ADLBC, ADLBH (PARCAT1, PARAM, AVISIT, AVAL, BASE, CHG, ABLFL, AENTMTFL) | summary.continuous (n, mean, SD): exists | per arm three columns (N, mean (SD) of the value, of the change); one row per visit under a parameter under a lab category: new (K2, K4); analyses of two datasets in one output: to verify (K9) | fixed decimals; a mean change that rounds to zero keeps its minus sign on the page, against statement 5 of `display.pattern` (D6) | A last on-treatment row ("End") with a footnote marker in its label. |
| 14-6.02 Lab beyond normal range | 95 to 96 (2) | safety; N in the arm's spanner | ADLBC, ADLBH (ANRIND or the reference range variables, on-treatment records) | count, percent with the denominator of subjects with an assessment, Fisher exact 3 x 3 (E27): exist | three columns per arm (low, normal, high) with the count in the spanner, one row per parameter under a lab category, a p-value column: new (K4, K8), `within` with a groups block (K6) | p-value at 3 decimals, trailing zeros kept; a count of zero shown alone | E27: the 3 x 3 reading gives all 59 printed p-values on the printed counts. One category per subject and parameter (the most extreme, to confirm). |
| 14-6.03 Lab change from previous visit | 97 to 98 (2) | safety | a dataset the reference ADaM lacks (E28) | as 14-6.02 | as 14-6.02 | as 14-6.02 | See "The two tables of E28". |
| 14-6.04 Lab shifts by visit | 99 to 131 (33) | safety; N in the arm's spanner; only subjects with a baseline | ADLBC, ADLBH (BNRIND or the threshold ranges A1LO, A1HI, ANRIND, AVISIT) | count, percent of the column's n: exist | per arm two columns (baseline normal, baseline high); per parameter and week a row "n" and one row per category reached: new (K2, K4); rows shown only where a category occurs: new (K7) | counts with integer percents | Which variables carry the "threshold ranges" is read from the SAP and the data. No p-value. |
| 14-7.01 Vital signs, baseline and end | 139 to 143 (5) | safety | ADVS (PARAM, ATPT, AVISIT, AVAL) | summary.continuous: exists | statistics as columns; rows measure, position, arm, time: new (K1, K4); the arm's N in a body column: new (K4) | fixed decimals | End of treatment is the last on-treatment value up to week 24. |
| 14-7.02 Vital signs, change | 144 to 147 (4) | safety | ADVS (CHG) | summary.continuous: exists | as 14-7.01 | fixed decimals | |
| 14-7.03 Weight | 148 (1) | safety | ADVS (weight: AVAL and CHG) | summary.continuous: exists | as 14-7.01, two measures | fixed decimals | |
| 14-7.04 Concomitant medications | 149 to 150 (2) | safety | a dataset from SDTM CM (E28) | count.subjects, percent.subjects: exist | terms block, class A to Z, medication by the placebo count (`descending_in_column`), an overall row: exist | integer percents; a count of zero shown alone | See "The two tables of E28". No footnote. |

Pages by table: 1, 1, 1, 3, 1, 1, 16, 1, 15, 2, 2, 33, 5, 4, 1, 2: 89 pages.

### Methods

Every statistical method the 16 tables need is in the registry today:
`count.subjects`, `percent.subjects` (with a referenced denominator),
`summary.continuous`, `test.chisq`, `test.anova.oneway` and
`test.fisher.exact` (exact for any r x c table, E27). D1 needs no model and
no CMH test.

New entries (none is added before the session methods, issue #32, has
merged; the base session sets the order):

| Entry | Kind | For | What it fixes |
| --- | --- | --- | --- |
| `count.records` | descriptive, Python and R | 14-5.01, 14-5.02 | The number of records of the cell (the events), not of subjects. The house template `open-default@3/ars/common.yaml` names it already (`Mth_EventCount`); the registry has no entry, so the house's events column cannot be built today. Needs vectors and a template of `specfirst.recompute` (ADR-021). |
| a p-value display entry (or options of one) | display | 14-1.02, 14-2.01, 14-5.0x, 14-6.02, 14-6.03 | D1 a bound text above the largest shown (above 0.99); D2 a flag appended below a threshold (an asterisk below 0.15); D3 trailing zeros dropped or kept, the leading zero of a bound dropped or kept; D4 rounding twice, to 4 and then to 3 decimals (E25). The lower bound exists as the part key `below`. |
| a truncation entry | display | 14-5.0x, 14-7.04 | D5 a term cut at a number of characters (E25: 38 or 40). |

A new entry changes `registry.json` and so `registry_sha256` in every
generated kit.yaml and every reader task folder (CLAUDE.md, gotchas); an
entry added does not fail read-2a's kept dry run (ADR-017). `display.pattern`
itself is not changed: it binds that run. D6 (the minus sign of a value
that rounds to zero) needs no new entry: real-5b added
`display.pattern.signed` for the same text in Table 14-3.11, named by an
`other_build` proof; the first version of this paragraph missed it.

### Layout kinds

Measured against `specfirst.machine.layout` on `main`. The list in
docs/state/real.md ("Next": a total column, threshold rules, sorts other
than A to Z, p-value formats) is out of date: the amendment of std-2c to
ADR-003 (2026-12-05) built the total column, the threshold of a terms
block, the sorts `descending` and `descending_in_column`, the cell of a
count of zero (`zero`) and the lower bound of a p-value (`below`).

What the 16 tables still need:

| Kind | What | Tables |
| --- | --- | --- |
| K1 | Statistics as columns: the rows are the groups of one or more row groupings (arm and visit; measure, position, arm and time), the columns the statistics of one or more analyses, with spanners over some | 14-3.10, 14-7.01, 14-7.02, 14-7.03 |
| K2 | One row per pair of row groups (parameter and visit) whose cells are statistics in columns within each arm (count; mean and SD of the value; of the change), and rows of categories under a pair (the shifts) | 14-6.01, 14-6.04 |
| K3 | Column sets: two blocks of columns, each the arms of another analysis set under its spanner, each with its own header count | 14-4.01 |
| K4 | Levels of the stub: more than one level of row heading (lab category, parameter, visit, statistic; measure, position, arm, time) and stub cells beside the label (the pooled site; the arm's N in the body). Grid schema version 0 has `section`, `label` and `indent` only: the levels are written into those (joined texts), or the schema changes (an ADR the owner approves). ADR-044 proposes the first. | 14-1.03, 14-6.0x, 14-7.01 to 14-7.03 |
| K5 | Extra cells on chosen rows of a groups block, not only its first row: the p-value on the "n" row of a characteristic, on chosen categories | 14-1.02, 14-2.01 |
| K6 | `within` together with a groups block and a total row (three counts per arm, one row per site); and the cell of a terms block across two sub-columns per arm (subjects and events) | 14-1.03, 14-5.0x, 14-6.02, 14-6.03 |
| K7 | Rows of a group shown only when it occurs: a category reached by no subject at that week has no row | 14-6.04 |
| K8 | The count of an arm inside its spanner label: the grid keeps it as a header cell (ADR-003, decision 4); the comparison maps the CSR's spanner to label and count | 14-6.02, 14-6.03, 14-6.04 |
| K9 | Analyses of two datasets in one output (chemistry from ADLBC, hematology from ADLBH): an analysis names its dataset, so the ARS file allows it; the builder, the trace and the recomputation are to be verified on it | 14-6.01 to 14-6.04 |
| K10 | Extra columns beside `within`: after the columns of every arm, one column filled in each row (the p-value of the table of arm and category of the row's parameter); found by real-4d (2026-12-16) | 14-6.02, 14-6.03 |

Each kind lands with its unit tests and a planted layout that must fail
(rule R5), in an amendment of real-4 to ADR-003, as real-5a, real-5b, issue
#31, real-3 and std-2c did.

### The parser of the CSR pages

`specfirst.machine.csrparse` (refcheck, format 1) reads one page per
output; it cuts a line into tokens of words joined by single blanks and
places a token in the nearest column, and it holds that every word of the
page stands in exactly one field. The 89 pages need, beyond it:

| Need | What the pages show | Tables |
| --- | --- | --- |
| P1 | A table over several pages: the header and the titles repeat, the body goes on, a block or a parameter's rows split across a page break, the page number of the page header changes | 14-2.01, 14-5.01, 14-6.01, 14-6.02, 14-6.03, 14-6.04, 14-7.01, 14-7.02, 14-7.04 |
| P2 | Cells and labels joined by a single blank (a label running into the first count; a count running into a mean), so tokens cannot be cut at two blanks: the columns come from the places of the header's labels | 14-3.10, 14-6.01, 14-7.01 to 14-7.03, some lines of 14-6.02 to 14-6.04 |
| P3 | Cells with blanks inside them (a mean and its SD in brackets, padded unevenly by pdftotext) | 14-6.01, 14-6.02 to 14-6.04 |
| P4 | A row label wrapped onto one or two more lines without cells (at the left margin or under the label) | 14-5.0x, 14-6.02, 14-6.03, 14-7.01 to 14-7.03 |
| P5 | A header of several lines: spanners with an underline of `_` or `-`, sub-labels under each arm, the count inside a spanner, a header of the row labels over two lines, a header with a spanner inside dashes | 14-1.03, 14-3.10, 14-4.01, 14-5.0x, 14-6.0x, 14-7.0x |
| P6 | Stub columns: two to five fields of the row heading side by side (pooled site and site; parameter, week and category; measure, position, arm, N and time) | 14-1.03, 14-6.04, 14-7.01 to 14-7.03 |
| P7 | Section headings without cells, one of them underlined by a line of dashes | 14-6.01 to 14-6.04 |
| P8 | Footnotes marked `[n]`, `NOTE:`, `NOTES:`, several `Note:` lines, a footnote without a marker, a footnote marker inside a row label | all |
| P9 | A title over two lines; a table without footnotes | 14-6.03; 14-3.10, 14-7.04 |
| P10 | Typing errors of the page kept as printed (a doubled bracket in a count, a missing blank in an arm's label) | 14-5.02 |

Two constraints come with refcheck's records. Any change of csrparse.py
moves the parser's SHA-256 in the five reference records of the efficacy
tables: the parser must give the same five grids (their hashes stay, so
their sign-offs stand) and the records are re-pinned with a reason. And
the completeness check must hold on every one of the 89 pages: a word in
no field or in two fails the parse.

A multi-page table needs a reference record that names its pages: the
`references` block of kit.yaml names one `page` today.

Measured (2026-12-09): refcheck's `csrparse.py` as pushed (`319dcae`),
copied to a scratch folder outside every checkout and run page by page on
the text of the 89 pages (`parse`, then `completeness`). Nothing of the
repository ran or changed.

| Outcome | Pages | Tables |
| --- | --- | --- |
| parsed, every word in one field | 8 | 14-1.01, 14-1.02, 14-2.01 (3), 14-4.01, 14-7.04 (2) |
| no line of counts `(N=...)` under the column labels | 26 | 14-3.10, 14-6.01 (15), 14-7.01 to 14-7.03 (10) |
| the count inside the arm's spanner (K8, P5) | 37 | 14-6.02 (2), 14-6.03 (2), 14-6.04 (33) |
| a line of sub-labels under the arms read as a row without a label (P5) | 16 | 14-5.01 |
| a typing error in a count, a doubled bracket (P10) | 1 | 14-5.02 |
| two texts in the first column, the stub columns (P6) | 1 | 14-1.03 |

"Parsed" is not yet "right": the eight pages' fields are not held against
the page here (14-4.01 has two spanners and two sets of counts over six
columns; 14-2.01's three pages are three parses of one table). Every
failure is in the header, so the body needs (P2 to P4, P6, P7) are not
measured yet.

### The two tables of E28

- **14-7.04, concomitant medications.** SDTM CM is in the kit already
  (`inputs/data/sdtm/cm.parquet`, pinned). The work: a yamaa spec of our
  own for an ADCM-like dataset, from the SAP; what counts as concomitant
  (taken during treatment, or any record) and how a missing class is shown
  are decided against the CSR's own counts (the overall row; the class
  shown for records without a class). The kit has no place yet for a spec
  of our own beside Pilot 7's: a new folder of the kit (proposed
  `gold/adam/`) and a build step that runs it after Pilot 7's project
  (ADR-044). Its trace must reach the SDTM columns like every other.
- **14-6.03, change from the previous visit.** No source in the kit holds
  the dataset. Atorus reads two datasets for it and a copy of them is in
  the PHUSE repository, in another edition of the pilot ADaM (E28); both
  are hints, not truth (E22). The work: the definition of a clinically
  significant change from the previous visit, read from the SAP, written
  as a yamaa spec of our own over ADLBC and ADLBH (or LB), and held
  against the CSR's printed counts and its p-values (the exact 3 x 3 test,
  E27). If the SAP leaves the definition open and the counts cannot settle
  it in time, the table moves to D2 and D1 ships without it (PLAN.md
  section 15), and this report records the move. The PHUSE repository is a
  pinned source already (`phuse`, commit `398a6d3`, third_party/SOURCES.md
  and PLAN.md appendix A; the first version of this section said it would
  be a new one, which was wrong). Its copy of the two datasets is read from
  the fetch cache through specfirst's own fetch and readers, a zip in
  memory, as a hint only: nothing is written into the cache by hand,
  nothing of its data is committed, and the CSR stays the only reference
  (the base session's answer 3). Atorus's programs are pinned too
  (`atorus`, `fc8d658`).

### Decisions that will meet node N2

None is decided here; each will be classified by recommendation with its
proof (N2 as the owner set it for this wave) and sent to the base session
as an SME point when a family has the proof. Known before any build:

- E25, rounding a p-value twice and cutting terms at 38 or 40 characters
  (14-5.01, 14-5.02): gold's rule or the CSR's.
- E27, the reading of "abnormal" for the exact test (3 x 3 against 3 x 2)
  in 14-6.02 and 14-6.03.
- E26, the baseline of a lab value (the last value before the first dose,
  unscheduled included, against Visit 1) where 14-6.01 and 14-6.04 show
  one.
- E15, race shown as origin in 14-2.01 (a custom grouping).
- D6, the minus sign of a value that rounds to zero (14-6.01).
- The definitions of E28 (14-6.03, 14-7.04).
- Which rows of 14-1.02 carry a test, and on which table.

### What other gates meet

- `gates.RECOMPUTE_ANALYSES` is 69, the analyses of the kit's three
  events. Every new event changes it, and the gates that count it
  (issue-29, real-3) with it; `gates.PILOT_GRIDS`, `EFFICACY_GRIDS`,
  `REAL5B_GRIDS` are per output and do not change. Refcheck's
  `gates.TEXTS` names the outputs of the gates issue-43 and issue-39, which
  required every output with a CSR reference to be one of them: from
  shared piece 2 they hold their own outputs only, and the gate real-4
  holds the sixteen.
- The review page of issue #31 (5.6 MB with five outputs) grows with every
  output that has a panel per number. With 16 tables and several
  thousand printed numbers it needs a measurement before the gate.
- A new registry entry changes every generated kit.yaml and every reader
  task folder (`registry_sha256`), as above.

## Plan: the fan-out

Proposed to the base session on 2026-12-09; the base session decides the
number of sessions, the order and when each starts. real-4 starts no
session itself.

### The parts

PLAN.md asks for 4 to 6 sessions by table family. Proposed: four family
sessions, and this session for the shared pieces and the integration.

| Part | Tables | Pages | Datasets | What is hardest |
| --- | --- | --- | --- | --- |
| real-4a, ADSL | 14-1.01, 14-1.02, 14-1.03, 14-2.01, 14-4.01 | 7 | ADSL | five layouts of four shapes (K3, K5, K6); E24 is its start |
| real-4b, class and term | 14-5.01, 14-5.02, 14-7.04 | 19 | ADAE, ADSL, SDTM CM | the p-value and truncation rules (E25), an ADCM spec of our own (E28) |
| real-4c, statistics by visit | 14-3.10, 14-7.01, 14-7.02, 14-7.03 | 11 | ADQSADAS, ADVS | statistics as columns (K1), windowed and LOCF visits, end of treatment |
| real-4d, laboratory | 14-6.01, 14-6.02, 14-6.03, 14-6.04 | 52 | ADLBC, ADLBH | the most pages, two datasets per table, E27, a dataset of our own (E28) |

If a fifth session fits the machine, real-4d splits into 14-6.01 and
14-6.04 (real-4d, which then owns the lab decision records: baseline, the
window during treatment, the end of treatment) and 14-6.02 and 14-6.03
(real-4e, which reads them). With fewer sessions, the order below holds.

### What each part touches, alone

Each part works in its own worktree on a branch cut from `track/real4`
after the shared pieces (below) have landed there, and merges
`track/real4` again when a shared piece it needs lands. A part writes only:

- `kits/cdiscpilot01/gold/events/csr-<part>.json`: its reporting event;
- `kits/cdiscpilot01/gold/layout/Out14-<n>-<nn>.yaml`: its outputs'
  layouts (Out14-1-01, Out14-2-01, Out14-5-01 and so on; not to be
  confused with the example's Out14-1-1);
- `kits/cdiscpilot01/gold/decisions/csr-<part>.jsonl`: its decision
  records;
- `kits/cdiscpilot01/gold/exceptions/csr-<part>.yaml`: the differences of
  its outputs (written empty by shared piece 2);
- `kits/cdiscpilot01/gold/adam/<dataset>.yaml`: its specs of our own
  (real-4b ADCM, real-4d the change from the previous visit);
- its block of `kits/cdiscpilot01/kit.yaml` (below);
- `tests/unit/test_real4_<part>.py`, `docs/reports/real-4<x>.md`, and
  notes in the shared notes folder; its lessons go into its report, and
  this session numbers them into docs/lessons.md at integration.

The one file two parts touch is kit.yaml: this session writes one
`results` entry per part, between marker comments, with the part's event
and an empty list of outputs, and a part edits only its own entry. The
`references` block is written only by `specfirst kit lock cdiscpilot01
--references`; when two parts' records meet at a merge, this session runs
the lock again (it writes the same hashes when the grids are the same, and
their sign-offs stand). `gold/signoffs.jsonl` is append-only: when two
parts append at its end, git asks for the merge by hand, and the merge
keeps both lines, which the check holds (ADR-032, decision 7).

Everything else is this session's alone: `csrparse.py`, `csr.py`,
`references.py`, `layout.py`, `grid.py`, `render.py`, `shells.py`, the
registry and its engines, `specfirst.recompute`, `gates.py`, PLAN.md,
ADRs, CLAUDE.md, docs/lessons.md, docs/state/real4.md and this report. A
part that needs a change there asks this session through the base session
and merges it from `track/real4`.

### The shared pieces, first, in this order

0. Wait for refcheck to merge (ADR-032; issues #43 and #39). Until then
   nothing of csr.py, the reference records or gold/exceptions.yaml
   changes. Meanwhile: ADR-044 drafted (below), and a parse of the 89
   pages tried in a scratch copy, outside the repository, to size P1 to
   P10.
1. Merge main into `track/real4`. The parser (P1 to P10): every page of
   the 16 tables parsed with completeness; a reference names its pages
   (`pages: [first, last]` beside `page`); the five efficacy grids
   unchanged; planted defects (a dropped column, row, continuation page,
   wrapped label line). The records of the five efficacy outputs re-pinned
   with a reason.
2. The kit scaffolding: one `results` entry per part in kit.yaml; the
   exceptions file split by part (`exceptions` a list, like `decisions`);
   the folder `gold/adam/` for specs of our own and the build step that
   runs them; the gate `real-4` in `gates.py`, which takes its outputs
   from kit.yaml and asks for all 16 (its counts are pinned at
   integration). The parts can start here.
3. The layout kinds, each with tests and a planted layout, in the order
   the parts need them: K5 and K4 (real-4a, real-4b), K6 and K8 (real-4a,
   real-4b, real-4d), K1 (real-4c), K3 (real-4a), K2, K7 and K9 (real-4d).
   Each lands on `track/real4` as it passes, and the base session is told.
4. The registry entries, after methods has merged: `count.records`
   (real-4b), the p-value display rules D1 to D4 (real-4b; real-4a and
   real-4d use D3), the truncation D5 (real-4b), with vectors, the R
   implementation, recomputation templates, `registry.json` and
   `env/engines.json` written again.
5. Integration: the parts merged into `track/real4` one at a time, the
   references locked, the counts of the gate pinned, `RECOMPUTE_ANALYSES`
   and the other gates' counts updated, the review page measured; the gate
   on a clean clone; the fresh-context review; this session tells the base
   session before it merges to main.

### Order of the parts

real-4a and real-4b first: they start from E24 and E25, and their kinds
(K4, K5, K6) come first. real-4c next (K1). real-4d last: the most pages,
the dataset of E28 and the riskiest table (14-6.03, which may move to D2).
If all four start at once, they share the heavy lock slots; a build of the
pilot kit runs both engines on every event of the kit.

### ADR-044

Approved by the base session for the owner on 2026-12-09, decisions 1 to
7 as drafted, with two consequences added (the `machine` hash of
`count.records`, and the kit-folder sentence of CLAUDE.md):
docs/decisions/ADR-044.md. Decisions 3 and 5 are listed for the owner's
reading. The proposal as sent: the reference of a table over several pages and
the parser's needs P1 to P10; the levels of the stub within grid schema
version 0 (K4); specs of our own for data the reference ADaM lacks, their
folder in the kit and their build step (an addition to the kit layout of
PLAN.md section 8, as ADR-001 to ADR-003 made); the exceptions file split
by part; the new registry entries; the parts real-4a to real-4d, merged
into `track/real4` and not into main, with one gate and one review for
real-4. The layout kinds go into an amendment of real-4 to ADR-003.

### Questions for the base session

1. The split: four parts as above, or five with the laboratory split.
2. The order and the start: all parts once shared piece 2 has landed, or
   real-4a and real-4b first.
3. The PHUSE copy of the datasets of 14-6.03 (E28): how it may be read.
4. Whether the parts' merges into `track/real4` need a review of their
   own (rule R7 applies to the work package; a reviewer per part would
   also sign the parsed grids of its pages against their images, as
   ADR-032 asks, 89 pages in all).

### The base session's answers (2026-12-09, for the owner)

The inventory, the plan, this session's ownership of the shared files and
the order are agreed.

1. Four parts. Whether real-4d splits is decided when it is about to
   start; it starts last, when the parser and the layout kinds are known.
   The heavy lock slots, not the sessions, are the limit.
2. real-4a and real-4b start once shared piece 2 is done; real-4c when the
   layout kinds it needs are in; real-4d last. This session tells the base
   session when piece 2 is pushed; the base session makes the parts'
   worktrees from `track/real4` and starts the sessions.
3. PHUSE is a pinned source (above): its ADLBCPV and ADLBHPV are read from
   the fetch cache through specfirst's own fetch and readers, as a hint
   only; the cache is never written by hand, the data are never
   committed, a zip is read in memory, and the CSR stays the only
   reference. If 14-6.03 cannot be settled from the SAP and the CSR, it
   moves to D2 and the report records the move.
4. Both: one fresh-context review per part before it merges into
   `track/real4`, which signs the part's parsed grids against the page
   images (ADR-032) and its exceptions; then one final fresh-context
   review of real-4 as a whole (shared pieces, integration, gate) before
   main.

Heavy jobs: slot 3 is open (`taskset -c 12-15`, lock
`/run/lock/specfirst-heavy.3.lock`); until the gates of ops' base-0 and
gen-1a have started, a job queued by hand goes on slot 2 or 3, whichever
has the shorter queue, with the slot's `SPECFIRST_HEAVY_LOCK`. No real-4
job needs CDISC CORE.

## Shared piece 4: the registry entries (2026-12-10)

Methods (issue #32) merged to main as `8ee14f0`; main was merged into
`track/real4` as `1c50d36`. ADR-044, decision 7, is carried out:

| Entry | Kind, engines | Statements | Vectors | Used by |
| --- | --- | --- | --- | --- |
| `count.records` | descriptive, Python and R | 3 | 6 cases | 14-5.01, 14-5.02 (the events of a term) |
| `display.pvalue` | display, Python | 6 | 22 cases | 14-1.02, 14-2.01, 14-5.0x, 14-6.02, 14-6.03 |
| `display.truncate` | display, Python | 2 | 5 cases | 14-5.0x, 14-7.04 |

(A record of 2026-12-10. Later sections correct it: `count.records` is main's entry,
with 4 statements, from the merge of 27b8869; `display.pvalue` has 7 statements and 24
cases from S3. The final review of real-4, M6.)

- `count.records`: the records of the cell whose value of the analysis
  variable is not missing, each counted once; a cell without records gives
  0. In `specfirst.machine.methods`, `r/specfirstr/R/methods.R`, both
  engines (`ard.py`, `engine.R`), the vector runner `vectors.R`, the oracle
  of tests/methods, and the Python template of `specfirst.recompute`
  (ADR-021), so its analyses are covered. ARS binds it by its description
  (`Method registry: count.records`, rule B2), as the house's
  `Mth_EventCount` does, or by the name "Count of records" (rule B3).
- `display.pvalue`: display.pattern unless a key of the part says
  otherwise: `below` (std-2c's), `above` (a text that names one number),
  `flag` (a number and a text appended below it), and the options
  `trailing_zeros` (kept or dropped; a number shown as zero keeps its
  zeros) and `rounding_steps` (once, or twice: four decimals, then the
  pattern's, E25). The pages decide them: 14-5.01 and 14-5.02 drop
  trailing zeros and keep "0.000"; 14-2.01 and 14-6.03 keep them; 14-1.02
  writes its bound without the leading zero, which the layout's text says
  as it is. ADR-044 listed an option `leading_zero` of a bound's text; it
  is not added, because no page needs it (a narrowing of the decision,
  told to the base session).
- `display.truncate`: a label longer than n characters is cut after n,
  blanks at the end dropped; the layout key `truncate: n` on the first
  level of a terms block or on its `nested` level. The rows are ordered,
  kept and filled by the whole value.
- The layout keys are real-4's amendment of ADR-003 (layout spec v0). A
  layout without them builds the same grid; a part with `below` alone
  gives the text std-2c gave.
- `registry.json` and `env/engines.json` written again
  (`specfirst methods --write`, `specfirst engines manifest --write`; the
  manifest from the committed registry of main to the new one, one entry
  moved to `superseded`). Every generated kit.yaml and reader task folder
  gets a new `registry_sha256`. read-2a's kept dry run is bound only to the
  entries its slice reaches (ADR-017): none of them changed. The R code of
  `count.records` changes the hash of the unit `machine` (ADR-031; ADR-044,
  consequences). Both checked on this change (below, "What the registry
  change does to the reader's records").

Tests first (rule R5). The vectors of the three entries were written
before their code and failed on it:

```
$ python -m pytest -q -x tests/methods/test_methods.py -k python-vectors
E       AssertionError: no Python implementation of count.records
1 failed, 6 deselected in 2.36s
...
E           AttributeError: module 'specfirst.machine.methods' has no attribute 'pvalue_text'
1 failed, 7 deselected in 2.24s
```

A planted `count.records` that counts distinct values, as `count.subjects`
does, fails the engine test on the house's table by organ class and term:

```
$ python -c "import specfirst.machine.methods as m; m.count_records = m.count_subjects; \
    import pytest; raise SystemExit(pytest.main(['-q', \
    'tests/unit/test_count_records.py::test_the_house_counts_events_by_term']))"
FAILED tests/unit/test_count_records.py::test_the_house_counts_events_by_term
1 failed in 6.73s
```

The unit suite on this change (before the merge of main `14c3a6d`, which
is docs only), on slot 3 of the heavy lock by hand (the base session's rule
of 2026-12-11), and the checks of the tree:

```
$ flock /run/lock/specfirst-heavy.3.lock taskset -c 12-15 \
    env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.3.lock \
    python -m pytest -m "not evidence" -q -p no:cacheprovider
2460 passed, 96 deselected in 5417.85s (1:30:17)
$ ruff check .
All checks passed!
$ make ascii
ASCII check: 1457 files checked, 0 with non-ASCII bytes
$ specfirst methods
methods: 22 entries
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
```

The release check failed before CHANGELOG.md listed ADR-044 ("git added
ADR-044 in the history up to HEAD; the changelog does not list them"): it
is listed from this commit, not only at the merge into main.

New tests: tests/unit/test_count_records.py (both engines on the house's
events by organ class and term, invented and seeded data; the Python
recomputation template), tests/unit/test_layout_real4.py (the keys of
display.pvalue through the grid, their checks, `truncate` on each level),
the three vector files; `count.records` replaces the absent method of two
tests (test_ars.py, test_registry.py: now `count.distinct`).

### What `count.records` reaches outside real-4

The house templates name `count.records` from `open-default@1`
(`Mth_EventCount`, "Count of records"). Until now no build could make the
value `subjects_and_events` of `tfl.ae.socpt.counts`: it stopped at "not
bound to the method registry" (docs/reports/std-2d.md, std-3.md). It now
builds. Measured on this checkout, under slot 0 of the heavy lock
(`python -m specfirst.resources hold real4-measure -- ...`):

```
$ specfirst rebuild cdiscpilot01 --random 8 --full
rebuild --diff random-7 on cdiscpilot01/sdtm:
  tfl.ae.socpt.counts (tfl-ae-soc-pt): '... counts subjects.' -> '... counts subjects and events.'
  ...
  changed: ADaM ADSL.AGEGR1 264; 829 results; 819 cells (...)
    Out_AESOCPT [Any treatment-emergent adverse event | Placebo]: '65 ( 75.6)' -> '65 ( 75.6) 281'
  ...
random edits: 8; 8 build, 8 of them sound; 6 change a printed cell; 0 do not build
rebuild: PASS

$ specfirst gen separate cdiscpilot01 --vector own
  separated: 29: ... tfl.ae.socpt.counts (tfl-ae-soc-pt), ...
  values tried, by level: fails 3, outputs 80, results 2, adam 31, none 20
    tfl.ae.socpt.counts (tfl-ae-soc-pt) = subjects: separated, identifiable separated; every value tried changes the outputs
      subjects_and_events: outputs (adam 0, results 762, cells 762); read by Out_AESOCPT
  problems: 0
the pilot's records against the matrix: 0 problems
```

Before, on main (std-3.gate.log, std-2d.std-2d.gate.log): "random edits:
8; 7 build, 7 of them sound; 5 change a printed cell; 1 do not build";
"values tried, by level: fails 4, outputs 79, ...", and for
`tfl.ae.socpt.counts` "no value tried can be built: each stops the build".
So the classes do not change (`tfl.ae.socpt.counts` stays separated; the
pilot's records hold, 0 problems), the reason does, and the random edit
random-7 builds and is sound. sep01's twelve random edits built before and
none touches the decision (std-3.gate.log). No gate pins these counts; the
gates std-2d and std-3 print them. Their reports read "cannot be built"
for this value; they are not rewritten here.

### What the registry change does to the reader's records

A change of standard/methods/ changes `registry.json`, and so
`registry_sha256` in every generated kit.yaml and in the registry.json of
every reader task folder. read-2a's kept dry run is bound to the registry
only by the entries its slice reaches (its binding.json: `count.subjects`,
`percent.subjects`, `display.pattern`, the rounding rule; ADR-017); none of
them changed, so the gate check "arm R" passes. The R code of
`count.records` changes the hash of the unit `machine`, which read-2b
reports as `not current` and does not fail (ADR-031). Both, on this
checkout at `cf47e7c` with the note of ADR-044 below, through the code's
heavy lock (`python -m specfirst.resources hold real4-armr -- ...`; it
waited 84 min for slot 0):

```
$ python -c "from specfirst.harness import gate; ...; gate.arm_r(root, print)"
kept run R-task-65d0aae26078: arm R, reader claude-code, model claude-opus-5-5, ...
  task task-65d0aae26078, built again now: task-806e2123ead4, the same on every bound part (ADR-017)
  ...
  a task that agrees with the task it read on every bound part, within budget, valid output files that are the run's own, canary scan clean against the canaries of the kit written now: yes
  score (report only): ...
arm R: PASS
$ specfirst unit current src/specfirst/harness/kept/R-task-65d0aae26078
run R-task-65d0aae26078: mod-ae-emergence: current
run R-task-65d0aae26078: mod-populations: current
run R-task-65d0aae26078: mod-treatment: current
run R-task-65d0aae26078: tfl-ae-summary: current
run R-task-65d0aae26078: core: current
run R-task-65d0aae26078: machine: not current (older code)
```

`specfirst unit current` exits 1 on a hash that is not current; the gate
read-2b reports that line and passes on it. The task built again has a new
ID (the registry's hash is part of it) and agrees with the kept task on
every bound part. real-4's gate checks both again at integration.

The base session approved the narrowing of ADR-044 decision 7 for the
owner (2026-12-11): a dated note under the decision says `leading_zero` is
not added, so a reader of ADR-044 alone does not expect the option.

### The merge of main 14c3a6d (docs only)

Main from `4c86b7c` to `14c3a6d` touches only docs/ (not docs/rounds/),
and the merge (`6c49363`) has no conflict: the base session's checks of a
docs-only merge, on the merge:

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1457 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 154 rows, numbered 1 to 154, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py -q
130 passed in 154.44s (0:02:34)
```

Main's `40d4b1d` (ops, the second amendment of ADR-034) brings code and is
not merged here yet: its merge needs the full `make test`.

## The merge of main f4086c6: refcheck on main (2026-12-13)

Refcheck (issues #43 and #39, ADR-032) merged into main as `f4086c6`,
with ops' four slots (`40d4b1d`), catalog-4a and 4b, exam (pyrage in the
lock), read-1b to read-1e and gen-3b. Main was merged into `track/real4`
as `f9a5189`. Three files had conflicts:

- docs/decisions/ADR-003.md and the docstring of
  specfirst.machine.layout: catalog-4's amendment (a pooled threshold) and
  real-4's (the display keys) were both added at the same place; both are
  kept, catalog-4's first.
- env/engines.json: main's taken and written again, never merged by hand:

```
$ specfirst engines manifest --write
engines: 10 entries written to env/engines.json; 1 moved to superseded
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ python -m specfirst.lessons --against origin/main
lessons: 220 rows, numbered 1 to 220, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ make install    (through python -m specfirst.resources hold real4-install)
doctor: ok
```

No lesson was added on `track/real4`. The full `make test` was not run on
the merge alone: it waited for a slot behind four clean-clone gates, and
it was cancelled (`python -m specfirst.resources cancel real4-maketest`:
"SIGTERM sent to pid 402275: real4-maketest, waiting for a slot, in
specfirst-real4") so that one full run holds the merge and shared piece 2
together (below).

What refcheck changes for real-4 was read against its code (csr.py,
csrparse.py, references.py, kit.py, gates.py) and goes to the base session
as a draft amendment of ADR-044: who writes the records and sign-offs of a
part's references, the page header of a table over several pages, the
`reading` in the grid of format 2, refcheck's gates held to their own
outputs, a constraint on an output over two analysis sets, and a typing
error in a count, which refcheck compares as a cell of the header where no
proof fits (one cell of 14-5.02; the base session chooses).

## Shared piece 2: the kit scaffolding (2026-12-13)

Built before the parser (piece 1), so that the parts can start: the
parser changes only the pages it reads, and the four tables of real-4a that
refcheck's parser reads today (14-1.01, 14-1.02, 14-4.01, and the three
pages of 14-2.01 each alone) need no change of it.

- `build.exceptions` may be a list of files (ADR-044, decision 6): the
  kit's file and one per part, `gold/exceptions/csr-real-4a.yaml` to
  `csr-real-4d.yaml`, written empty (`exceptions: 0`, `results: {}`) so
  that no two parts write the same file. specfirst.machine.kitexceptions
  reads every section (`results`, `formats`, `cells`, `texts`) from every
  file; an entry for the same thing (a result, a cell, a text part) in two
  files fails, with the loader's own error. The build, the reproduction
  kits and the tests read the kit's exceptions through it; `Kit.exceptions`
  is a tuple, as `Kit.decisions` is.
- Refcheck's gates issue-43 and issue-39 hold the texts, the completeness
  and the records of the outputs of `gates.TEXTS` only (they failed on any
  other output with a CSR reference); the sign-offs and the log of every
  record are still checked.
- The gate `real-4`: `gates.REAL4_TABLES` names the 16 tables by the part
  that builds each and its pages (89 in all); the check `descriptive` takes
  each table's output from kit.yaml (the output whose reference names the
  table) and asks every printed cell to equal the CSR or to have one class
  with a proof, with no problem, and the counts `gates.REAL4_COUNTS` pins,
  which are pinned at integration: until then the gate fails.
- The kit READMEs name `gold/exceptions/`. The sentence of CLAUDE.md on
  the kit folder (ADR-044, consequences) is not changed here: the session's
  permission rules refused an edit of CLAUDE.md. The owner approved its new
  text word for word on 2026-12-14 (the list of the kit's own files names
  the files of gold/exceptions/ and gold/adam/, and a cell that differs takes
  its entry in gold/exceptions.yaml or in a file of gold/exceptions/); the
  base session applies it at the merge into main.

Tests first (rule R5):

```
$ pytest -q tests/unit/test_exceptions_parts.py      (before the code)
ERROR tests/unit/test_exceptions_parts.py            (no module kitexceptions)
$ pytest -q tests/unit/test_exceptions_parts.py      (the code, its check of an
                                                      entry in two files planted away)
4 failed, 3 passed in 4.03s
$ pytest -q tests/unit/test_exceptions_parts.py
7 passed in 4.01s
$ pytest -q tests/unit/test_gates_real4.py -k ignore (refcheck's gates as committed)
FAILED tests/unit/test_gates_real4.py::test_the_texts_of_refcheck_ignore_the_outputs_of_the_parts
FAILED tests/unit/test_gates_real4.py::test_the_completeness_of_refcheck_ignores_the_outputs_of_the_parts
FAILED tests/unit/test_gates_real4.py::test_the_records_of_refcheck_ignore_the_outputs_of_the_parts
3 failed, 2 deselected in 5.12s
$ pytest -q tests/unit/test_gates_real4.py tests/unit/test_gates.py
37 passed in 6.27s
```

The test of the check `descriptive` plants seven defects (a table without
an output, two outputs of a table, counts not pinned, other counts, a
problem, a difference without a class, a table not built); it fails on
each. The other side of refcheck's gates, asked by the base session: an
output inside `gates.TEXTS` still fails each of the three checks on a
planted defect (a problem or a text count for the texts, a dropped word
for the completeness, a record that pins another grid or is missing for
the records), with the outputs of the parts beside it:

```
$ pytest -q tests/unit/test_gates_real4.py
8 passed in 4.57s
```

### The amendments after refcheck (approved 2026-12-13)

The base session approved for the owner the amendment of ADR-044 after
refcheck (items 1, 2, 4 and 6 as drafted; item 2 with a unit test of the
five efficacy grids' hashes under the new parser; item 5 with the planted
tests above and a dated correction under the line of
docs/reports/issue-43.md, which is not rewritten) and, for item 3, option
A: a cell proof `as_printed` for the cells of the line of counts, written
as an amendment of ADR-032 by real-4. Both amendments are in the decision
records; the proof is built with piece 1, tests first.

### The full test of the merge, piece 2 and the amendments

One full `make test` on `c4b7987` (the merge of main `f4086c6`, shared
piece 2 and the amendments after refcheck), through the code's heavy lock;
it waited 114 s for slot 0:

```
$ python -m specfirst.resources hold real4-maketest2 -- make test
heavy lock /run/lock/specfirst-heavy.lock: taken after 114 s (slot 0, processors 0-3)
3704 passed, 109 deselected in 10667.09s (2:57:47)
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m specfirst.lessons
lessons: 220 rows, numbered 1 to 220
$ make ascii
ASCII check: 1991 files checked, 0 with non-ASCII bytes
$ make lint
All checks passed!
```

## Shared piece 2b: a project of our own (2026-12-13)

ADR-044, decision 5: kit.yaml may name `build.own_project`, a yamaa
project of our own for data the reference ADaM lacks (14-7.04 of real-4b,
14-6.03 of real-4d).

- The manifest names the project file and the specification files it runs:
  `own_project: {project: gold/adam/project.yaml, specs: [gold/adam/...]}`.
  The specs are listed, not only read from the project, because the check
  of the kit folder (`kit.tracked_data_problems`) and `kit assemble` take
  each file of our own from the manifest. Each is a .yaml file of our own
  under `gold/adam/`, each once, none also an exceptions file, a decision
  file, a layout or a reporting event; a kit that compiles its datasets
  (`build.compile`) has none.
- `specfirst build` runs it after the pinned project
  (`build.run_own_project`). An input that no specification of our own
  produces may be a dataset the first project built, named by its file
  name as an SDTM input is (`runner.run_project(..., upstream=...)`). A
  dataset of our own with the name of one of the first project's fails the
  build; so does a listed spec the project does not run.
- Its datasets join the build's ADaM folder, the graph and the trace like
  the others; build.json lists them under `own_datasets` (the key is there
  only when the kit has some, so the build of every other kit is the same
  byte for byte). P2 prints `<name>: no reference (a dataset of our own,
  ADR-044 decision 5)` and compares the first project's datasets only.
- What reads only the first project: `check --by-result` (byresult.py)
  and the pilot's data facts (smefacts.py), which build the reference
  datasets; `recompute`, which runs on the reference ADaM, so an analysis
  of a dataset of our own is for real-4b and real-4d to settle there.
- cdiscpilot01 names no project of our own yet: a project needs at least
  one spec, and real-4b writes the first (an ADCM-like dataset for
  14-7.04); real-4d adds its own to the same project.

Tests first (rule R5), on the toy kit with a project of our own in
`gold/adam/` (one spec, ADOWN, reading the first project's ADSL and the
SDTM AE):

```
$ pytest -q tests/unit/test_own_project.py          (before the code)
16 failed, 1 passed in 19.70s                         (the one that passes: a kit
                                                       without one builds as before)
$ pytest -q tests/unit/test_own_project.py
17 passed in 5.15s
```

Each check planted away in turn (the scratch script restores the files):

```
== a dataset that replaces one of the first project
1 failed, 16 passed in 6.66s
== a listed spec the project does not run
1 failed, 16 passed in 6.51s
== P2 compares a dataset of our own
1 failed, 16 passed in 6.58s
== a spec outside gold/adam/
2 failed, 15 passed in 6.30s
== beside build.compile
1 failed, 16 passed in 6.26s
== restored
17 passed in 5.56s
```

The neighbouring tests first found that the toy kit's own `make` named
its exceptions file `own` too, which hid the new parameter (five tests of
test_build failed with "'PosixPath' object has no attribute 'items'");
the local name is now `kept`:

```
$ pytest -q tests/unit/test_build.py tests/unit/test_own_project.py
38 passed in 68.11s (0:01:08)
$ ruff check .
All checks passed!
```

## Piece 1, first steps: the efficacy grids and the proof as_printed (2026-12-13)

Two things the approved amendments ask for before the parser changes.

**The five efficacy grids under the checkout's parser** (ADR-044's
amendment, item 2). tests/unit/test_csr_efficacy_grids.py parses each of
the five pages of `gates.TEXTS` again from the pinned CSR in the fetch
cache and holds the SHA-256 of the grid's canonical JSON to the record's
(and the grid to format 1, its page, no `pages`). Without the cache or
poppler of the records' version it is skipped, under SPECFIRST_STRICT=1
it fails. Planted: the parser changed to add an empty title.

```
$ pytest -q tests/unit/test_csr_efficacy_grids.py      (the parser as committed)
1 passed in 4.05s
$ pytest -q tests/unit/test_csr_efficacy_grids.py      (the parser planted)
E           assert '055b8a523553...247cebd2ccba5' == 'bb796f877f7e...68d7f6d333a09'
1 failed in 4.43s
```

**The cell proof `as_printed`** (ADR-032, amendment of 2026-12-13 by
real-4). `{kind: as_printed}`, class `reference_error`, for a cell of the
line of counts only (`Comparison.header`, the cells `compare` reads from
the CSR's counts): the CSR's text reads the same numbers, marks and words
as ours in the same order (`accepted.marks_of`) and is the same text
without blanks and the punctuation that carries no value
(`accepted.without_neutral`). The exceptions file refuses it with another
class or another key. A cell so classified is counted apart in the
comparison's lines ("counted apart: N cells of the line of counts as the
CSR printed them (as_printed)"); `Comparison.proofs` names the proof of
each classified cell. The counts the build records are unchanged.

Writing the code showed that the amendment's first text listed the
punctuation by hand, and not as `accepted` reads it (it named the hyphen,
the slash and "!", which are marks there). The bullet now says the proof
reads them as `accepted` does, with a dated note under it.

Tests first (rule R5), the texts invented: a doubled opening or closing
bracket, other brackets and a point after the number hold; digits that
differ, two numbers for one, a point inside the number, a value mark
added, dropped or changed, a letter of another case, the same numbers in
another order, a body cell, another class and an entry for a cell that
does not differ fail:

```
$ pytest -q tests/unit/test_csr_as_printed.py     (csr.py and accepted.py as committed)
17 failed in 5.13s
== a body cell
1 failed, 16 passed in 10.10s
== numbers, marks and words not read
2 failed, 15 passed in 4.22s
== the text without blanks and punctuation not compared
1 failed, 16 passed in 4.16s
== another class
1 failed, 16 passed in 4.44s
== compare names no cell of the line of counts
1 failed, 16 passed in 4.19s
== restored
17 passed in 3.81s
```

The tests of the comparison, the catalogue, the references and the gates:

```
$ pytest -q tests/unit/test_accepted.py tests/unit/test_csr_as_printed.py
    tests/unit/test_csr_efficacy_grids.py tests/unit/test_csr_method.py
    tests/unit/test_csr_texts.py tests/unit/test_csrparse.py tests/unit/test_efficacy.py
    tests/unit/test_efficacy_5b.py tests/unit/test_gen_reference.py
    tests/unit/test_references.py tests/unit/test_byresult.py
    tests/unit/test_gen_families.py tests/unit/test_gates.py tests/unit/test_gates_real4.py
579 passed in 291.06s (0:04:51)
$ ruff check .
All checks passed!
```

csrparse.py is not changed, so no record is re-pinned.

## The merge of main 65f7022: exam (2026-12-13)

Main `65f7022` (track/exam: the seen of a round line, ADR-041's amendment
of 2026-12-12, and the docstring of `job.write_kits`) was merged into
`track/real4` as `c53d633`, with no conflict. It changes code
(src/specfirst/exam/job.py, src/specfirst/score/roundcheck.py and
rounds.py) and a schema (standard/schemas/round.schema.json, through
ADR-041's amendment on main), so the merge needs the full `make test`. It
brings no lock in env/ and no change of the method registry:
env/engines.json is the manifest of the checkout without being written
again.

One full `make test` on `c53d633`, through the code's heavy lock. Four
clean-clone gates of other checkouts held the four slots when it started;
slot 3 came free after 3 minutes:

```
$ python -m specfirst.resources hold real4-maketest3 -- make test
heavy lock /run/lock/specfirst-heavy.3.lock: taken after 3 min (slot 3, processors 12-15)
. scripts/env.sh && python -m pytest -m "not evidence" -q
ERROR tests/unit/test_units.py::test_every_unit_of_the_catalog_has_a_hash_of_its_own
  (13 more lines of tests/unit/test_units.py)
3726 passed, 109 deselected, 14 errors in 11245.85s (3:07:25)
make: *** [Makefile:35: test] Error 1
```

The 14 errors are the 14 tests of tests/unit/test_units.py, and each is the
same error of one module fixture: `copy_of` copies the catalog to /tmp
(`tmp_path_factory.mktemp("units-base")`), and the copy of one file failed
with `[Errno 12] Cannot allocate memory`; no test of the module ran. The
module alone, on the same commit, after the run:

```
$ free -m
               total        used        free      shared  buff/cache   available
Mem:           15858        2251         941           3       12918       13606
$ pytest -q tests/unit/test_units.py
14 passed in 29.16s
```

An error of memory while four clean-clone gates ran beside the run is
most likely a failure of the machine, not of the code (the full run on
`c4b7987` had no such error), but an error is not a pass: the base session
does not count this run as one (2026-12-13). The full suite runs again on
the commit of piece 1, which holds the merge (section "Piece 1: the wide
reader").

```
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ python -m specfirst.lessons --against origin/main
lessons: 220 rows, numbered 1 to 220, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ make ascii
ASCII check: 1998 files checked, 0 with non-ASCII bytes
$ make lint
All checks passed!
```

## Piece 1: the wide reader (2026-12-13)

The parser of real-4's tables: a reference over pages, the readings of
ADR-044's decision 3, and the grid of format 2. Its rules are ADR-044's
"Amendment of 2026-12-13 (2): the wide reader", approved by the base
session for the owner with four edits (`reading: {}` for a table of one
page, fixed tolerances with planted cases just outside them, a table over
pages refused unless every page numbers itself, and the line that no
schema changes). This section shows what was read and what fails.

**Why not refcheck's parse.** It reads pdftotext's `-layout` text, whose
columns fall where the labels stand on the five efficacy pages. On
real-4's pages they do not. On the laboratory pages a row's cells were
joined by one blank and moved off their columns. On 14-1.03 the rules and
the arms' labels came out at another width than the sub-labels. `-fixed
6` glued two cells into one word on 14-6.01, and refcheck's parse on
`-fixed 6` text no longer reads 14-3.13. So refcheck's parse keeps
`-layout` and reads a reference of one `page` without a `reading`, format
1 byte for byte: the five efficacy outputs and 14-1.01, 14-1.02, 14-4.01.

**The wide reader.** The CSR is set in one fixed-pitch font. The reader
reads poppler's word boxes (`pdftotext -bbox`, the same poppler) and sets
every word at its own place. Then, on that text: the header lines down to
the lowest, its labels the columns (the reading `words` says how many
words each label has when two stand one blank apart); the rules over
them group the columns under spanners; a cell goes to the column its
place overlaps, two texts never to one column and a bracket never cut;
row labels are the text left of the first cell (`stub` says how many
labels of the lowest header line stand over them); footnotes start at a
marker or at the line `footnotes` names. Each page is read whole
(completeness) and the pages are joined: what each page repeats must be
equal, and every page of a table over pages must number itself, none
missing.

**The tolerances of the boxes** (item 2 of the amendment). The boxes give
decimals; the reader holds them to fixed numbers in csrparse.py, measured
first on the 86 pages of the wide reader (a scratch script, numbers only):

```
pitch: largest deviation of a word 0.00195 of the pitch at ('14-1.03', 45)
line: largest spread of y within one line 0.0600 pt at ('14-7.01', 139)
ratios up to 4: [(1.0, 332), (1.01, 1214), (1.05, 1), (1.06, 49), (1.09, 276),
  (1.1, 169), (2.01, 363), (2.04, 2), (2.05, 84), (2.06, 36), (2.45, 14),
  (2.72, 23), (2.8, 7), (2.81, 6), (2.9, 1), (3.01, 1), (3.02, 2), (3.46, 1),
  (3.72, 11), (3.81, 10)]
max one-line ratio 1.1 min gap ratio 2.01
```

(The ratios are the steps between two lines over the page's smallest, with
how often each occurs.) A word more than 2% from the pitch refuses the
page; words less than a point apart in height stand on one line; a step of
at most 1.25 times the smallest is the next line, one of 1.75 times or
more one empty line, and a step between refuses the page. The draft read
a gap as a whole multiple of the smallest step, and the measure showed it
is not one: on 14-5.02 a gap is 16.52 times the smallest, on 14-5.01 2.45
times, so the number of empty lines was a toss of the rounding. The
parser reads only whether an empty line is there (it ends the titles and
the header), so a gap is now one empty line. The 13 grids are byte for
byte those of the draft:

```
$ python gridhashes.py ... (the parser before the four edits, then after)
all 13 grids byte for byte the same
```

All 89 pages: refcheck's parse reads 3 (one page each), the wide reader
86, for 13 tables. Numbers only (rule 4); the CSR's texts stay in the
session's scratch:

```
table    pages    reader    reading                   columns  spanners  lines
14-1.01  43       refcheck  -
14-1.02  44       refcheck  -
14-1.03  45       wide      words [1] x 12                 12         4     18
14-2.01  46-48    wide      stub 0                          5         0     58
14-3.10  58       wide      stub 0, words [1] x 13         13         1     21
14-4.01  62       refcheck  -
14-5.01  63-78    wide      words [2, 2, 2, 2, 2]           5         1    295
14-5.02  79       wide      words [2, 2, 2, 2, 2]           5         1      5
14-6.01  80-94    wide      -                               9         3    362
14-6.02  95-96    wide      -                              10         3     43
14-6.03  97-98    wide      -                              10         3     43
14-6.04  99-131   wide      -                               6         3    611
14-7.01  139-143  wide      stub 5, footnotes 2             6         0     90
14-7.02  144-147  wide      stub 5, footnotes 2             6         0     63
14-7.03  148      wide      stub 4, footnotes 1             6         0     16
14-7.04  149-150  wide      -                               3         0     45
```

Every cell is one value (a count, a percent, a mean with its spread, a
p-value); every page of the nine tables over pages numbers itself (82
pages), and each last page's total is the number of pages read:

```
14-2.01 pages 46-48: numbered 3 of 3; numbers True; last total 3
14-5.01 pages 63-78: numbered 16 of 16; numbers True; last total 16
14-6.01 pages 80-94: numbered 15 of 15; numbers True; last total 15
14-6.02 pages 95-96: numbered 2 of 2; numbers True; last total 2
14-6.03 pages 97-98: numbered 2 of 2; numbers True; last total 2
14-6.04 pages 99-131: numbered 33 of 33; numbers True; last total 33
14-7.01 pages 139-143: numbered 5 of 5; numbers True; last total 5
14-7.02 pages 144-147: numbered 4 of 4; numbers True; last total 4
14-7.04 pages 149-150: numbered 2 of 2; numbers True; last total 2
```

**Tests first** (rule R5), on pages made up in the test (tests/unit/
test_csr_wide.py) and on the CSR's own pages from the fetch cache
(tests/unit/test_csr_wide_pages.py, skipped without the cache, failing
under SPECFIRST_STRICT=1). The first run of the wide reader, before the
four edits (36 tests then):

```
$ pytest -q tests/unit/test_csr_wide.py         (the wide reader, first run)
FAILED test_csr_wide.py::test_a_label_runs_on_into_the_columns_until_a_value
FAILED test_csr_wide.py::test_the_reading_stub_0_keeps_a_number_in_a_row_label
FAILED test_csr_wide.py::test_a_reading_outside_the_closed_set_is_refused[reading0-...]
3 failed, 33 passed in 0.45s
```

The first two were mistakes of the made-up pages: they had no empty line
under the header, which every page of the CSR has and the reader's rule
names (a line without cells right under the header is a line of the
header). The third was the reader's: `reading or {}` read an empty list
as no reading; it is now refused. A plant of each rule, one at a time
(the copies of the parser in the session's scratch), the last eight for
the four edits:

```
plant                                        tests that fail
the pitch check dropped                      3 (test_a_page_of_two_pitches_is_refused, both
                                               cases just outside the tolerance)
no column held inside an open bracket        test_a_page_reads_its_columns_spanners_counts_and_cells
two texts may share a column                 test_a_line_with_more_cells_than_columns_fails (+2)
no split of a header text at the first       (none at first: a test was added)
  column's edge                              test_a_header_text_one_blank_from_the_first_column_is_split_at_its_edge
no count apart from its label                test_a_page_reads_its_columns..., test_a_count_is_read_as_printed
the page numbers not checked                 test_a_page_missing_from_the_table_fails_the_join (2 cases)
the last page's total not checked            test_a_page_missing_from_the_table_fails_the_join (1 case),
                                               test_a_table_over_pages_whose_headers_do_not_number_every_page_is_refused
pages that differ not checked                test_a_page_that_differs_fails_the_join_and_names_the_page (3)
a reading's unknown option kept              test_a_reading_outside_the_closed_set_is_refused[rows]
the reading footnotes ignored                test_the_reading_footnotes_names_a_footnote_without_a_marker
the reading words ignored                    test_the_reading_words_splits_two_labels_one_blank_apart
the reading stub ignored                     6 tests of the readings
stub 0 without its left-area rule            test_the_reading_stub_0_keeps_a_number_in_a_row_label
format 1 never chosen                        test_one_page_without_a_reading_is_read_as_format_1
the pitch tolerance doubled                  test_a_word_just_outside_the_pitch_tolerance_refuses_the_page (2)
the step between the tolerances taken        test_a_step_just_outside_both_tolerances_refuses_the_page (3)
the next line's tolerance 1.3                test_a_step_just_outside_both_tolerances_refuses_the_page[1.26]
the gap's tolerance 1.7                      test_a_step_just_outside_both_tolerances_refuses_the_page[1.74]
a gap read as a whole multiple again         test_a_step_between_lines_is_the_next_line_or_one_empty_line[4.0]
one line within 0.5 points                   test_words_less_than_a_point_apart_in_height_stand_on_one_line
pages without numbers taken (fail open)      test_a_table_over_pages_whose_headers_do_not_number_every_page_is_refused
`reading: {}` read as no reading             test_pages_or_a_reading_are_read_by_the_wide_reader
== restored
50 passed in 0.36s
```

**The kit and the record.** A reference names `pages: [first, last]` in
place of `page`, and may name a `reading`, checked by the parser's own
list of options when the kit is read; `reading: {}` on one page sends it
to the wide reader, and over pages it is refused. A record of a table
over pages names `pages` in its source; a record of one page keeps its
form byte for byte, so the five records' text is unchanged but for the
parser's hash. The re-pin and the build read a reference through
`references.read`, which picks the reader.

```
plant (kit.py, references.py, build.py)      tests that fail
a record always names `page`                 3 tests of tests/unit/test_references.py
the kit drops the reading                    3 (test_a_csr_reference_over_pages_or_with_a_reading,
                                               a re-pin's, the build's)
no reading read as `reading: {}`             5 (the kit's test and four re-pins of one page)
`reading: {}` over pages taken               test_a_csr_reference_over_pages_or_with_a_reading
`reading: {}` on one page refused            test_a_csr_reference_over_pages_or_with_a_reading
pages [n, n] taken                           test_a_csr_reference_over_pages_or_with_a_reading
the reading not checked when the kit is read test_a_csr_reference_over_pages_or_with_a_reading
the re-pin reads no reading                  test_a_re_pin_reads_the_pages_and_the_reading,
                                               test_the_reader_gets_the_reading_as_the_kit_names_it
`reading: {}` passed on as no reading        test_the_reader_gets_the_reading_as_the_kit_names_it
a record's pages not compared                test_a_record_whose_pages_moved_is_stale
a record drops its last page                 3 tests of tests/unit/test_references.py
the re-pin reads with read_table             test_a_re_pin_reads_the_pages_and_the_reading
the build reads with read_table              test_the_build_reads_a_reference_through_its_reader
== restored
93 passed, 1 deselected in 15.07s
```

(The scratch copy has no git repository, so
`test_the_repository_tracks_no_study_data` is deselected there; it runs
in the checkout below.)

**The re-pin.** csrparse.py changed, so the five efficacy records were
re-pinned; every grid kept its hash, so no sign-off was added:

```
$ specfirst kit lock cdiscpilot01 --references --reason "real-4 piece 1: csrparse.py gains the wide reader (format 2, ADR-044); format 1 is unchanged, so are the five grids"
kit cdiscpilot01: Out14-3-01: grid bb796f877f7e -> bb796f877f7e (the grid is unchanged)
kit cdiscpilot01: Out14-3-03: grid eab44485ab6d -> eab44485ab6d (the grid is unchanged)
kit cdiscpilot01: Out14-3-05: grid 3622626110ec -> 3622626110ec (the grid is unchanged)
kit cdiscpilot01: Out14-3-11: grid d08558c106ab -> d08558c106ab (the grid is unchanged)
kit cdiscpilot01: Out14-3-13: grid 3417b204c4ce -> 3417b204c4ce (the grid is unchanged)
kit cdiscpilot01: reference records rewritten from a parse of the fetch cache; 5 changed; a changed grid needs a new sign-off
$ wc -l gold/references.log.jsonl gold/signoffs.jsonl     (before; after)
  10 kits/cdiscpilot01/gold/references.log.jsonl     15
   5 kits/cdiscpilot01/gold/signoffs.jsonl            5
```

**In the checkout**, after the re-pin:

```
$ pytest -q tests/unit/test_csr_wide.py         (csrparse.py as committed before piece 1)
47 failed, 3 errors in 2.09s
$ SPECFIRST_STRICT=1 pytest -q -rs tests/unit/test_csr_wide.py
    tests/unit/test_csr_wide_pages.py tests/unit/test_csr_efficacy_grids.py
64 passed in 10.22s
$ python refproblems.py    (the gate's check `references`, on the fetch cache in place of a build)
references: Out14-3-01: grid bb796f877f7e, parser e45cda62b0ee; 0 problems
references: Out14-3-03: grid eab44485ab6d, parser e45cda62b0ee; 0 problems
references: Out14-3-05: grid 3622626110ec, parser e45cda62b0ee; 0 problems
references: Out14-3-11: grid d08558c106ab, parser e45cda62b0ee; 0 problems
references: Out14-3-13: grid 3417b204c4ce, parser e45cda62b0ee; 0 problems
$ pytest -q -rs tests/unit/test_kit.py tests/unit/test_references.py
    tests/unit/test_csrparse.py tests/unit/test_accepted.py tests/unit/test_csr_as_printed.py
    tests/unit/test_csr_method.py tests/unit/test_csr_texts.py tests/unit/test_efficacy.py
    tests/unit/test_efficacy_5b.py tests/unit/test_gen_reference.py tests/unit/test_byresult.py
    tests/unit/test_gen_families.py tests/unit/test_gates.py tests/unit/test_gates_real4.py
626 passed in 326.10s (0:05:26)
$ make lint
All checks passed!
$ make ascii
ASCII check: 2000 files checked, 0 with non-ASCII bytes
```

The full `make test` on the commit of piece 1 is in the next section: it
ran on the merge of main that followed piece 1, which holds it.

## The merge of main 27580f6 and the full make test (2026-12-13)

Main `27580f6` (track/read: read-3a's canary scan, K28 to K61 and
i40.canary-forms, ADR-038) was merged into `track/real4` as `a049401`,
after piece 1 (`d7409a3`). One conflict, in docs/lessons.md: main adds
rows 221 to 223 and piece 1 had added a row 221; main's rows are kept
first and piece 1's row is renumbered 224. src/specfirst/gates.py merged
by itself (main changes only the description of read-3a's gate). The
merge brings code (src/specfirst/harness/, gates.py, their tests), no
lock in env/ and no change of the method registry, so it needs the full
`make test`.

The full `make test` on `a049401`, which holds the merge of main
65f7022 (`c53d633`), piece 1 and this merge, through the code's heavy
lock. Four clean-clone gates of other checkouts held the four slots when
it started; slot 0 came free after 36 minutes:

```
$ python -m specfirst.resources hold real4-maketest4 -- make test
heavy lock /run/lock/specfirst-heavy.lock: taken after 36 min (slot 0, processors 0-3)
. scripts/env.sh && python -m pytest -m "not evidence" -q
3923 passed, 109 deselected in 12365.32s (3:26:05)
make test exit 0 at 2026-12-14T02:58:48Z
```

No failure and no error. This is the full run the base session asked for
before "ready" (section "The merge of main 65f7022"), in place of the run
on `c53d633`, whose 14 errors were not counted.

Main has since moved to `730c041` (track/gen3: exam-testonly, ADR-041's
amendment of 2026-12-13), which adds a lesson 224 of its own. The base
session asked that this run not be started again for it: `730c041` comes
in with the next merge of main, and piece 1's lesson is renumbered 225
then. Against the main merged here and against today's main:

```
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ python -m specfirst.lessons --against 27580f6
lessons: 224 rows, numbered 1 to 224, and none of the new ones is on 27580f6
$ python -m specfirst.lessons --against origin/main      (origin/main is 730c041)
lessons: lesson 224 is on origin/main already (found in exam-testonly); renumber to 225
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
```

## The merge of main 57442fe (2026-12-14)

Main `57442fe` was merged into `track/real4` as `9629481` (parents
`ecdcc0d` and `57442fe`). It brings two work packages: exam-testonly
(`730c041`, track/gen3, ADR-041's amendment of 2026-12-13) and
catalog-4c (the stated design, ADR-030 decision 5): the module
`specfirst.kitdesign`, the record `design` of kit.yaml, which `parse_kit`
reads wherever a kit loads, and changes of src/specfirst/harness/task.py,
score/report.py, score/reading.py, gen/separate.py, edit/rebuild.py,
exam/ and gates.py. No lock in env/ and no entry of the method registry
changes.

Two conflicts, each resolved by keeping both sides:

- src/specfirst/kit.py: the call `Kit(...)` at the end of `parse_kit`.
  Piece 2b passes `own_project`, catalog-4c `design`; the call passes
  both. The dataclass and the rest of `parse_kit` merged by themselves.
- docs/lessons.md: main adds rows 224 (exam-testonly) and 225
  (catalog-4c); they stay first and piece 1's row is renumbered 226.

kits/cdiscpilot01/kit.yaml, src/specfirst/gates.py and
tests/unit/test_kit.py merged by themselves. kit.yaml keeps the
exceptions file and the efficacy records piece 1 re-pinned (parser
`e45cda62...`) and gains main's record `design`. env/engines.json was
written again with the tool, not merged by hand, and did not change.

The checks on the merge, before its commit:

```
$ specfirst engines manifest --write
engines: 10 entries written to env/engines.json; 0 moved to superseded
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ python -m specfirst.lessons --against origin/main
lessons: 226 rows, numbered 1 to 226, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ make lint
All checks passed!
$ make ascii
ASCII check: 2036 files checked, 0 with non-ASCII bytes
$ pytest -q tests/unit/test_kit.py tests/unit/test_kit_design.py tests/unit/test_references.py tests/unit/test_csr_wide.py tests/unit/test_csr_efficacy_grids.py tests/unit/test_task_flags.py tests/unit/test_reading_asks.py
200 passed in 36.36s
```

The full `make test` on `9629481`, through the heavy lock:

```
$ python -m specfirst.resources hold real4-maketest5 -- make test
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
. scripts/env.sh && python -m pytest -m "not evidence" -q
3983 passed, 109 deselected in 9105.26s (2:31:45)
make test exit 0 at 2026-12-14T10:14:57Z
```

The base session's merge queue rule: `make test`, lint and the light set
on the merge, and a gate again on a clean clone only where the merge
conflicts in src/ or tests/ or where main's code touches a file the gate
reads. The light set's tests (test_release, test_sources, test_progress,
test_gates, test_reviewlist) are in the full run above. The gates of this
work package:

- real-4: not run again. The conflict in kit.py and main's kit.py are
  files its checks "kit" and "descriptive" read, but the gate has not run
  yet: it is a skeleton of the shared pieces and runs on a clean clone at
  integration, after the last merge of main.

No other gate is this work package's to hold. The base session reported
that main `57442fe` fails the check "pilot tests" (case A5-adapted) of
the gates that run tests/pilot: read-3a's `except (ValueError,
RecursionError)` lines in src/specfirst/harness/api.py share four lines
with a cached source. That cause is main's, not this merge's; gen-rest
fixes it in tests/pilot/test_pilot.py and it comes in with a later merge
of main. The gate real-4 runs no tests/pilot, and `make test` deselects
them (they are marked `evidence`); no other fix is made here.

## Piece 3: K5 and the first part of K4 (2026-12-14)

The first layout kinds, in the order of the plan (K5 and K4 first, for
real-4a and real-4b): what Tables 14-1.02 and 14-2.01 need beyond the groups
block of real-5b and issue #31. ADR-003, the amendment of real-4, points 4
and 5.

- **K5.** A groups block may give `lead`, a row above its groups' rows
  whose parts name an analysis of the block's dataset and analysis set, by
  the column grouping alone (the total column shows its twin). The lead row
  is then the block's first row and holds the cells of `extra`. And
  `extra_rows`, the cells of extra columns in the rows of named groups,
  each part an analysis that compares the column grouping and is split by
  no grouping. 14-2.01 prints the count of a categorical characteristic's
  subjects with its p-value on such a lead row; 14-1.02 prints p-values on
  chosen rows of a block. Which test a row carries is real-4a's to read;
  the layout places the result and checks its groupings.
- **K4, first part.** 14-2.01 prints a characteristic's name left of its
  first row's label on that row's line, and the wide reader (`stub: 0`)
  reads the text left of the first column as one label. The grid keeps the
  name as the rows' section; `csr.compare` holds a heading and the first
  row of its section against one such line, counts it (`joined`) and says
  so. Refcheck's parse reads a line of two labels as a heading line and a
  row (real-5b), so no comparison of the efficacy outputs changes.
- **Not changed.** Grid schema version 0, PLAN.md and every file of
  standard/schemas/; every layout that exists (all keys are optional);
  csrparse.py (no re-pin, the five records stand); the registry.

Code: src/specfirst/machine/layout.py (`lead`, `extra_rows`, their reading
and checks; the lead row's analyses counted by `in_group_columns` for the
total column's twin and by `block_analyses` for "one block per analysis"),
grid.py (the lead row and the named cells of a groups block), csr.py
(`_paired`, `Comparison.joined`). Tests: tests/unit/test_layout_kinds.py,
33 tests.

**Tests first.** The test file against the modules as they were before
piece 3 (the four that pass hold what the code did before: the extra
cells in a block's first row, a heading on a line of its own, and planted
lines the comparison saw before):

```
$ pytest -q tests/unit/test_layout_kinds.py      (the modules unchanged)
29 failed, 4 passed in 6.49s
```

**Planted defects in the code.** Each rule broken in a copy of the drafted
module, one at a time, in a scratch copy of the checkout; the file of tests
run against each:

| Plant (K5) | What is broken | Tests that fail |
| --- | --- | --- |
| lead-last | the lead row is not planned | 3 |
| lead-keeps-first | with a lead row, `extra` stays in the first group's row | 2 |
| named-ignored | a named row's cell is dropped | 2 |
| lead-total | the total column shows the lead's analysis, not its twin | 2 |
| lead-groupings | the lead's analysis may have any groupings | 1 |
| lead-records | the lead's analysis may be of another dataset or analysis set | 1 |
| named-group | a group the grouping does not list is taken | 1 |
| named-twice | a named cell may stand where `extra` puts one | 1 |
| named-split | a named cell's analysis may be split by a grouping | 1 |
| named-driven | `extra_rows` on a data-driven grouping is taken | 1 |
| named-column | a named cell may stand in a column that is no extra column | 1 |
| twin | the lead's analysis is not held to a twin of the total column | 1 |
| repeated | the lead's analysis may stand in a second block | 1 |
| lead-form | a lead row with more keys is read | 1 |
| rows-form | a group with no cell is read | 1 |

| Plant (K4) | What is broken | Tests that fail |
| --- | --- | --- |
| never-join | a heading never shares a line | 5 |
| any-label | a heading joins whatever the line's label | 2 |
| no-cells | a heading joins a line without cells | 1 |
| length | the count of lines does not subtract the joined ones | 1 |
| label-check | a joined row's label is held to the line's whole label | 2 |
| count | `joined` is not counted | 4 |
| said | the comparison's lines do not say it | 1 |
| second-row | a joined line consumes the heading only | 3 |

Restored: 33 passed. The 19 test files of the layout, the grid, the
comparison and their callers (the scratch copy with the drafted modules):
786 passed in 190.81s.

**In the checkout:**

```
$ pytest -q tests/unit/test_layout_kinds.py
33 passed in 4.15s
$ pytest -q tests/unit/test_layout_kinds.py tests/unit/test_grid.py tests/unit/test_layout_real4.py tests/unit/test_layout_std2c.py tests/unit/test_layout_terms.py tests/unit/test_efficacy.py tests/unit/test_efficacy_5b.py tests/unit/test_pending_v0.py tests/unit/test_count_records.py tests/unit/test_ars.py tests/unit/test_rebuild.py tests/unit/test_gen_gold.py tests/unit/test_byresult.py tests/unit/test_csr_texts.py tests/unit/test_csr_as_printed.py tests/unit/test_csr_method.py tests/unit/test_csrparse.py tests/unit/test_accepted.py tests/unit/test_shells.py
786 passed in 208.16s (0:03:28)
$ make lint
All checks passed!
$ make ascii
ASCII check: 2037 files checked, 0 with non-ASCII bytes
```

The full `make test` on this commit was queued and cancelled while it
still waited for a slot of the heavy lock (`python -m specfirst.resources
cancel real4-maketest6`; no test had run), so that one run covers K5 and
the next section: it is at the end of the next section.

## Piece 3: K6, K8 and the second part of K4 (2026-12-14)

What Table 14-1.03 (real-4a) needs: three counts under each arm for each
site, a line of totals, the count of each arm in its spanner, and two stub
columns. ADR-003, the amendment of real-4, points 6 to 8.

- **K6, first part.** Under columns.within a groups block names
  `analyses`, one analysis for each item, shown in the item's column of
  every group, and an optional `total_row` after the groups' rows, whose
  analyses (one for each item) have the column grouping as their only
  grouping and the records of the block's analysis of that item. The total
  column shows the twins. The cell of a terms block across two sub-columns
  of an arm (14-5.0x) is the other half of K6 and follows with real-4b.
- **K8.** `csr.compare` reads the wide reader's spanners: each label
  against the grid's spanner over the same columns, as a column label is;
  a count in a spanner as the count of its first column, where
  columns.within puts the count of a group. A format 1 page is compared as
  before.
- **K4, second part.** No key: the row grouping of 14-1.03 lists one group
  per site, with a compound condition on the pooled site and the site,
  named by the two values joined by a blank. A data-driven grouping would
  leave a site without completers without results in the completers'
  column, where the CSR prints zeros.
- **For real-4a.** The population line of 14-1.03 names one population;
  the grid's analyses are of three analysis sets, whose names
  `csr.population_of` joins. That text difference is the part's to settle
  (an accepted text or a classified one).
- **Not changed.** Grid schema version 0, PLAN.md, standard/schemas/,
  csrparse.py (no re-pin), the registry; every layout that exists.

Code: src/specfirst/machine/layout.py (`analyses` and `total_row` of a
groups block, `TotalRow`, their reading and checks; the analyses of a
total row counted by `in_group_columns` and `block_analyses`), grid.py (a
groups block under columns.within and its total row), csr.py (the spanners
and their counts). Tests: tests/unit/test_layout_kinds.py, 36 tests more
(69 in all).

**Tests first.** The test file against the modules of K5 (the 33 that
pass are K5's and K4's; the 7 errors are the tests of K8, whose grid
under columns.within the modules of K5 do not build):

```
$ pytest -q tests/unit/test_layout_kinds.py      (the modules of K5)
29 failed, 33 passed, 7 errors in 7.63s
```

**Planted defects in the code.** Each rule broken in a copy of the drafted
module, one at a time, in a scratch copy of the checkout; the test file run
against each:

| Plant | What is broken | Tests that fail |
| --- | --- | --- |
| items-cover | the items need not each be the column of one analysis | 4 |
| analyses-needed | under columns.within a groups block may name one `analysis` | 1 |
| outside-within | `analyses` and `total_row` are taken without columns.within | 1 |
| no-lead | under columns.within a lead row or extra cells are taken | 2 |
| item-form | an item of `analyses` with more keys is read | 1 |
| item-twice | an analysis may be listed for two items | 1 |
| both | `analysis` and `analyses` are both taken | 1 |
| total-form | a total row without a label is read | 1 |
| groupings | an analysis of the block may have any groupings | 1 |
| total-groupings | an analysis of the total row may have any groupings | 1 |
| total-records | an analysis of the total row may be of other records | 1 |
| total-parts | the total row's operations are not checked | 1 |
| labels | a label of a group the grouping lacks is taken | 1 |
| twin-columns | the total row's analyses are not held to twins | 2 |
| one-block | the total row's analyses are not counted in their block | 1 |
| item-analysis | every column shows the first item's analysis | 2 |
| total-missing | the total row is not planned | 4 |
| total-twin | the total column shows the analysis, not its twin | 2 failed, 7 errors |
| values-union | a data-driven grouping takes the values of the first analysis only | 1 |
| spanner-count | the count in a spanner is not read | 2 |
| spanner-cover | a spanner over columns of two spanners of the grid is taken | 1 |
| uncovered | a grid spanner no CSR spanner covers is taken | 1 |
| spanner-text | a spanner's label is not compared | 2 |
| both-counts | a count in the spanner and under its column is taken | 1 |
| format-1 | a page without spanners is read as one with them | 1 |

All 25 fail. item-form passed at first: its planted item carried a key
whose value the form refuses anyway; the test now gives a key with a text
value, and the plant fails it. Restored: 69 passed.

**In the checkout:**

```
$ pytest -q tests/unit/test_layout_kinds.py
69 passed in 4.50s
$ pytest -q tests/unit/test_layout_kinds.py tests/unit/test_grid.py tests/unit/test_layout_real4.py tests/unit/test_layout_std2c.py tests/unit/test_layout_terms.py tests/unit/test_efficacy.py tests/unit/test_efficacy_5b.py tests/unit/test_pending_v0.py tests/unit/test_count_records.py tests/unit/test_ars.py tests/unit/test_rebuild.py tests/unit/test_gen_gold.py tests/unit/test_byresult.py tests/unit/test_csr_texts.py tests/unit/test_csr_as_printed.py tests/unit/test_csr_method.py tests/unit/test_csrparse.py tests/unit/test_accepted.py tests/unit/test_shells.py tests/unit/test_csr_wide.py tests/unit/test_csr_efficacy_grids.py
873 passed in 228.52s (0:03:48)
$ make lint
All checks passed!
$ make ascii
ASCII check: 2037 files checked, 0 with non-ASCII bytes
```

The full `make test` on `91a8562`, which holds K5 and the first part of
K4 too, through the heavy lock, and the docs checks after it:

```
$ python -m specfirst.resources hold real4-maketest7 -- make test
heavy lock /run/lock/specfirst-heavy.lock: taken after 3 min (slot 0, processors 0-3)
. scripts/env.sh && python -m pytest -m "not evidence" -q
4052 passed, 109 deselected in 8788.80s (2:26:28)
make test exit 0 at 2026-12-14T13:26:16Z
$ make lint
All checks passed!
$ make ascii
ASCII check: 2037 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 226 rows, numbered 1 to 226, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
```

4052 is the 3983 of the merge of main `57442fe` and the 69 tests of
tests/unit/test_layout_kinds.py.

## The merge of main 27b8869 (2026-12-14)

Main `27b8869` was merged into `track/real4` as `a9710a4` (parents
`e876823` and `27b8869`). It brings gen-1b and gen-2c (ADR-048 and its
amendment of gen-2c): the gen code of the m1 kits, read-3a's A5 fix
`ce837e9` (an idiom of tests/pilot/test_pilot.py) and lessons 226 to
231. It adds the method `count.records` to the registry (`ac6da2a`,
2026-12-12), which real-4's piece 4 had added on this track before
(`9687141`, 2026-12-11), both with the same meaning: the number of
records of a cell whose analysis variable is not missing, two records
with the same value counted twice.

Twelve files conflicted. The resolution takes main's entry whole and
keeps real-4's own lines beside it:

- standard/methods/count.records.yaml, tests/methods/count_records.json:
  main's (four statements, six cases). The engines' lines (ard.py,
  methods.py, r/specfirstr/R/) were the same on both sides and merged by
  themselves into one; the docstring of `methods.count_records` is
  main's.
- src/specfirst/recompute/pywrite.py: main's three hunks (the template
  cites statements 1, 2 and 4, and serves an analysis whose only method
  is count.records). The file is main's, byte for byte.
- tests/unit/test_count_records.py: main's. real-4's tests of its use
  move to tests/unit/test_count_records_house.py: the house's table by
  organ class and term with `subjects_and_events` counts every record of
  a term on both engines, and the recomputation script counts the same;
  its check of the template's comment now reads "statements 1 to 4".
- tests/unit/test_ars.py and test_registry.py: main's name of a method
  that is not in the registry (`count.nothing`); the list of entries
  keeps `display.pvalue` and `display.truncate`.
- standard/methods/README.md: main's sentence on count.records, then
  real-4's use of it and its two display rules.
- standard/methods/registry.json and env/engines.json: written again
  with the tools, not merged by hand. The registry is main's and
  real-4's two display entries; its hash `b00a40c9...` replaces main's
  `c803841e...`, which moves to the manifest's superseded list. As with
  real-4's entries before, registry_sha256 changes in every generated
  kit and reader task folder; read-2a's kept dry run binds only the
  entries the slice reaches, and none of them changed.
- docs/lessons.md: main's rows 226 to 231 stay first; piece 1's row is
  renumbered 232.

Against main, the merged src/specfirst/machine/methods.py differs only
by real-4's display rules (and the heading comment that names
count.records), and tests/unit/test_registry.py only by the two entries.
The checks on the merge, before its commit:

```
$ python -m specfirst.lessons --against origin/main
lessons: 232 rows, numbered 1 to 232, and none of the new ones is on origin/main
exit 0
$ python -m specfirst.release check
release: [Unreleased]: lists ADR-048, which git did not add in the history up to HEAD
release: FAILED
exit 1
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
exit 0
$ specfirst methods
test.fisher.exact                  test         8 statements  python+r operations: p_value; options: alternative=two_sided
test.logrank                       test         5 statements  python+r operations: p_value; options: censor=[], strata=[]
methods: 22 entries
exit 0
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 2102 files checked, 0 with non-ASCII bytes
exit 0
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q

--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 380 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 7.52s
exit 0
$ python -m pytest -q tests/unit/test_count_records.py tests/unit/test_count_records_house.py tests/methods/test_methods.py tests/unit/test_registry.py tests/unit/test_ars.py tests/unit/test_recompute.py tests/unit/test_layout_kinds.py tests/unit/test_kit.py
........................................................................ [ 72%]
......................................................                   [100%]
198 passed in 66.71s (0:01:06)
exit 0
$ python -m pytest -q tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py
........................................................................ [ 95%]
.......                                                                  [100%]
151 passed in 224.42s (0:03:44)
exit 0
```

The release check fails before the commit: [Unreleased] lists ADR-048,
which only the merge's commit adds to the history up to HEAD. On the
commit it passes (the last checks below).

The full `make test` on `a9710a4`, through the heavy lock:

```
$ python -m specfirst.resources hold real4-maketest8 -- make test
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
. scripts/env.sh && python -m pytest -m "not evidence" -q
4411 passed, 109 deselected in 10420.29s (2:53:40)
make test exit 0 at 2026-12-14T21:18:56Z
$ make lint
All checks passed!
$ make ascii
ASCII check: 2102 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 232 rows, numbered 1 to 232, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
```

During the run, at about 19:50Z, a scratch script of this session wrote
docs/decisions/ADR-003.md in the checkout (the points of the next
landing) for under a minute; the file was put back from a copy taken
just before and equals the commit's again. No test failed.

The base session's merge queue rule: `make test`, lint and the light set
on the merge, and a gate again on a clean clone only where the merge
conflicts in src/ or tests/ or where main's code touches a file the gate
reads. The merge conflicts in src/ and tests/ (the count of records);
lesson 231 adds that a change of a Python file under src/ or tests/
reaches every gate that runs tests/pilot through its case A5-adapted.

- real-4: not run again. It has not run yet: a skeleton of the shared
  pieces, it runs on a clean clone at integration, after the last merge
  of main.
- real-1, real-2, real-3a, real-3, real-5a, real-5b (and gen-2a, gen-2b),
  the gates that run tests/pilot: not run; lesson 231's check runs on
  the merge in their place (`SPECFIRST_STRICT=1 pytest tests/pilot -k
  A5-adapted`, above), and the conflicting code is main's.

No other gate is this work package's to hold.

## Piece 3: K6's second half, K5 for 14-5.0x, K1 and K4's third part (2026-12-14)

What Tables 14-5.01 and 14-5.02 (real-4b), 14-3.10 and 14-7.01 to 14-7.03
(real-4c) need: the subjects and the events of a term in one cell, the
tests of the row of any event, statistics as columns, and a stub of up to
four levels with the arm's N in it and labels that wrap. ADR-003, the
amendment of real-4, points 9 to 11. With these in, the kinds of real-4c
are in.

- **K6, second part: no key.** The wide reader reads each arm of 14-5.01
  as one column, its label the arm's with the two sub-labels, and the
  count and percent of subjects and the number of events in one cell
  (section "Piece 1: the wide reader"). Layout v0 shows that cell
  already: a part of a terms block or an analyses block may show an
  analysis of the same records split the same way (amendment of std-2c),
  at both levels of the terms (`nested.parts`), and `zero` writes the
  cell of a count of zero alone. tests/unit/test_layout_std2c.py ("a
  part of the same records") holds it.
- **K5 for 14-5.0x.** The row of any event prints the two tests in the
  extra columns. An analysis of an analyses block may give the extra
  cells of its row (`extra`, as a row of a statistics block does); each
  part names an analysis that compares the column grouping alone. A row
  without them keeps empty extra cells, as before.
- **K1.** A layout may name `columns.statistics` in place of
  `columns.grouping`: one column per statistic (an id, a label and
  optionally a spanner). It then has a header block with a label only
  (empty cells: the CSR prints no counts under these columns) and
  `group_rows` blocks: one row per group of the last of its row groupings
  under each group of the first, which is the section of its rows; `cells`
  gives each column an operation of an analysis split by the row
  groupings and nothing else; `skip` names the groups an analysis has no
  rows for, its cells there empty (the change at baseline). The section
  stands left of the first row's label on the CSR's line, which the
  comparison already joins (K4, first part). 14-3.10 prints its spanner
  as a rule with words, which the wide reader keeps as the spanner's rule
  and no label; `csr.compare` reads the rule's words as the label.
- **K4, third part.** A group_rows block names one to four row
  groupings; every grouping between the section and the last gives a
  heading row before the rows under each of its groups (with a `section`
  of the block's own, the first does too). A cell placed `at` such a
  grouping stands on its heading rows: the arm's N, which the CSR prints
  in the stub; its analysis is split by that grouping and by none, some
  or all above it, and its column stands first. `only` names the groups
  of a grouping a block lists (14-7.03's change from baseline has no
  baseline row). In the comparison, a grid with more columns than the
  CSR whose first columns the CSR's stub header names prints them in the
  stub, after their row's label, and each such cell is held to the number
  printed there; the grid's heading and heading rows above a row stand
  against the row's line and as few lines without cells after it as the
  texts need, each text in order and broken over the lines anywhere.
- **On the real pages (scratch only).** Grids built by hand in this shape
  from the parsed 14-7.01 and 14-7.03 (their own cells and labels, the
  three arms' counts), compared with the drafted csr.py: no problem,
  every cell equal, 39 and 8 lines of the grid on the line of a row below
  them, 9 and 1 lines of the CSR that go on with a label. The real grids
  are real-4c's.
- **Not changed.** Grid schema version 0, PLAN.md, standard/schemas/,
  csrparse.py (no re-pin), the registry; every layout that exists.

Code: src/specfirst/machine/layout.py (`extra` of an analysis of an
analyses block, kept in `extra_rows` by analysis; `columns.statistics`, a
header block with a label only, the block `group_rows` with `at` and
`only`, their reading and checks, the analyses of its cells in
`block_analyses`), grid.py (the extra cells of a row of an analyses
block; the columns of statistics and the section, heading rows and rows
of a group_rows block), csr.py (a spanner's words in its rule; the
columns printed in the stub; the lines of a stub of several levels and
their continuations, `stacked` and `continued`). Tests:
tests/unit/test_layout_kinds.py, 62 tests more (131 in all).

**Tests first.** In scratch, each kind's tests ran first against the
modules before it and failed: K5's but the guard named below, K1's 27,
K4's 23 new ones (and the two of K1 whose messages it changes). Three
expectations of K4's tests
were mine to correct while writing the code (a count of continued lines
off by one, and two planted pages whose lines realign after the plant so
that a later message is the first). Two tests were added after the code,
for rules no test held (a section that is not text; a page of format 1),
each failing on its planted defect below. The test file against the
modules of a9710a4, in the checkout before the code (61 of the 62 new
tests fail; the one that passes is a planted form the reading refused
before, an analysis with a key it does not know, held by the plant
item-keys below):

```
the three modules are those the drafts were made from
$ pytest -q tests/unit/test_layout_kinds.py      (the modules unchanged)
52 failed, 70 passed, 9 errors in 11.68s
```

**Planted defects in the code.** Each rule broken in a copy of the drafted
modules (a scratch copy of the checkout, never the checkout), the tests of
the kind run, the draft put back. K5 for 14-5.0x, 13 tests selected:

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| parse-drop | an analysis's `extra` is read and dropped | 10 |
| item-keys | an item of an analyses block may carry an unknown key | 1 |
| no-block | the cells read are not kept in the block | 7 |
| checks-skip | the extra cells of a row are not checked | 4 |
| groupings-wrong | they are held to another grouping than the column grouping alone | 3 |
| block-analyses | their analyses are not counted in their block | 1 |
| twin-needed | their analyses are held to twins of the total column | 1 |
| grid-ignore | the grid leaves the extra cells of a row empty | 2 |
| every-row | the grid puts one row's extra cells in every row | 2 |

K1, 27 tests selected:

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| both | `grouping` and `statistics` are both taken | 1 |
| none | an empty list of statistics is taken | 1 |
| twice | a column id may be listed twice | 1 |
| no-total | a total, extra or within column is taken beside statistics | 1 |
| blocks-only | another block kind is taken under statistics | 1 |
| header-parts | a header block with parts is taken under statistics | 1 |
| outside | a group_rows block is taken without statistics | 1 |
| header-plain | a header block with a label only is taken without statistics | 1 |
| cover | a column without its cell is taken | 1 |
| unknown-cell | a cell of no column is taken | 1 |
| by-count | five row groupings are taken | 1 |
| cell-form | a cell without its operation gets another message | 1 |
| skip-form | a group named as text, not a list, is taken | 1 |
| early | a layout of statistics is checked as one of a column grouping | 13 |
| grouping | a row grouping not in the event is taken | 1 |
| driven | a data-driven row grouping is taken | 1 |
| labels | a label of a group of no row grouping is taken | 1 |
| cell-analysis | a cell of an analysis not in the event is taken | 1 |
| cell-groupings | a cell's analysis may have any groupings | 1 |
| cell-parts | a cell's operation and pattern are not checked | 1 |
| skip-analysis | a skip of an analysis not in the block is taken | 1 |
| skip-group | a skip of a group of no row grouping is taken | 1 |
| block-analyses | the analyses of the cells are not counted in their block | 1 |
| sections (grid) | the first grouping's group is not the section | 4 |
| skip (grid) | a skipped group's cells are filled | 2 |
| labels (grid) | the block's labels are not used | 1 |
| spanners (grid) | the columns of statistics lose their spanners | 3 |
| order (grid) | the groups stand in reverse order | 3 |
| rule-label (csr) | a spanner without a label is compared as having none | 1 |
| rule-strip (csr) | the rule's dashes stay in the label | 1 |

K4's third part, 56 tests selected (the kinds of the stub, K1 and K4's
first part):

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| by-four | five row groupings are taken | 1 |
| section-text | a section that is not text is taken | 1 |
| headed | a cell may stand `at` the grouping of the section | 1 |
| at-check | `at` may name any grouping, or no text | 4 |
| at-dropped | `at` is read and dropped | 7 |
| only-form | `only` may name a grouping not in `by` | 1 |
| only-dropped | `only` is read and dropped | 3 |
| stub-first | a column placed `at` may stand after the others | 1 |
| above | the analysis of a placed cell may be split by levels below it | 1 |
| level | the analysis of a placed cell need not be split by its level | 1 |
| placed-as-row | a placed cell is checked as a cell of the rows | 6 |
| only-groups | `only` may list a group of another grouping | 1 |
| no-heading (grid) | no heading rows | 7 |
| every-heading (grid) | a heading row before every row | 7 |
| own-section (grid) | the block's section is ignored with two groupings | 1 |
| indent (grid) | heading rows and rows share one indent | 3 |
| placed-everywhere (grid) | a placed cell also stands on the rows | 8 |
| only-ignored (grid) | every group is listed despite `only` | 2 |
| stub-off (csr) | no column is read as printed in the stub | 7 |
| stub-named (csr) | the grid's extra columns are taken as the stub's unnamed | 1 |
| stub-format1 (csr) | a page of format 1 gets stub columns | 1 |
| stacked-off (csr) | the levels of a stub on one line are not read | 5 |
| literal-only (csr) | a count in the stub that differs is not read | 1 |
| no-continuation (csr) | a label that wraps is not read | 1 |
| one-more (csr) | a line without cells after a whole row is read as its label's | 2 |
| woven-whole (csr) | a text left unread in the stub passes | 2 |
| stub-read (csr) | a cell of the stub is held to nothing | 3 |
| heading-cells (csr) | the empty cells of heading rows are not counted | 1 |
| stacked-count (csr) | the stacked lines are not counted | 3 |
| continued-count (csr) | the continued lines are not counted | 1 |

All 69 fail. Restored: 131 passed. One defect of the draft was found
before planting: the list of columns without a cell took the name of the
layout's text for a missing result, which then printed "[]" for a mean
without data; the test of K1's cells caught it.

**In the checkout:**

```
$ pytest -q tests/unit/test_layout_kinds.py
131 passed in 8.71s
$ pytest -q tests/unit/test_layout_kinds.py tests/unit/test_grid.py tests/unit/test_layout_real4.py tests/unit/test_layout_std2c.py tests/unit/test_layout_terms.py tests/unit/test_efficacy.py tests/unit/test_efficacy_5b.py tests/unit/test_pending_v0.py tests/unit/test_count_records.py tests/unit/test_ars.py tests/unit/test_rebuild.py tests/unit/test_gen_gold.py tests/unit/test_byresult.py tests/unit/test_csr_texts.py tests/unit/test_csr_as_printed.py tests/unit/test_csr_method.py tests/unit/test_csrparse.py tests/unit/test_accepted.py tests/unit/test_shells.py tests/unit/test_csr_wide.py tests/unit/test_csr_efficacy_grids.py tests/unit/test_count_records_house.py tests/unit/test_gen_shells.py tests/unit/test_viewer.py
985 passed in 251.54s (0:04:11)
$ make lint
All checks passed!
$ make ascii
ASCII check: 2102 files checked, 0 with non-ASCII bytes
```

The full `make test` on `76e0883`, through the heavy lock, and the docs
checks after it:

```
$ python -m specfirst.resources hold real4-maketest9 -- make test
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
. scripts/env.sh && python -m pytest -m "not evidence" -q
4473 passed, 109 deselected in 10735.83s (2:58:55)
make test exit 0 at 2026-12-15T00:52:45Z
$ make lint
All checks passed!
$ make ascii
ASCII check: 2102 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 232 rows, numbered 1 to 232, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
```

4473 is the 4411 of the merge of main `27b8869` and the 62 tests added to
tests/unit/test_layout_kinds.py.

## Piece 3: K3, column sets, and three rules of the reader (2026-12-14)

What Table 14-4.01 (real-4a) needs: the arms twice, each time under the
spanner of another analysis set, every column with its own count
(ADR-003, the amendment of real-4, point 12); and what real-4a asked of
the wide reader for 14-1.01, 14-1.02 and 14-2.01 (ADR-044, the amendment
of 2026-12-14).

- **The reader.** By format 1 the page's spanners run into the column
  labels; the wide reader read it only with the reading `{"stub": 0}` (a
  footnote marker in a row label reads as a value otherwise), and then
  took the first word of two arms' labels, printed once over each arm
  under the rule, for part of the spanner's label; 14-1.02 prints the
  same words with no rule. Refcheck's parse reads 14-1.01, 14-1.02 and
  14-4.01 whole but not as printed (real-4a), so the three are read by the
  wide reader with `{"stub": 0}`. Three rules: (1) under the last rule of
  the header, or on a header without rules, a text over two columns or
  more whose words each lie over one column, a different one each, gives
  those columns a word each of their labels; (2) a line of the body that
  ends in a colon is a heading without cells (14-1.02's heading runs into
  the first column and ends in a number before its colon); (3) a footnote
  line that ends in a letter and a hyphen goes on without a blank
  (14-2.01), and the completeness check counts a word joined at its hyphen
  as its pieces, on the page and in the grid alike. Read again by the wide
  reader, of the 16 tables only 14-1.02 (two labels of three words; the
  heading without cells), 14-2.01 (a footnote joined at its hyphen) and
  14-4.01 (three columns a set, each label of the arm's three words with
  its count, the two spanners the sets' labels) read otherwise than without
  the rules; 14-1.01 moves from refcheck's parse to the wide reader as it
  is.
- **A known limit (from the base session), and 14-6.04.** On CSR page 138
  (Table 14-6.06, not one of the 16) each arm's name and N stand over two
  sub-columns, whose labels take two lines: the wide reader with
  `{"stub": 0}` puts every cell in its place but sets the column labels
  one column off, and two spanners overlap (read before and after this
  piece alike). Table 14-6.04 (real-4d, pages 99 to 131) prints its header
  the same way, and the wide reader refuses its first page today (a row
  label in a second stub column). No reader rule is added here: a plant of
  that shape needs the rule real-4d writes for 14-6.04, and the comparison
  of the column labels names a shifted label, so the limit cannot pass
  unseen.
- **The layout.** A layout may name `columns.sets`: sets in order, each
  an id, a label and a suffix. The columns are the column grouping's
  groups set by set, the set's label their spanner; a column of a set
  shows each analysis's twin, the analysis whose ID has the set's suffix
  appended (split the same way, on the set's records; "" is the analysis
  itself), the count in the header row too. Such a layout has header and
  statistics blocks only and no total, extra, within or statistics
  columns. A twin missing from the reporting event, or split otherwise,
  is refused; the compile check counts the twins as shown (P3: nothing
  unused).
- **On the real page (scratch only).** A grid built by hand in this shape
  from 14-4.01 as the drafted reader reads it (its own labels, counts and
  cells), compared with csr.py: no problem, 78 cells of 78 equal (the six
  counts and 72 in the body), both section headings on the line of their
  first row. A count changed in the grid is a cell that differs; a
  spanner moved over another set's column is a problem. The real grid is
  real-4a's.
- **Not changed.** Grid schema version 0, csr.py, PLAN.md,
  standard/schemas/, the registry; every layout that exists. csrparse.py
  changes, so the kit's references are locked again (below); no parsed
  grid of a kit changes, since none reads 14-4.01 yet.

Code: src/specfirst/machine/layout.py (`columns.sets`, its reading and
checks, `set_twins`), grid.py (the columns of the sets and the twin each
column shows), csrparse.py (the rule of labels under a rule),
src/specfirst/compile/checks.py (the twins counted as shown). Tests:
tests/unit/test_layout_kinds.py, 13 tests more (144 in all), and
tests/unit/test_csr_wide.py, 10 more (60 in all).

**Tests first.** In scratch, K3's tests ran first against the modules
before it: the 12 of the layout and the grid failed, the compile check's
failed on the check before it. Of the reader's ten, the four of its
rules fail and the four that hold its guards pass on both (a text not a
word over each column, in two cases; a footnote marker in a row label; a
hyphen after a blank). The other two were added after the plants, for
rules no test held (a text over the rule stays the spanner's; a word with
a hyphen inside is counted alike on both sides): each fails on its
planted defect below and on the reader before the code. In the checkout
before the code (6 of the reader's 10 fail):

```
the modules, the entry and its vectors are those the drafts start from
$ pytest -q tests/unit/test_layout_kinds.py      (the modules unchanged)
FAILED tests/unit/test_layout_kinds.py::test_column_sets
FAILED tests/unit/test_layout_kinds.py::test_a_mock_shell_of_column_sets
FAILED tests/unit/test_layout_kinds.py::test_column_sets_against_a_page
FAILED tests/unit/test_layout_kinds.py::test_the_compile_check_names_the_twins_of_column_sets
FAILED tests/unit/test_layout_kinds.py::test_a_planted_form_of_column_sets_is_refused[<lambda>-columns: a layout with 'sets' has no total, extra, within or statistics columns0]
FAILED tests/unit/test_layout_kinds.py::test_a_planted_form_of_column_sets_is_refused[<lambda>-columns: a layout with 'sets' has no total, extra, within or statistics columns1]
FAILED tests/unit/test_layout_kinds.py::test_a_planted_form_of_column_sets_is_refused[<lambda>-columns.sets[2]: a set has an 'id' (a name), a 'label' and a 'suffix' (text)]
FAILED tests/unit/test_layout_kinds.py::test_a_planted_form_of_column_sets_is_refused[<lambda>-columns.sets: an id is listed twice]
FAILED tests/unit/test_layout_kinds.py::test_a_planted_form_of_column_sets_is_refused[<lambda>-columns.sets: a suffix is listed twice]
FAILED tests/unit/test_layout_kinds.py::test_a_planted_form_of_column_sets_is_refused[<lambda>-columns.sets: lists no set]
FAILED tests/unit/test_layout_kinds.py::test_a_planted_form_of_column_sets_is_refused[<lambda>-rows[2]: a layout with columns.sets has header and statistics blocks only]
FAILED tests/unit/test_layout_kinds.py::test_a_planted_twin_of_a_set_is_refused[sets0-messages0]
FAILED tests/unit/test_layout_kinds.py::test_a_planted_twin_of_a_set_is_refused[sets1-messages1]
13 failed, 131 passed in 12.42s
$ pytest -q tests/unit/test_csr_wide.py      (the modules unchanged)
FAILED tests/unit/test_csr_wide.py::test_words_under_a_rule_each_over_a_column_of_their_own_are_its_labels
FAILED tests/unit/test_csr_wide.py::test_a_text_over_the_rule_with_a_word_over_each_column_stays_its_spanner
FAILED tests/unit/test_csr_wide.py::test_words_over_a_column_each_are_its_labels_on_a_header_without_rules
FAILED tests/unit/test_csr_wide.py::test_a_line_that_ends_in_a_colon_is_a_heading_without_cells
FAILED tests/unit/test_csr_wide.py::test_a_footnote_broken_at_a_hyphen_goes_on_without_a_blank[notes0-[1] Tests by the chi-square test.]
FAILED tests/unit/test_csr_wide.py::test_completeness_counts_a_word_joined_at_its_hyphen_as_its_pieces
6 failed, 54 passed in 3.99s
```

**Planted defects in the code.** As before, in a scratch copy. The layout,
the grid and the compile check, 13 tests selected:

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| sets-dropped | `columns.sets` is read and dropped | 6 |
| set-form | a set without its suffix is taken | 1 |
| id-twice | a set's id may be listed twice | 1 |
| suffix-twice | a suffix may be listed twice | 1 |
| no-set | an empty list of sets is taken | 1 |
| others | an extra, within or statistics column is taken beside sets | 1 |
| blocks | another block kind is taken under sets | 1 |
| twin-missing | a twin not in the reporting event is taken | 1 |
| twin-split | a twin split otherwise is taken | 1 |
| set-twins | the twins are not counted as shown | 2 |
| one-set (grid) | the grid shows the first set only | 3 |
| suffix-ignored (grid) | every set's columns show the analysis itself | 1 |
| no-spanner (grid) | the sets' columns lose their spanners | 2 |
| header-base (grid) | the header row shows the analysis itself in every set | 1 |
| statistics-base (grid) | the statistics rows show the analysis itself in every set | 1 |
| set-twins (check) | the compile check does not count the twins | 1 |

The reader, 11 tests selected (the 10 and the footnote reading's):

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| rule-off (reader) | no labels are read under a rule | 3 |
| above-too (reader) | a text over the rule is read as labels too | 1 |
| guards-off (reader) | any text under the rule over two columns is read as labels | 2 |
| no-rule-off (reader) | no labels are read on a header without rules | 1 |
| colon-off (reader) | a line that ends in a colon is read as other lines | 1 |
| colon-cells (reader) | a heading's line is read again for cells | 1 |
| hyphen-off (reader) | a footnote broken at a hyphen goes on with a blank | 2 |
| hyphen-any (reader) | a footnote line that ends in a blank and a hyphen goes on without one | 1 |
| pieces-page (reader) | the page's words are counted whole | 1 |
| pieces-grid (reader) | the grid's words are counted whole | 2 |

All 26 fail. Restored: 144 passed (the kinds), 204 passed (the kinds and the reader).

**In the checkout:**

```
$ specfirst methods --write
test.logrank                       test         5 statements  python+r operations: p_value; options: censor=[], strata=[]
wrote standard/methods/registry.json
methods: 22 entries
$ specfirst engines manifest --write
engines: 10 entries written to env/engines.json; 1 moved to superseded
$ specfirst kit lock cdiscpilot01 --references --reason "..."
kit cdiscpilot01: Out14-3-01: grid bb796f877f7e -> bb796f877f7e (the grid is unchanged)
kit cdiscpilot01: Out14-3-03: grid eab44485ab6d -> eab44485ab6d (the grid is unchanged)
kit cdiscpilot01: Out14-3-05: grid 3622626110ec -> 3622626110ec (the grid is unchanged)
kit cdiscpilot01: Out14-3-11: grid d08558c106ab -> d08558c106ab (the grid is unchanged)
kit cdiscpilot01: Out14-3-13: grid 3417b204c4ce -> 3417b204c4ce (the grid is unchanged)
kit cdiscpilot01: reference records rewritten from a parse of the fetch cache; 5 changed; a changed grid needs a new sign-off
$ pytest -q tests/unit/test_layout_kinds.py
144 passed in 9.11s
$ pytest -q tests/unit/test_csr_wide.py
60 passed in 3.52s
$ pytest -q tests/unit/test_csr_pvalue_proof.py
22 passed in 3.76s
$ pytest -q tests/unit/test_csr_rows_order.py
22 passed in 5.34s
$ pytest -q tests/unit/test_csr_texts_quoted.py
18 passed in 6.25s
$ pytest -q tests/methods/test_methods.py
8 passed in 47.04s
$ pytest -q (36 files)
1252 passed in 1185.56s (0:19:45)
$ make lint
All checks passed!
$ make ascii
ASCII check: 2105 files checked, 0 with non-ASCII bytes
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
```

## Piece 3: S3, display.pvalue in an other_build proof, and statement 7 (2026-12-14)

What real-4a (14-1.02, 14-2.01) and real-4b (14-5.01, 14-5.02) asked: a
cell the CSR shows by keys of display.pvalue that gold does not use had no
proof, since an `other_build` shows the other build by display.pattern
only. ADR-032, the amendment of 2026-12-14 (real-4); ADR-044, the
amendment of 2026-12-14 (2).

- **The key.** `other_build` takes `pvalue`: a part of the cell to the
  keys of display.pvalue (`below`, `above`, `flag`, `trailing_zeros`,
  `rounding_steps`), written as a part of a layout writes them. Those
  parts are shown by `methods.pvalue_text`, the function the grid uses,
  with the part's pattern (the proof's `patterns`, or the cell's); the
  other parts by `display`, as before. The keys are checked by the
  layout's own check (`layout.pvalue_keys`, named without its underscore
  for it), each refusal naming the part.
- **Statement 7.** real-4b found that statement 4 with `twice` lifts a
  number below one unit of the pattern's last decimal to that unit
  (0.00048 to 0.0005, then 0.001 under "X.XXX"), where the CSR shows zero
  (E25). Statement 7, added at the end so that no statement cited by
  number moves: the first step is taken from one unit of the last decimal
  on only. Two vectors more. No layout of the pilot sets `rounding_steps`,
  so no grid changes.
- **SME-110 (Recommended, pending SME review): the double rounding below
  the smallest shown.** The question: under `rounding_steps: twice`, is a
  p-value below one unit of the pattern's last decimal rounded in two
  steps (to four decimals, then to the pattern) or once? The options: two
  steps, as statement 4 said for every number (0.00048 shows "0.001"); or
  once for such a number, statement 7. Recommended: statement 7, which is
  what CSR Table 14-5.01 prints (E25); the rule is read off one cell of
  that table and holds under `twice` only (the default, `once`, does not
  change). The state: statement 7 of display.pvalue (registry), approved
  by the base session on 2026-12-14 (ADR-044, the amendment of 2026-12-14
  (2)). A number of an output changes between the options: a p-value of
  14-5.01 below 0.001 under `twice`; with gold's `once`, none of gold's.
- **What it changes.** standard/methods/registry.json (`specfirst methods
  --write`) and env/engines.json (`specfirst engines manifest --write`),
  and so `registry_sha256` in every generated kit.yaml and every reader
  task folder. read-2a's kept dry run binds display.pattern and
  display.round.half_even, not display.pvalue, so it is not made again
  (ADR-017).

Code: src/specfirst/machine/csr.py (`BUILD_KEYS`, `PVALUE_KEYS`,
`_pvalue_parts`, the parts of an other build), src/specfirst/machine/
methods.py (statement 7), src/specfirst/machine/layout.py (`pvalue_keys`),
standard/methods/display.pvalue.yaml, tests/methods/display_pvalue.json.
Tests: tests/unit/test_csr_pvalue_proof.py, 22 tests.

Tests first (rule R5), in the checkout before the code:

```
$ pytest -q tests/unit/test_csr_pvalue_proof.py      (the modules unchanged)
FAILED tests/unit/test_csr_pvalue_proof.py::test_a_bound_of_four_decimals_is_proved_by_display_pvalue
FAILED tests/unit/test_csr_pvalue_proof.py::test_the_ae_p_values_are_proved_with_every_key
FAILED tests/unit/test_csr_pvalue_proof.py::test_a_percent_under_one_is_proved_by_a_bound_of_its_part_alone
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof0-'pvalue' must give parts of the cell (p) the keys of display.pvalue]
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof1-'pvalue' must give parts of the cell (p) the keys of display.pvalue]
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof2-'pvalue' must give parts of the cell (p) the keys of display.pvalue]
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof3-'pvalue' must give parts of the cell (p) the keys of display.pvalue]
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof4-p: 'below' is a text]
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof5-p: above: the text '>x']
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof6-p: 'above' is a text]
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof7-p: 'flag' gives the number it is 'below' and its 'text']
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof8-p: 'flag' gives the number it is 'below' and its 'text']
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof9-p: 'trailing_zeros' must be one of kept, dropped]
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof10-p: 'rounding_steps' must be one of once, twice]
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof11-with the other build the cell is '<0.001']
FAILED tests/unit/test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing[proof12-with the other build the cell is '<.001']
FAILED tests/unit/test_csr_pvalue_proof.py::test_display_pvalue_by_the_proof_changes_something
FAILED tests/unit/test_csr_pvalue_proof.py::test_a_number_below_the_smallest_shown_is_rounded_once[0.00048074-twice-0.000]
18 failed, 4 passed in 5.50s
$ pytest -q tests/methods/test_methods.py -k 'python-vectors or r-vectors'      (the two vectors added, the entry unchanged)
FAILED tests/methods/test_methods.py::test_methods[python-vectors]
1 failed, 1 passed, 6 deselected in 8.37s
```

The four that pass on both are those whose text the code before already
gives: two rounded `once`, one of a unit or more of the last decimal
(statement 7 does not apply) and one whose two roundings agree. The case
r-vectors passes on both: display.pvalue is Python only
(`implementations: [python]`), so R runs none of its vectors.

With the code, in the same run as the section on K3 (whose block shows
the whole run, with the wider set, ruff and the ASCII check):

```
$ pytest -q tests/unit/test_csr_pvalue_proof.py
22 passed in 3.76s
$ pytest -q tests/methods/test_methods.py
8 passed in 47.04s
```

Planted defects (scratch copy, never the checkout), each against
tests/unit/test_csr_pvalue_proof.py:

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| once-off (methods) | statement 7 dropped: a number below the smallest shown rounded twice | 2 |
| pvalue-ignored (csr) | the parts named in `pvalue` are shown by display.pattern | 6 |
| own-pattern (csr) | a part of `pvalue` is shown under the cell's pattern, not the proof's | 1 |
| not-a-build-key (csr) | `pvalue` is not a key of other_build | 17 |
| parts-unchecked (csr) | `pvalue` may name a part the cell has not | 1 |
| keys-unchecked (csr) | `pvalue` may give a key display.pvalue has not | 1 |
| empty-taken (csr) | a `pvalue` that is no mapping is read as none | 1 |
| texts-unchecked (csr) | a `below` or `above` that is no text is taken | 2 |
| keys-unread (csr) | the keys of a part are not read (the layout's check skipped) | 6 |
| below-dropped (csr) | a part's `below` is dropped | 5 |

All 10 fail. Restored: 22 passed.

## Piece 3: S2, rows in another order (2026-12-14)

What real-4b asked for 14-5.01, 14-5.02 and 14-7.04: gold sorts the organ
classes and terms (classes and ingredients) by one alternative of a
decision, the CSR by another, so every line of the table differed and no
cell proof reaches an order. ADR-032, the amendment of 2026-12-14
(real-4): rows in another order.

- **The entry.** A section `rows` of an exceptions file, an output to one
  entry: `{class: rule_choice, decision: ..., proof: {kind: other_order,
  sort: ..., by: ..., column: ...}}`, the keys those of a terms block.
  `csr.load_row_exceptions` reads it, `kitexceptions.rows` from every file
  of `build.exceptions` (an output named in two files fails).
- **The proof.** `build.in_other_order`: the layout with every terms block
  sorted by the proof's keys (`layout.resorted`, which checks them with the
  terms block's own check, `_sort_problems`, factored out of it), planned
  again from the same results; each row of the build's grid goes where
  that plan puts the row of its label under the same rows above it. A run
  of rows the sort ranks equal stands in the CSR's order where the CSR
  prints all their labels after their parent's line: the grid's plan now
  keeps each terms row's rank (`PlannedRow.rank`, the key the block's sort
  ranks it by before A to Z; the order of every grid is unchanged). The
  comparison and the judgement of every cell then run as before, on the
  build's rows and cell IDs; the grid the build writes does not change.
- **Counted apart.** The output's line says "rows in another order: n, by
  other_order; ties in the CSR's order: k", k the runs of equal rank whose
  order is not A to Z.

Code: src/specfirst/machine/build.py (`in_other_order`, `_tree`, `_keys`;
`csr_against` and `csr_comparison` take the entry; the display checks read
the section), src/specfirst/machine/csr.py (`OTHER_ORDER`, `ORDER_KEYS`,
`load_row_exceptions`, the counts), src/specfirst/machine/grid.py (the
rank), src/specfirst/machine/layout.py (`resorted`, `_sort_problems`),
src/specfirst/machine/kitexceptions.py (`rows`). Tests:
tests/unit/test_csr_rows_order.py, 22 tests, on the toy event of the terms
block (tests/toy_results.py).

Tests first (rule R5), in the checkout before the code:

```
$ pytest -q tests/unit/test_csr_rows_order.py      (the modules unchanged)
FAILED tests/unit/test_csr_rows_order.py::test_the_rows_of_a_terms_block_carry_the_rank_of_their_sort
FAILED tests/unit/test_csr_rows_order.py::test_rows_in_another_order_are_compared_in_it
FAILED tests/unit/test_csr_rows_order.py::test_rows_of_equal_rank_stand_in_the_csrs_order
FAILED tests/unit/test_csr_rows_order.py::test_a_cell_keeps_the_id_it_has_in_the_build
FAILED tests/unit/test_csr_rows_order.py::test_an_other_order_that_proves_nothing[order0-keys0-None-the other order is the build's own: it changes nothing]
FAILED tests/unit/test_csr_rows_order.py::test_an_other_order_that_proves_nothing[order1-keys1-None-the other order is the build's own: it changes nothing]
FAILED tests/unit/test_csr_rows_order.py::test_an_other_order_that_proves_nothing[order2-keys2-decisions2-no decision record custom:ae-sort]
FAILED tests/unit/test_csr_rows_order.py::test_an_other_order_that_proves_nothing[order3-keys3-None-the other order: 'sort' must be one of alphabetical, descending, descending_in_column]
FAILED tests/unit/test_csr_rows_order.py::test_an_other_order_that_proves_nothing[order4-keys4-None-the sort descending names the part it reads in 'by']
FAILED tests/unit/test_csr_rows_order.py::test_an_other_order_that_proves_nothing[order5-keys5-None-'by' is for a sort by frequency, 'column' for descending_in_column]
FAILED tests/unit/test_csr_rows_order.py::test_an_other_order_that_proves_nothing[order6-keys6-None-the other order: the sort descending_in_column names the column 'Arm_X', which the grid has 0 times]
FAILED tests/unit/test_csr_rows_order.py::test_a_csr_order_that_is_not_the_other_order_is_named[order0]
FAILED tests/unit/test_csr_rows_order.py::test_a_csr_order_that_is_not_the_other_order_is_named[order1]
FAILED tests/unit/test_csr_rows_order.py::test_the_layout_takes_an_other_order_only_where_it_fits
FAILED tests/unit/test_csr_rows_order.py::test_the_rows_section_has_one_entry_an_output
FAILED tests/unit/test_csr_rows_order.py::test_a_rows_entry_of_another_shape_is_refused[rows: [1]\n-'rows' must map an output to its entry]
FAILED tests/unit/test_csr_rows_order.py::test_a_rows_entry_of_another_shape_is_refused[rows:\n  Out1: {class: rule_choice, decision: d}\n-rows of Out1: an entry has exactly class, decision and proof]
FAILED tests/unit/test_csr_rows_order.py::test_a_rows_entry_of_another_shape_is_refused[rows:\n  Out1: {class: rule_choice, decision: [], proof: {kind: other_order, sort: alphabetical}}\n-rows of Out1: 'decision' is a record's ID or a list of them]
FAILED tests/unit/test_csr_rows_order.py::test_a_rows_entry_of_another_shape_is_refused[rows:\n  Out1: {class: data_difference, decision: d, proof: {kind: other_order, sort: alphabetical}}\n-rows of Out1: other_order proves a rule_choice]
FAILED tests/unit/test_csr_rows_order.py::test_a_rows_entry_of_another_shape_is_refused[rows:\n  Out1: {class: rule_choice, decision: d, proof: {kind: other_build, sort: alphabetical}}\n-rows of Out1: 'proof' is of the kind other_order]
FAILED tests/unit/test_csr_rows_order.py::test_a_rows_entry_of_another_shape_is_refused[rows:\n  Out1: {class: rule_choice, decision: d, proof: {kind: other_order}}\n-rows of Out1: 'proof' is of the kind other_order]
FAILED tests/unit/test_csr_rows_order.py::test_a_rows_entry_of_another_shape_is_refused[text6-rows of Out1: 'proof' is of the kind other_order]
22 failed in 8.62s
```

With the code, in the same run as the section on K3 (whose block shows
the whole run, with the wider set, ruff and the ASCII check):

```
$ pytest -q tests/unit/test_csr_rows_order.py
22 passed in 5.34s
```

Planted defects (scratch copy, never the checkout), each against
tests/unit/test_csr_rows_order.py:

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| no-rank (grid) | the organ classes carry no rank | 2 |
| no-inner-rank (grid) | the terms carry no rank | 2 |
| rank-unsorted (grid) | the grid sorts by label alone | 4 |
| not-replaced (layout) | the other order keeps the layout's sort | 6 |
| no-terms-taken (layout) | a layout without a terms block is taken | 1 |
| any-sort (layout) | a sort the layout has not is taken | 1 |
| keys-unchecked (layout) | `by` and `column` are not checked against the sort | 2 |
| flat-taken (layout) | descending_in_column is taken for a block without nested rows | 1 |
| any-class (csr) | a rows entry of another class is taken | 1 |
| any-proof (csr) | a rows entry of another proof kind is taken | 1 |
| other-keys (csr) | a rows proof may give keys a terms block has not | 1 |
| not-said (csr) | the rows in another order are not counted on the output's line | 1 |
| twice-taken (kitexceptions) | an output's rows entry may stand in two files | 1 |
| any-decision (build) | a decision the kit has no record of is taken | 1 |
| ties-off (build) | rows of equal rank keep the grid's order | 1 |
| ties-uncounted (build) | the runs of equal rank in the CSR's order are not counted | 1 |
| nothing-taken (build) | an other order that is the build's own is taken | 2 |
| own-order (build) | the comparison runs on the build's order | 4 |
| unsaid (build) | a rows proof that does not hold is not a problem | 7 |
| uncounted (build) | the rows that moved are not counted | 2 |

All 20 fail. Restored: 22 passed.

## Piece 3: S4, footnotes worded as the documents word them (2026-12-14)

What real-4a and real-4b asked for: a footnote that holds no fact is
accepted by no entry of the catalogue (`footnote_reworded` holds the facts
of two footnotes, and with none it accepts nothing), and gold words such a
footnote as the kit's SAP does while the CSR words it otherwise. The base
session ruled for the proof `quoted` on 2026-12-14, with three conditions.
The alternative it turned down was a new frozen version of the catalogue,
which would accept any text without a fact and has no source. ADR-032, the
amendment of 2026-12-14 (real-4): footnotes worded as the documents word
them.

- **The entry.** An entry of the `texts` section, class `rule_choice`,
  whose decision is a custom record of the kit (the first condition: that
  gold's footnotes follow its documents, a record of each kit that uses
  it), with the proof `{kind: quoted, doc: <document ID>, page: <number>}`.
  `csr.load_text_exceptions` checks the shape.
- **The proof.** `csr._quoted`: the text is a footnote; the two differ in
  their words alone (the verdict names no fact, marker or mark that
  differs); neither holds a fact as `accepted.facts` reads it (an analysis
  set or a qualifier of one, a method, an arm, a dose, an N or a number;
  the third condition: a footnote with a fact keeps the catalogue's rules);
  and our footnote, without its marker (`accepted.footnote_body`) and its
  blanks, stands in the text of the named page.
- **The page.** `build.document_pages`: pdftotext reads the page from the
  build's file of the document, which `_built` holds to the kit's pin (the
  second condition); each page is read once a check. The entry holds two
  hashes, an ID and a number, and a reason names the part, the document and
  the page, never their words (rule 4).

Code: src/specfirst/machine/csr.py (`TEXT_PROOFS`, `QUOTED_FACTS`,
`_quoted`; `judge_texts` takes the catalogue and the pages), build.py
(`document_pages`; `csr_comparison` hands them to `csr_against`, which
hands them to the judge), accepted.py (`footnote_body`). Tests:
tests/unit/test_csr_texts_quoted.py, 18 tests, on invented footnotes and an
invented page, with the toy grid of S2's tests.

Tests first (rule R5), in the checkout before the code: every test fails,
because the code before has no `pages` and no proof quoted (the test of the
loader fails on its first entry of the proof):

```
$ pytest -q tests/unit/test_csr_texts_quoted.py      (the modules unchanged)
FAILED tests/unit/test_csr_texts_quoted.py::test_a_footnote_without_a_fact_that_stands_on_a_page_of_a_document_of_the_kit
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments0-quoted proves a rule_choice]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments1-quoted cites a custom decision of the kit]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments2-no decision record custom:none]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments3-our footnote does not stand on page 5 of sap]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments4-our footnote does not stand on page 4]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments5-the kit has no document dataguide]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments6-the proof reads a page of a document of the kit, which the check was not given]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments7-quoted is the proof for a footnote]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments8-the footnotes differ in mark]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments9-the footnotes differ in marker]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments10-a footnote that holds a fact keeps the catalogue's rules (number)]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_proof_that_does_not_hold_is_a_problem[arguments11-our footnote holds no words besides its marker]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_footnote_with_a_fact_keeps_the_catalogues_rules
FAILED tests/unit/test_csr_texts_quoted.py::test_a_quoted_entry_of_the_texts_section
FAILED tests/unit/test_csr_texts_quoted.py::test_the_pages_of_the_documents_of_a_kit_come_from_the_build
FAILED tests/unit/test_csr_texts_quoted.py::test_the_build_holds_a_quoted_entry_against_the_pages_it_is_given
FAILED tests/unit/test_csr_texts_quoted.py::test_the_check_of_a_build_reads_the_pages_from_the_build
18 failed in 8.83s
```

With the code, in the same run as the section on K3 (whose block shows
the whole run, with the wider set, ruff and the ASCII check):

```
$ pytest -q tests/unit/test_csr_texts_quoted.py
18 passed in 6.25s
```

Planted defects (scratch copy, never the checkout), each against
tests/unit/test_csr_texts_quoted.py:

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| not-a-proof (csr) | quoted is no proof kind of a text | 1 |
| shape-unchecked (csr) | a quoted proof of any keys is taken | 1 |
| page-bool (csr) | a page `true` is taken as page 1 | 1 |
| any-class (csr) | a quoted entry of another class is taken | 1 |
| any-decision (csr) | a quoted entry may cite a decision that is not custom | 1 |
| any-kind (csr) | a title or a label may be quoted | 1 |
| facts-differ-taken (csr) | footnotes that differ in a fact, a marker or a mark may be quoted | 2 |
| facts-unchecked (csr) | a footnote that holds a fact may be quoted | 1 |
| number-dropped (csr) | a number is not counted as a fact | 1 |
| no-pages-taken (csr) | the proof holds when the check has no pages to read | 2 |
| error-taken (csr) | the proof holds when the page cannot be read | 1 |
| marker-kept (csr) | our footnote is looked for with its marker | 4 |
| empty-taken (csr) | a footnote of its marker alone stands on any page | 1 |
| not-found-taken (csr) | our footnote need not stand on the page | 2 |
| blanks-kept (csr) | our footnote is looked for with its blanks | 3 |
| pages-dropped (build) | `csr_against` does not hand the pages to the judge | 2 |
| comparison-unwired (build) | the check of a build gives the judge no pages | 1 |
| any-document (build) | a document the kit has not is read by its ID as a path | 1 |
| any-file (build) | a document that is no PDF is read as one | 1 |
| read-again (build) | a page is read again at every footnote | 1 |
| marker-in-body (accepted) | the body of a footnote keeps its marker | 4 |

All 21 fail. Restored: 18 passed.

## The merge of main cbe417c (2026-12-14)

Main `cbe417c` was merged into `track/real4` as `e352939` (parents
`43c4c53` and `cbe417c`). It brings spike-csr, the spike E26 parsing its
CSR page from the fetch cache (evidence/csr_hylaw_spike.py,
tests/unit/test_csr_hylaw_spike.py, tests/evidence_cases.py, its report,
review and clean-clone gate log), and #37, the four dev kits of ADR-016
marked seen in kits/seen.yaml. No file conflicted, and main adds no
lesson. The spike reads `csrparse.page_text` and `csrparse.CsrError`;
the landing before the merge changes the wide reader of csrparse.py and
neither of them.

The checks on the merge, after its commit (the light set with main's
spike test):

```
$ python -m specfirst.lessons --against origin/main
lessons: 232 rows, numbered 1 to 232, and none of the new ones is on origin/main
exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
exit 0
$ specfirst methods
methods: 22 entries
exit 0
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 2109 files checked, 0 with non-ASCII bytes
exit 0
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 384 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 12.33s
exit 0
$ python -m pytest -p no:cacheprovider -q tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py tests/unit/test_csr_hylaw_spike.py
.......                                                                  [100%]
223 passed in 352.48s (0:05:52)
exit 0
```

The full `make test` on `e352939`, which holds K3, the three rules of
the reader, S3, S2 and S4 (the sections above) and main's spike test,
through the heavy lock, and the docs checks after it:

```
$ python -m specfirst.resources hold real4-maketest10 -- make test
heavy lock /run/lock/specfirst-heavy.lock: held by pid 146711: clean-clone read-2b in specfirst-fix, since 2026-12-15T01:45:21Z; heavy lock /run/lock/specfirst-heavy.1.lock: held by pid 116415: clean-clone catalog-4c in specfirst-catalog4, since 2026-12-15T01:18:50Z; heavy lock /run/lock/specfirst-heavy.2.lock: held by pid 141422: clean-clone gen-2c in specfirst-gen, since 2026-12-15T01:23:15Z; heavy lock /run/lock/specfirst-heavy.3.lock: held by pid 143611: clean-clone gen-1b in specfirst-gen, since 2026-12-15T01:39:01Z; waiting up to 360 min
heavy lock /run/lock/specfirst-heavy.lock: taken after 86 min (slot 0, processors 0-3)
. scripts/env.sh && python -m pytest -m "not evidence" -q
4630 passed, 109 deselected in 11706.07s (3:15:06)
make test exit 0 at 2026-12-15T06:58:07Z
$ make lint
All checks passed!
$ make ascii
ASCII check: 2109 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: lesson 232 is on origin/main already (found in catalog-4); renumber to 233
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
```

The check of the lessons after it fails, and not on this merge: it
compares with origin/main as fetched when it ran, and main had moved
after the merge to `eb99e42` (catalog-4c's freeze of version 4 and the
base session's merge), whose rows take lesson 232 for catalog-4. Against
the merge's own main, `cbe417c`, it passes (the checks above: 232 rows,
none of the new ones on main). This work's lesson 232 (piece 1) is
renumbered 233 at the merge of `eb99e42`.

The base session's merge queue rule: `make test`, lint and the light set
on the merge, and a gate again on a clean clone only where the merge
conflicts in src/ or tests/ or where main's code touches a file the gate
reads. Nothing conflicts. Main's code touches
evidence/csr_hylaw_spike.py, tests/unit/test_csr_hylaw_spike.py,
tests/evidence_cases.py and kits/seen.yaml.

- real-4: not run again. Its check "unit tests" runs main's spike test,
  which the make test above runs; it reads neither evidence/ nor
  kits/seen.yaml. It runs on a clean clone at integration, after the
  last merge of main.
- real-1, real-2, real-3a, real-3, real-5a, real-5b (and gen-2a,
  gen-2b), the gates that run tests/pilot: not run; lesson 231's check
  runs on the merge in their place (above: 384 Python files of ours,
  none that is not recorded sharing more than two lines). Main's new
  files were gated on main (spike-csr's clean-clone gate).

No other gate is this work package's to hold.

## Piece 3: S5 and S6, two more proofs of a footnote (2026-12-14)

What real-4b asked for, for footnotes 4 and 5 of 14-5.01 and 14-5.02: the
proof quoted classes footnote 1 alone. In one footnote the CSR leaves out
a word the catalogue reads as a relation, with no number for it to
relate; the other is ours and one sentence more, on the flag the CSR's
p-values carry. The base session approved both by recommendation on
2026-12-14, each with a narrowing, carried out below: ADR-032, the
amendments of 2026-12-14 (real-4): a relation word one footnote lacks; a
footnote that states the CSR's flag. No point for the SME: these are
proof mechanics.

**S5.**

- **The rule.** `csr._quoted` also holds when the only marks that differ
  are words of the catalogue's `relation_words` that one footnote has and
  the other lacks (`_relation_words_apart`: the marks of one, in their
  order, are those of the other without them). No fact may differ,
  neither footnote may hold a number, and ours stands on the page. A
  relation word in another's place, a word of a number ("once") or a
  relation word dropped beside a number fails.
- **The page.** Ours and the page are read with
  `accepted.typeset_folded`: the catalogue's folding (`_folded`), the
  typographic quotes the plain ones, the dashes and the minus sign a
  hyphen. The page of real-4b's footnote 1 sets a typographic apostrophe.

Tests: tests/unit/test_csr_texts_quoted.py, 7 tests more (25 in all), on
invented footnotes and an invented page that sets a typographic
apostrophe, a ligature and an en dash (written as `chr(...)`, lesson 25).

**S6.**

- **The entry.** An entry of the `texts` section, class `rule_choice`,
  proof `{kind: display_flag}`; `csr.load_text_exceptions` takes the kind.
- **The proof.** `csr._display_flag`: the text is a footnote; the CSR's
  without its last sentence is ours under the catalogue; that sentence
  holds no fact but one number, its marks are a relation of below
  (`FLAG_RELATIONS`) before that number and the flag's text, nothing
  else; a cell entry of the same decision, classified, is an other_build
  whose `pvalue` gives a part a `flag` whose `below` is that number; and
  the sentence holds the flag's text or, for a flag of one character, its
  name in the Unicode standard in whole words, case folded, and not as a
  part of another character's name (`_names`: "double dagger" does not
  name the dagger; the base session's ruling of 2026-12-14).
- **The judge.** It took a proof kind it did not know without a reason:
  the loader refuses one, but `judge_texts` classed the text. A kind it
  does not know is now a problem of the entry. Before the code, four of
  S6's tests that accept a footnote passed for that reason alone.

Tests: tests/unit/test_csr_texts_flag.py, 22 tests, on invented footnotes
with the toy grid of S2's tests.

Code: src/specfirst/machine/csr.py (`_relation_words_apart`, `_quoted`
folds both sides; `TEXT_PROOFS`, `FLAG_RELATIONS`, `_display_flag`,
`_names`, `_is_name`; `judge_texts` refuses a kind it does not know),
accepted.py (`typeset_folded`).

Tests first (rule R5), in the checkout before the code. Of S5's seven,
the four cases it accepts fail, and so does the relation word dropped
beside a number: the proof refused it before, but as a mark that differs,
not for its number. The swap and the word of a number are refused on
both. Of S6's 22, 17 fail; the four that accept a footnote pass for the
judge's fault alone (above), and an entry whose decision has no record is
refused before any proof on both:

```
the modules and the test of quoted are those of the K3 commit
$ pytest -q tests/unit/test_csr_texts_quoted.py      (the modules unchanged)
FAILED tests/unit/test_csr_texts_quoted.py::test_a_relation_word_one_footnote_lacks_with_no_number_is_a_wording[[5] Events are counted within each group.-[5] Events are counted in each group.]
FAILED tests/unit/test_csr_texts_quoted.py::test_a_relation_word_one_footnote_lacks_with_no_number_is_a_wording[[5] Each event is counted in each group.-[5] Each event is counted within each group.]
FAILED tests/unit/test_csr_texts_quoted.py::test_quotes_dashes_and_ligatures_are_read_as_the_catalogue_reads_them[[5] Each subject's events are specified in each group
FAILED tests/unit/test_csr_texts_quoted.py::test_quotes_dashes_and_ligatures_are_read_as_the_catalogue_reads_them[[5] Each patient\u2019s records are listed by visit \u2013 one per row.-[5] A patient's records list by visit
FAILED tests/unit/test_csr_texts_quoted.py::test_another_mark_than_a_relation_word_one_footnote_lacks_fails[[5] Events within 30 days are counted.-[5] Events in 30 days are counted.-a footnote that holds a fact keeps the catalogue's rules (number)]
5 failed, 20 passed in 9.40s
$ pytest -q tests/unit/test_csr_texts_flag.py      (the modules unchanged)
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments0-no flag of a cell entry]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments1-names no flag's text]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments2-names no flag's text]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments3-names no flag's text]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments4-holds one number, not 2]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments5-no relation of below]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments6-holds a fact besides its number (analysis_set)]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments7-the CSR's footnote without its last sentence is not ours]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments8-the CSR's footnote has no sentence after ours]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments9-no cell entry of the output cites custom:pvalue-display]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments10-no cell entry of the output cites custom:pvalue-display]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments11-no cell entry of the output cites custom:pvalue-display]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments12-no cell entry of the output cites custom:pvalue-display]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments13-display_flag proves a rule_choice]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments14-display_flag is the proof for a footnote]
FAILED tests/unit/test_csr_texts_flag.py::test_a_display_flag_entry_of_the_texts_section
FAILED tests/unit/test_csr_texts_flag.py::test_a_proof_the_judge_does_not_know_is_a_problem
17 failed, 5 passed in 5.30s
```

With the code:

```
$ pytest -q tests/unit/test_csr_texts_quoted.py
25 passed in 7.75s
$ pytest -q tests/unit/test_csr_texts_flag.py
22 passed in 6.47s
$ pytest -q (16 files)
574 passed in 786.24s (0:13:06)
$ make lint
All checks passed!
$ make ascii
ASCII check: 2110 files checked, 0 with non-ASCII bytes
```

Planted defects (scratch copy, never the checkout). S5's, each against
tests/unit/test_csr_texts_quoted.py:

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| mark-always (csr) | a mark that differs always fails | 3 |
| mark-never (csr) | a mark that differs never fails | 3 |
| any-word (csr) | any word one footnote lacks is taken | 1 |
| order-free (csr) | the marks are taken in any order | 1 |
| page-unfolded (csr) | the page is read as it is set | 1 |
| ours-unfolded (csr) | our footnote is read as it is written | 1 |
| quotes-kept (accepted) | the typographic quotes are kept | 2 |
| dashes-kept (accepted) | the dashes are kept | 2 |
| ligatures-kept (accepted) | the compatibility forms are kept | 1 |

All 9 fail. Restored: 25 passed.

S6's, each against tests/unit/test_csr_texts_flag.py:

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| not-a-proof (csr) | display_flag is no proof of the texts section | 1 |
| unknown-taken (csr) | the judge takes a proof kind it does not know | 1 |
| any-class (csr) | display_flag proves another class | 1 |
| any-kind (csr) | display_flag proves a text that is not a footnote | 1 |
| one-sentence-taken (csr) | a CSR footnote of one sentence is taken | 1 |
| rest-unchecked (csr) | the CSR's footnote without its last sentence need not be ours | 1 |
| facts-unchecked (csr) | a fact in the last sentence is taken | 1 |
| numbers-unchecked (csr) | a second number in the last sentence is taken | 1 |
| any-decision (csr) | a cell entry of another decision is taken | 1 |
| unclassified-taken (csr) | a cell entry whose proof does not hold is taken | 1 |
| any-proof-kind (csr) | a flag in a proof of another kind is taken | 1 |
| flag-text-kept (csr) | the flag's text counts as another mark | 2 |
| any-relation (csr) | a relation other than below is taken | 1 |
| below-unchecked (csr) | a number other than the flag's `below` is taken | 1 |
| text-unchecked (csr) | a sentence that names no flag is taken | 3 |
| name-unread (csr) | a flag named by its Unicode name is refused | 2 |
| name-any (csr) | any sentence names a flag of one character | 3 |
| longer-taken (csr) | a name inside another character's name counts | 1 |
| parts-of-words (csr) | the name is found inside a word | 2 |

All 19 fail. Restored: 22 passed. The five plants the base session named
are below-unchecked, text-unchecked, any-decision, numbers-unchecked and
rest-unchecked (a flag sentence that is not the last), with the dagger
named "double dagger" under longer-taken.

## Piece 3: K2, K7 and K9, the kinds of the laboratory tables (2026-12-15)

What real-4d's tables need before they are built: statistics in columns
within each arm, with rows per parameter and visit (14-6.01), and a shift
table whose category rows are printed only where the category occurs,
each parameter and week with a row "n" (14-6.04); two datasets in one
output (ADLBC and ADLBH, 14-6.01 to 14-6.04); and two lines of the CSR's
print the comparison did not read: the rule under a section heading
(14-6.02, 14-6.04) and a parameter's heading on a line of its own
(14-6.01). ADR-003, the amendment of real-4, point 13. The CSR's pages
were read in scratch only, through the wide reader, for their shape (the
lines without cells, the rule lines, the categories that are absent); no
text of them is in git.

- **K2.** A group_rows block may stand under columns.within: `cells`
  gives each item its cell, `{analysis, cell, parts}`, the analysis split
  by the column grouping and the row groupings, every part a result of
  it; the total column shows its twin; a heading row has no cell. `lead`
  is a row above the rows of the last grouping under each group of those
  above it (the "n"), its analyses split by the column grouping and the
  groupings above the last, of the dataset and analysis set of the rows'
  analysis of the same item. `zero` is the cell of a count of zero of the
  rows of the last grouping; a planned cell now carries its own (a cell
  with its own template did not take its row's). Under columns.within a
  header block may have a label only.
- **K7.** `occurring: <part>` shows a row of the last grouping only where
  that part's result is above 0 in some column. The row groupings are
  defined, so the engines give every count, 0 included; a result the ARD
  lacks keeps its row, and the grid builder names it (no silent zero, the
  review of real-3a, F2). A heading row stands only above a row shown or
  a lead row. A mock shell shows every row.
- **The comparison.** A section heading on a line of its own and the line
  under it of three dashes or more (or underscores), without cells, are
  one pair (`ruled`), counted in `rules`. A grid row whose cells are all
  empty stands against a line without cells of its label (before, such a
  line was "a heading" against "a row").
- **K9.** No key: each analysis names its dataset, and the grid builder
  and the trace take it. The test builds an output of two group_rows
  blocks, one of ADSL and one of ADAE, and traces it: each analysis reads
  the columns of its own dataset.

Tests: tests/unit/test_layout_lab.py, 40 tests on the toy event of
tests/toy_results.py (age groups and classes, organ classes as defined
groups and a subset aged 60 or more added; the expected values worked out
by hand in the file). tests/unit/test_layout_kinds.py: the K1 test of the
message for a group_rows block without columns.statistics now names
columns.within too.

**Tests first.** In the checkout before the code:

```
the modules are those the drafts start from (HEAD 70aa1a5)
$ pytest -q tests/unit/test_layout_lab.py      (the modules unchanged)
ERROR tests/unit/test_layout_lab.py::test_a_shift_table_against_a_page
ERROR tests/unit/test_layout_lab.py::test_a_page_without_the_rule_is_read_as_before
ERROR tests/unit/test_layout_lab.py::test_a_planted_rule_or_row_of_a_shift_page_is_seen[<lambda>-line 4: the grid has the row 'A3_Hi', the CSR '----------']
ERROR tests/unit/test_layout_lab.py::test_a_planted_rule_or_row_of_a_shift_page_is_seen[<lambda>-line 2: the grid has the row 'Sex_F', the CSR '==========']
ERROR tests/unit/test_layout_lab.py::test_a_planted_rule_or_row_of_a_shift_page_is_seen[<lambda>-line 2: the grid has the row 'Sex_F', the CSR '----------']
ERROR tests/unit/test_layout_lab.py::test_a_planted_rule_or_row_of_a_shift_page_is_seen[<lambda>-line 5: the grid has the row 'Sex_M', the CSR 'A3_Top']
FAILED tests/unit/test_layout_lab.py::test_statistics_in_columns_within_each_group
FAILED tests/unit/test_layout_lab.py::test_a_mock_shell_of_statistics_in_columns_within_each_group
FAILED tests/unit/test_layout_lab.py::test_the_total_column_shows_the_twin_of_each_item
FAILED tests/unit/test_layout_lab.py::test_a_header_with_a_count_under_within
FAILED tests/unit/test_layout_lab.py::test_a_planted_form_of_statistics_in_columns_within_is_refused[<lambda>-rows[1]: under columns.within every item has its cell: old]
FAILED tests/unit/test_layout_lab.py::test_a_planted_form_of_statistics_in_columns_within_is_refused[<lambda>-rows[1], cell 'other': not an item of columns.within]
FAILED tests/unit/test_layout_lab.py::test_a_planted_form_of_statistics_in_columns_within_is_refused[<lambda>-message2]
FAILED tests/unit/test_layout_lab.py::test_a_planted_form_of_statistics_in_columns_within_is_refused[<lambda>-rows[1], cell 'n', part 'n': the part of a cell under columns.within shows the cell's analysis]
FAILED tests/unit/test_layout_lab.py::test_a_planted_form_of_statistics_in_columns_within_is_refused[<lambda>-rows[1], cell 'n': the template names n, x, the parts are n]
FAILED tests/unit/test_layout_lab.py::test_the_keys_of_k2_stand_under_columns_within_only
FAILED tests/unit/test_layout_lab.py::test_a_planted_analysis_of_statistics_in_columns_within_is_refused[keys0-message0]
FAILED tests/unit/test_layout_lab.py::test_a_planted_analysis_of_statistics_in_columns_within_is_refused[keys1-rows[1], cell 'n': the analysis 'A_NONE' is not in the reporting event]
FAILED tests/unit/test_layout_lab.py::test_a_planted_analysis_of_statistics_in_columns_within_is_refused[keys2-rows[1], cell 'n', analysis 'A_V', part 'n': 'M_N_n' is not an operation of its method]
FAILED tests/unit/test_layout_lab.py::test_a_planted_analysis_of_statistics_in_columns_within_is_refused[keys3-rows[1]: skip: 'A_V_S' is not an analysis of the block]
FAILED tests/unit/test_layout_lab.py::test_each_item_of_a_total_column_needs_its_twin
FAILED tests/unit/test_layout_lab.py::test_a_shift_table_with_its_n_rows_and_the_categories_that_occur
FAILED tests/unit/test_layout_lab.py::test_without_occurring_every_category_has_its_row
FAILED tests/unit/test_layout_lab.py::test_a_heading_row_stands_only_above_a_row_shown
FAILED tests/unit/test_layout_lab.py::test_a_result_the_ard_lacks_is_named_not_hidden
FAILED tests/unit/test_layout_lab.py::test_without_zero_a_count_of_zero_shows_the_template
FAILED tests/unit/test_layout_lab.py::test_a_mock_shell_of_a_shift_table_shows_every_category
FAILED tests/unit/test_layout_lab.py::test_a_planted_form_of_a_shift_table_is_refused[<lambda>-rows[1], lead: under columns.within every item has its cell: old]
FAILED tests/unit/test_layout_lab.py::test_a_planted_form_of_a_shift_table_is_refused[<lambda>-rows[1]: 'lead' has a 'label' and, for each item of columns.within, its cell]
FAILED tests/unit/test_layout_lab.py::test_a_planted_form_of_a_shift_table_is_refused[<lambda>-rows[1]: 'occurring' names a part of every cell of the rows: pct2]
FAILED tests/unit/test_layout_lab.py::test_a_planted_form_of_a_shift_table_is_refused[<lambda>-rows[1]: 'zero' names a part of every cell of the rows: x]
FAILED tests/unit/test_layout_lab.py::test_a_planted_form_of_a_shift_table_is_refused[<lambda>-rows[1]: zero: the cell names parts of every cell of the rows, each once: y]
FAILED tests/unit/test_layout_lab.py::test_a_planted_analysis_of_a_shift_table_is_refused[keys0-message0]
FAILED tests/unit/test_layout_lab.py::test_a_planted_analysis_of_a_shift_table_is_refused[keys1-rows[1], lead, cell 'saf': the analysis 'A_NS_AE' is not of the dataset and analysis set of 'A_C3']
FAILED tests/unit/test_layout_lab.py::test_a_planted_analysis_of_a_shift_table_is_refused[keys2-rows[1], lead, cell 'saf': the analysis 'A_NONE' is not in the reporting event]
FAILED tests/unit/test_layout_lab.py::test_the_analyses_of_the_lead_row_stand_in_one_block
FAILED tests/unit/test_layout_lab.py::test_a_page_of_statistics_in_columns_within_each_group
FAILED tests/unit/test_layout_lab.py::test_two_datasets_in_one_output_each_cell_traced_to_its_own
32 failed, 2 passed, 6 errors in 11.58s
```

The two that pass on the modules before are planted forms whose messages
the parser gave already (a header with a template and no parts; a layout
with both statistics and within columns).

After the code:

```
$ pytest -q tests/unit/test_layout_lab.py
40 passed in 6.31s
$ pytest -q tests/unit/test_layout_kinds.py
144 passed in 10.19s
$ pytest -q (36 files)
1114 passed in 1141.11s (0:19:01)
$ make lint
All checks passed!
$ make ascii
ASCII check: 2119 files checked, 0 with non-ASCII bytes
```

**Planted defects.** Each on a scratch copy of the drafts, the module the
draft again after it, against tests/unit/test_layout_lab.py and
tests/unit/test_layout_kinds.py:

| Plant | What it breaks | Tests that fail |
| --- | --- | --- |
| items-unread (layout) | an item's cell is not read as one | 35 |
| part-any-analysis (layout) | a part of another analysis than its cell's is taken | 1 |
| extra-keys-taken (layout) | a cell of an item with more keys (`at`) is taken | 1 |
| lead-label-unchecked (layout) | a lead row without a text label is taken | 1 |
| zero-part-unchecked (layout) | `zero` names a part a cell lacks | 1 |
| zero-cell-unchecked (layout) | the cell of `zero` names a part a cell lacks | 1 |
| occurring-unchecked (layout) | `occurring` names a part a cell lacks | 1 |
| items-uncovered (layout) | an item without its cell is taken | 2 |
| not-an-item (layout) | a cell of no item is taken | 1 |
| statistic-under-within (layout) | a cell of a statistic alone is taken under columns.within | 1 |
| keys-under-statistics (layout) | `lead`, `zero`, `occurring` taken under columns.statistics | 1 |
| group-rows-refused (layout) | a group_rows block under columns.within is refused | 31 |
| header-label-refused (layout) | a header with a label only is refused under columns.within | 9 |
| split-unchecked (layout) | an analysis split otherwise is taken | 2 |
| lead-records-unchecked (layout) | a lead analysis of other records is taken | 1 |
| parts-unchecked (layout) | a part's operation of another method is taken | 1 |
| analyses-unlisted (layout) | the block does not list its items' analyses | 3 |
| total-unlisted (layout) | the total column does not ask for the items' twins | 2 |
| lead-unlisted (layout) | the block does not list its lead row's analyses | 2 |
| cell-zero-ignored (grid) | a cell with its own template ignores `zero` | 3 |
| no-twin (grid) | the total column shows the analysis, not its twin | 1 |
| heading-cells (grid) | a heading row has the items' cells | 14 |
| lead-split-by-all (grid) | the lead row's groups hold the last grouping's too | 0 |
| lead-split-by-fewer (grid) | the lead row's groups lack one above the last | 9 |
| lead-once (grid) | one lead row for the block, not one per group above | 3 |
| occurring-ignored (grid) | every row is shown | 3 |
| absent-hidden (grid) | a row whose count the ARD lacks is hidden | 1 |
| heading-alone (grid) | a heading row stands over no row | 1 |
| skip-ignored (grid) | an item's cell ignores `skip` | 3 |
| rule-unread (csr) | the rule under a heading is not read | 3 |
| any-characters (csr) | a line of any three characters reads as a rule | 2 |
| rule-with-cells (csr) | a line with cells reads as a rule | 1 |
| rules-uncounted (csr) | the rules are not counted | 1 |
| heading-row-refused (csr) | a heading row against a line without cells is refused | 1 |
| any-row-alone (csr) | a row with cells against a line without cells is taken | 1 |

All but one fail (34 of 35). The one that does not, lead-split-by-all,
gives the lead row's cells the group of the last grouping beside those
above it: `grid.ard_id` reads only the groupings the analysis is split
by, so the cells name the same ARD rows and the grid does not change. It
breaks nothing; what it would break, a lead analysis split by the last
grouping, the layout check refuses (planted above, split-unchecked, and
in the tests of a planted analysis of a shift table).
lead-split-by-fewer, the lead row's groups without one above the last,
fails. Unplanted and restored: 184 passed.

## The merges of main eb99e42 and 3096574 (2026-12-15)

Main `eb99e42` was merged into `track/real4` as `691c237` (parents
`bdaa9d6` and `eb99e42`). It brings catalog-4c, the zero-dose fix of
issue #60 in catalog@4 and the freeze of catalog@4 and open-default@4
(their trees pinned in src/specfirst/compile/versions.py, `PINNED`, and
in standard/versions.yaml; the freeze's gate log, report and review),
catalog-4d's held texts and the amendments of ADR-029 and ADR-030
(docs), and the base session's merge (CLAUDE.md, docs/state/base.md,
docs/state/sme-review.md). One file conflicted, docs/lessons.md: both
sides had added a row 232. Main's (catalog-4) stays; this work's row of
piece 1 followed it as 233, as the check of the lessons after the last
make test asked. src/specfirst/gates.py merged by itself: main changed
docstrings and comments there only.

Main `3096574` was merged as `70aa1a5` (parents `691c237` and
`3096574`). It brings gen-f8, the fix of the KeyError of `plant_socpt`
(src/specfirst/gen/plant_socpt.py, src/specfirst/gen/probes.py,
tests/unit/test_gen_plant_socpt.py), its gate logs, report, review and
state, and lesson 233. One file conflicted, docs/lessons.md: main's row
233 (gen-f8) stays, and this work's row of piece 1 follows it as 234.

The checks on each merge, after its commit (the light set and lesson
231's check):

```
$ python -m specfirst.lessons --against origin/main
lessons: 233 rows, numbered 1 to 233, and none of the new ones is on origin/main
exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
exit 0
$ specfirst methods
test.fisher.exact                  test         8 statements  python+r operations: p_value; options: alternative=two_sided
test.logrank                       test         5 statements  python+r operations: p_value; options: censor=[], strata=[]
methods: 22 entries
exit 0
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 2113 files checked, 0 with non-ASCII bytes
exit 0
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 386 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 15.23s
exit 0
$ python -m pytest -p no:cacheprovider -q tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py
........................................................................ [ 95%]
.......                                                                  [100%]
151 passed in 343.33s (0:05:43)
exit 0
done 2026-12-15T07:27:32Z
```

```
$ python -m specfirst.lessons --against origin/main
lessons: 234 rows, numbered 1 to 234, and none of the new ones is on origin/main
exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
exit 0
$ specfirst methods
test.fisher.exact                  test         8 statements  python+r operations: p_value; options: alternative=two_sided
test.logrank                       test         5 statements  python+r operations: p_value; options: censor=[], strata=[]
methods: 22 entries
exit 0
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 2118 files checked, 0 with non-ASCII bytes
exit 0
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 386 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 15.24s
exit 0
$ python -m pytest -p no:cacheprovider -q tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py
........................................................................ [ 95%]
.......                                                                  [100%]
151 passed in 374.14s (0:06:14)
exit 0
done 2026-12-15T08:03:20Z
```

One full `make test` for both, on `92682e7`, which holds S5 and S6, both
merges, K2, K7 and K9 (section "Piece 3: K2, K7 and K9, the kinds of the
laboratory tables") and the merge of real-4a (the next section), through
the heavy lock, and the docs checks after it:

```
$ python -m specfirst.resources hold real4-maketest13 -- make test
heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
. scripts/env.sh && python -m pytest -m "not evidence" -q
FAILED tests/unit/test_kit.py::test_the_pilot_kit_is_pinned_like_the_sources
FAILED tests/unit/test_kit.py::test_the_pilot_kit_says_which_output_each_is_and_states_its_design
FAILED tests/unit/test_kit.py::test_the_cut_command_prints_the_outputs_or_refuses
3 failed, 4756 passed, 109 deselected in 11532.71s (3:12:12)
make test exit 2 at 2026-12-15T14:58:35Z
$ make lint
All checks passed!
$ make ascii
ASCII check: 2129 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 241 rows, numbered 1 to 241, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
```

The make test fails 3 tests, all of them in tests/unit/test_kit.py. They
pin the pilot kit as main left it: its results entries, its ten outputs
and their families, its records, and the cut's count of outputs.
real-4a's entry of kit.yaml (five outputs, their event and their
records) changes each of these. real-4a ran its own tests, lint and the
kit check, not the full `make test`, and its review passed (lesson 242).
The pins now hold real-4a's entry, its five outputs with their families,
their pages and tables of the CSR, and its records; no file of src/
changes. On the merge with the pins and lesson 242:

```
start 2026-12-15T15:06:34Z at 92682e7 plus the pins of tests/unit/test_kit.py and lesson 242
$ pytest tests/unit/test_kit.py -q
43 passed in 34.00s
$ make lint
All checks passed!
$ make ascii
ASCII check: 2129 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 242 rows, numbered 1 to 242, and none of the new ones is on origin/main
lessons exit 0
```

The make test's other 4756 tests ran on the same code and the same kit,
and only tests/unit/test_kit.py changed, so the tip's count is 4759. The
full `make test` runs again on the tip with S7, which changes
src/specfirst/machine/csr.py and src/specfirst/machine/build.py.

The base session's merge queue rule: `make test`, lint and the light set
on the merge, and a gate again on a clean clone only where the merge
conflicts in src/ or tests/ or where main's code touches a file the gate
reads. Neither merge conflicts in src/ or tests/. Main's code of
`eb99e42` touches src/specfirst/compile/versions.py (`PINNED`: the trees
of catalog@4 and open-default@4), src/specfirst/compile/gate.py and
src/specfirst/gates.py (comments and docstrings), the folders of
catalog@4 and open-default@4, standard/versions.yaml,
standard/BACKLOG.yaml and the tests of catalog-4; that of `3096574`
touches src/specfirst/gen/plant_socpt.py, src/specfirst/gen/probes.py
and their test.

- issue-43: not run again. Its check "frozen"
  (`compile.gate.frozen_check`, over `versions.PINNED`) now also holds
  catalog@4 and open-default@4 to their pinned trees. The merge has
  main's versions.py, standard/versions.yaml and folders of version 4
  unchanged, and
  `test_versions.py::test_the_frozen_folders_have_their_trees`, which
  runs `versions.frozen_problems` on the checkout, passes in the make
  test above. Its other checks read none of main's files.
- real-4: not run again. The pilot kit stays on catalog@3 and
  open-default@3 (kit.yaml, `standard`); its check "unit tests" runs
  main's tests, which the make test above runs. It runs on a clean clone
  at integration, after the last merge of main.
- real-1, real-2, real-3a, real-3, real-5a, real-5b (and gen-2a,
  gen-2b), the gates that run tests/pilot: not run; lesson 231's check
  runs on each merge in their place (above: 386 and 386 Python files of
  ours, none that is not recorded sharing more than two lines).
- catalog-2a, catalog-2b, std-2c1, catalog-4a, catalog-4b and
  catalog-4c, the other gates that read the frozen pins or version 4:
  main's, gated there (catalog-4c's gate on the freeze); this work
  changes none of the files they read.
- gen-1a, gen-1b, gen-2c and the other gates that read
  src/specfirst/gen/: main's, gated there (gen-f8's gate logs on
  `4e0c4ee`); this work changes no file under src/specfirst/gen/.

No other gate is this work package's to hold.

## The merge of real-4a (2026-12-15)

real-4a, the five ADSL tables (14-1.01, 14-1.02, 14-1.03, 14-2.01,
14-4.01), said it was ready at `97ef986`, after its review's second pass
gave "pass" (docs/reports/real-4a.review.md, rule R7, the per-part
review the base session's answer 4 asks for) and the reviewer signed its
five parsed grids against the page images (gold/signoffs.jsonl). On the
base session's go of 2026-12-15 it was merged into `track/real4` as
`92682e7` (parents `ef95a5c` and `97ef986`), without a conflict: it adds
its report and review, its layouts, reporting event, decisions,
exceptions, the five reference records (gold/references.log.jsonl,
written by `specfirst kit lock --references`), its entry of kit.yaml and
tests/unit/test_real4_real-4a.py, and changes no file of this work.

In the merge commit, as the part asked: its seven lessons are rows 235
to 241 of docs/lessons.md, after this work's 234, and its three SME
candidates are SME-111 (the reasons for early termination as the rows of
SAP template 2), SME-112 (the row of a continuous characteristic's
p-value) and SME-113 (the display of its counts and p-values), in its
report; SME-105 to SME-109 are real-4b's, SME-110 this work's.

The quick checks on the merge:

```
$ python -m specfirst.lessons --against origin/main
lessons: 241 rows, numbered 1 to 241, and none of the new ones is on origin/main
exit 0
$ make lint
All checks passed!
$ make ascii
ASCII check: 2129 files checked, 0 with non-ASCII bytes
$ pytest -q tests/unit/test_real4_real-4a.py tests/unit/test_layout_lab.py tests/unit/test_layout_kinds.py
202 passed in 18.65s
```

K2 changed src/specfirst/machine/layout.py, grid.py and csr.py after
real-4a's last check (at `4b2fa92`), so the kit was built and checked
again on `92682e7`. Its summary lines and the lines of the part's five
grids:

```
$ specfirst build cdiscpilot01
heavy lock /run/lock/specfirst-heavy.2.lock: taken (slot 2, processors 8-11)
build exit 0 at 2026-12-15T11:31:22Z
$ python -m specfirst.resources hold real4-check4a -- specfirst check cdiscpilot01
heavy lock /run/lock/specfirst-heavy.2.lock: taken (slot 2, processors 8-11)
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
ARS schema (gold/spec/ars/ars_ldm.schema.json): gold/spec/ars/common-safety-displays.json fits; gold/ars/common-safety-displays.json fits
ARS schema (gold/spec/ars/ars_ldm.schema.json): gold/events/efficacy-adas.json fits; gold/ars/efficacy-adas.json fits
ARS schema (gold/spec/ars/ars_ldm.schema.json): gold/events/efficacy-cibic.json fits; gold/ars/efficacy-cibic.json fits
ARS schema (gold/spec/ars/ars_ldm.schema.json): gold/events/csr-real-4a.json fits; gold/ars/csr-real-4a.json fits
results csr-real-4a, Python engine: 0 embedded results, 0 reproduced as printed, 0 with another value, 0 without a result of ours
results csr-real-4a, Python engine: 0 unexplained
results csr-real-4a, R engine: 0 embedded results, 0 reproduced as printed, 0 with another value, 0 without a result of ours
results csr-real-4a, R engine: 0 unexplained
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results: pass
grid Out14-1-01 against CSR Table 14-1.01: 24 cells, 24 of them printed in the CSR; 24 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-01: 8 texts (titles, column labels, population line, footnotes): 7 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-01: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
grid Out14-1-02 against CSR Table 14-1.02: 70 cells, 59 of them printed in the CSR; 67 equal the CSR, 3 differ, 3 of them with one class and a proof that holds
grid Out14-1-02: 10 texts (titles, column labels, population line, footnotes): 9 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-02: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
grid Out14-1-03 against CSR Table 14-1.03: 228 cells, 220 of them printed in the CSR; 228 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-03: 20 texts (titles, column labels, population line, footnotes): 19 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-03: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
grid Out14-2-01 against CSR Table 14-2.01: 295 cells, 248 of them printed in the CSR; 280 equal the CSR, 15 differ, 15 of them with one class and a proof that holds
grid Out14-2-01: 10 texts (titles, column labels, population line, footnotes): 9 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-2-01: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
grid Out14-4-01 against CSR Table 14-4.01: 78 cells, 78 of them printed in the CSR; 78 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-4-01: 13 texts (titles, column labels, population line, footnotes): 11 identical, 2 accepted (footnote_reworded 2), 0 differ, 0 of them with one class and a proof that holds
grid Out14-4-01: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
grids: 15 outputs, pass
references: 10 records for 10 outputs with a reference; 10 of them signed off at their present grid (grid sign-offs by role: reviewer 10; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-15T11:33:54Z
```

Each of the fifteen lines of the five grids is the line real-4a's report
shows at `4b2fa92`, byte for byte (held by the script that wrote this
section): no cell, text or count changed, and every reference is signed
off at its present grid, so no parsed grid changed and none is signed
again. The gate real-4 runs on a clean clone at integration, after the
last part and the last merge of main.

The full `make test` on this merge is in the section "The merges of main
eb99e42 and 3096574" above. It found that real-4a's entry of kit.yaml
had left the pins of tests/unit/test_kit.py stale (lesson 242); they now
hold the entry, and the file passes.

## Piece 3: S7, a footnote whose flag marks nothing on its page (2026-12-15)

Asked by real-4b for Table 14-5.02, approved by the base session for the
owner on 2026-12-15 with two points of its own (3' and 5); ADR-032, the
amendment of 2026-12-15 (real-4), "a footnote whose flag marks nothing
on its page". Footnote 4 of 14-5.02 is the SAP template's sentence on
the flag of the p-values, and none of the page's eight p-values is below
the flag's number: every p-value cell equals ours, no cell entry of the
output gives the flag, so S6 refuses the footnote, and an entry for a
cell that does not differ is itself a problem. The flag's number is
proved where it marks something, on 14-5.01, by a cell entry of the same
decision.

The proof display_flag now has a second way, taken only when no cell
entry of the output gives a flag (`csr._Unmarked`): (1) the decision
binds the output; (2) a cell entry of another output of the kit, of the
same decision, gives a flag of display.pvalue in an other_build proof;
(3) every p-value of the output that the decision binds, under a part
the flag is given to, is at or above the flag's number, and one at least
has a number; (3') the number compared is the number itself, as
display.pvalue's statement 6 compares it by its statement 4, not the
shown one; (5) every such cell equals ours with no cell entry over it,
and no cell the CSR prints carries the flag's text; (4) the sentence as
S6 reads it, against that other output's flag. `csr.judge_texts` takes
the ARD's raw values and the cell entries of every output (`values`,
`kit_cells`); `build.csr_against` gives both and `build.csr_comparison`
hands the check's cell entries of the kit on. The entry is unchanged and
holds two hashes; the CSR's sentence and cells are read at the check
(rule 4). No SME point: it is proof mechanics.

A part's own test that calls `build.csr_against` for an output held by
this way passes `kit_cells`, as the check does; real-4b's test of
14-5.02 is the part's.

Before the code, the new tests against the modules of HEAD:

```
$ bash landing_s7.sh before
the modules are those the drafts start from (HEAD d94706f)
$ pytest -q tests/unit/test_csr_texts_flag_unmarked.py      (the modules unchanged)
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_footnote_whose_flag_marks_nothing_on_its_page
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_the_way_of_s6_is_unchanged_when_the_output_gives_the_flag
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments0-custom:pvalue-display does not bind the output Out2]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments1-no cell entry of another output of the kit cites custom:pvalue-display with a flag of display.pvalue]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments2-no cell entry of another output of the kit cites]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments3-no cell entry of another output of the kit cites]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments4-no cell entry of another output of the kit cites]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments5-no cell entry of another output of the kit cites]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments6-cell:Out2/r3/c4: its p-value is below the flag's number 0.15, so the flag marks it]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments7-cell:Out2/r3/c4: its p-value is below the flag's number 0.15, so the flag marks it]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments8-message8]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments9-message9]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments10-no p-value of the output that custom:pvalue-display binds has a number]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments11-cell:Out2/r3/c4: a p-value the decision binds differs from the CSR]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments12-cell:Out2/r3/c4: a cell entry stands over a p-value the decision binds]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments13-cell:Out2/r2/c1: the CSR prints the flag's text in a cell]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments14-no flag of a cell entry]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments15-names no flag's text]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments16-the results and the cell entries of the kit, which the check was not given]
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_the_build_gives_the_judge_the_results_and_the_kits_cell_entries
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_the_check_hands_the_kits_cell_entries_on
21 failed in 8.11s
```

After the code: the new tests and S6's, then the wider set of 22 files
of the comparison, the build and the references through the heavy lock,
then lint and the ASCII check:

```
$ bash landing_s7.sh after
start 2026-12-15T15:10:44Z
$ pytest -q tests/unit/test_csr_texts_flag_unmarked.py
21 passed in 6.63s
$ pytest -q tests/unit/test_csr_texts_flag.py
22 passed in 4.83s
$ pytest -q (22 files)
heavy lock /run/lock/specfirst-heavy.lock: held by pid 685: read-mt206 in specfirst-read, since 2026-12-15T14:01:18Z; heavy lock /run/lock/specfirst-heavy.1.lock: held by pid 67185: clean-clone read-2b in specfirst-fix2, since 2026-12-15T15:01:31Z; heavy lock /run/lock/specfirst-heavy.2.lock: held by pid 68019: clean-clone site-2 in specfirst-read, since 2026-12-15T14:35:07Z; heavy lock /run/lock/specfirst-heavy.3.lock: held by pid 615: fix2-maketest in specfirst-fix2, since 2026-12-15T14:19:52Z; waiting up to 360 min
$ make lint
All checks passed!
$ make ascii
ASCII check: 2130 files checked, 0 with non-ASCII bytes
after exit 0 at 2026-12-15T19:09:39Z
```

The wider set never ran. It waited for a slot from 15:11Z while the
gates and make tests of other work packages held all four; no slot is a
queue (lesson 108), and jobs that came later took the slots that were
freed. At 19:09Z it was cancelled, by its name, as one of this
checkout's jobs:

```
$ python -m specfirst.resources cancel real4-s7wider  (2026-12-15T19:09:05Z)
SIGTERM sent to pid 81609: real4-s7wider, waiting for a slot, in specfirst-real4; and to every process under it
cancel exit 0
```

The full `make test` on the commit runs those files and every other; it
is the next heavy job of this work. In its place before the push, the
quick tests of the comparison, its texts, real-4a's tables and the
layout kinds, without the lock (seconds each):

```
start 2026-12-15T19:09:50Z at d94706f with S7's modules and test
$ pytest -q (11 files: tests/unit/test_csr_texts_flag_unmarked.py tests/unit/test_csr_texts_flag.py tests/unit/test_csr_texts.py tests/unit/test_csr_texts_quoted.py tests/unit/test_csr_pvalue_proof.py tests/unit/test_csr_rows_order.py tests/unit/test_csr_as_printed.py tests/unit/test_csr_method.py tests/unit/test_real4_real-4a.py tests/unit/test_layout_lab.py tests/unit/test_layout_kinds.py)
401 passed in 48.03s
light exit 0 at 2026-12-15T19:10:42Z
```

**Planted defects.** Each on a scratch copy of the drafts, the module
the draft again after it, against
tests/unit/test_csr_texts_flag_unmarked.py and
tests/unit/test_csr_texts_flag.py (S6's tests, unchanged):

| Plant | Point | What it breaks | Tests that fail |
| --- | --- | --- | --- |
| binds-unchecked (csr) | 1 | a decision that does not bind the output is taken | 1 |
| same-output-taken (csr) | 2 | an entry of this output counts as another output's | 1 |
| any-decision (csr) | 2 | a flag of another decision's entry is taken | 1 |
| any-proof-kind (csr) | 2 | a flag in a proof of another kind is taken | 1 |
| shown-value-tested (csr) | 3' | the shown (rounded) number is compared, not the number | 1 |
| below-unchecked (csr) | 3 | a p-value below the flag's number is not seen | 2 |
| differing-unchecked (csr) | 5 | a bound p-value that differs is not seen | 1 |
| entry-unchecked (csr) | 5 | a cell entry over a bound p-value is not seen | 1 |
| flag-text-unchecked (csr) | 5 | a cell the CSR prints with the flag's text is not seen | 1 |
| nothing-tested-taken (csr) | 3 | an output with no p-value under the flag's part holds | 2 |
| no-number-taken (csr) | 3 | an output whose p-values are all missing holds | 1 |
| other-parts-tested (csr) | 3 | a part the flag is not given to is tested | 1 |
| marks-skipped (csr) | 3, 5 | points 3 and 5 are not asked | 6 |
| no-values-taken (csr) | - | a judge given no results holds by S7 | 1 |
| values-not-given (build) | - | `csr_against` gives the judge no raw values | 1 |
| kit-not-given (build) | - | `csr_comparison` hands on no cell entries of the kit | 1 |

All 16 fail. Unplanted and restored: 43 passed. The check loop's handing
of the kit's cell entries to `csr_comparison` is held by real-4b's
`specfirst check` of 14-5.02, not by a unit test. The full `make test`
runs on the commit that brings S7, through the heavy lock; its log
follows in a section of its own.

## The merge of main 5c7bef6 (2026-12-15)

Main `5c7bef6` was merged into `track/real4` as `230b15e` (parents
`c8cc58e` and `5c7bef6`). It brings gen-f8b: the limits of the plants
raise `PlantLimit`, a `KitError` (src/specfirst/gen/errors.py, kits.py,
plant_demog.py, plant_socpt.py), and a split arm's demographics column,
with their tests (tests/unit/test_gen_parts.py, test_gen_plant_demog.py,
test_gen_plant_limits.py), its gate logs, report, review and state, and
lesson 234. One file conflicted, docs/lessons.md: both sides had added a
row 234. Main's (gen-f8b) stays, and this work's rows follow it: 234 to
242 are now 235 to 243 (piece 1 is 235, real-4a's seven are 236 to 242,
the pins of test_kit.py are 243). The status lines above, the state file
and the heading of real-4a's lessons in its report give the new numbers;
the dated sections and their logs keep the numbers they printed.

The checks on the merge, after its commit (the light set and lesson
231's check):

```
$ python -m specfirst.lessons --against origin/main
lessons: 243 rows, numbered 1 to 243, and none of the new ones is on origin/main
exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
exit 0
$ specfirst methods
test.fisher.exact                  test         8 statements  python+r operations: p_value; options: alternative=two_sided
test.logrank                       test         5 statements  python+r operations: p_value; options: censor=[], strata=[]
methods: 22 entries
exit 0
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 2137 files checked, 0 with non-ASCII bytes
exit 0
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 391 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 13.01s
exit 0
$ python -m pytest -p no:cacheprovider -q tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py
........................................................................ [ 95%]
.......                                                                  [100%]
151 passed in 323.03s (0:05:23)
exit 0
done 2026-12-15T19:24:10Z
```

The full `make test` on `230b15e` was queued at 2026-12-15T19:17:19Z and
waited for a slot while the gates and make tests of other work packages
held all four (lesson 108: no slot is a queue). No test had run when
real-4b said it was ready; on the base session's go one run was to cover
both merges, so the job was cancelled by its name at
2026-12-15T21:16:25Z, and the checks of its script after the cancel ran
on `230b15e`:

```
$ python -m specfirst.resources hold real4-maketest14 -- make test
heavy lock /run/lock/specfirst-heavy.lock: held by pid 137637: clean-clone exam-1 in specfirst-fix2, since 2026-12-15T18:32:38Z; heavy lock /run/lock/specfirst-heavy.1.lock: held by pid 162653: clean-clone std-2d in specfirst-fix2, since 2026-12-15T19:08:53Z; heavy lock /run/lock/specfirst-heavy.2.lock: held by pid 137240: read-mt210 in specfirst-read, since 2026-12-15T19:06:03Z; heavy lock /run/lock/specfirst-heavy.3.lock: held by pid 40884: clean-clone read-1d in specfirst-fix, since 2026-12-15T17:44:33Z; waiting up to 360 min
make test exit 143 at 2026-12-15T21:16:26Z
$ make lint
All checks passed!
$ make ascii
ASCII check: 2137 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 243 rows, numbered 1 to 243, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout

$ python -m specfirst.resources cancel real4-maketest14  (2026-12-15T21:16:25Z)
SIGTERM sent to pid 166501: real4-maketest14, waiting for a slot, in specfirst-real4; and to every process under it
cancel exit 0
```

The base session's merge queue rule: `make test`, lint and the light set
on the merge, and a gate again on a clean clone only where the merge
conflicts in src/ or tests/ or where main's code touches a file the gate
reads. The merge does not conflict in src/ or tests/; main's code
touches src/specfirst/gen/ and its tests only. The `make test` is the
one on the merge of real-4b (next section), which holds this merge.

- gen-1a, gen-1b, gen-2a, gen-2c, the gates of exam (src/specfirst/exam/
  imports `gen.kits`) and the other gates that read src/specfirst/gen/:
  main's (gen-f8b's gate logs on `7c532b6` hold gen-1b, gen-2a and
  gen-2c); this work changes no file under src/specfirst/gen/ or
  src/specfirst/exam/, so the merge gives them main's files.
- real-4: not run again. Its build and check of the kit
  (src/specfirst/machine/) import nothing of src/specfirst/gen/; its
  check "unit tests" runs main's tests, which the make test of the next
  section runs. It runs on a clean clone at integration, after the last
  part and the last merge of main.
- real-1, real-2, real-3a, real-3, real-5a, real-5b (and gen-2a,
  gen-2b), the gates that run tests/pilot: not run; lesson 231's check
  runs in their place (above: 391 Python files of ours, none that is not
  recorded sharing more than two lines).
- The gates that reach src/specfirst/machine/accepted.py, csr.py and
  build.py, which S5, S6, K2 and S7 changed: named at the end of the
  package, each run or not run with its reason, as the base session
  asks.

No other gate is this work package's to hold.

## The merge of real-4b and the full make test (2026-12-15)

real-4b, the three tables by class and term (14-5.01, 14-5.02, 14-7.04),
said it was ready at `811eb5c`, after its review's third pass signed
without conditions (docs/reports/real-4b.review.md, rule R7, the
per-part review the base session's answer 4 asks for); the reviewer had
signed its three parsed grids against the page images
(gold/signoffs.jsonl). It holds S7 (`c8cc58e` merged). On the base
session's go of 2026-12-15 it was merged into `track/real4` as `6cbb3d9`
(parents `230b15e` and `811eb5c`), without a conflict: it adds its
report and review, ADCM (a dataset of our own, gold/adam/adcm.yaml and
project.yaml), its layouts, reporting event, decisions, the three
reference records (gold/references.log.jsonl, written by `specfirst kit
lock --references`) and their sign-offs, its entry of kit.yaml and
tests/unit/test_real4_real-4b.py; it fills its exceptions file
(gold/exceptions/csr-real-4b.yaml, empty since shared piece 2) and
extends the pins of tests/unit/test_kit.py to its entry (lesson 243); it
changes no other file of this work.

In the merge commit, as the part asked: its four lessons are rows 244 to
247 of docs/lessons.md, after this work's 243, and the heading of its
report's lessons says so. Its three SME candidates, in its report, are
SME-114 (footnote 1 of 14-5.01 and 14-5.02 keeps the SAP's definition of
a treatment-emergent event, while the counts read ADAE.TRTEMFL), SME-115
(14-7.04 counts every CM record of a subject, whatever its dates) and
SME-116 (14-7.04 prints no footnote and the CSR's stub, where SAP
template 24 has a note and another stub). docs/state/sme-review.md is
the base session's list: real-4's points go in at the merge into main,
from the list at the end of this section. SME-116's question, whether
the check needs a way to class a footnote or a stub the CSR lacks, joins
this work's candidates after the parts.

The quick checks on the merge, after its commit, without the lock:

```
$ python -m specfirst.lessons --against origin/main
lessons: 247 rows, numbered 1 to 247, and none of the new ones is on origin/main
exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
exit 0
$ specfirst methods
test.fisher.exact                  test         8 statements  python+r operations: p_value; options: alternative=two_sided
test.logrank                       test         5 statements  python+r operations: p_value; options: censor=[], strata=[]
methods: 22 entries
exit 0
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 2147 files checked, 0 with non-ASCII bytes
exit 0
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 392 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 11.96s
exit 0
$ python -m pytest -p no:cacheprovider -q tests/unit/test_real4_real-4b.py tests/unit/test_kit.py
........................................................................ [ 88%]
.........                                                                [100%]
81 passed in 47.32s
exit 0
done 2026-12-15T21:21:18Z
```

The kit was built and checked again on the merge, and the light set's
tests ran in the same slot. The summary lines, the lines of real-4b's
build and of its three grids:

```
start 2026-12-15T21:21:42Z at 6cbb3d9
$ specfirst build cdiscpilot01
heavy lock /run/lock/specfirst-heavy.lock: held by pid 137415: clean-clone read-1d in specfirst-read, since 2026-12-15T19:48:20Z; heavy lock /run/lock/specfirst-heavy.1.lock: held by pid 162653: clean-clone std-2d in specfirst-fix2, since 2026-12-15T19:08:53Z; heavy lock /run/lock/specfirst-heavy.2.lock: held by pid 137240: read-mt210 in specfirst-read, since 2026-12-15T19:06:03Z; heavy lock /run/lock/specfirst-heavy.3.lock: held by pid 151594: clean-clone catalog-4c in specfirst-catalog4, since 2026-12-15T20:53:15Z; waiting up to 360 min
heavy lock /run/lock/specfirst-heavy.lock: taken after 8 min (slot 0, processors 0-3)
built ADCM        7510 rows x   9 columns from ADSL, CM
results csr-real-4b: Python engine, 22 analyses, 3015 rows in 0.3 s (reading the files: 0.6 s)
results csr-real-4b: R engine 4.6.2, 3015 rows in 2.67 s; it read the same values of 11 columns
display Out14-5-01: 255 rows x 5 columns, 1275 cells; its mock shell; a page for each
display Out14-5-02: 5 rows x 5 columns, 25 cells; its mock shell; a page for each
display Out14-7-04: 46 rows x 3 columns, 138 cells; its mock shell; a page for each
build cdiscpilot01: 11 datasets, 16194 nodes, 25475 edges, 112 files in .../build/kits/cdiscpilot01
build exit 0 at 2026-12-15T21:31:32Z
$ python -m specfirst.resources hold real4-check4b -- bash check4b-inner.sh
heavy lock /run/lock/specfirst-heavy.lock: held by pid 216227: clean-clone exam-1 in specfirst-read, since 2026-12-15T21:31:31Z; heavy lock /run/lock/specfirst-heavy.1.lock: held by pid 162653: clean-clone std-2d in specfirst-fix2, since 2026-12-15T19:08:53Z; heavy lock /run/lock/specfirst-heavy.2.lock: held by pid 137240: read-mt210 in specfirst-read, since 2026-12-15T19:06:03Z; heavy lock /run/lock/specfirst-heavy.3.lock: held by pid 151594: clean-clone catalog-4c in specfirst-catalog4, since 2026-12-15T20:53:15Z; waiting up to 360 min
heavy lock /run/lock/specfirst-heavy.lock: taken after 169 min (slot 0, processors 0-3)
$ specfirst check cdiscpilot01
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
trace: complete
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results: pass
grid Out14-5-01 against CSR Table 14-5.01: 1275 cells, 1178 of them printed in the CSR; 288 equal the CSR, 987 differ, 987 of them with one class and a proof that holds
grid Out14-5-01: 14 texts (titles, column labels, population line, footnotes): 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 3 of them with one class and a proof that holds
  population: accepted, same_analysis_set
  footnote 1: differs (text) (rule_choice)
  footnote 4: differs (number) (rule_choice)
  footnote 5: differs (mark) (rule_choice)
grid Out14-5-01: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
grid Out14-5-02 against CSR Table 14-5.02: 25 cells, 22 of them printed in the CSR; 12 equal the CSR, 13 differ, 13 of them with one class and a proof that holds
grid Out14-5-02: 14 texts (titles, column labels, population line, footnotes): 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 3 of them with one class and a proof that holds
  population: accepted, same_analysis_set
  footnote 1: differs (text) (rule_choice)
  footnote 4: differs (number) (rule_choice)
  footnote 5: differs (mark) (rule_choice)
grid Out14-5-02: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
grid Out14-7-04 against CSR Table 14-7.04: 138 cells, 138 of them printed in the CSR; 93 equal the CSR, 45 differ, 45 of them with one class and a proof that holds
grid Out14-7-04: 6 texts (titles, column labels, population line, footnotes): 5 identical, 1 accepted (same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
  population: accepted, same_analysis_set
grid Out14-7-04: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
grids: 18 outputs, pass
references: 13 records for 13 outputs with a reference; 13 of them signed off at their present grid (grid sign-offs by role: reviewer 13; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-16T00:28:24Z
$ pytest -q tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py
151 passed in 313.24s (0:05:13)
light pytest exit 0 at 2026-12-16T00:33:38Z
held job exit 0 at 2026-12-16T00:33:38Z
```

Every line of the grids and references is held to the line it had before
(the script gridcmp.py, in scratch): the fifteen grids before real-4b to
the check on the merge of real-4a (`92682e7`), real-4b's three to the
lines of its own check with S7 (`ba1c41e`, its report, "The check with
S7"):

```
new check: 72 lines of grids and references; 58 of the 15 grids before real-4b, 12 of real-4b's 3
the 15 grids: 58 lines on 92682e7 (check4a); 58 equal in the new check, 0 missing, 0 new
real-4b's 3 grids: 9 lines in real-4b's report (ba1c41e); 9 equal in the new check, 0 missing
real-4b's 3 grids: 3 other lines in the new check (the trace lines, which its report does not print)
new: grids: 18 outputs, pass
new: references: 13 records for 13 outputs with a reference; 13 of them signed off at their present grid (grid sign-offs by role: reviewer 13; by a person's role: 0); 0 cells signed off by a person's role; pass
grid lines: all equal
```

No cell, text or count of a grid changed, and every reference is signed
off at its present grid (13 of 13), so no parsed grid changed and none
is signed again.

One full `make test` on `6cbb3d9`, which holds S7, the merge of main
`5c7bef6` and real-4b, through the heavy lock, and the docs checks after
it. It runs S7's wider set, real-4b's file and every other file of
tests/ outside the evidence marker:

```
$ python -m specfirst.resources hold real4-maketest15 -- make test
heavy lock /run/lock/specfirst-heavy.lock: held by pid 137415: clean-clone read-1d in specfirst-read, since 2026-12-15T19:48:20Z; heavy lock /run/lock/specfirst-heavy.1.lock: held by pid 162653: clean-clone std-2d in specfirst-fix2, since 2026-12-15T19:08:53Z; heavy lock /run/lock/specfirst-heavy.2.lock: held by pid 137240: read-mt210 in specfirst-read, since 2026-12-15T19:06:03Z; heavy lock /run/lock/specfirst-heavy.3.lock: held by pid 151594: clean-clone catalog-4c in specfirst-catalog4, since 2026-12-15T20:53:15Z; waiting up to 360 min
heavy lock /run/lock/specfirst-heavy.2.lock: taken after 150 min (slot 2, processors 8-11)
. scripts/env.sh && python -m pytest -m "not evidence" -q
4825 passed, 109 deselected in 11723.92s (3:15:23)
make test exit 0 at 2026-12-16T03:13:58Z
$ make lint
All checks passed!
$ make ascii
ASCII check: 2147 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: lesson 246 then follows as 251
lessons: lesson 247 then follows as 252
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
```

The make test passes in full: 4825 passed. The lessons line of the
checks after it compares with origin/main as it stood when the run
ended: main had moved during the run to `5da260d` (fix-2 and read-3b),
which has lessons 235 to 239 of its own. So that check fails and names
the renumbering: this work's rows 235 to 247 follow main's as 240 to
252. The file itself is in order. Main is not merged here; merging it is
the base session's call, and at that merge the tool renumbers the rows
and the pointers above follow:

```
$ python -m specfirst.lessons
lessons: 247 rows, numbered 1 to 247
exit 0
$ python -m specfirst.lessons --against origin/main
lessons: lesson 235 is on origin/main already (found in fix-2); renumber to 240
lessons: lesson 236 is on origin/main already (found in fix-2); renumber to 241
lessons: lesson 237 is on origin/main already (found in read-3a, merge into main `27580f6`); renumber to 242
lessons: lesson 238 is on origin/main already (found in read-3b, the first live round); renumber to 243
lessons: lesson 239 is on origin/main already (found in read-3b, the first committed round records); renumber to 244
lessons: lesson 240 then follows as 245
lessons: lesson 241 then follows as 246
lessons: lesson 242 then follows as 247
lessons: lesson 243 then follows as 248
lessons: lesson 244 then follows as 249
lessons: lesson 245 then follows as 250
lessons: lesson 246 then follows as 251
lessons: lesson 247 then follows as 252
exit 1
```

The merge of a part brings no code of src/: kits/cdiscpilot01/ (kit.yaml
and gold/), docs/ and two test files. The gates:

- real-4: at the end of the package, on a clean clone, after the last
  part and the last merge of main.
- real-1, real-2, real-3a, real-3, real-5a, real-5b, the gates that run
  tests/pilot: not run; lesson 231's check runs in their place (above:
  392 Python files of ours).
- The gates that build or check kits/cdiscpilot01, which now holds
  real-4b's entry, and those that reach
  src/specfirst/machine/accepted.py, csr.py and build.py: named at the
  end of the package, each run or not run with its reason.

### The SME points of real-4 (SME-100 to SME-119, SME-121 to SME-129, SME-145)

The base session adds these to docs/state/sme-review.md at the merge of
real-4 into main (its answer of 2026-12-15), from this list. Each text
is final as numbered here: it is the part's report's, as its review
signed it (docs/reports/real-4a.md and real-4b.md, "SME points"). Each
choice was taken by recommendation, pending SME review. Most texts name
the record that holds the choice; SME-106 to SME-109 are real-4b's
domain points (b) to (e), whose records its section "The decisions"
names (custom:r4b-ae-percent and custom:r4b-cm-percent;
custom:r4b-pvalue-display; custom:r4b-label-truncation;
custom:r4b-cm-population). SME-104 is shared by both parts; real-4b's
report words it as the output identity of a CSR print whose variant ID
equals an output of the ARS example (custom:csr-<family>). SME-110 is
this work's (section "Piece 3: S3, display.pvalue in an other_build
proof, and statement 7"), and the base session writes its entry itself.

- SME-100, the MMSE test: SAP section 9.2 names a model with treatment
  and site; the analysis results metadata and the page take the one-way
  ANOVA. The registry has no ANOVA with a site term.
  `custom:real4a-mmse-test`. (real-4a.)
- SME-101, the Fisher tests of 14-1.02: each reason against all other
  ITT subjects (what reproduces the page: lack of efficacy 0.3281), or
  the reasons in one table among those who terminated early (the
  analysis results metadata's code; lack of efficacy then 0.0114),
  against SAP section 9.1. `custom:real4a-eos-tests`. (real-4a.)
- SME-102, the BMI group of a subject without a baseline BMI: ADSL's
  BMIBLGR1 puts the one such subject in <25, as the page prints it.
  `custom:real4a-bmi-group`. (real-4a.)
- SME-103, race as origin: the categories and the rule (Hispanic first,
  then RACE), from RACE and ETHNIC (E15). `custom:real4a-origin`.
  (real-4a.)
- SME-104, the output identity: the CSR's demographics take the family
  `custom:csr-demographics` with the axes of CDISC's example (here the
  intent-to-treat population); shared with real-4b. (real-4a.)
- SME-105: the order of the AE terms (A to Z, the house default) against
  the CSR's order by the high dose's count; the order of the concomitant
  medications by total incidence (SAP 11.6) against the CSR's; classes
  of the same total A to Z, where SAP 11.6 gives the tie rule for
  ingredients only (two classes of the pilot tie; custom:r4b-cm-sort).
  (real-4b.)
- SME-106: the percents without decimals and a zero with its percent
  (SAP templates 13 and 24) against the CSR's one decimal and zero
  alone. (real-4b.)
- SME-107: the p-values with 3 decimals, rounded once, against E25's
  display. (real-4b.)
- SME-108: the truncation of the labels at 40 and 38 characters, copied
  from the CSR with no source and no house default. (real-4b.)
- SME-109: the population of 14-7.04: the safety set, where template 24
  names all subjects (the same 254 subjects in the pilot). (real-4b.)
- SME-111, the reasons for early termination: which value of DCREASCD is
  which row of SAP template 2 (Withdrew Consent as "subject decided to
  withdraw", Physician Decision as "physician decided to withdraw
  subject", I/E Not Met as "protocol criteria not met").
  `custom:real4a-reason-terms`. (real-4a.)
- SME-112, where the p-value of a continuous characteristic stands: its
  n row (the page) or its Mean row (template 3, for age).
  `custom:real4a-pvalue-row`. (real-4a.)
- SME-113, the display of counts and p-values: the templates' whole
  percents with a 0 shown with its percent and 3-decimal p-values,
  against the page's 4 decimals, a 0 alone and a bound below 1 percent.
  `custom:real4a-display`, `custom:real4a-eos-display`. (real-4a.)
- SME-114 (C1, F1): footnote 1 of 14-5.01 and 14-5.02 keeps the SAP's
  definition of a treatment-emergent event (starts, worsens or recurs on
  or after the start of treatment), while the counts read ADAE.TRTEMFL,
  derived from the start date alone (define-adam.xml), which is what the
  CSR's footnote 1 says (custom:r4b-footnotes). (real-4b.)
- SME-115 (C2, F4): 14-7.04 counts every CM record of a subject,
  whatever its dates: 784 records start before the first dose and 5475
  have no full start date; SAP 11.6 says nothing of dates; the CSR's
  counts are the same (custom:cm-concomitant-records). (real-4b.)
- SME-116 (C3, F2, F10): 14-7.04 prints no footnote and the CSR's stub,
  where SAP template 24 has one note and the stub "ATC Level 1" over
  "Ingredient" (custom:r4b-cm-texts, a gold quirk). What forces it is
  the check: it holds a grid's footnotes to the CSR's number and its row
  label header to the CSR's stub, and no entry classes either. Whether
  the check needs a way to class a note or stub the CSR lacks is on
  real-4's list of candidates after the parts. (real-4b.)

SME-117 to SME-119 and SME-145 are real-4c's, numbered at its merge
(section "The merge of real-4c"), and SME-121 to SME-129 real-4d's,
numbered at its merge (section "The merge of real-4d"), each as its
report words it and its review signed it. SME-145 was SME-120 in
real-4c's report and is renumbered because gen-2c holds SME-120 on main
(the base session, 2026-12-21). SME-117 is one point for both parts: the
end of treatment, read two ways, the two readings side by side, each
"(Recommended, pending SME review)" (the review of real-4d, F2; the base
session for the owner).

- SME-117, the end of treatment, read two ways (SAP 11.6 for the vital
  signs, 8.3 and template 15's footnote for the laboratory tables); the
  parts read it each by the CSR's rows, and the two readings stand side by
  side:
  - The vital signs and the weight, 14-7.01 to 14-7.03 (Recommended, pending
    SME review): the end of treatment of the vital signs and the weight
    (custom:r4c-vs-eot, asked; ADVSEOT). Two questions. First, SME-37's
    (custom:advs-eot-last-visit): the reference ADVS's End of Treatment
    records repeat the latest visit, Week 26 included: 1,220 of its 2,496
    such records repeat Week 26 (111 subjects; 999 of the three vital signs,
    333 per parameter; 111 of weight). With them 54 of 81, 27 of 54 and 9 of
    15 rows of 14-7.01 to 14-7.03 equal the CSR's (every end-of-treatment
    row differs); with the last visit on or before Week 24, as ADVSEOT flags
    it, all 81, 54 and 15 do: the CSR follows SME-37's option B. Second,
    which reading of SAP 11.6's "last visit": the latest visit with a value
    for each subject, parameter and time point (the build's; the reading of
    the description that opens the Define-XML's comment on AENTMTFL of
    ADLBC and ADLBH, and of the CSR's footnote; the rule that follows in the
    same comment, which the pilot's own laboratory records follow, flags the
    record of Week 24 even without a value, 3 pairs of bilirubin, real-4d),
    the latest visit with or without a value (5 of 2,496 keys of
    the safety set and the four parameters change; 79, 52 and 15 rows), or
    the subject's latest visit (13 keys of 3 subjects; 69, 42 and 13 rows).
    With it goes which footnote: gold prints the templates' note (the last
    on-treatment visit), the CSR words its own per parameter. Recommended:
    the build's reading, and ADVSEOT for the tables, ADVS left as it is;
    pending SME review. The treatment end date is not read (three date-based
    variants give 54, 27 and 9 rows). (real-4c.)
  - The laboratory tables, 14-6.01 (Recommended, pending SME review):
    14-6.01's end of treatment has no value where the flagged record of Week
    24 has none (3 pairs, bilirubin), as the rule in the Define-XML's comment
    on AENTMTFL, the pilot's own records and the CSR have it; the SAP's "last
    observed value", and the description that opens the same comment, read
    as the value of Week 20 (custom:r4d-lab-end, a conflict). The vital
    signs (real-4c) follow the description; the two readings part where the
    record of Week 24 has no value. Recommended: the build's reading, the
    rule of that comment, which the pilot's own laboratory records follow;
    pending SME review. (real-4d.)
- SME-118: the decimals of 14-3.10 (custom:r4c-adas-display): SAP template 9
  shows the mean and median with 2 decimals, the SD with 3, the minimum and
  maximum with 1; the CSR prints one fewer each (231 cells, other_pattern).
  The columns follow the CSR's form, not the template's: the template prints
  the baseline mean (SD) in one column and an n of the change, the CSR and
  gold the baseline mean and SD in two columns and no n of the change.
  Recommended: the template's decimals, as earlier parts read the templates
  literally, and the CSR's columns, so that every cell has one to compare
  with; pending SME review. (real-4c.)
- SME-119: the minimum and maximum of 14-7.01 to 14-7.03
  (custom:r4c-vs-display): templates 21 to 23 show none, the CSR one decimal
  (300 cells, other_pattern). Recommended: the templates; pending SME
  review. (real-4c.)
- SME-145: the rows of 14-3.10 (custom:r4c-adas-visits, stated;
  custom:r4c-adas-baseline, asked): a windowed row reads the records of the
  week that are not carried forward (DTYPE not LOCF), a LOCF row all of
  them; the baseline columns of a row describe the subjects of that row, the
  question SME-20 (custom:eff-baseline-rows) asks of the tables at Weeks 8,
  16 and 24; template 9's layout points to it but does not say it. Every
  cell of these rows agrees with the CSR but for its decimals. Recommended
  as built; pending SME review. (real-4c.)
- SME-121: 14-6.02 counts the category of the record flagged ANL01FL (the
  Define-XML's analysis results metadata and derivation, and the CSR), where
  the SAP counts a subject low or high if any scheduled value during
  treatment is. The flag takes the record furthest beyond the threshold
  range (ALBTRVAL), the table counts the normal range, so 48 pairs of a
  subject and a parameter differ: each flagged record is normal, with a high
  value (47) or a low value (1) at another week (custom:r4d-freq-normal).
  (real-4d.)
- SME-122: the one cell of 14-6.01 at a half in floating error, which the
  CSR rounds up: a rule_choice under SME-26 (custom:r4d-lab-display).
  (real-4d.)
- SME-123: 14-6.03: for 126 pairs of a subject and a parameter with both a
  low and a high change, the SAP is silent on the category; the Define-XML's
  flag takes the largest absolute change, the first on a tie
  (custom:r4d-freq-previous). (real-4d.)
- SME-124: 14-6.04 shows a count of 0 alone, as the CSR, where template 18
  shows a count and percent; 14-6.02 and 14-6.03 show a count of 0 with its
  percent (SME-106) (custom:r4d-shift-display, custom:r4d-freq-display).
  (real-4d.)
- SME-125: 14-6.01 drops the sign of a mean change that rounds to zero; the
  CSR keeps it (custom:r4d-lab-display). (real-4d.)
- SME-126: the percents of 14-6.02 and 14-6.03 are of the subjects with a
  category, as the CSR's footnote says; the templates do not say. (real-4d.)
- SME-127: the order of the parameters: A to Z by label in 14-6.01 and
  14-6.04, by test code in 14-6.02 and 14-6.03, copied from the CSR
  (custom:r4d-lab-order). (real-4d.)
- SME-128: the footnotes of 14-6.02 and 14-6.03 are the CSR's note on the
  percents, not the templates' notes; the label of the p-values names a
  footnote the CSR does not print (custom:r4d-lab-texts). (real-4d.)
- SME-129: 14-6.04 has no column of the subjects low at baseline, which
  template 18 has; no subject of the pilot is (custom:r4d-lab-texts).
  (real-4d.)

SME-116, SME-128 and SME-129 ask one question of three tables: whether
gold prints a SAP template's text that the CSR does not print. The check
cannot class such a text, so gold follows the CSR's printed texts and
each place stays a recorded quirk; what the check accepts does not change
(the base session for the owner, 2026-12-20; recommended, pending SME
review). An answer of "the template's" to any of the three leads to the
BACKLOG record i43.text-the-csr-lacks, which names what the check would
then need.

## The merge of main 5da260d (2026-12-16)

Main moved to `5da260d` while the make test of the last section ran. On
the base session's go it was merged into `track/real4` as `1898ed3`
(parents `ec2b8e1` and `5da260d`). It brings fix-2 (a missing AE column
takes out its rows, not the table, #64; the reading notes of the nine M1
units, #68; exam-1's seen-list plant) and read-3b (the first live round,
the real SAP report and the ask demo, #40):
src/specfirst/compile/compiler.py, cli.py, gates.py (the description of
read-2a's check "skills"), exam/gate1.py, harness/knowledge.py,
progressgate.py and score/candidate.py, kits/seen.yaml,
standard/BACKLOG.yaml, their tests, CLAUDE.md's words on `compile
--sdtm-columns`, lessons 235 to 239, and their reports and state. One
file conflicted, docs/lessons.md: both sides had added rows from 235.
Main's stay, and this work's rows follow them: 235 to 247 are now 240 to
252 (piece 1 is 240, real-4a's seven are 241 to 247, the pins of
test_kit.py are 248, real-4b's four are 249 to 252). The status lines
above, the state file and the headings of the lessons in real-4a's and
real-4b's reports give the new numbers; the dated sections and their
logs keep the numbers they printed.

The merge queue rule: a gate runs again on a clean clone only where the
merge conflicts in src/ or tests/, or where main's code touches a file
the gate reads. The merge does not conflict there (gates.py merged by
itself), and main's code touches no file the build or the check of the
kit imports: compiler.py is reached only through machine/byresult.py
(`specfirst check --by-result`). So, as the base session ruled, no gate
runs again; the kit check runs once on the tip anyway, since it reads
standard/ and the catalog files, and every signed grid is held to its
lines before.

On the same tip, `eb511a5`, the counts of the eight tables built so far
are pinned in the gate, with the base session's approval:
`gates.REAL4_COUNTS` holds each table's cells and those the CSR prints,
as the check gives them, for real-4a's five and real-4b's three. The
gate's check "descriptive" was proved on planted defects when shared
piece 2 built it (a table without an output, two outputs of a table,
counts not pinned, other counts, a problem, a difference without a
class, a table not built); the new test holds the pins themselves, and
it came first. It failed on the empty pins, then passed with them:

```
$ python -m pytest -q tests/unit/test_gates_real4.py
FAILED tests/unit/test_gates_real4.py::test_the_counts_of_the_built_tables_are_pinned_and_no_other
1 failed, 8 passed in 5.63s
pytest exit 1

$ python -m pytest -q tests/unit/test_gates_real4.py
9 passed in 5.97s
pytest exit 0
```

real-4c's and real-4d's tables are pinned when they are built; until
then the gate fails on them, as ADR-044's 16 tables ask. The quick
checks on the tip, without the lock:

```
at eb511a5
$ python -m specfirst.lessons
lessons: 252 rows, numbered 1 to 252
exit 0
$ python -m specfirst.lessons --against origin/main
lessons: 252 rows, numbered 1 to 252, and none of the new ones is on origin/main
exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
exit 0
$ specfirst methods
test.fisher.exact                  test         8 statements  python+r operations: p_value; options: alternative=two_sided
test.logrank                       test         5 statements  python+r operations: p_value; options: censor=[], strata=[]
methods: 22 entries
exit 0
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 2177 files checked, 0 with non-ASCII bytes
exit 0
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q

--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 395 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 11.97s
exit 0
$ python -m pytest -p no:cacheprovider -q tests/unit/test_gates_real4.py tests/unit/test_kit.py
....................................................                     [100%]
52 passed in 40.69s
exit 0
done 2026-12-16T03:26:23Z
```

The kit was built and checked again on the tip, and the light set's
tests and main's four new test files ran in the same slot. The summary
lines, and the line of each of the eight tables whose counts the gate
pins:

```
start 2026-12-16T03:24:41Z at eb511a5
$ specfirst build cdiscpilot01
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
build exit 0 at 2026-12-16T03:26:24Z
$ python -m specfirst.resources hold real4-check5da -- bash check5da-inner.sh
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
$ specfirst check cdiscpilot01
TOTAL cells=9119605 mismatched=0
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
TOTAL         424     422      14       2     0
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results: pass
grid Out14-1-01 against CSR Table 14-1.01: 24 cells, 24 of them printed in the CSR; 24 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-02 against CSR Table 14-1.02: 70 cells, 59 of them printed in the CSR; 67 equal the CSR, 3 differ, 3 of them with one class and a proof that holds
grid Out14-1-03 against CSR Table 14-1.03: 228 cells, 220 of them printed in the CSR; 228 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-2-01 against CSR Table 14-2.01: 295 cells, 248 of them printed in the CSR; 280 equal the CSR, 15 differ, 15 of them with one class and a proof that holds
grid Out14-4-01 against CSR Table 14-4.01: 78 cells, 78 of them printed in the CSR; 78 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-5-01 against CSR Table 14-5.01: 1275 cells, 1178 of them printed in the CSR; 288 equal the CSR, 987 differ, 987 of them with one class and a proof that holds
grid Out14-5-02 against CSR Table 14-5.02: 25 cells, 22 of them printed in the CSR; 12 equal the CSR, 13 differ, 13 of them with one class and a proof that holds
grid Out14-7-04 against CSR Table 14-7.04: 138 cells, 138 of them printed in the CSR; 93 equal the CSR, 45 differ, 45 of them with one class and a proof that holds
grids: 18 outputs, pass
references: 13 records for 13 outputs with a reference; 13 of them signed off at their present grid (grid sign-offs by role: reviewer 13; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-16T03:29:30Z
$ pytest -q tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py
152 passed in 361.18s (0:06:01)
light pytest exit 0 at 2026-12-16T03:35:41Z
$ pytest -q tests/unit/test_ae_column_gaps.py tests/unit/test_exam1_seen_plant.py tests/unit/test_m1_notes.py tests/unit/test_sdtm_gaps.py
40 passed in 589.87s (0:09:49)
main's new tests exit 0 at 2026-12-16T03:45:48Z
held job exit 0 at 2026-12-16T03:45:48Z
```

The lines of P2, the trace, the results and the grids are those of the
check on `6cbb3d9`, and each table's line gives the counts the gate
pins. Every grid line and every line of a differing cell is held to the
check on `6cbb3d9` (the script gridcmp2.py, in scratch; it prints the
cell lines as counts only, since they hold the CSR's values):

```
new check: 72 lines of grids and references over 18 outputs; 1108 lines of differing cells
grid lines: 72 in check4b; 72 equal in the new check, 0 missing, 0 new; the same order
cell lines: 1108 in check4b, 1108 in the new check; the same lines
new: grids: 18 outputs, pass
new: references: 13 records for 13 outputs with a reference; 13 of them signed off at their present grid (grid sign-offs by role: reviewer 13; by a person's role: 0); 0 cells signed off by a person's role; pass
grids and cells: all equal
```

No cell, text or count of a grid changed, and every reference is signed
off at its present grid (13 of 13), so no parsed grid changed and none
is signed again.

Then, at `5400e6e`, empty markers for real-4c and real-4d in kit.yaml,
before their branches are cut: a results entry each ("# real-4c begin"
and "# real-4c end", the same for real-4d) and a line each in
`build.decisions`, so that the two parts, if they run at the same time,
edit kit.yaml between their own markers and their edits merge without a
conflict. Comments only, and a trial three-way merge of two copies that
each fill their own markers shows it (`git merge-file`, in scratch); the
tests of the kit, of the gate and of the two merged parts after them:

```
at 5400e6e
$ git merge-file -p c.yaml base.yaml d.yaml  (real-4c's copy, the base, real-4d's)
merge-file exit 0 (the number of conflicts)
the merged file holds both entries and both decision lines: yes
$ git merge-file -p old-c.yaml old.yaml old-d.yaml  (the plant: the same edits without the markers)
merge-file exit 2 (the number of conflicts)
trial exit 0
$ python -m pytest -q tests/unit/test_kit.py tests/unit/test_gates_real4.py tests/unit/test_real4_real-4a.py tests/unit/test_real4_real-4b.py
....................................                                     [100%]
108 passed in 60.72s (0:01:00)
pytest exit 0
$ make ascii
ASCII check: 2177 files checked, 0 with non-ASCII bytes
exit 0
```

The gates:

- real-4: not run. Its check "descriptive" asks for all 16 tables, and
  eight are built. Its run on a clean clone, the final fresh-context
  review and the merge into main wait until real-4c and real-4d are
  merged here (the base session, 2026-12-16); landing eight tables would
  change the gate's scope, which is the owner's call.
- real-1, real-2, real-3a, real-3, real-5a, real-5b, the gates that run
  tests/pilot: not run; lesson 231's check runs in their place (above:
  395 Python files of ours).
- The gates that read the files main changed (src/specfirst/compile/,
  exam/, harness/, score/, progressgate.py, cli.py): main's, which fix-2
  and read-3b ran; this work changes none of those files, and gates.py
  merged by itself, so no gate runs again (the base session's ruling
  above).
- The gates that build or check kits/cdiscpilot01 and those that reach
  src/specfirst/machine/accepted.py, csr.py and build.py: named at the
  end of the package, each run or not run with its reason.

## Piece 3: K10, extra columns beside columns.within (2026-12-16)

real-4d found, reading 14-6.02 and 14-6.03 for their shape, that each
prints per arm a column per category (low, normal, high) and, after the
columns of all the arms, one more: the p-value of the exact test of the
3 x 3 table of arm and category of the row's parameter (E27, 59 p-values
over the two tables). Layout spec v0 refused an extra column beside
columns.within. S-lab1 was approved by the base session for the owner on
2026-12-16, on these terms: tests first, with three plants that fail on
the layout of before (an extra column beside within refused; an extra
whose analysis does not compare the column grouping refused; an extra
column placed before the columns of the groups refused); only the three
readers change (grid; shell and page; csr.compare), no other layout; one
kit check on the tip, whose references line keeps every record signed off
at its present grid with 0 problems, and whose grids line keeps the
number of outputs; the line of the ADR-003 amendment sent first. ADR-003,
the amendment of real-4, point 14 (approved as written by the base
session on 2026-12-16).

- **The form.** `columns.extra` may stand beside `columns.within`. The
  extra columns stand after the columns of every group, the total
  column's too.
- **The fill.** A groups block (K6) or a group_rows block (K2) under
  columns.within fills them in each row with `extra`, whose analysis
  compares the column grouping, is split by the row groupings of the
  block and by nothing else, and compares at most one grouping more (the
  category of the table). A heading row, a lead row, a total row and the
  header leave them empty; a mock shell masks them; a missing result
  shows the layout's text of a missing value and names its ARD row.
- **What stays refused.** Under columns.within a groups block has no lead
  row and no `extra_rows`; a group_rows block has `extra` under
  columns.within only.
- **The readers.** layout.py (the form, the fit, the text of the spec)
  and grid.py change. shells.py, render.py and csr.py read the grid's
  columns as they are and do not change: a test compares such a grid with
  a reference of its own build (0 problems), a p-value that differs is a
  difference of its cell, and a spanner over the extra column that the
  grid lacks is seen. The grid schema does not change.
- **The third plant.** A layout cannot say "before": the spec has no key
  for the place of a column. So the test holds the grid's order (the
  extra columns after those of every group, the total's included), and
  the plant puts them first (the base session accepted this reading).

Tests first: tests/unit/test_layout_within_extra.py (a toy event of
tests/toy_displays.py with age groups, a subset per age group and exact
Fisher tests of arm by age group per sex; the expected values by hand in
the file) and the planted form under within of
tests/unit/test_layout_kinds.py, which planted `extra` and now plants
`lead` and `extra_rows`. The commit of the tests, `88faed2`, on a scratch
copy of its own tree, before the code:

```
$ pytest -q tests/unit/test_layout_within_extra.py tests/unit/test_layout_kinds.py -k 'within_extra or planted_form_under_within'
27 failed, 11 passed, 132 deselected, 3 errors in 8.21s
```

(The first run before the code counted 28 failed: one test's expected
message was a regular expression with brackets, fixed with re.escape
before the commit; that test passes on the code of before, as a guard.)
After the code, `0ee6007`:

```
$ pytest -q tests/unit/test_layout_within_extra.py tests/unit/test_layout_kinds.py -k 'within_extra or planted_form_under_within'
41 passed in 3.52s
```

The planted defects, each on a scratch copy of the code, which is K10's
again after each (the three of the terms first):

```
$ bash k10plants.sh
== unplanted: 41 passed in 4.15s
== layout within-refuses-extra: 22 failed, 16 passed, 3 errors in 6.88s
== layout column-grouping-unchecked: 2 failed, 39 passed in 3.81s
== grid extra-first: 9 failed, 32 passed in 3.77s
== layout split-unchecked: 5 failed, 36 passed in 3.30s
== layout more-unchecked: 2 failed, 39 passed in 3.26s
== layout column-unchecked: 1 failed, 40 passed in 3.41s
== layout groups-unchecked: 6 failed, 35 passed in 3.51s
== layout rows-unchecked: 7 failed, 34 passed in 3.87s
== layout statistics-extra-taken: 1 failed, 40 passed in 3.91s
== layout lead-taken: 2 failed, 39 passed in 4.52s
== grid groups-first-row-only: 5 failed, 36 passed in 4.50s
== grid groups-unsplit: 4 failed, 34 passed, 3 errors in 5.15s
== grid rows-unfilled: 3 failed, 38 passed in 4.78s
== grid heading-filled: 1 failed, 40 passed in 4.83s
== grid total-unguarded: 1 failed, 40 passed in 4.44s
== restored: 41 passed in 3.96s
== the copy's layout.py and grid.py are K10's
```

The neighbours: the tests of the layouts, the grids, the shells, the
graph, the comparison and the two merged parts, then lint and the ASCII
check:

```
$ bash k10wider.sh
start 2026-12-17T02:50:00Z
$ pytest -q (22 files)
841 passed in 84.58s (0:01:24)
exit 0
$ make lint
All checks passed!
$ make ascii
ASCII check: 2178 files checked, 0 with non-ASCII bytes
end 2026-12-17T02:51:47Z
```

The kit was built and checked on the tip, and the kit's and the parts'
tests ran in the same slot. The summary lines and the line of each of the
eight tables whose counts the gate pins:

```
start 2026-12-17T03:28:05Z at 0ee6007
$ specfirst build cdiscpilot01
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
build exit 0 at 2026-12-17T03:29:24Z
$ python -m specfirst.resources hold real4-checkk10 -- bash checkk10-inner.sh
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
$ specfirst check cdiscpilot01
TOTAL cells=9119605 mismatched=0
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
TOTAL         424     422      14       2     0
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results: pass
grid Out14-1-01 against CSR Table 14-1.01: 24 cells, 24 of them printed in the CSR; 24 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-02 against CSR Table 14-1.02: 70 cells, 59 of them printed in the CSR; 67 equal the CSR, 3 differ, 3 of them with one class and a proof that holds
grid Out14-1-03 against CSR Table 14-1.03: 228 cells, 220 of them printed in the CSR; 228 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-2-01 against CSR Table 14-2.01: 295 cells, 248 of them printed in the CSR; 280 equal the CSR, 15 differ, 15 of them with one class and a proof that holds
grid Out14-4-01 against CSR Table 14-4.01: 78 cells, 78 of them printed in the CSR; 78 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-5-01 against CSR Table 14-5.01: 1275 cells, 1178 of them printed in the CSR; 288 equal the CSR, 987 differ, 987 of them with one class and a proof that holds
grid Out14-5-02 against CSR Table 14-5.02: 25 cells, 22 of them printed in the CSR; 12 equal the CSR, 13 differ, 13 of them with one class and a proof that holds
grid Out14-7-04 against CSR Table 14-7.04: 138 cells, 138 of them printed in the CSR; 93 equal the CSR, 45 differ, 45 of them with one class and a proof that holds
grids: 18 outputs, pass
references: 13 records for 13 outputs with a reference; 13 of them signed off at their present grid (grid sign-offs by role: reviewer 13; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-17T03:32:03Z
$ pytest -q tests/unit/test_kit.py tests/unit/test_gates_real4.py tests/unit/test_real4_real-4a.py tests/unit/test_real4_real-4b.py
108 passed in 48.22s
kit pytest exit 0 at 2026-12-17T03:32:55Z
held job exit 0 at 2026-12-17T03:32:55Z
```

Every grid line and every line of a differing cell is held to the check
on `eb511a5` (gridcmp2.py, in scratch; the cell lines as counts only):

```
new check: 72 lines of grids and references over 18 outputs; 1108 lines of differing cells
grid lines: 72 in eb511a5; 72 equal in the new check, 0 missing, 0 new; the same order
cell lines: 1108 in eb511a5, 1108 in the new check; the same lines
new: grids: 18 outputs, pass
new: references: 13 records for 13 outputs with a reference; 13 of them signed off at their present grid (grid sign-offs by role: reviewer 13; by a person's role: 0); 0 cells signed off by a person's role; pass
grids and cells: all equal
```

The gates:

- real-4: not run; it waits for real-4c and real-4d (the base session,
  2026-12-16).
- The gates that build or check kits/cdiscpilot01 and those that reach
  src/specfirst/machine/accepted.py, csr.py and build.py: named at the end
  of the package; this piece changes layout.py and grid.py, and the kit
  check above holds the kit on it.

## Piece 3: S-lab2, a cell proof half_in_floating_error (2026-12-16)

real-4d found one cell of 14-6.01, a mean of the hematology data, that
differs from the CSR in its last digit: the mean is a half at its
pattern's decimals only up to floating error, held a hair nearer zero,
so display.pattern rounds it the other way from the CSR. It is SME-26's
question, which real-3 answered for the results section with the proof
half_in_floating_error (grid.half_problem). real-4d asked for a display
rule; the base session approved, for the owner on 2026-12-16, a cell
proof instead, on these terms: reuse real-3's grid.half_problem; tests
first, with the plant "equal texts refused"; the ADR-032 amendment sent
first (approved as written); one entry uses it, real-4d's cell, which
real-4d's kit check holds. ADR-032, the amendment of 2026-12-16 (real-4,
S-lab2).

- **The proof.** `{kind: half_in_floating_error}`, class rule_choice, no
  other key. It holds when every part of the cell is shown by
  display.pattern, the cell built again with each value rounded first to
  12 significant digits gives the CSR's text and differs from ours, and
  every part so changed passes real-3's check with the value so written
  standing for the reference's raw value. load_exceptions refuses it
  with another class or another key.
- **Reuse.** real-3's other rule is taken out of grid.half_problem
  unchanged as grid.other_rule_text; half_problem calls it, and the proof
  calls both. A test gives the same verdict from both checks on real-3's
  four medians, which hold, and on two values off the half, which both
  refuse. real-3's tests of grid.half_problem pass unchanged
  (test_grid.py, in the runs below).
- **A gap closed on the way.** Found while writing S-lab2: csr.judge,
  called directly, classified a differing cell whose proof names no kind
  of csr.PROOFS. It is an existing gap, and no kit was affected, because
  real runs go through load_exceptions, which refuses such an entry. The
  judge now refuses it too ("no proof of a cell is called <kind>"). Its
  test came first, in its own commit, so S-lab2's tests fail before the
  code but for two guards.
- **Counted apart.** The check's line of an output counts the cells of
  this proof apart, as it counts those of as_printed: "counted apart: N
  cells at a half in floating error (half_in_floating_error): ...". A
  cell explained by floating error is seen as such, not folded into
  rule_choice (the base session for the owner, 2026-12-16). With no such
  cell the lines are byte for byte those of before; no output of
  track/real4 has one.
- **real-4d's cell.** Both checks hold on it, run in scratch only: the
  CSR's text and the value stay out of git (rule 4). real-4d's entry is
  `{cell, csr, class: rule_choice, decision: custom:r4d-lab-display,
  proof: {kind: half_in_floating_error}}`, held by real-4d's kit check.

The six commits, each run on its own tree. `32c747b`, the gap's test
(tests/unit/test_csr_proof_kinds.py), before the line:

```
$ pytest -q tests/unit/test_csr_proof_kinds.py
FAILED tests/unit/test_csr_proof_kinds.py::test_judge_refuses_a_proof_kind_it_does_not_know
1 failed in 2.21s
$ ruff check tests/unit/test_csr_proof_kinds.py
All checks passed!
```

`51f0a44`, the gap's line in csr.judge:

```
$ pytest -q tests/unit/test_csr_proof_kinds.py tests/unit/test_csr_method.py tests/unit/test_csr_pvalue_proof.py tests/unit/test_csr_as_printed.py
81 passed in 6.58s
$ ruff check src/specfirst/machine/csr.py
All checks passed!
```

`1aa6bb3`, S-lab2's tests (tests/unit/test_csr_half_proof.py, 15 tests;
the values invented but real-3's four medians, which test_grid.py holds
already), before the code. The two that pass are guards: real-3's check
and the cell proof give the same verdict on a value 0.04999999999, which
is not at a half at 12 digits, and on a value 0.0499; the judge refuses
those cells already, as it knows no proof of that kind.

```
$ pytest -q tests/unit/test_csr_half_proof.py
PASSED tests/unit/test_csr_half_proof.py::test_real_3s_check_and_the_cell_proof_give_the_same_verdict[0.05-0.04999999999- 0.1]
PASSED tests/unit/test_csr_half_proof.py::test_real_3s_check_and_the_cell_proof_give_the_same_verdict[0.05-0.0499- 0.1]
13 failed, 2 passed in 2.73s
$ ruff check tests/unit/test_csr_half_proof.py
All checks passed!
```

`61b4297`, the code (csr.py; grid.py's extraction), then every csr and
grid test file, ascii and lint:

```
$ pytest -q tests/unit/test_csr_half_proof.py tests/unit/test_csr_proof_kinds.py tests/unit/test_grid.py tests/unit/test_csr_method.py tests/unit/test_csr_pvalue_proof.py tests/unit/test_csr_as_printed.py
205 passed in 9.79s
$ ruff check src/specfirst/machine/csr.py src/specfirst/machine/grid.py
All checks passed!
$ pytest -q tests/unit/test_csr_as_printed.py tests/unit/test_csr_efficacy_grids.py tests/unit/test_csr_half_proof.py tests/unit/test_csr_hylaw_spike.py tests/unit/test_csr_method.py tests/unit/test_csr_proof_kinds.py tests/unit/test_csr_pvalue_proof.py tests/unit/test_csr_rows_order.py tests/unit/test_csr_texts.py tests/unit/test_csr_texts_flag.py tests/unit/test_csr_texts_flag_unmarked.py tests/unit/test_csr_texts_quoted.py tests/unit/test_csr_wide.py tests/unit/test_csr_wide_pages.py tests/unit/test_csrparse.py tests/unit/test_grid.py
484 passed in 32.12s
exit 0
$ make ascii
ASCII check: 2180 files checked, 0 with non-ASCII bytes
$ make lint
All checks passed!
```

`4ad4194`, the test of the line that counts the proof apart (one test
fails; the other, a guard, holds the lines without such a cell byte for
byte):

```
$ pytest -q tests/unit/test_csr_half_proof.py
FAILED tests/unit/test_csr_half_proof.py::test_the_check_counts_the_cells_of_this_proof_apart
1 failed, 16 passed in 2.79s
$ ruff check tests/unit/test_csr_half_proof.py
All checks passed!
```

`2a29983`, the line, then every csr and grid test file, ascii and lint:

```
$ pytest -q tests/unit/test_csr_half_proof.py
17 passed in 2.66s
$ ruff check src/specfirst/machine/csr.py
All checks passed!
$ pytest -q tests/unit/test_csr_as_printed.py tests/unit/test_csr_efficacy_grids.py tests/unit/test_csr_half_proof.py tests/unit/test_csr_hylaw_spike.py tests/unit/test_csr_method.py tests/unit/test_csr_proof_kinds.py tests/unit/test_csr_pvalue_proof.py tests/unit/test_csr_rows_order.py tests/unit/test_csr_texts.py tests/unit/test_csr_texts_flag.py tests/unit/test_csr_texts_flag_unmarked.py tests/unit/test_csr_texts_quoted.py tests/unit/test_csr_wide.py tests/unit/test_csr_wide_pages.py tests/unit/test_csrparse.py tests/unit/test_grid.py
486 passed in 39.14s
exit 0
$ make ascii
ASCII check: 2180 files checked, 0 with non-ASCII bytes
$ make lint
All checks passed!
```

The planted defects, each on a scratch copy of the code, which is
S-lab2's again after each; the 17 tests and the gap's test:

- gap-open: the gap's line in csr.judge made empty;
- any-keys: the proof takes another key;
- any-display: a part by display.pvalue, `relative` or `below` is taken;
- real-3-unasked: real-3's check is not called;
- csr-unchecked: the cell built again is not held to the CSR's text;
- equal-taken: equal texts are taken;
- file-any-class, file-any-keys: load_exceptions takes another class,
  or another key;
- not-a-kind: the kind left out of csr.PROOFS;
- not-judged: the judge does not call the proof;
- half-uncounted, half-counted-always: the line counts no cell of the
  proof, or stands with none;
- grid other-rule-unrounded: grid.other_rule_text without the rounding
  to 12 significant digits.

```
== unplanted: 18 passed in 4.03s
== csr gap-open: 1 failed, 17 passed in 4.63s
== csr any-keys: 1 failed, 17 passed in 4.42s
== csr any-display: 2 failed, 16 passed in 4.25s
== csr real-3-unasked: 2 failed, 16 passed in 5.06s
== csr csr-unchecked: 3 failed, 15 passed in 5.32s
== csr equal-taken: 1 failed, 17 passed in 4.49s
== csr file-any-class: 1 failed, 17 passed in 4.04s
== csr file-any-keys: 1 failed, 17 passed in 4.04s
== csr not-a-kind: 6 failed, 12 passed in 4.29s
== csr not-judged: 10 failed, 8 passed in 4.95s
== csr half-uncounted: 1 failed, 17 passed in 3.86s
== csr half-counted-always: 1 failed, 17 passed in 4.16s
== grid other-rule-unrounded: 6 failed, 12 passed in 4.73s
== restored: 18 passed in 3.80s
```

The gates:

- real-4: not run; it waits for real-4c and real-4d (the base session,
  2026-12-16).
- The gates that build or check kits/cdiscpilot01 and those that reach
  src/specfirst/machine/csr.py and grid.py: named at the end of the
  package. No entry of the pilot kit uses the new proof, and the gap's
  line refuses only what load_exceptions refuses already. The full
  STRICT `make test` of S-lab3, the next piece, runs on a tip that holds
  this one.

## Piece 3: S-lab3, rule R11 near zero for summary.continuous (2026-12-16)

real-4d found one result of 14-6.01 on which the two engines disagree
under rule R11: a mean of the change from baseline that is 0 in exact
arithmetic (a chemistry parameter, placebo, one week). Python and R give
two values near -1.95e-16, the floating error of two correct sums, a
relative difference of 1.9e-03 against the allowed 1e-9. The base
session approved, for the owner on 2026-12-16, a floor scaled by the
cell, not a flat one, on these terms: a result of summary.continuous
agrees when its relative difference is within 1e-9 or its absolute
difference within 1e-9 times the scale of its cell; the scale is the
largest absolute value among the results of the same analysis, groups
and method, over both engines' rows; the results the registry declares
integer never enter it (decided by the registry, not by how an engine
writes a number); every other method stays relative only; tests first,
with plants; the build only (the generator is being rewritten by
catalog-4d2); the gates a full STRICT make test, real-2 and gen-2a.
ADR-002, the amendment of 2026-12-16 (real-4, S-lab3); PLAN.md, the gate
of real-2.

- **The counts.** An ARD row names its method, not the registry's
  operation, so `results.agreement` takes the counts from its caller:
  `results.counts_of(binding, registry)`, the ARS operations bound to a
  registry operation the registry declares integer (`n` of
  summary.continuous and of the two count methods, and the survival
  entry's `n_events` and `n_censored`). Without them no result has a
  floor.
- **The callers.** The build gives the counts from the kit's binding
  (build.py). The generator's four calls (gen.gold, gen.kits twice,
  gen.gate2) give none, so a generated kit keeps the relative rule,
  which is stricter; the BACKLOG record i32.engine-floor-generator (waits
  for catalog-4d2) holds the rest. No file under src/specfirst/gen/
  changes.
- **The line.** results.agreement's line is unchanged when no result
  needs the floor; otherwise it adds "N near zero within 1e-09 of the
  scale of its cell (largest X of it)", and the largest relative
  difference leaves those results out.
- **The case.** The test holds real-4d's two engine values (our engines'
  results; the CSR prints neither) with an invented SD: the CSR prints
  the SD of that cell (rule 4).

`378f147`, the tests (tests/unit/test_results_agreement_floor.py, 12
tests), before the code:

```
$ pytest -q tests/unit/test_results_agreement_floor.py
FAILED tests/unit/test_results_agreement_floor.py::test_a_mean_of_zero_agrees_within_the_floor_of_its_cell
FAILED tests/unit/test_results_agreement_floor.py::test_the_line_is_unchanged_when_no_result_needs_the_floor
FAILED tests/unit/test_results_agreement_floor.py::test_without_the_counts_no_result_has_a_floor
FAILED tests/unit/test_results_agreement_floor.py::test_a_statistic_off_by_more_than_the_floor_disagrees
FAILED tests/unit/test_results_agreement_floor.py::test_p_values_stay_relative_only
FAILED tests/unit/test_results_agreement_floor.py::test_a_large_count_does_not_widen_the_floor
FAILED tests/unit/test_results_agreement_floor.py::test_whole_valued_results_keep_their_place_in_the_scale
FAILED tests/unit/test_results_agreement_floor.py::test_a_cell_of_the_statistic_alone_gets_no_wider_than_relative
FAILED tests/unit/test_results_agreement_floor.py::test_the_scale_is_taken_over_both_engines
FAILED tests/unit/test_results_agreement_floor.py::test_another_method_near_zero_stays_relative_only
FAILED tests/unit/test_results_agreement_floor.py::test_the_counts_are_the_operations_the_registry_declares_integer
FAILED tests/unit/test_results_agreement_floor.py::test_an_integer_result_by_another_name_is_a_count_too
12 failed in 3.82s
$ ruff check tests/unit/test_results_agreement_floor.py
All checks passed!
```

All 12 fail on it: results.agreement takes no counts and results has no
counts_of. What each test catches is shown by the planted defects below.
`1360e4d`, the code (results.py; build.py gives the counts):

```
$ pytest -q tests/unit/test_results_agreement_floor.py tests/unit/test_results.py tests/unit/test_ard.py tests/unit/test_build.py
91 passed in 53.87s
$ ruff check src/specfirst/machine/results.py src/specfirst/machine/build.py
All checks passed!
$ make ascii
ASCII check: 2181 files checked, 0 with non-ASCII bytes
$ make lint
All checks passed!
```

The planted defects, each on a scratch copy of the code, which is
S-lab3's again after each:

- every-method: the floor for every method;
- counts-in-scale: the counts in the scale;
- floats-only: only floats in the scale (the way an engine writes a
  number, not the registry);
- floor-without-counts: a floor without the counts;
- counts-by-name: the counts by the name `n`, not the registry's
  declaration;
- first-engine-only: the scale of the first engine's rows only;
- wider-floor: a floor of 1e-6;
- own-scale: the result's own scale;
- no-clause: no clause in the line;
- floored-in-largest: the floored results counted in the largest
  relative difference.

```
== unplanted: 12 passed in 2.37s
== results every-method: 2 failed, 10 passed in 2.27s
== results counts-in-scale: 3 failed, 9 passed in 2.40s
== results floats-only: 1 failed, 11 passed in 2.30s
== results floor-without-counts: 2 failed, 10 passed in 2.28s
== results counts-by-name: 1 failed, 11 passed in 2.29s
== results first-engine-only: 1 failed, 11 passed in 2.38s
== results wider-floor: 2 failed, 10 passed in 2.42s
== results own-scale: 4 failed, 8 passed in 2.64s
== results no-clause: 1 failed, 11 passed in 2.51s
== results floored-in-largest: 1 failed, 11 passed in 3.07s
== restored: 12 passed in 2.57s
```

The gates on `1360e4d`, one at a time. real-4d's case is not in the
pilot kit, whose agreement lines are unchanged, and real-2's planted
engine defects (D5) stay caught.

- gen-2a: PASS, 13 checks.
- real-2: FAIL, 14 of 15 checks; to be rerun at the package end. Its
  planted defects (tests/defects) fail in three cases, and 113 pass:
  - D13-review: its two plants of the formats section patch
    results.load_formats, so the planted entry goes into every
    exceptions file of the kit. Since shared piece 2 (ADR-044 decision
    1) the kit has several, so the entry stands twice, and kitexceptions
    refuses it before the message the plant expects.
  - D16-completeness: its plant "a footnote dropped" takes a footnote of
    every reference table, and 14-1.01, a reference since real-4a, has
    none.
  - D17-references: it reads each reference with csrparse.read_table,
    which does not read 14-1.03, a reference since real-4a; the check
    reads that table otherwise.

  None of the three reaches results.agreement, the only code S-lab3
  changes. The plants are wrong, not the checks; the next piece fixes
  them.
- The full STRICT `make test` was not run: the gates' unit-test check
  runs the same command as `make test`, SPECFIRST_STRICT changes only
  skips (a skip becomes a failure), and real-2's unit tests on `1360e4d`
  skipped none ("4909 passed, 109 deselected"; the base session for the
  owner, 2026-12-17). The job queued for it was stopped as it started
  (exit 143).

The lines of the logs that give the checks, the verdicts and the
engines' agreement:

```
start 2026-12-17T04:03:58Z at 1360e4d1
$ specfirst gate real-2
gate real-2 at commit 1360e4d1080fa089d379ef871ee6990a78353ded (clean)
== [1/15] environment: specfirst doctor
== [2/15] pins: specfirst fetch --verify
== [3/15] lint: ruff check .
== [4/15] registry: specfirst methods
== [5/15] unit tests: pytest -m "not evidence" -q
== [6/15] method vectors: SPECFIRST_STRICT=1 pytest tests/methods -s -q
== [7/15] kit: specfirst kit assemble cdiscpilot01
== [8/15] P1 determinism: specfirst check cdiscpilot01 --twice (its first part)
== [9/15] P2 reproduction: specfirst check cdiscpilot01 --build build/p1/cdiscpilot01/first (its second part)
== [10/15] trace: specfirst check cdiscpilot01 --build build/p1/cdiscpilot01/first (its third part)
== [11/15] results: specfirst check cdiscpilot01 --build build/p1/cdiscpilot01/first (its last part)
== [12/15] pilot tests: SPECFIRST_STRICT=1 pytest tests/pilot -s -q
== [13/15] planted defects: SPECFIRST_STRICT=1 pytest tests/defects -s -q
== [14/15] cache untouched: specfirst fetch --verify
== [15/15] ASCII: python -m specfirst.asciicheck
4909 passed, 109 deselected in 8488.10s (2:21:28)
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
--- D5-engines
unchanged: engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
R engine alone, low and high dose exchanged: 1930 results disagree
R engine alone, safety set read from EFFFL: 1287 results disagree
R engine alone, quantile definition r7: 2160 results disagree
R engine alone, An07_01_TEAE_Summ_ByTrt without its data subset: 4 results disagree
FAILED tests/defects/test_defects.py::test_defects[D13-review] - AssertionErr...
FAILED tests/defects/test_defects.py::test_defects[D16-completeness] - IndexE...
FAILED tests/defects/test_defects.py::test_defects[D17-references] - specfirs...
3 failed, 113 passed in 660.78s (0:11:00)
PASS  environment          0.6 s
PASS  pins                 0.5 s
PASS  lint                 0.4 s
PASS  registry             0.6 s
PASS  unit tests        8490.8 s
PASS  method vectors      37.4 s
PASS  kit                 20.9 s
PASS  P1 determinism     139.5 s
PASS  P2 reproduction      5.5 s
PASS  trace               14.1 s
PASS  results             13.6 s
PASS  pilot tests         83.6 s
FAIL  planted defects    661.7 s
PASS  cache untouched      0.4 s
PASS  ASCII               14.2 s
GATE real-2: FAIL
gate real-2 exit 1 at 2026-12-17T06:53:52Z
$ specfirst gate gen-2a
heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
gate gen-2a at commit 1360e4d1080fa089d379ef871ee6990a78353ded (clean)
4909 passed, 109 deselected in 8158.60s (2:15:58)
PASS  environment          0.7 s
PASS  pins                 0.3 s
PASS  lint                 0.4 s
PASS  registry             0.5 s
PASS  unit tests        8160.9 s
PASS  method vectors      40.3 s
PASS  pilot tests         75.6 s
PASS  kits               736.9 s
PASS  separation         154.1 s
PASS  engines              0.2 s
PASS  splits               1.5 s
PASS  cache untouched      0.5 s
PASS  ASCII               13.4 s
GATE gen-2a: PASS
gate gen-2a exit 0 at 2026-12-17T09:38:52Z
$ python -m specfirst.resources hold real4-slab3-mt -- env SPECFIRST_STRICT=1 make test
heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
make test exit 143 at 2026-12-17T09:39:14Z
make: *** [Makefile:35: test] Terminated
$ make lint
All checks passed!
$ make ascii
ASCII check: 2181 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: lesson 251 then follows as 256
lessons: lesson 252 then follows as 257
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
all done 2026-12-17T09:39:32Z
```

## Piece 3: the planted defects D13, D16 and D17 (2026-12-17)

S-lab3's gate real-2 on `1360e4d` failed at its check "planted
defects" (`SPECFIRST_STRICT=1 pytest tests/defects -s -q`): 3 failed and
113 passed (section "Piece 3: S-lab3", its gate log). That log is the
record before the fix. tests/defects runs only in gates, not in `make
test`, so nothing earlier showed it. The three plants were wrong, not
the checks: none of the three reaches results.agreement, and the fix
changes no file of src/ and nothing any check accepts (the base session
for the owner, 2026-12-17). Each fixed plant shows that it planted
something:

- D13-review, its two plants in the section `formats` of the exceptions.
  Since shared piece 2 the kit reads its exceptions from five files
  (ADR-044, decision 6), and an entry stands in one of them. The plants
  patched results.load_formats so that every file gave the planted
  entry; it stood five times, and kitexceptions refused it before the
  message each plant waits for. Now each plant changes only the file that
  holds the result set's entries (gold/exceptions.yaml), fails when that
  is not exactly one file, and waits for the same message as before.
- D16-completeness. It read every reference with the reader of format 1
  and dropped a footnote from each: 14-1.01, a reference since real-4a,
  has none (IndexError), and 14-1.03 is read by the wide reader only. Now
  each page of each reference is read as the check reads it
  (`references.read`: format 1 for one page without a reading, the wide
  reader for the pages or the reading of format 2), and the pages' grid,
  joined, must be the grid the check reads. A plant counts on the pages
  where it changes the grid, it must be seen on each of them, and each
  plant must change the grid of one page at least: the footnote is
  dropped on the 29 of the 31 pages that have one.
- D17-references. It read every reference with csrparse.read_table, which
  does not read 14-1.03 (CsrError). Now it reads each as the check does
  (`references.read`, as build.py does); its plants are those of before,
  on 14-3.13, and each is seen.

The lines of the run, after the fix, on `c086701` (`resources hold`, the
cases' lines with their counts; the lines of single cells are left out):

```
start 2026-12-17T09:58:22Z at c0867018 0 changed
$ python -m specfirst.resources hold real4-defects -- env SPECFIRST_STRICT=1 python -m pytest tests/defects -s -q
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
--- D13-review
planted in the exceptions (exceptions.yaml), a difference of display no cell shows: passes False
planted in the exceptions (exceptions.yaml), a difference of display under common-safety-display: passes False
--- D16-completeness
unchanged, CSR Table 14-3.01 (page 49): 196 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.03 (page 51): 194 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.05 (page 53): 194 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.11 (page 59): 128 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.13 (page 61): 260 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-1.01 (page 43): 157 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-1.02 (page 44): 255 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-1.03 (page 45): 332 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-2.01 (page 46): 268 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-2.01 (page 47): 220 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-2.01 (page 48): 186 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-4.01 (page 62): 168 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 63): 339 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 64): 301 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 65): 348 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 66): 331 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 67): 325 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 68): 319 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 69): 343 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 70): 306 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 71): 338 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 72): 328 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 73): 323 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 74): 356 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 75): 325 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 76): 349 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 77): 323 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.01 (page 78): 192 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-5.02 (page 79): 192 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-7.04 (page 149): 211 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-7.04 (page 150): 178 words in the fields of the parsed grid, 0 problems
planted, the last column dropped: changes the grid of 31 of 31 pages, seen on 31
planted, a line of the body dropped: changes the grid of 31 of 31 pages, seen on 31
planted, a footnote dropped: changes the grid of 29 of 31 pages, seen on 29
planted, the population line dropped: changes the grid of 31 of 31 pages, seen on 31
planted, the source line dropped: changes the grid of 31 of 31 pages, seen on 31
planted, a title read twice: changes the grid of 31 of 31 pages, seen on 31
--- D17-references
unchanged, Out14-1-01: grid 524c38603446, 0 problems
unchanged, Out14-1-02: grid cfaf6987b6a9, 0 problems
unchanged, Out14-1-03: grid 80fa5bcfdac1, 0 problems
unchanged, Out14-2-01: grid b500778f800e, 0 problems
unchanged, Out14-3-01: grid bb796f877f7e, 0 problems
unchanged, Out14-3-03: grid eab44485ab6d, 0 problems
unchanged, Out14-3-05: grid 3622626110ec, 0 problems
unchanged, Out14-3-11: grid d08558c106ab, 0 problems
unchanged, Out14-3-13: grid 3417b204c4ce, 0 problems
unchanged, Out14-4-01: grid a44aae8dfc67, 0 problems
unchanged, Out14-5-01: grid 1b145d8d14cf, 0 problems
unchanged, Out14-5-02: grid 585a7f18edd8, 0 problems
unchanged, Out14-7-04: grid 0b2cf374c8c4, 0 problems
unchanged: 13 records, 13 signed off at their present grid, by role {'reviewer': 13}; 0 problems
planted, a cell of the parsed grid changed: 1 problems
planted, another parser behind the same grid: 1 problems
planted, another poppler behind the same grid: 1 problems
planted, another source behind the same grid: 1 problems
planted, a record of another page: 1 problems
planted, the record left out: 1 problems
planted, an earlier sign-off changed: 1 problems
planted, an earlier sign-off removed: 1 problems
planted, a sign-off by a person's name: 1 problems
planted, a sign-off for no reference: 1 problems
planted, a re-pinned grid without a new sign-off: 1 problems
planted, the sign-offs moved to another file: 1 problems
116 passed in 710.69s (0:11:50)
exit 0 at 2026-12-17T10:11:35Z
```

pytest's summary names failed and skipped tests only when there are any:
116 passed, 0 failed, 0 skipped, in tests/defects's five files (17 cases
of test_defects.py and the checkers of the standard). Under
SPECFIRST_STRICT=1 a skip would have been a failure.

## The merge of real-4c (2026-12-17)

real-4c, CSR Tables 14-3.10, 14-7.01, 14-7.02 and 14-7.03, said it was
ready at `ac8dd0c`, after its review's second pass signed without
conditions at `e1ec00a` (docs/reports/real-4c.review.md, rule R7) and
the reviewer signed its four parsed grids against the page images
(gold/signoffs.jsonl); its kit check gave exit 0 and its full make test
4925 passed (its report, "The full test run"). As the base session's
plan has it (the parts merge here when ready), it was merged into
`track/real4` as `54eeb22` (parents `20bb112` and `ac8dd0c`), without a
conflict: it adds its report and review, ADVSEOT (a dataset of our own,
gold/adam/advseot.yaml and project.yaml), its reporting event,
decisions, layouts and exceptions (gold/exceptions/csr-real-4c.yaml),
the four reference records and their sign-offs, its entry of kit.yaml,
the pins of tests/unit/test_kit.py for its entry and
tests/unit/test_real4_real-4c.py. This side had changed no file of
kits/ since the merge base `c0da64e`.

Its branch held this work up to K10 (`c0da64e`). S-lab2 (the proof
half_in_floating_error, and the judge's refusal of a proof kind it does
not know), S-lab3 (rule R11 near zero for summary.continuous) and the
fixed plants of tests/defects meet its tables first here. The kit check
on the merge holds them: every grid and every reference passes, the
counts of real-4c's grids are those of its report, and its two engines
agree on its 1470 results by the relative rule.

In the merge commit, as the part asked: its seven lessons are rows 254
to 260 of docs/lessons.md, after this work's 253, and the heading of its
report's lessons says so. Its four SME candidates are SME-117 to
SME-120, numbered in its report and in the list of section "The SME
points of real-4"; real-4d's reading of the end of treatment of the
laboratory tables joins SME-117 at real-4d's merge, the two readings
side by side (the review of real-4d, F2).

After the merge, the counts of its four tables are pinned for the gate's
check "descriptive", tests first: `759fb35` adds them to BUILT_COUNTS of
tests/unit/test_gates_real4.py (1 failed, 8 passed), `b4cdaf1` to
REAL4_COUNTS of src/specfirst/gates.py (9 passed; with
tests/unit/test_gates.py, 42 passed). real-4d's four tables are pinned
at its merge; until then the gate real-4 fails on them, as before.

The build and the kit check on the merge, in a slot of the heavy lock
(the lines of the engines, of real-4c's grids and of the verdicts; the
lines of single cells are left out):

```
start 2026-12-17T10:19:54Z at 54eeb223
$ specfirst build cdiscpilot01
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
build exit 0 at 2026-12-17T10:21:09Z
$ python -m specfirst.resources hold real4-check4c -- bash check4c-inner.sh
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
$ specfirst check cdiscpilot01
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
trace: complete
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results csr-real-4c, engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
grid Out14-3-10 against CSR Table 14-3.10: 286 cells, 252 of them printed in the CSR; 55 equal the CSR, 231 differ, 231 of them with one class and a proof that holds
grid Out14-3-10: 17 texts (titles, column labels, population line, footnotes): 16 identical, 1 accepted (same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-7-01 against CSR Table 14-7.01: 826 cells, 513 of them printed in the CSR; 664 equal the CSR, 162 differ, 162 of them with one class and a proof that holds
grid Out14-7-01: 10 texts (titles, column labels, population line, footnotes): 8 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-7-02 against CSR Table 14-7.02: 637 cells, 351 of them printed in the CSR; 529 equal the CSR, 108 differ, 108 of them with one class and a proof that holds
grid Out14-7-02: 10 texts (titles, column labels, population line, footnotes): 8 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-7-03 against CSR Table 14-7.03: 154 cells, 96 of them printed in the CSR; 124 equal the CSR, 30 differ, 30 of them with one class and a proof that holds
grid Out14-7-03: 10 texts (titles, column labels, population line, footnotes): 8 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grids: 22 outputs, pass
references: 17 records for 17 outputs with a reference; 17 of them signed off at their present grid (grid sign-offs by role: reviewer 17; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-17T10:23:36Z
$ pytest -q tests/unit/test_kit.py tests/unit/test_gates_real4.py tests/unit/test_real4_real-4a.py tests/unit/test_real4_real-4b.py tests/unit/test_real4_real-4c.py
154 passed in 55.55s
kit pytest exit 0 at 2026-12-17T10:24:39Z
$ make lint; make ascii; python -m specfirst.lessons
All checks passed!
ASCII check: 2191 files checked, 0 with non-ASCII bytes
lessons: 260 rows, numbered 1 to 260
held job exit 0 at 2026-12-17T10:24:52Z
```

The pins, on `759fb35` (the test), then with gates.py's change:

```
$ pytest -q tests/unit/test_gates_real4.py
E         Use -v to get more diff

tests/unit/test_gates_real4.py:244: AssertionError
=========================== short test summary info ============================
FAILED tests/unit/test_gates_real4.py::test_the_counts_of_the_built_tables_are_pinned_and_no_other
1 failed, 8 passed in 3.30s
exit 1
$ pytest -q tests/unit/test_gates_real4.py
.........                                                                [100%]
9 passed in 3.47s
exit 0
$ make lint
All checks passed!
$ pytest -q tests/unit/test_gates.py tests/unit/test_gates_real4.py
42 passed in 4.49s
exit 0
```

## The merge of real-4d (2026-12-20)

real-4d, CSR Tables 14-6.01, 14-6.02, 14-6.03 and 14-6.04, said it was
ready at `6d8a7f1`, after its review signed in pass 2
(docs/reports/real-4d.review.md, rule R7) and the reviewer signed its
four parsed grids (gold/signoffs.jsonl); its final check of `2806d19`
gave exit 0 and its full make test 4966 passed (its report). Its branch
held this work up to S-lab3 (`a99953d`), not real-4c. As the base
session's plan has it (and its word of 2026-12-20), it was merged into
`track/real4` as `ccdf64d` (parents `8f812ab` and `6d8a7f1`). It adds its
report and review, its reporting event, decisions, layouts and
exceptions (gold/exceptions/csr-real-4d.yaml), the four reference
records and their sign-offs, its entry of kit.yaml and
tests/unit/test_real4_real-4d.py.

Four files conflicted, each where both parts added lines, and each is
resolved by keeping both:

- gold/references.log.jsonl and gold/signoffs.jsonl, the append-only
  files: real-4c's four lines, then real-4d's four. The check holds that
  every earlier version of such a file is a subsequence of it
  (references.append_only_problems), which both parts' versions are.
- kit.yaml: build.decisions lists real-4c's file, then real-4d's; the 21
  reference records stand in the order of their outputs (14-6.01 to
  14-6.04 before 14-7.01 to 14-7.03).
- tests/unit/test_kit.py: both parts' entries (seven result sets, seven
  decision files, the variants of both). Both sides had raised the same
  two pins from 18 to 22 outputs, which git merged without a conflict;
  with both parts there are 26, so the merge commit sets the variants'
  count and the cut's "2 of 26".

In the merge commit, as the part asked: its six lessons are rows 261 to
266 of docs/lessons.md, and the heading of its report's lessons says so.
Its end-of-treatment point joins SME-117, which now names real-4c's
reading of the vital signs and real-4d's of the laboratory tables side
by side, each "(Recommended, pending SME review)"; its nine other SME
candidates are SME-121 to SME-129, numbered in its report and in the
list of section "The SME points of real-4" (F2 of real-4d's review, the
base session for the owner). The final fresh review is to see the two
readings side by side.

F7 of real-4d's review, in the merge commit: real-4b's three layouts
(Out14-5-01, Out14-5-02, Out14-7-04) cited "decision 17 of ADR-044";
they now cite "PLAN.md decision 17", as real-4d's four do. A comment
only. No lock changed: the layouts are our own files, which no hash of
kit.yaml pins (`specfirst kit lock` rewrites the hashes of the fetched
files only), and no reference record was re-pinned. The kit check below
gives every grid as before.

After the merge, the counts of real-4d's four tables are pinned for the
gate's check "descriptive", tests first: `1531b65` adds them to
BUILT_COUNTS of tests/unit/test_gates_real4.py and holds REAL4_COUNTS to
all 16 tables of REAL4_TABLES (1 failed, 8 passed), `aae1cda` to
REAL4_COUNTS of src/specfirst/gates.py (9 passed; with
tests/unit/test_gates.py, 42 passed).

The build and the kit check on the merge, in a slot of the heavy lock
(the lines of the engines, of the four parts' grids and of the verdicts;
the lines of single cells are left out):

```
start 2026-12-20T14:57:02Z at ccdf64d0
$ specfirst build cdiscpilot01
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
build exit 0 at 2026-12-20T14:58:51Z
$ python -m specfirst.resources hold real4-check4d -- bash check4d-inner.sh
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
$ specfirst check cdiscpilot01
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
trace: complete
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results csr-real-4c, engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results csr-real-4d, engines: 18603 results in both, 0 disagree; largest relative difference 7.0e-13 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 3.8e-20 of it)
grid Out14-3-01 against CSR Table 14-3.01: 51 cells, 40 of them printed in the CSR; 48 equal the CSR, 3 differ, 3 of them with one class and a proof that holds
grid Out14-3-01: 9 texts (titles, column labels, population line, footnotes): 5 identical, 4 accepted (footnote_reworded 3, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-3-03 against CSR Table 14-3.03: 51 cells, 40 of them printed in the CSR; 48 equal the CSR, 3 differ, 3 of them with one class and a proof that holds
grid Out14-3-03: 9 texts (titles, column labels, population line, footnotes): 5 identical, 4 accepted (footnote_reworded 3, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-3-05 against CSR Table 14-3.05: 51 cells, 40 of them printed in the CSR; 48 equal the CSR, 3 differ, 3 of them with one class and a proof that holds
grid Out14-3-05: 9 texts (titles, column labels, population line, footnotes): 5 identical, 4 accepted (footnote_reworded 3, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-3-11 against CSR Table 14-3.11: 24 cells, 15 of them printed in the CSR; 12 equal the CSR, 12 differ, 12 of them with one class and a proof that holds
grid Out14-3-11: 7 texts (titles, column labels, population line, footnotes): 5 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-3-13 against CSR Table 14-3.13: 100 cells, 78 of them printed in the CSR; 76 equal the CSR, 24 differ, 24 of them with one class and a proof that holds
grid Out14-3-13: 8 texts (titles, column labels, population line, footnotes): 6 identical, 1 accepted (same_analysis_set 1), 1 differ, 1 of them with one class and a proof that holds
grid Out14-1-01 against CSR Table 14-1.01: 24 cells, 24 of them printed in the CSR; 24 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-01: 8 texts (titles, column labels, population line, footnotes): 7 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-02 against CSR Table 14-1.02: 70 cells, 59 of them printed in the CSR; 67 equal the CSR, 3 differ, 3 of them with one class and a proof that holds
grid Out14-1-02: 10 texts (titles, column labels, population line, footnotes): 9 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-03 against CSR Table 14-1.03: 228 cells, 220 of them printed in the CSR; 228 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-03: 20 texts (titles, column labels, population line, footnotes): 19 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-2-01 against CSR Table 14-2.01: 295 cells, 248 of them printed in the CSR; 280 equal the CSR, 15 differ, 15 of them with one class and a proof that holds
grid Out14-2-01: 10 texts (titles, column labels, population line, footnotes): 9 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-4-01 against CSR Table 14-4.01: 78 cells, 78 of them printed in the CSR; 78 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-4-01: 13 texts (titles, column labels, population line, footnotes): 11 identical, 2 accepted (footnote_reworded 2), 0 differ, 0 of them with one class and a proof that holds
grid Out14-5-01 against CSR Table 14-5.01: 1275 cells, 1178 of them printed in the CSR; 288 equal the CSR, 987 differ, 987 of them with one class and a proof that holds
grid Out14-5-01: 14 texts (titles, column labels, population line, footnotes): 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 3 of them with one class and a proof that holds
grid Out14-5-02 against CSR Table 14-5.02: 25 cells, 22 of them printed in the CSR; 12 equal the CSR, 13 differ, 13 of them with one class and a proof that holds
grid Out14-5-02: 14 texts (titles, column labels, population line, footnotes): 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 3 of them with one class and a proof that holds
grid Out14-7-04 against CSR Table 14-7.04: 138 cells, 138 of them printed in the CSR; 93 equal the CSR, 45 differ, 45 of them with one class and a proof that holds
grid Out14-7-04: 6 texts (titles, column labels, population line, footnotes): 5 identical, 1 accepted (same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-3-10 against CSR Table 14-3.10: 286 cells, 252 of them printed in the CSR; 55 equal the CSR, 231 differ, 231 of them with one class and a proof that holds
grid Out14-3-10: 17 texts (titles, column labels, population line, footnotes): 16 identical, 1 accepted (same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-7-01 against CSR Table 14-7.01: 826 cells, 513 of them printed in the CSR; 664 equal the CSR, 162 differ, 162 of them with one class and a proof that holds
grid Out14-7-01: 10 texts (titles, column labels, population line, footnotes): 8 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-7-02 against CSR Table 14-7.02: 637 cells, 351 of them printed in the CSR; 529 equal the CSR, 108 differ, 108 of them with one class and a proof that holds
grid Out14-7-02: 10 texts (titles, column labels, population line, footnotes): 8 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-7-03 against CSR Table 14-7.03: 154 cells, 96 of them printed in the CSR; 124 equal the CSR, 30 differ, 30 of them with one class and a proof that holds
grid Out14-7-03: 10 texts (titles, column labels, population line, footnotes): 8 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-6-01 against CSR Table 14-6.01: 3249 cells, 2880 of them printed in the CSR; 3066 equal the CSR, 183 differ, 183 of them with one class and a proof that holds
grid Out14-6-01: 16 texts (titles, column labels, population line, footnotes): 14 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-6-02 against CSR Table 14-6.02: 310 cells, 302 of them printed in the CSR; 265 equal the CSR, 45 differ, 45 of them with one class and a proof that holds
grid Out14-6-02: 17 texts (titles, column labels, population line, footnotes): 16 identical, 1 accepted (same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-6-03 against CSR Table 14-6.03: 310 cells, 303 of them printed in the CSR; 265 equal the CSR, 45 differ, 45 of them with one class and a proof that holds
grid Out14-6-03: 18 texts (titles, column labels, population line, footnotes): 17 identical, 1 accepted (same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grid Out14-6-04 against CSR Table 14-6.04: 5418 cells, 3615 of them printed in the CSR; 5418 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-6-04: 13 texts (titles, column labels, population line, footnotes): 12 identical, 1 accepted (same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
grids: 26 outputs, pass
references: 21 records for 21 outputs with a reference; 21 of them signed off at their present grid (grid sign-offs by role: reviewer 21; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-20T15:01:49Z
$ pytest -q tests/unit/test_kit.py tests/unit/test_gates_real4.py tests/unit/test_real4_real-4a.py tests/unit/test_real4_real-4b.py tests/unit/test_real4_real-4c.py tests/unit/test_real4_real-4d.py tests/unit/test_gates.py
244 passed in 239.35s (0:03:59)
kit pytest exit 0 at 2026-12-20T15:05:56Z
$ make lint; make ascii; python -m specfirst.lessons
All checks passed!
ASCII check: 2200 files checked, 0 with non-ASCII bytes
lessons: 266 rows, numbered 1 to 266
held job exit 0 at 2026-12-20T15:06:10Z
```

The pins, on `1531b65` (the test), then with gates.py's change:

```
$ pytest -q tests/unit/test_gates_real4.py
E         Use -v to get more diff

tests/unit/test_gates_real4.py:245: AssertionError
=========================== short test summary info ============================
FAILED tests/unit/test_gates_real4.py::test_the_counts_of_the_built_tables_are_pinned_and_no_other
1 failed, 8 passed in 3.47s
exit 1
$ pytest -q tests/unit/test_gates_real4.py
.........                                                                [100%]
9 passed in 2.60s
exit 0
$ make lint
All checks passed!
$ pytest -q tests/unit/test_gates.py tests/unit/test_gates_real4.py
42 passed in 4.27s
exit 0
```

## tests/defects on the merged tip (2026-12-20)

The merges of real-4c and real-4d add eight references, so D16 and D17
read 21 of them now (lesson 253: a piece that changes a kit's references
runs tests/defects before "ready"). The STRICT run on `c4bb552`, in a
slot of the heavy lock (the lines of D13, D16 and D17 with their counts;
the lines of each page and of each record unchanged are left out):

```
start 2026-12-20T15:12:29Z at c4bb5520 0 changed
$ python -m specfirst.resources hold real4-defects2 -- env SPECFIRST_STRICT=1 python -m pytest tests/defects -s -q
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
--- D13-review
planted in the exceptions (exceptions.yaml), a difference of display no cell shows: passes False
planted in the exceptions (exceptions.yaml), a difference of display under common-safety-display: passes False
--- D16-completeness
planted, the last column dropped: changes the grid of 94 of 94 pages, seen on 94
planted, a line of the body dropped: changes the grid of 94 of 94 pages, seen on 94
planted, a footnote dropped: changes the grid of 91 of 94 pages, seen on 91
planted, the population line dropped: changes the grid of 94 of 94 pages, seen on 94
planted, the source line dropped: changes the grid of 94 of 94 pages, seen on 94
planted, a title read twice: changes the grid of 94 of 94 pages, seen on 94
--- D17-references
unchanged: 21 records, 21 signed off at their present grid, by role {'reviewer': 21}; 0 problems
planted, a cell of the parsed grid changed: 1 problems
planted, another parser behind the same grid: 1 problems
planted, another poppler behind the same grid: 1 problems
planted, another source behind the same grid: 1 problems
planted, a record of another page: 1 problems
planted, the record left out: 1 problems
planted, an earlier sign-off changed: 1 problems
planted, an earlier sign-off removed: 1 problems
planted, a sign-off by a person's name: 1 problems
planted, a sign-off for no reference: 1 problems
planted, a re-pinned grid without a new sign-off: 1 problems
planted, the sign-offs moved to another file: 1 problems
116 passed in 777.81s (0:12:57)
exit 0 at 2026-12-20T15:26:08Z
```

pytest's summary names failed and skipped tests only when there are any:
116 passed, 0 failed, 0 skipped. D16 plants on 94 pages now and drops a
footnote on the 91 that have one; D17 holds the 21 records and their
sign-offs.

## E28: what the reference ADaM lacks or derives otherwise (2026-12-20)

PLAN.md's E28, as ADR-044's amendment of 2026-12-16 leaves it: a
descriptive table that needs data the reference ADaM lacks, or derives
otherwise than our reading of the SAP, gets a spec of our own written
from the SAP, and the CSR table is its reference (ADR-044, decision 5); a
table that cannot be settled in time moves to D2 (PLAN.md section 15).
With both parts merged (`c4bb552`), each case stands as follows; the
counts are those of the kit check on the merge of real-4d (section "The
merge of real-4d").

- **14-7.04, concomitant medications (real-4b).** The reference ADaM has
  no dataset of them; SDTM CM is in the kit. ADCM, a dataset of our own
  (gold/adam/adcm.yaml, build.own_project): every record of CM, keyed by
  STUDYID, USUBJID and CMSEQ, with ADSL's arm and SAFFL, 7510 rows; the
  safety set is the event's analysis set, not a filter of the dataset
  (custom:cm-concomitant-records; SME-115). The grid: 138 cells, 93 equal
  the CSR, 45 with one class and a proof.
- **14-7.01 to 14-7.03, the vital signs and the weight at the end of
  treatment (real-4c).** The reference ADVS derives the end of treatment
  otherwise than our reading of SAP section 11.6: its End of Treatment
  records repeat the latest visit, Week 26 included (1,220 of its 2,496
  such records). ADVSEOT, a dataset of our own over ADVS
  (gold/adam/advseot.yaml), flags for each subject, parameter and position
  the last scheduled visit from Week 2 to Week 24 with a value
  (custom:r4c-vs-eot, asked; SME-117). The grids: 826, 637 and 154 cells,
  each equal to the CSR or with one class and a proof.
- **14-6.03, the change from the previous visit (real-4d).** No case of
  E28 after all: the reference ADLBC and ADLBH carry a parameter of the
  change from the previous visit for each laboratory parameter, and the
  table is built like 14-6.02 from them, with no spec of our own; the
  PHUSE copy of ADLBCPV and ADLBHPV is not read (ADR-044's amendment of
  2026-12-16). The grid: 310 cells, 265 equal the CSR, 45 with one class
  and a proof.
- **14-6.01's end of treatment (real-4d), measured after real-4c.** The
  reference ADLBC and ADLBH keep their end of treatment within Weeks 2 to
  24, so the build reads the ADaM's records, with no spec of our own. In
  3 pairs of a subject and a parameter (bilirubin) the flagged record of
  Week 24 has no value, where SAP section 8.3's "last observed value"
  reads as that of Week 20; the CSR has no value there, as the ADaM
  (custom:r4d-lab-end, a conflict; SME-117). The grid: 3249 cells, 3066
  equal the CSR, 183 with one class and a proof.

The outcome: every table of E28 stays in D1, none moved to D2, and the
risk of E28 in PLAN.md section 15 did not come true. Two specs of our own
carry it (ADCM, ADVSEOT), each with its only reference the CSR table; no
dataset of Pilot 7's project is changed or replaced.

The end of treatment is read two ways, and each part follows the CSR's
rows: in the vital signs the CSR's rows follow the last scheduled visit
with a value (real-4c: with or without a value they give 79, 52 and 15 of
the 81, 54 and 15 rows), in the laboratory tables the record AENTMTFL
flags, whatever its value (real-4d: the other reading adds 3 values to
bilirubin's N and differs from the CSR). real-4c's point named its
reading the meaning of AENTMTFL in the pilot's own ADLBC and ADLBH;
real-4d found that the pilot's records flag the record of Week 24 even
where it has no value, so the two part in those 3 pairs. The point now
says the meaning the Define-XML gives the flag, and that the pilot's own
laboratory records flag Week 24 even without a value (section "The
wording of custom:r4c-vs-eot"). Since the lead review's I4 (`8c5d5ab8`,
section "The lead review and its fixes") the two points say which half
of the Define-XML's comment on AENTMTFL each reads: the vital signs its
opening description, the laboratory tables the rule that follows it.
SME-117 holds the two readings side by
side, each by recommendation, pending SME review; the final fresh review
is to see them so (F2 of real-4d's review).

## The wording of custom:r4c-vs-eot (2026-12-20)

The statement of custom:r4c-vs-eot (gold/decisions/csr-real-4c.jsonl)
and the comment of gold/adam/advseot.yaml called the build's reading
the meaning of AENTMTFL of the pilot's own ADLBC and ADLBH. It is the
meaning the Define-XML gives the flag (the record cites its label); the
pilot's own laboratory records flag the record of Week 24 even without a
value, in 3 pairs of bilirubin (real-4d). Both now say the meaning the
Define-XML gives AENTMTFL of ADLBC and ADLBH, and the statement adds
that the pilot's own laboratory records flag the record of Week 24 even
without a value (3 pairs, bilirubin; real-4d, SME-117). Decided by the
base session for the owner, 2026-12-20. Text only: the record's value,
status, source, scoring, citations, evidence and binds are unchanged
(held by the edit's own script); kit.yaml pins neither file by a hash,
and no test pins the statement's words. real-4c's report keeps its
words of the time (its section on ADVSEOT). (The record cites the
description that opens the Define-XML's comment, not the label; the
lead review's I4 corrected both texts, section "The lead review and its
fixes".)

The build and check after the fix, in a slot of the heavy lock, and the
hashes of the built grids and pages against those before the fix:

```
start 2026-12-20T15:37:47Z at a1597349
$ specfirst build cdiscpilot01
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
build cdiscpilot01: 12 datasets, 39131 nodes, 50796 edges, 152 files in /mnt/d/trial_work/specfirst-real4/build/kits/cdiscpilot01
build exit 0 at 2026-12-20T15:40:00Z
$ specfirst check cdiscpilot01
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
trace: complete
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results csr-real-4c, engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results csr-real-4d, engines: 18603 results in both, 0 disagree; largest relative difference 7.0e-13 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 3.8e-20 of it)
grids: 26 outputs, pass
references: 21 records for 21 outputs with a reference; 21 of them signed off at their present grid (grid sign-offs by role: reviewer 21; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-20T15:43:44Z
$ pytest -q tests/unit/test_kit.py tests/unit/test_gates_real4.py tests/unit/test_real4_real-4a.py tests/unit/test_real4_real-4b.py tests/unit/test_real4_real-4c.py tests/unit/test_real4_real-4d.py tests/unit/test_gates.py
244 passed in 319.40s (0:05:19)
kit pytest exit 0 at 2026-12-20T15:49:18Z
$ sha256sum gold/grid/*.json gold/out/*.html, against the hashes before the fix
grids and pages: 104 files, every hash unchanged
```

## The gate real-4 on a clean clone, a dry run (2026-12-20)

Before the merge of main, so that the gate's problems show early (the
base session for the owner, 2026-12-20): `scripts/clean_clone_gate.sh
real-4` on `c4bb552`, the merged tip of both parts, in slot 1 of the
heavy lock, with a fresh install and fetch in a new folder. The gate's
check "descriptive" pins the counts of all 16 tables (REAL4_COUNTS).
The commits after `c4bb552` change docs, the statement of one decision
and a comment of a spec (sections "tests/defects on the merged tip" to
"The wording of custom:r4c-vs-eot"); every gate runs again on the merged
tip at the package end. The log's own lines and the gate's summary (the
lines of each cell are left out; the full log is build/gates/real-4/
clean-clone.log and clone/gate.log, not in git):

```
start 2026-12-20T15:16:53Z at c4bb5520
$ scripts/clean_clone_gate.sh real-4
heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
repository: /mnt/d/trial_work/specfirst/.git
commit:     c4bb5520c40b704255f8d87c6838c1a475851af2
$ bash env/install.sh
R library matches the lock: 99 packages in /tmp/specfirst-clean-vzqBRU/env/r-lib
python lock: 24 packages pinned, 0 differ
R lock: 99 packages pinned, 0 differ
system lock: 32 packages recorded, 3 differ
note: system package ca-certificates: installed 20261130ubuntu0.24.04.1, lock has 20260816ubuntu0.24.04.2
note: system package git: installed 1:2.43.0-1ubuntu7.5, lock has 1:2.43.0-1ubuntu7.4
note: system package libssl-dev: installed 3.0.13-0ubuntu3.18, lock has 3.0.13-0ubuntu3.16
heavy lock /run/lock/specfirst-heavy.1.lock: held by the caller (pid 1754); not taken again
...
gate real-4 at commit c4bb5520c40b704255f8d87c6838c1a475851af2 (clean)
...
5012 passed, 109 deselected in 3896.88s (1:04:56)
...
grids: 26 outputs, pass
descriptive: 16 tables built against the CSR; classified differences: 1 reference_error, 1866 rule_choice
...
PASS  environment          0.6 s
PASS  pins                 1.7 s
PASS  lint                 0.1 s
PASS  registry             0.1 s
PASS  unit tests        3898.8 s
PASS  kit                  0.6 s
PASS  P1 determinism     148.6 s
PASS  P2 reproduction      0.7 s
PASS  trace               24.5 s
PASS  results             14.2 s
PASS  descriptive         15.8 s
PASS  cache untouched      0.5 s
PASS  ASCII                0.1 s
GATE real-4: PASS
copied: the clone's build/gates/real-4/ to build/gates/real-4/clone/ here
clone deleted: /tmp/specfirst-clean-vzqBRU
clean-clone exit 0 at 2026-12-20T16:30:12Z
```

The three notes of the system lock are packages of Ubuntu newer than the
lock; `specfirst doctor`, the gate's first check, passes with them. CI
on the tip: `ci` and `reader` succeed on `c4bb552` and on `a1597349`
(read through the GraphQL API: the REST limit of the account was used
up).

## The final review, first pass: the fixes (2026-12-20)

The final fresh-context review (rule R7) read the track's shared code in
four areas at `26c236a5`: R, the reader and the kit; C, the comparison and
the proofs; L, layout and grid; M, methods, results and the build. Verdicts
of the first pass: R pass with conditions (one must fix, R2), C fail (C1 to
C5 must fix), L and M pass with conditions. Their files go into
docs/reports/real-4.review.md verbatim, with the lead reviewer's verdict.
The base session for the owner approved the plan of fixes on 2026-12-20,
with edits to the ADR texts. It ordered every finding fixed on the track,
tests first. The notes M4, M6 and R7 become comment or doc lines; the other
notes wait in the review file. R4 (CLAUDE.md's kit-folder sentence) is the
base session's at the package merge.

Two commits, so the order can be checked: `5e90ee24` holds the plants alone
(tests only, on the code of `26c236a5`), `68ce6549` the code, the ADR texts,
the re-lock and the notes.

| Finding | What changes | Plants |
| --- | --- | --- |
| C1 | csr._pvalue_text_problems: a `below` is "<" before the pattern's smallest number, an `above` ">" before one number, only the pattern's own text around either; a flag's text holds no digit | 7 cases, and the old `<.001` case under its new message; the pilot's forms hold |
| C2 | csr._display_flag: a negation in the flag's sentence fails, by either way | 3 cases (S6), 1 case (S7) |
| C3 | csr.S5_RELATION_WORDS = ("within",): S5 takes an extra relation word only from its own list | sign (4), "less" read as minus, direction (8), comparison ("higher"), every relation word of accepted@1 outside the list on either side (38), and the list itself |
| C4 | csr._woven: a text of the stub begins on the line of its cells | format 1 (2 cases and a control), the wide reader (1 test, 2 plants) |
| C5 | build.in_other_order: keys that are every terms block's own fail | the layout's own sort against ties the CSR breaks otherwise |
| C6 | S6 counts only a cell entry whose flag fires in its own cell (`_Unmarked.fires`); otherwise S7 | 3 cases (S6), 1 test (S7) |
| M1 | results.agreement: a count takes no floor | a count off by one in a cell of scale 2e9 |
| M2 | none (the build gave the counts) | test_build holds the whole engines line and the counts the build gives; the plant build-no-counts in the test |
| R1 | csrparse.printed_text refuses a page with a `<word>` it cannot read; the records re-pinned | 3 cases |
| R2 | gates._descriptive also calls references.checks | a failing references check fails the descriptive check |
| R3 | none (the rule held) | `rows` in two files |
| L1 | layout.problems: a column set's twin of another method fails | 1 case |
| L2 | layout.parse: `labels`, `values`, `order` beside `statistics` fail | 3 cases |
| L3, L4, L5 | none (the rules held) | `extra` beside statistics; a lead row leaves the extra column empty; an item cell under statistics |

ADR-032 gains the amendment of 2026-12-20 ("five proofs narrowed"). ADR-002
gains a paragraph after the final review (M1, M2), and its "three tests pin
it" becomes "its tests are named below". ADR-003 gains a paragraph on its
points 10 and 12 (L2, L1), and ADR-044 one sentence in its item 2 (R1).
These are the texts the base session approved. The S5 list was checked
before it was written. A probe of every quoted footnote of the pilot finds
S5 holding only footnote 5 of Out14-5-01 and of Out14-5-02, each by the one
extra word "within", which states membership there: no sign, direction or
comparison.

The plants on `5e90ee24` (the code of `26c236a5`), by test:

```
$ python -m pytest -q -rf --tb=no <the 12 changed test files>
83 failed, 400 passed in 48.70s
   7 test_csr_pvalue_proof.py::test_a_text_of_display_pvalue_that_is_not_its_meaning_fails
   1 test_csr_pvalue_proof.py::test_an_other_build_by_display_pvalue_that_proves_nothing
   1 test_csr_rows_order.py::test_the_layouts_own_sort_fails_when_the_csr_breaks_ties_otherwise
   6 test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem
   1 test_csr_texts_flag_unmarked.py::test_a_flag_that_fires_in_no_cell_of_its_own_leaves_the_footnote_to_s7
   1 test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise
   1 test_csr_texts_quoted.py::test_a_comparison_word_one_footnote_lacks_fails
   8 test_csr_texts_quoted.py::test_a_direction_word_one_footnote_lacks_fails
   4 test_csr_texts_quoted.py::test_a_sign_word_one_footnote_lacks_fails
  38 test_csr_texts_quoted.py::test_every_relation_word_outside_s5s_list_fails
   1 test_csr_texts_quoted.py::test_less_read_as_minus_one_footnote_lacks_fails
   1 test_csr_texts_quoted.py::test_s5s_own_list_is_the_words_the_pilot_needs
   3 test_csr_wide.py::test_a_word_of_poppler_whose_box_the_reader_cannot_read_refuses_the_page
   1 test_gates_real4.py::test_the_descriptive_check_holds_the_pinned_tables_and_fails_on_planted_defects
   1 test_gates_real4.py::test_the_descriptive_check_holds_the_sign_offs_and_the_change_log
   1 test_layout_kinds.py::test_a_heading_printed_below_its_first_row_on_a_page_of_the_wide_reader
   3 test_layout_kinds.py::test_a_planted_form_of_statistics_as_columns_is_refused
   1 test_layout_kinds.py::test_a_sets_twin_of_another_method_is_refused
   2 test_layout_kinds.py::test_a_stub_text_that_begins_below_its_line_of_cells_on_a_page_of_format_1
   1 test_results_agreement_floor.py::test_a_count_off_by_one_in_a_cell_of_scale_1e9_disagrees
```

The same files on `68ce6549`, and lint:

```
$ python -m pytest -q -rf --tb=no <the 12 changed test files>
483 passed in 51.09s
$ make lint; make ascii
All checks passed!
ASCII check: 2200 files checked, 0 with non-ASCII bytes
```

The findings whose rule held (M2 aside) have tests that pass on both
commits. Each was seen failing on a scratch copy of src/ with its guard
removed, the first pass's own plants (never in the checkout):

```
$ python plants_held.py   (each plant on its own copy of src/)
== control: 23 passed in 4.71s
== rows-in-two-files-taken: 1 failed, 4 passed in 3.29s
    FAILED test_exceptions_parts.py::test_an_entry_for_the_same_thing_in_two_files_fails[rows-first4-second4-CsrError]
== statistics-extra-taken: 1 failed, 16 passed in 3.16s
    FAILED test_layout_kinds.py::test_a_planted_form_of_statistics_as_columns_is_refused[<lambda>-columns: a layout with
== lead-fills-extra: 1 failed in 4.02s
    FAILED test_layout_within_extra.py::test_a_lead_row_leaves_the_extra_column_empty
== item-cell-under-statistics: 1 failed, 16 passed in 3.09s
    FAILED test_layout_kinds.py::test_a_planted_form_of_statistics_as_columns_is_refused[<lambda>-message9]
```

The re-lock after R1. The parser's hash moves in the 21 records of
kit.yaml. gold/references.log.jsonl gains exactly 21 lines, each with the
reason below; gold/signoffs.jsonl keeps its 21 lines:

```
$ specfirst kit lock cdiscpilot01 --references --reason "The final review of real-4, R1: the wide reader refuses a page with a word whose box it cannot read (csrparse.printed_text); no parsed grid changes."
kit cdiscpilot01: Out14-3-01: grid bb796f877f7e -> bb796f877f7e (the grid is unchanged)
kit cdiscpilot01: Out14-3-03: grid eab44485ab6d -> eab44485ab6d (the grid is unchanged)
kit cdiscpilot01: Out14-3-05: grid 3622626110ec -> 3622626110ec (the grid is unchanged)
...
kit cdiscpilot01: Out14-6-02: grid c799a5cf1d6f -> c799a5cf1d6f (the grid is unchanged)
kit cdiscpilot01: Out14-6-03: grid 2574704d3a61 -> 2574704d3a61 (the grid is unchanged)
kit cdiscpilot01: Out14-6-04: grid 8bb56aa28fb7 -> 8bb56aa28fb7 (the grid is unchanged)
kit cdiscpilot01: reference records rewritten from a parse of the fetch cache; 21 changed; a changed grid needs a new sign-off
exit 0
log lines before 36, after 57; sign-off lines 21
appended 21 grid unchanged 21 outputs 21
```

The build and the check in slot 1, on `f852fa32`. That is the tree of
`68ce6549` but for one comment of csr.py and the parametrize of one test,
since the two commits were split from one after the run. Every grid and
page hash is compared with the build at `26c236a5` (the lines of each
cell are left out):

```
$ specfirst build cdiscpilot01
build exit 0 at 2026-12-20T17:23:00Z
$ specfirst check cdiscpilot01
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
trace: complete
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results csr-real-4c, engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results csr-real-4d, engines: 18603 results in both, 0 disagree; largest relative difference 7.0e-13 (allowed 1e-09); 1 near zero within 1e-09 of the scale o...
grids: 26 outputs, pass
references: 21 records for 21 outputs with a reference; 21 of them signed off at their present grid (grid sign-offs by role: reviewer 21; by a person's role:...
check exit 0 at 2026-12-20T17:26:16Z
$ pytest -q tests/unit/test_kit.py test_gates_real4.py test_real4_real-4a.py
  test_real4_real-4b.py test_real4_real-4c.py test_real4_real-4d.py test_gates.py
245 passed in 265.54s (0:04:25)
held job exit 0 at 2026-12-20T17:31:05Z
$ sha256sum gold/grid/*.json gold/out/*.html, against the build at 26c236a5
grids and pages: 104 files, every hash unchanged
```

The unit suite as the gate runs it, on `68ce6549`, under a slot of the
heavy lock (the script keeps the last 40 lines; lines of progress left
out here):

```
start 2026-12-20T17:36:31Z at 68ce6549 0 changed
$ python -m specfirst.resources hold real4-units -- python -m pytest -m "not evidence" -q
...
5101 passed, 109 deselected in 8885.00s (2:28:04)
exit 0 at 2026-12-20T20:05:41Z
```

It ran beside the STRICT run below, so it took longer than the gate's
own run on `c4bb552` (1:04:56); 89 tests more than there.

STRICT tests/defects on `68ce6549`, in slot 1. D17 reads the change log
on its new history (57 lines): its 21 records are unchanged with 0 problems
each, and each of its 12 plants gives 1 problem. D16's 94 pages are
unchanged with 0 problems, and its six plants change 94, 94, 91, 94, 94
and 94 pages, as before the fixes:

```
start 2026-12-20T17:36:31Z at 68ce6549 0 changed
$ python -m specfirst.resources hold real4-defects3 -- env SPECFIRST_STRICT=1 python -m pytest tests/defects -s -q
heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
...
--- D16-completeness
unchanged, CSR Table 14-3.01 (page 49): 196 words in the fields of the parsed grid, 0 problems
... (94 pages unchanged, 0 problems each)
planted, the last column dropped: changes the grid of 94 of 94 pages, seen on 94
planted, a footnote dropped: changes the grid of 91 of 94 pages, seen on 91
...
--- D17-references
unchanged, Out14-1-01: grid 524c38603446, 0 problems
... (21 records unchanged, 0 problems each)
planted, a re-pinned grid without a new sign-off: 1 problems, ...
... (12 plants, 1 problem each)
116 passed in 789.36s (0:13:09)
exit 0 at 2026-12-20T17:50:05Z
```

CI on `26c236a5`, the tip before these commits: `ci` and `reader`
succeed (read through the GraphQL API). CI on the pushed tip is read
after the push and quoted with the second pass.

## The final review, second pass (2026-12-20)

Three fresh reviewers (rule R7) read the fixes of their areas at
`ea1996f5`, each limited to its first pass's findings: whether each is
fixed as this report and the ADR texts say, whether its test fails
without it (they took each fix out of a scratch copy of src/ and ran
the tests against the copy), and what a fix itself brings. Their files
go into docs/reports/real-4.review.md verbatim. Verdicts: M pass (two
notes), R pass (one note), C pass with one condition (C2-1, should fix;
six notes). CI on `ea1996f5`: `ci` and `reader` succeed (read through
the GraphQL API).

The base session ruled for the owner on 2026-12-20:

- C2-1, fixed, failing closed. Since C6 a cell entry of the output whose
  flag fires nowhere left the footnote to S7, which could hold it by
  another output's flag when the entry stood over a p-value the decision
  does not bind (the reviewer's run 7, a toy). Now such an entry bars
  both ways (csr._display_flag); ADR-032's amendment of 2026-12-20 says
  so, in the texts the base session approved. No verdict of the pilot
  changes.
- The notes C2-2 (ADR-003 item 11: each text begun on the row's line),
  C2-3 (two docstrings of csr.py, a comment of a test), M2-1 (the
  comment over results.SCALED, the floor test's docstring), M2-2 (ADR-002
  names the scale 2e9 its test holds; the test renamed
  ..._of_scale_2e9_disagrees) and R2-1 (the gate's comment, and the
  label of its check "descriptive", which the gate prints) are made in
  the code commit. C2-5, C2-7, the other half of M2-2 (no cell of the
  toy build needs the floor: its test changes the rows on their way),
  and D16 and D17, which run in no check of the gate real-4, wait in the
  review file; the gate list of the package end includes a gate that
  runs the whole of tests/defects strictly on the final tip.
- C2-6, rule 4: see "Rule 4: gold's texts against the CSR" below.
- f852fa32, the tree the pilot of the first pass was built from, still
  holds a four-word comment the push range rewrote: it stays unpushed and
  untagged, and no branch is based on it.

Two commits, plants first: `1d2ad622` holds the plant alone (tests only,
on the code of `ea1996f5`), `fa8d2c3a` the code, the ADR texts and the
notes. The plant on `1d2ad622`:

```
$ python -m pytest -q -rf --tb=short tests/unit/test_csr_texts_flag_unmarked.py
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_fires_in_no_cell_of_its_own_bars_both_ways
FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_of_the_output_over_a_p_value_the_decision_does_not_bind_bars_s7
2 failed, 22 passed in 10.32s
```

The same file with the others the base session named, on the tree
committed as `fa8d2c3a` (`1d2ad622` with its 9 files changed), and lint:

```
start 2026-12-20T20:44:52Z at 1d2ad622, 9 changed
$ python -m specfirst.resources hold real4-c21 -- python -m pytest -q -rf --tb=short <every tests/unit/test_csr*.py, test_results_agreement_floor.py, test_gates_real4.py, test_layout_kinds.py>
heavy lock /run/lock/specfirst-heavy.2.lock: taken (slot 2, processors 8-11)
628 passed in 43.04s
exit 0 at 2026-12-20T20:45:51Z
$ make lint; make ascii
All checks passed!
ASCII check: 2200 files checked, 0 with non-ASCII bytes
```

The build and the check in a slot, on `fa8d2c3a` (the lines of each cell
left out). With timings and free space set aside, its 386 lines of
verdicts are those of the check of `f852fa32` (the first pass) but for
the job's name; every grid and page hash is compared with the build at
`26c236a5`:

```
start 2026-12-20T20:46:47Z at fa8d2c3a
$ specfirst build cdiscpilot01
build exit 0 at 2026-12-20T20:48:50Z
$ python -m specfirst.resources hold real4-c21check -- bash check4d-inner.sh
$ specfirst check cdiscpilot01
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
trace: complete
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results csr-real-4c, engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results csr-real-4d, engines: 18603 results in both, 0 disagree; largest relative difference 7.0e-13 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 3.8e-20 of it)
grids: 26 outputs, pass
references: 21 records for 21 outputs with a reference; 21 of them signed off at their present grid (grid sign-offs by role: reviewer 21; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-20T20:52:10Z
$ pytest -q tests/unit/test_kit.py tests/unit/test_gates_real4.py tests/unit/test_real4_real-4a.py tests/unit/test_real4_real-4b.py tests/unit/test_real4_real-4c.py tests/unit/test_real4_real-4d.py tests/unit/test_gates.py
245 passed in 272.61s (0:04:32)
$ make lint; make ascii; python -m specfirst.lessons
held job exit 0 at 2026-12-20T20:56:57Z
$ sha256sum gold/grid/*.json gold/out/*.html, against the hashes at 26c236a5
grids and pages: 104 files, every hash unchanged
```

STRICT tests/defects on `fa8d2c3a`, in slot 3:

```
start 2026-12-20T20:46:47Z at fa8d2c3a 0 changed
$ python -m specfirst.resources hold real4-defects4 -- env SPECFIRST_STRICT=1 python -m pytest tests/defects -s -q
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
116 passed in 830.83s (0:13:50)
exit 0 at 2026-12-20T21:00:55Z
```

### Rule 4: gold's texts against the CSR

The base session's ruling (2026-12-20): gold's texts are the spec the
build prints and come from the kit's documents or our own words, never
from the CSR; the guard of C3 covers what we write about the CSR (code,
comments, tests, reports, ADRs, commit messages, the `texts` entries by
hash), not gold's own texts. Our footnote 5 of 14-5.01 and 14-5.02 is the
SAP's, as the quoted proof requires, and stays.

The test sentences of S5 (test_csr_texts_quoted.py, from `bdaa9d6c`) are
reworded in the code commit into words of their own. Against footnote 5
of 14-5.01 and 14-5.02, as the CSR prints it and as ours prints it (a
script that prints line numbers and counts, no word):

```
$ python fn5check.py tests/unit/test_csr_texts_quoted.py 206 336   (at fa8d2c3a)
footnote 5 words: CSR 14-5.01 14, ours Out14-5-01 17, CSR 14-5.02 14, ours Out14-5-02 17
lines 206-336: 0 with a shared run of two or more (longest 0); 18 with a content word of footnote 5
$ python fn5check.py <the same file at ea1996f5> 206 336
footnote 5 words: CSR 14-5.01 14, ours Out14-5-01 17, CSR 14-5.02 14, ours Out14-5-02 17
  line 212: runs 1, longest 2, content words 4
  line 227: runs 1, longest 2, content words 3
  line 229: runs 1, longest 2, content words 3
  line 254: runs 1, longest 2, content words 3
lines 206-336: 4 with a shared run of two or more (longest 2); 33 with a content word of footnote 5
```

The content words they still share with it are "within", the word S5
tests, and one word of the code's own vocabulary that stands in names
and comments, in no test sentence (lines 206 to 336 hold 10 such lines
when "within" is set aside, all of them code). fn5check.py is a scratch
helper: it reads footnote 5 from the parsed and the built grid and
prints line numbers and counts.

The scan of gold's texts, once for the package, by a script that writes
counts only: every string of the kit's decision records and of the
layouts of the 21 outputs with a reference, against the CSR's text of
the same output (its parsed grid: titles, column labels, the population
line, footnotes, row labels); each run of 4 words or more they share is
sought in the documents the kit pins (sap, dataguide, define-adam,
define-sdtm), with the quoted proof's folding (accepted.typeset_folded),
case and the marks between words set aside. A run in a field the build
does not print is reworded; one in printed text goes to the base session
first, because of the sign-offs.

```
start 2026-12-20T21:13:36Z at 1c40b509
$ python scripts/real4_rule4_scan.py
documents: sap 13169 words, dataguide 1996 words, define-adam 3446 words, define-sdtm 1594 words
gold strings: 4005 of 27 files; 1628 with 4 words or more
built texts: 174391 ; data values: 12140
runs of 4 words or more shared with the CSR's text of the same output, by part:
  title: runs 99, also in a kit document 83, CSR only 16 (of them the table's number alone, a name of the part: 16)
  column label: runs 14, also in a kit document 2, CSR only 12 (of them the table's number alone, a name of the part: 0)
  population: runs 0, also in a kit document 0, CSR only 0 (of them the table's number alone, a name of the part: 0)
  footnote: runs 64, also in a kit document 64, CSR only 0 (of them the table's number alone, a name of the part: 0)
  row label: runs 36, also in a kit document 35, CSR only 1 (of them the table's number alone, a name of the part: 0)
CSR-only runs besides the table's number: 13
  Out14-5-01.yaml; Out14-5-01; columns.extra[0].label; column label; 4 words; field printed; run not in the data; its longest part in a document or the data 2 words (words 3-4, in sap, define-adam)
  Out14-5-01.yaml; Out14-5-01; columns.extra[0].spanner; column label; 5 words; field printed; run not in the data; its longest part in a document or the data 3 words (words 1-3, in sap, define-adam)
  Out14-5-01.yaml; Out14-5-01; columns.extra[1].label; column label; 4 words; field printed; run not in the data; its longest part in a document or the data 2 words (words 3-4, in sap, define-adam)
  Out14-5-01.yaml; Out14-5-01; columns.extra[1].spanner; column label; 5 words; field printed; run not in the data; its longest part in a document or the data 3 words (words 1-3, in sap, define-adam)
  Out14-5-01.yaml; Out14-5-01; columns.labels.Grp_High; column label; 4 words; field printed; run not in the data; its longest part in a document or the data 2 words (words 1-2, in sap, define-adam)
  Out14-5-01.yaml; Out14-5-01; columns.labels.Grp_Low; column label; 4 words; field printed; run not in the data; its longest part in a document or the data 2 words (words 1-2, in sap, define-adam)
  Out14-5-02.yaml; Out14-5-02; columns.extra[0].label; column label; 4 words; field printed; run not in the data; its longest part in a document or the data 2 words (words 3-4, in sap, define-adam)
  Out14-5-02.yaml; Out14-5-02; columns.extra[0].spanner; column label; 5 words; field printed; run not in the data; its longest part in a document or the data 3 words (words 1-3, in sap, define-adam)
  Out14-5-02.yaml; Out14-5-02; columns.extra[1].label; column label; 4 words; field printed; run not in the data; its longest part in a document or the data 2 words (words 3-4, in sap, define-adam)
  Out14-5-02.yaml; Out14-5-02; columns.extra[1].spanner; column label; 5 words; field printed; run not in the data; its longest part in a document or the data 3 words (words 1-3, in sap, define-adam)
  Out14-5-02.yaml; Out14-5-02; columns.labels.Grp_Low; column label; 4 words; field printed; run not in the data; its longest part in a document or the data 2 words (words 1-2, in sap, define-adam)
  Out14-6-01.yaml; Out14-6-01; columns.within[2].label; column label; 5 words; field printed; run not in the data; its longest part in a document or the data 3 words (words 1-3, in sap)
  Out14-7-04.yaml; Out14-7-04; rows[1].rows[0].label; row label; 7 words; field printed; run not in the data; its longest part in a document or the data 3 words (words 3-5, in sap)
runs of 8 words or more: 28
  Out14-1-02.yaml; Out14-1-02; rows[2].section; row label; 8 words; in sap
  Out14-3-01.yaml; Out14-3-01; rows[6].rows[0].label; row label; 8 words; in sap
  Out14-3-03.yaml; Out14-3-03; rows[6].rows[0].label; row label; 8 words; in sap
  Out14-3-05.yaml; Out14-3-05; rows[6].rows[0].label; row label; 8 words; in sap
  csr-real-4a.jsonl; custom:real4a-exposure; citations[6].quote; footnote; 10 words; in sap
  csr-real-4a.jsonl; custom:real4a-footnotes; citations[0].quote; footnote; 10 words; in sap
  csr-real-4a.jsonl; custom:real4a-footnotes; citations[1].quote; footnote; 24 words; in sap
  csr-real-4a.jsonl; custom:real4a-populations; citations[0].quote; footnote; 11 words; in sap
  csr-real-4a.jsonl; custom:real4a-sites; citations[0].quote; footnote; 8 words; in sap
  csr-real-4b.jsonl; custom:r4b-ae-cells; citations[0].quote; footnote; 8 words; in sap
  csr-real-4b.jsonl; custom:r4b-ae-cells; citations[0].quote; footnote; 16 words; in sap
  csr-real-4b.jsonl; custom:r4b-ae-cells; citations[1].quote; footnote; 9 words; in sap
  csr-real-4b.jsonl; custom:r4b-ae-records; citations[2].quote; title; 10 words; in sap, dataguide
  csr-real-4b.jsonl; custom:r4b-footnotes; citations[0].quote; footnote; 9 words; in sap
  csr-real-4c.jsonl; custom:r4c-footnotes; citations[0].quote; footnote; 8 words; in sap
  csr-real-4c.jsonl; custom:r4c-vs-eot; citations[1].quote; footnote; 8 words; in sap
  csr-real-4d.jsonl; custom:r4d-lab-end; citations[1].quote; footnote; 8 words; in sap
  csr-real-4d.jsonl; custom:r4d-lab-end; citations[2].quote; footnote; 13 words; in sap
  csr-real-4d.jsonl; custom:r4d-lab-end; statement; footnote; 8 words; in sap
  efficacy.jsonl; custom:eff-cmh; citations[1].quote; footnote; 13 words; in sap
  efficacy.jsonl; custom:eff-mmrm-records; citations[2].quote; title; 10 words; in sap
  efficacy.jsonl; custom:eff-mmrm-terms; citations[2].quote; footnote; 8 words; in sap
  efficacy.jsonl; custom:eff-mmrm-visit; citations[1].quote; title; 10 words; in sap
  safety.jsonl; pop.safety.rule; citations[0].quote; footnote; 10 words; in sap
  safety.jsonl; tfl.ae.socpt.counts; citations[1].quote; footnote; 9 words; in sap
  safety.jsonl; tfl.output.include; citations[1].quote; title; 9 words; in sap
  safety.jsonl; tfl.output.include; citations[1].quote; title; 10 words; in sap, dataguide
  safety.jsonl; tfl.population; citations[0].quote; title; 9 words; in sap
exit 0 at 2026-12-20T21:13:45Z
```

The one run of the first scan in a field the build does not print, 5
words of the statement of custom:real4a-sites shared with footnote 1 of
14-6.02 and of 14-6.03, is broken by one word in `1c40b509` (text only).
The build and check on it give the same lines of verdicts as on
`fa8d2c3a`, and every grid and page hash unchanged:

```
start 2026-12-20T21:03:44Z at 1c40b509
$ specfirst build cdiscpilot01
build exit 0 at 2026-12-20T21:05:37Z
$ python -m specfirst.resources hold real4-c21check2 -- bash check4d-inner.sh
$ specfirst check cdiscpilot01
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
trace: complete
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results csr-real-4c, engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results csr-real-4d, engines: 18603 results in both, 0 disagree; largest relative difference 7.0e-13 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 3.8e-20 of it)
grids: 26 outputs, pass
references: 21 records for 21 outputs with a reference; 21 of them signed off at their present grid (grid sign-offs by role: reviewer 21; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-20T21:08:44Z
$ pytest -q tests/unit/test_kit.py tests/unit/test_gates_real4.py tests/unit/test_real4_real-4a.py tests/unit/test_real4_real-4b.py tests/unit/test_real4_real-4c.py tests/unit/test_real4_real-4d.py tests/unit/test_gates.py
245 passed in 255.54s (0:04:15)
$ make lint; make ascii; python -m specfirst.lessons
held job exit 0 at 2026-12-20T21:13:15Z
$ sha256sum gold/grid/*.json gold/out/*.html, against the hashes at 26c236a5
grids and pages: 104 files, every hash unchanged
```

The base session's ruling on the 13 runs in printed text (2026-12-20):
they stay. Each is a printed label that the comparison holds to the CSR
(the column labels of Out14-5-01, 6, and of Out14-5-02, 5: the arms'
labels and the labels and spanners of the extra columns of p-values; a
column label of Out14-6-01; a row label of Out14-7-04), short, and made
of words each of which stands in a document of the kit or the data; it
matches the CSR's because the comparison asks that of a reproduction.
The line rule 4 draws for gold is a passage that stands in the CSR alone
(a title's text, a footnote, the population line), and the scan finds
none in what it reads: every footnote's run stands in a document of the
kit, and so does every title's but for the table's own number. (It read
the decision records and the layouts, not gold/events/, where two
footnotes of the CSR alone stand; the lead review's I1, section "The lead
review and its fixes".) The runs of
csr-real-4b.jsonl that the review named (C2-6) are `citations[].quote`
of the SAP, and stand in it; so do all 28 runs of 8 words or more.

The scan is scripts/real4_rule4_scan.py, evidence rather than a checker
(no plant; the base session, 2026-12-20). Its first run, by a scratch
version of the same script on `fa8d2c3a`, before its clean-up, gave the
footnotes 65 runs, 64 in a document of the kit and 1 CSR only: the
statement of custom:real4a-sites, 5 words, a field the build does not
print; that is the run `1c40b509` breaks.

## The lead review and its fixes (2026-12-20)

The lead reviewer, a fresh-context agent (rule R7), read the package at
`ca4e3875`, the work of the two passes of the areas and this report, and
wrote docs/reports/real-4.review.md (`865755ea`): its findings I1 to
I12, the seven area files of the two passes copied whole (six lines
withheld under rule 4, each with a placeholder), and its verdict: pass
with conditions, not ready to merge into main until I1, I2, I3 and I5
are fixed; I4 should be fixed with them; I6 to I12 are notes. Before the
commit the file was searched: the tree scan finds no CSR-only run of 4
words in it, and no line holds the earlier fragment. CI on
`ca4e3875`, read through the GraphQL API (the REST limit is shared):

```
$ gh api graphql -f query=<the check suites of the commit> -f sha=ca4e38750e108c9800befa22286180033059ef0a   (scratch ci.sh)
ca4e3875
reader run 50681143661: COMPLETED SUCCESS
ci run 50681143674: COMPLETED SUCCESS
```

The base session ruled for the owner on 2026-12-20:

- I5: the recomputation keeps ADR-021's scope (decision 2, the owner's
  answer to Q1): the kit's three reporting events, 69 analyses; the
  report names each result set it leaves out with its number of
  analyses; a BACKLOG record for real-4's four events; the gates real-3,
  issue-29 and issue-31 join the package end's, and the review page of
  issue #31 is measured.
- I2: the sentences reworded into invented words, the tests seen failing
  on their plants again; public history is not rewritten (the owner's
  call, which the base session puts to the owner).
- I3: approved, text only. I4: the texts the base session approved (text
  1 with an edit), text only.
- I1: option (a), with the owner's say before the merge into main: the
  two footnotes stay, the one exception to rule 4's line for gold (below).
  No proof kind is added: a proof whose only job is to accept unsourced
  words would weaken the check, which ADR-032 avoids on purpose. If the
  owner wants our own words, an amendment of ADR-032 and accepted@2 come
  first, tests first. SME-128 keeps its ruling.
- The scan is made complete (`--tree`, every tracked text file), and its
  findings ruled: a passage that stands in the CSR alone is reworded in
  code, tests, docs and reports and comes to the base session in gold;
  labels that gold prints and the comparison holds, the tests that pin
  them and generic forms stay, counted below without words. The places
  from before the package change on no track (rule R9; frozen versions,
  evidence, files bound by hash); those on main that can move are the
  base session's, after the owner's answer on rule 4.
- I6 to I12 wait in the review file. I8: the CI results here show their
  command.

### I5: the recomputation keeps its scope

`generate.COVERED_EVENTS` names the pilot's three events;
`generate.covered_results` refuses a scope that names an event the kit
lacks, and a kit it does not name is covered whole. The four events of
real-4 are left out, each named with its number of analyses in plan.json
("left_out"), README.txt, the generator's output and compare.py's report.
`run.analysis_numbers` reads the covered analyses only.
`gates.RECOMPUTE_ANALYSES` stays 69. standard/BACKLOG.yaml:
i29.recompute-real4 (waits for the owner's answer on the scope): the 145
analyses of real-4's four events, which read ADCM and ADVSEOT, datasets
of our own the reference ADaM lacks. The plants (`30fdba55`, tests only),
then the fix (`9723de09`):

```
start 2026-12-20T22:15:14Z at 865755ea
$ python -m pytest -q -rf --tb=line tests/unit/test_recompute.py
E   AttributeError: module 'specfirst.recompute.generate' has no attribute 'COVERED_EVENTS'
/mnt/d/trial_work/specfirst-real4/tests/unit/test_recompute.py:482: AttributeError: module 'specfirst.recompute.generate' has no attribute 'COVERED_EVENTS'
E   AttributeError: module 'specfirst.recompute.generate' has no attribute 'covered_results'
/mnt/d/trial_work/specfirst-real4/tests/unit/test_recompute.py:490: AttributeError: module 'specfirst.recompute.generate' has no attribute 'covered_results'
E   KeyError: 'left_out'
/mnt/d/trial_work/specfirst-real4/tests/unit/test_recompute.py:516: KeyError: 'left_out'
=========================== short test summary info ============================
FAILED tests/unit/test_recompute.py::test_the_pilot_recomputes_its_three_reporting_events_only
FAILED tests/unit/test_recompute.py::test_a_scope_that_names_an_event_the_kit_lacks_is_refused
FAILED tests/unit/test_recompute.py::test_a_kit_the_scope_does_not_name_is_covered_whole
FAILED tests/unit/test_recompute.py::test_compare_names_the_events_left_out
4 failed, 16 passed in 9.08s
```

```
start 2026-12-20T22:16:04Z at 30fdba55
$ python -m pytest -q -rf --tb=line tests/unit/test_recompute.py tests/unit/test_gates*.py
...............................................................          [100%]
63 passed in 12.65s
```

The recomputation on the pilot's build and the review page of issue #31,
in a slot (the lines of each reproduced analysis left out):

```
start 2026-12-20T22:19:18Z at 9723de09
$ python -m specfirst.resources hold real4-i5rc -- bash rc_inner.sh
heavy lock /run/lock/specfirst-heavy.2.lock: taken (slot 2, processors 8-11)
$ specfirst recompute cdiscpilot01
recompute cdiscpilot01: 69 scripts of 69 analyses written to /mnt/d/trial_work/specfirst-real4/build/recompute/cdiscpilot01/bundle
recompute cdiscpilot01: left out: csr-real-4a, 79 analyses: not in the recomputation's scope, the kit's three reporting events of ADR-021, decision 2 (BACKLOG i29.recompute-real4)
recompute cdiscpilot01: left out: csr-real-4b, 22 analyses: not in the recomputation's scope, the kit's three reporting events of ADR-021, decision 2 (BACKLOG i29.recompute-real4)
recompute cdiscpilot01: left out: csr-real-4c, 11 analyses: not in the recomputation's scope, the kit's three reporting events of ADR-021, decision 2 (BACKLOG i29.recompute-real4)
recompute cdiscpilot01: left out: csr-real-4d, 33 analyses: not in the recomputation's scope, the kit's three reporting events of ADR-021, decision 2 (BACKLOG i29.recompute-real4)
cdiscpilot01: 69 analyses: reproduced 69
left out: csr-real-4a, 79 analyses: not in the recomputation's scope, the kit's three reporting events of ADR-021, decision 2 (BACKLOG i29.recompute-real4)
left out: csr-real-4b, 22 analyses: not in the recomputation's scope, the kit's three reporting events of ADR-021, decision 2 (BACKLOG i29.recompute-real4)
left out: csr-real-4c, 11 analyses: not in the recomputation's scope, the kit's three reporting events of ADR-021, decision 2 (BACKLOG i29.recompute-real4)
left out: csr-real-4d, 33 analyses: not in the recomputation's scope, the kit's three reporting events of ADR-021, decision 2 (BACKLOG i29.recompute-real4)
E24 CSR 14-2.01 (demographics): not built as a CSR table (real-4); covered in part: its rows of age, age group, sex, race and height are recomputed by the demographics analyses of CDISC's example (Out14-1-1), on the safety population and race by another grouping; its ITT population and its rows of MMSE, duration of disease, education, weight and BMI are not
E25 CSR 14-5.01 (adverse events by organ class and term): not built as a CSR table (real-4); its content is recomputed by the analyses of CDISC's example Out14-3-2-1, on ADAE (AESOC, equal to AEBODSYS on every record)
E26 CSR 14-6.06 (Hy's law shifts, CMH): not built: no ARS analysis in the kit (real-5); its method, test.cmh, is recomputed for CSR 14-3.13
static check: 69 of 69 scripts pass it (imports, calls, reads, texts and numbers; ADR-021, decision 5)
recompute cdiscpilot01: PASS
recompute exit 0 at 2026-12-20T22:20:05Z
$ specfirst view cdiscpilot01
Out14-6-02: 302 printed numbers; 302 open a panel; 302 reach SDTM; 302 reach a citation or a house default; 302 draw every decision behind them
Out14-6-03: 303 printed numbers; 303 open a panel; 303 reach SDTM; 303 reach a citation or a house default; 303 draw every decision behind them
Out14-6-04: 3615 printed numbers; 3615 open a panel; 3615 reach SDTM; 3615 reach a citation or a house default; 3615 draw every decision behind them
sheet: 15 catalog entry, 3 kit binding, 26 layout, 124 record; 124 of 124 records listed
view cdiscpilot01: /mnt/d/trial_work/specfirst-real4/build/kits/cdiscpilot01/viewer/index.html (16092776 bytes), 208 analyses, 14308 cells with a panel, 168 lines on the sheet; 0 problems
view exit 0 at 2026-12-20T22:20:19Z
review page bytes: 16092776
held job exit 0 at 2026-12-20T22:20:19Z
```

The review page has 16,092,776 bytes with real-4's outputs, 14,308 cells with a panel and no problem; the check
"review" of the gate issue-31 holds what the page shows, not its size.

### I2: the flag tests in invented words

`FLAG` of tests/unit/test_csr_texts_flag.py and the sentences built on it
held the last sentence of a CSR footnote, in runs of 4 to 13 words; they,
the negation case of test_csr_texts_flag_unmarked.py and ADR-032's
example in its point on the flag are reworded (`0071556b`; the example
again in `4d08264f`, as the base session asked: an invented one, which
shares 1 word at most with the footnote). Each case is the case it was.
The tests, then each guard of the flag's sentence taken out of a scratch
copy of src/ in turn (csr._display_flag):

```
start 2026-12-20T22:23:15Z at 9723de09, 3 files changed
$ python -m pytest -q -rf --tb=short tests/unit/test_csr_texts_flag.py tests/unit/test_csr_texts_flag_unmarked.py
....................................................                     [100%]
52 passed in 11.06s
$ python scripts/real4_rule4_scan.py --tree tests/unit/test_csr_texts_flag.py tests/unit/test_csr_texts_flag_unmarked.py docs/decisions/ADR-032.md
CSR texts: 2213 of 21 tables; documents: sap 13169 words, dataguide 1996 words, define-adam 3446 words, define-sdtm 1594 words
files read: 3; runs of 4 words or more shared with a text of the CSR, by area:
  docs: runs 11, also in a kit document 1, in the kit's data 0, the table's number alone 10, CSR only 0
CSR-only runs: 0
start 2026-12-20T22:23:58Z
$ python i2_plants.py   (a scratch copy of src/ per plant; the two flag test files)
== control: 52 passed in 9.07s
== negation-taken: 4 failed, 48 passed in 9.11s
    FAILED test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments4-the CSR's last sentence holds a negation]
    FAILED test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments5-the CSR's last sentence holds a negation]
    FAILED test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments6-the CSR's last sentence holds a negation]
    FAILED test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments17-the CSR's last sentence holds a negation]
== fact-besides-taken: 1 failed, 51 passed in 9.10s
    FAILED test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments12-holds a fact besides its number (analysis_set)]
== second-number-taken: 1 failed, 51 passed in 9.21s
    FAILED test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments10-holds one number, not 2]
== relation-taken: 1 failed, 51 passed in 9.06s
    FAILED test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments11-no relation of below]
== flag-number-taken: 2 failed, 50 passed in 9.30s
    FAILED test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments0-no flag of a cell entry]
    FAILED test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments14-no flag of a cell entry]
== flag-text-taken: 4 failed, 48 passed in 9.02s
    FAILED test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments1-names no flag's text]
    FAILED test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments2-names no flag's text]
    FAILED test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem[arguments3-names no flag's text]
    FAILED test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise[arguments15-names no flag's text]
```

```
$ python adr_ex.py
ADR-032's example (7 words) against footnote 4 of 14-5.01 (33 words): longest shared run 1 words
```

### I3 and I4: SME-117 and the two end-of-treatment records

I3 (`3916bbff`): SME-117's bullet of the vital signs says what the record
says. I4 (`8c5d5ab8`): in define-adam, AENTMTFL of ADLBC and ADLBH has a
comment that opens with a description (the last observed value of the
treatment phase) and then gives a rule (the record of Visit 12 whatever
its value or, for a subject who discontinues before Visit 12, the last
assessment); neither record cites the variable's label. custom:r4c-vs-eot
(the vital signs) reads the description, custom:r4d-lab-end (the
laboratory tables) the rule, which the pilot's own laboratory records
follow; the two part where the record of Week 24 has no value. Both
statements, SME-117's two bullets and the comment of
gold/adam/advseot.yaml say so, each (Recommended, pending SME review).
Text only: the edit's script held every other field of every record and
the serialization of every line, and every grid and page hash is
unchanged (the build and check below). The section "The wording of
custom:r4c-vs-eot" stays as the record of its day.

### I1: two footnotes, the one exception to rule 4's line for gold

Two footnotes of the event csr-real-4d stand in gold as the CSR prints
them: Fn_LB_Pct, footnote 1 of 14-6.02 and of 14-6.03, printed in
Out14-6-02 and Out14-6-03, and Fn_LB_Shift, footnote 1 of 14-6.04,
printed in Out14-6-04. Each states what a table's numbers are of, which
the reproduction must print and no kit document states:

```
$ python fn_docs.py
Fn_LB_Pct: 31 words; longest run in each kit document: sap 9, dataguide 4, define-adam 6, define-sdtm 2
Fn_LB_Shift: 21 words; longest run in each kit document: sap 3, dataguide 4, define-adam 2, define-sdtm 2
```

Neither route of the base session's ruling holds another text (counts
from accepted.facts, accepted.verdict and csr.QUOTED_FACTS, no words):

- Fn_LB_Pct holds the facts marker, mark and negation. The notes of SAP
  templates 16 and 17 (pages 35 and 36, 33 and 36 words) stand on their
  pages and hold marker and mark: the verdict differs in mark and
  negation, and the quoted proof (S4) holds only footnotes that differ in
  their words alone. Fn_LB_Shift holds marker and negation; template
  18's one note (page 37, 16 words) is an instruction to the programmer
  that holds numbers: the verdict differs in number, mark and negation,
  and a note with a number keeps the catalogue's rules.
- Neither footnote holds a fact the catalogue's footnote_reworded can
  hold (an analysis set, a method, an arm, a dose or a number), so no
  wording of our own is accepted.

So they stay (option (a)), recorded here, in the state file and in
BACKLOG i43.text-the-csr-lacks (`4a00f9b8`), as cases whose CSR words gold
drops once there is a way to hold our own words. Their agreement with the
CSR proves nothing about the reproduction: gold took their words from the
CSR. The owner has the say before the merge into main.

The section "Rule 4: gold's texts against the CSR" above said the scan
found no passage of the CSR alone in gold. That held for what it read,
the decision records and the layouts, not for gold: the footnotes and
labels of the four real-4 events stand in gold/events/, which it did not
read (lesson 267). The tree scan below reads them.

### The scan of the whole tree

`scripts/real4_rule4_scan.py --tree` (`24e1497d`) reads every tracked
text file of the checkout, gold's events and ADaM specs among them, each
as one run of words, against the CSR's text of every output with a
reference, and counts each run of 4 words or more it shares with one text
of the CSR: also in a kit document, in a value of the kit's data, the
table's number alone, or the CSR's only, listed by file and line. On the
tip of the fixes:

```
start 2026-12-20T22:48:10Z at 4a00f9b8
$ python scripts/real4_rule4_scan.py --tree
CSR texts: 2213 of 21 tables; documents: sap 13169 words, dataguide 1996 words, define-adam 3446 words, define-sdtm 1594 words
files read: 2202; runs of 4 words or more shared with a text of the CSR, by area:
  .github: runs 1, also in a kit document 1, in the kit's data 0, the table's number alone 0, CSR only 0
  docs: runs 1401, also in a kit document 686, in the kit's data 0, the table's number alone 655, CSR only 60
  evidence: runs 7, also in a kit document 1, in the kit's data 0, the table's number alone 6, CSR only 0
  kits: runs 850, also in a kit document 444, in the kit's data 0, the table's number alone 349, CSR only 57
  skills: runs 70, also in a kit document 58, in the kit's data 0, the table's number alone 10, CSR only 2
  src: runs 1882, also in a kit document 1755, in the kit's data 0, the table's number alone 61, CSR only 66
  standard: runs 835, also in a kit document 673, in the kit's data 0, the table's number alone 139, CSR only 23
  tests: runs 133, also in a kit document 83, in the kit's data 5, the table's number alone 26, CSR only 19
  top level: runs 47, also in a kit document 35, in the kit's data 0, the table's number alone 9, CSR only 3
CSR-only runs: 230
(the 230 places, one line each, are cut here; they are sorted below)
exit 0
```

The CSR-only places, sorted as the base session ruled:

- On lines the package added (`5da260d..HEAD`; the split is the scan's
  `--since 5da260d`, section "The delta review's notes"): 66.
  - I1's two footnotes, the one exception (above), 2: kits/cdiscpilot01/gold/events/csr-real-4d.json 4826, 4830.
  - labels that gold prints and the comparison holds (they stay), 48: kits/cdiscpilot01/gold/events/csr-real-4a.json 4603; kits/cdiscpilot01/gold/events/csr-real-4b.json 30, 36, 48, 54, 66, 72, 100, 106, 118, 124, 136, 142, 674, 697, 758, 786, 857, 890, 956, 979, 1040, 1068, 1139, 1172, 1382, 1456; kits/cdiscpilot01/gold/events/csr-real-4c.json 1097, 1155; kits/cdiscpilot01/gold/events/csr-real-4d.json 1976, 3182, 3410; kits/cdiscpilot01/gold/exceptions/csr-real-4b.yaml 5270, 5274; kits/cdiscpilot01/gold/layout/Out14-5-01.yaml 32, 33, 35, 36; kits/cdiscpilot01/gold/layout/Out14-5-02.yaml 32, 33, 35, 36; kits/cdiscpilot01/gold/layout/Out14-6-01.yaml 33; kits/cdiscpilot01/gold/layout/Out14-7-04.yaml 41.
  - Fn_DEM_1, a run of 5 words, 4 of them in the SAP, not a passage (it stays), 1: kits/cdiscpilot01/gold/events/csr-real-4a.json 4450.
  - tests that pin a label gold prints (they stay), 6: tests/unit/test_real4_real-4b.py 112, 323, 378; tests/unit/test_real4_real-4d.py 66, 76, 308.
  - the generic page-header form "Page k of n" (it stays; csrparse.py is not touched), 9: docs/decisions/ADR-044.md 385, 392; src/specfirst/machine/csrparse.py 796; tests/unit/test_csr_wide.py 178, 235, 340, 440, 504.
- On lines from before the package: 164, by folder: PLAN.md 3, docs/decisions 2, docs/reports 9, docs/reports (gate logs) 46, docs/state 1, kits/cdiscpilot01 6, skills/tfl-demographics 2, src/specfirst 65, standard/catalog@1 3, standard/catalog@2 6, standard/catalog@3 6, standard/catalog@4 5, standard/houses 3, tests/unit 7.

The 46 places of the gate logs are one string: the ID of an alternative
of the catalog entry ae.teae.start (catalog@1 to @4, frozen), the
standard wording of a rule of when an adverse event starts, which
main's generator gates print in their planted defects and the gates
std-2c1, std-2c2 and std-2d in their migration lines. No real-4 code
prints it, and no check prints a text of the CSR into a log; they are
counted and stay (the base session, 2026-12-20).

### The checks before the push

The build and `specfirst check cdiscpilot01` on `4a00f9b8`, the kit's
tests and the light set in the same slot, then the hashes of the 104
grids and pages against those of `26c236a5` (the lines of `grep -E` for
the verdicts; every other line is equal to the check of the section
"The final review, second pass" but for the free memory and the counts
of files and lessons):

```
start 2026-12-20T22:35:25Z at 4a00f9b8
$ specfirst build cdiscpilot01
build exit 0 at 2026-12-20T22:38:04Z
$ python -m specfirst.resources hold real4-icheck -- bash check4d-inner.sh
$ specfirst check cdiscpilot01
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
trace: complete
  explained:   1 reference_error, proof between_equal_values
  explained:   1 reference_error, proof no_alternative
  explained:   1 reference_error, proof no_records
  explained:  22 reference_error, proof value_of_other_result
  explained:   1 reference_error, proof between_equal_values
  explained:   1 reference_error, proof no_alternative
  explained:   1 reference_error, proof no_records
  explained:  22 reference_error, proof value_of_other_result
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results csr-real-4c, engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results csr-real-4d, engines: 18603 results in both, 0 disagree; largest relative difference 7.0e-13 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 3.8e-20 of it)
  14 cells differ by a result classed reference_error
  1 cells differ by a result classed reference_error
  63 cells differ by a result classed reference_error
  63 cells differ by a result classed reference_error
  footnote 1: differs (method) (reference_error)
  counted apart: 1 cells of the line of counts as the CSR printed them (as_printed): the count is ours, its text a typing error of the CSR
  counted apart: 1 cells at a half in floating error (half_in_floating_error): the value is ours, the CSR's text that of the value at 12 significant digits
grids: 26 outputs, pass
references: 21 records for 21 outputs with a reference; 21 of them signed off at their present grid (grid sign-offs by role: reviewer 21; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-20T22:41:59Z
$ pytest -q tests/unit/test_kit.py tests/unit/test_gates_real4.py tests/unit/test_real4_real-4a.py tests/unit/test_real4_real-4b.py tests/unit/test_real4_real-4c.py tests/unit/test_real4_real-4d.py tests/unit/test_gates.py
245 passed in 324.82s (0:05:24)
kit pytest exit 0 at 2026-12-20T22:47:28Z
$ make lint; make ascii; python -m specfirst.lessons
All checks passed!
ASCII check: 2202 files checked, 0 with non-ASCII bytes
lessons: 268 rows, numbered 1 to 268
held job exit 0 at 2026-12-20T22:47:44Z
$ sha256sum gold/grid/*.json gold/out/*.html, against the hashes at 26c236a5
grids and pages: 104 files, every hash unchanged
```

STRICT tests/defects in a second slot:

```
start 2026-12-20T22:35:24Z at 4a00f9b8 0 changed
$ python -m specfirst.resources hold real4-defects5 -- env SPECFIRST_STRICT=1 python -m pytest tests/defects -s -q
116 passed in 965.09s (0:16:05)
exit 0 at 2026-12-20T22:52:02Z
```

The changed test files:

```
start 2026-12-20T22:49:13Z at 4a00f9b8
$ python -m pytest -q -rf --tb=short tests/unit/test_recompute.py tests/unit/test_gates*.py tests/unit/test_csr_texts_flag.py tests/unit/test_csr_texts_flag_unmarked.py tests/unit/test_versions.py
........................................................................ [ 53%]
..............................................................           [100%]
134 passed in 70.73s (0:01:10)
exit 0
```

pushcheck, and the searches over the commits not yet pushed: the
earlier fragment (its 3 lines are context lines of neighbouring
records in the diff of `8c5d5ab8`, the SAP's phrase quoted in
`citations[].quote`), and the scan of the lines the range adds and of
its commit messages:

```
start 2026-12-20T22:50:40Z at 4a00f9b8; 9 commits in origin/track/real4..HEAD
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 148 commits, 512 files, 53818 lines scanned; 0 findings
$ git log -p origin/track/real4..HEAD | grep -ciE "<the earlier fragment>"
3
$ git log -p origin/track/real4..HEAD | grep "^+" | python scripts/real4_rule4_scan.py --tree -   (the lines the range adds)
files read: 1; runs of 4 words or more shared with a text of the CSR, by area:
  standard input: runs 11, also in a kit document 9, in the kit's data 0, the table's number alone 2, CSR only 0
CSR-only runs: 0

$ git log --format=%B origin/track/real4..HEAD | python scripts/real4_rule4_scan.py --tree -   (the commit messages)
files read: 1; runs of 4 words or more shared with a text of the CSR, by area:
CSR-only runs: 0
```

## The delta review's notes (2026-12-20)

The delta review at `85d8c490` (docs/reports/real-4.review.md, section
"Delta review at 85d8c490", `03cc5057`), by a fresh-context reviewer:
pass; I1 to I5 fixed as ruled, the tree scan reproduced; notes D1 to D5,
none must-fix. They are taken up here, text and evidence only:

- D1: the E28 paragraph points to I4's fix, and the section "The wording
  of custom:r4c-vs-eot" says in a parenthesis that the record cites the
  description that opens the Define-XML's comment, not the label, and
  points to the same fix; both stay records of their day.
- D2 (R8): the scan block of the section "The scan of the whole tree"
  marks where its listed places are cut; the split of the places into
  those on lines the package added and those from before, by folder, is
  the scan's own (`--since REV`, scripts/real4_rule4_scan.py); the
  outputs behind I1's bullets on the SAP's templates and behind I4's
  "every other field held" stand below.
- D3: lesson 267 says the two footnotes stand in gold/events/ (they
  still do); docs/state/real4.md names Fn_DEM_1 among the 66 places.
- D4: BACKLOG i43.text-the-csr-lacks waits also for the owner's say on
  I1.
- D5: the help of `specfirst recompute` and the docstring of
  src/specfirst/recompute/generate.py name the scope and `left_out`.
  CLAUDE.md's line on the recomputation is the base session's, at the
  package merge.

The scan with the split, the facts behind I1's bullets (by name; no
words), and the scan of what this change adds:

```
start 2026-12-21T00:51:16Z at 03cc5057, 7 changed
$ python scripts/real4_rule4_scan.py --tree --since 5da260d
CSR texts: 2213 of 21 tables; documents: sap 13169 words, dataguide 1996 words, define-adam 3446 words, define-sdtm 1594 words
files read: 2202; runs of 4 words or more shared with a text of the CSR, by area:
  .github: runs 1, also in a kit document 1, in the kit's data 0, the table's number alone 0, CSR only 0
  docs: runs 1401, also in a kit document 686, in the kit's data 0, the table's number alone 655, CSR only 60
  evidence: runs 7, also in a kit document 1, in the kit's data 0, the table's number alone 6, CSR only 0
  kits: runs 850, also in a kit document 444, in the kit's data 0, the table's number alone 349, CSR only 57
  skills: runs 70, also in a kit document 58, in the kit's data 0, the table's number alone 10, CSR only 2
  src: runs 1882, also in a kit document 1755, in the kit's data 0, the table's number alone 61, CSR only 66
  standard: runs 835, also in a kit document 673, in the kit's data 0, the table's number alone 139, CSR only 23
  tests: runs 133, also in a kit document 83, in the kit's data 5, the table's number alone 26, CSR only 19
  top level: runs 47, also in a kit document 35, in the kit's data 0, the table's number alone 9, CSR only 3
CSR-only runs: 230
on lines added since 5da260d: 66; from before it: 164, by folder: PLAN.md 3, docs/decisions 2, docs/reports 9, docs/reports (gate logs) 46, docs/state 1, kits/cdiscpilot01 6, skills/tfl-demographics 2, src/specfirst 65, standard/catalog@1 3, standard/catalog@2 6, standard/catalog@3 6, standard/catalog@4 5, standard/houses 3, tests/unit 7
(the 230 places, one line each, are cut here: 66 marked added since 5da260d)
exit 0
$ python i1_routes.py   (scratch: the facts each footnote and each template note holds, by name; whether each note stands on its page; the verdict)
14-6.02 footnotes: 1 ; fn[0] words 28 ; facts held (names): ['mark', 'marker', 'negation']
14-6.03 footnotes: 1 ; fn[0] words 28 ; facts held (names): ['mark', 'marker', 'negation']
14-6.04 footnotes: 1 ; fn[0] words 20 ; facts held (names): ['marker', 'negation']
14-6.02 fn[0] == 14-6.03 fn[0]: True
T16 (SAP page 35) note words 33 ; facts held: ['mark', 'marker']
   stands on its page: True
T17 (SAP page 36) note words 36 ; facts held: ['mark', 'marker']
   stands on its page: True
T18 (SAP page 37) note words 16 ; facts held: ['mark', 'marker', 'number']
   stands on its page: True
14-6.02 vs T16 (SAP page 35): verdict differs, differing facts ['mark', 'negation'], QUOTED_FACTS held []
14-6.03 vs T17 (SAP page 36): verdict differs, differing facts ['mark', 'negation'], QUOTED_FACTS held []
14-6.04 vs T18 (SAP page 37): verdict differs, differing facts ['number', 'mark', 'negation'], QUOTED_FACTS held ['number']
exit 0
$ python scripts/real4_rule4_scan.py --tree <the 7 changed files>
files read: 7; runs of 4 words or more shared with a text of the CSR, by area:
  docs: runs 103, also in a kit document 14, in the kit's data 0, the table's number alone 89, CSR only 0
  standard: runs 5, also in a kit document 4, in the kit's data 0, the table's number alone 1, CSR only 0
CSR-only runs: 0

$ git diff | grep "^+" | python scripts/real4_rule4_scan.py --tree -
files read: 1; runs of 4 words or more shared with a text of the CSR, by area:
CSR-only runs: 0
```

I4's edit, field by field (`git show` of the two files before and after
`8c5d5ab8`):

```
$ python i4_fields.py   (scratch: each record of the two files at 8c5d5ab8^ and 8c5d5ab8, field by field)
csr-real-4c.jsonl: 9 records, every line as json.dumps writes it; changed: custom:r4c-vs-eot (statement)
csr-real-4d.jsonl: 13 records, every line as json.dumps writes it; changed: custom:r4d-lab-end (statement)
exit 0
```

The light set:

```
start 2026-12-21T00:49:18Z at 03cc5057, 7 changed
$ make lint; make ascii; python -m specfirst.lessons
All checks passed!
ASCII check: 2202 files checked, 0 with non-ASCII bytes
lessons: 268 rows, numbered 1 to 268
$ python -c "...backlog.problems(Path(.))"
0 BACKLOG problems
$ python -m pytest -q -p no:cacheprovider tests/unit/test_recompute.py tests/unit/test_versions.py tests/unit/test_lessons.py
...........................................................              [100%]
59 passed in 69.14s (0:01:09)
exit 0
```

## The merge of main f5ccd41f (2026-12-21)

On the base session's word that catalog-4d2 is on main, main `f5ccd41f`
was merged into `track/real4` as `28dd692d` (parents `c6f2778b` and
`f5ccd41f`). Since `5da260d` main brings fix-1 (issues #59, #61, #62 and
#63), catalog-4d1 and 4d1b (code on the version-3 slice; the rebuild
passes the planned arms' warnings), read-3c (#70), ops-2 (the waiters of
the heavy lock in order; ADR-034, third amendment), ADR-050, and
catalog-4d2: the slice and the pilot on catalog@4 and open-default@4
(kit.yaml `standard`), where a record without a review is proposed; the
stamp of unconfirmed decisions on each grid they reach; `--allow-proposed`
on every build of the pilot; D18; the planned arms' warnings and the arm
map of the column labels (`build.arm_map`); lessons 240 to 246.

Four files conflicted, and each keeps both sides:

- src/specfirst/machine/build.py: `run_own_project` (real-4) and
  `strict_failure` (4d2); `document_pages` and `arm_map`; `csr_against`
  takes `order`, `pages` and `kit_cells` (real-4) and `arms` (4d2), and
  hands `arms` to `csr.compare`. Where two grids are compared the stamp
  is left out: `display_problems` (main's fix A of 4d2) and
  `csr.compare` (already so here).
- tests/defects/test_defects.py: the imports of both; the efficacy
  loaders read the text exceptions through `kitexceptions` (real-4) and
  take the arm map (4d2).
- standard/BACKLOG.yaml: main's records first, then real-4's.
  i32.engine-floor-generator is open now: it waited for catalog-4d2's
  rewrite of gen.gold and gen.kits, which is on main.
- docs/lessons.md: main's 240 to 246 first; this work's rows follow as
  247 to 275, each number plus 7, and the one cross-reference among them
  (lessons 250 and 253, now 257 and 260) follows. The tool on the
  conflicted rows put back in order before the renumbering:

```
$ python -m specfirst.lessons
lessons: line 253: lesson 240 is on line 246 already; renumber the later one
lessons: line 254: lesson 241 is on line 247 already; renumber the later one
lessons: line 255: lesson 242 is on line 248 already; renumber the later one
lessons: line 256: lesson 243 is on line 249 already; renumber the later one
lessons: line 257: lesson 244 is on line 250 already; renumber the later one
lessons: line 258: lesson 245 is on line 251 already; renumber the later one
lessons: line 259: lesson 246 is on line 252 already; renumber the later one
$ python -m specfirst.lessons --against origin/main
lessons: line 253: lesson 240 is on line 246 already; renumber the later one
lessons: line 254: lesson 241 is on line 247 already; renumber the later one
lessons: line 255: lesson 242 is on line 248 already; renumber the later one
lessons: line 256: lesson 243 is on line 249 already; renumber the later one
lessons: line 257: lesson 244 is on line 250 already; renumber the later one
lessons: line 258: lesson 245 is on line 251 already; renumber the later one
lessons: line 259: lesson 246 is on line 252 already; renumber the later one
lessons: lesson 240 is on origin/main already (found in catalog-4); renumber to 247
lessons: lesson 241 is on origin/main already (found in catalog-4); renumber to 248
lessons: lesson 242 is on origin/main already (found in read-3c, read-2a's kept dry run made again); renumber to 249
lessons: lesson 243 is on origin/main already (found in read-3c, review pass 1 (R3C-1)); renumber to 250
lessons: lesson 244 is on origin/main already (found in ops-2 (ADR-034, third amendment)); renumber to 251
lessons: lesson 245 is on origin/main already (found in catalog-4d, part 4d2); renumber to 252
lessons: lesson 246 is on origin/main already (found in catalog-4d, part 4d2); renumber to 253
lessons: lesson 247 then follows as 254
lessons: lesson 248 then follows as 255
lessons: lesson 249 then follows as 256
lessons: lesson 250 then follows as 257
lessons: lesson 251 then follows as 258
lessons: lesson 252 then follows as 259
lessons: lesson 253 then follows as 260
lessons: lesson 254 then follows as 261
lessons: lesson 255 then follows as 262
lessons: lesson 256 then follows as 263
lessons: lesson 257 then follows as 264
lessons: lesson 258 then follows as 265
lessons: lesson 259 then follows as 266
lessons: lesson 260 then follows as 267
lessons: lesson 261 then follows as 268
lessons: lesson 262 then follows as 269
lessons: lesson 263 then follows as 270
lessons: lesson 264 then follows as 271
lessons: lesson 265 then follows as 272
lessons: lesson 266 then follows as 273
lessons: lesson 267 then follows as 274
lessons: lesson 268 then follows as 275
```

The status lines above, the state file and the headings of the lessons
in the four parts' reports give the new numbers; the dated sections and
their logs keep the numbers of their day. real-4's rows moved at each
merge of main that added lessons, so the shift depends on the section; a
lesson below the first of real-4's rows of its day is main's and kept its
number (the final review, F2):

| Sections | real-4's rows then | Now |
| --- | --- | --- |
| The sections of 2026-12-13 and 2026-12-14 | one row, piece 1's: 224, 226 or 232, as each merge's log shows | 247 |
| "The merges of main eb99e42 and 3096574" and "The merge of real-4a" (2026-12-15); real-4b.md's "The merge of real-4a" | 234 to 242 (piece 1's row is 233, then 234, in the logs of the two merges) | 247 to 255 |
| "The merge of main 5c7bef6" and "The merge of real-4b and the full make test" (2026-12-15) | 235 to 247 | 247 to 259 |
| "The merge of main 5da260d" (2026-12-16) to the sections of 2026-12-20 | 240 to 268 | 247 to 275 |

So lesson 242 in "The merges of main eb99e42 and 3096574", in "The
merge of real-4a" and in real-4b.md, and lesson 243 in "The merge of
real-4b and the full make test", are the lesson on the pins of
tests/unit/test_kit.py, 255 now. The rows of real-4 in docs/lessons.md at
the merges (`grep -E "^\| [0-9]+ \| real-4"`, first and last):

```
$ for c in a0494017 96294811 a9710a40 e3529398 691c237d 70aa1a59 d94706f2 ec2b8e10 1898ed3a c6f2778b 53edd58f; do r=$(git show $c:docs/lessons.md | grep -E "^\| [0-9]+ \| real-4" | cut -d'|' -f2 | tr -d ' '); echo "$c $(git log -1 --format=%ad --date=short $c): real-4 rows $(echo "$r" | head -1) to $(echo "$r" | tail -1), $(echo "$r" | wc -l) rows"; done
a0494017 2026-12-13: real-4 rows 224 to 224, 1 rows
96294811 2026-12-14: real-4 rows 226 to 226, 1 rows
a9710a40 2026-12-14: real-4 rows 232 to 232, 1 rows
e3529398 2026-12-14: real-4 rows 232 to 232, 1 rows
691c237d 2026-12-15: real-4 rows 233 to 233, 1 rows
70aa1a59 2026-12-15: real-4 rows 234 to 234, 1 rows
d94706f2 2026-12-15: real-4 rows 234 to 242, 9 rows
ec2b8e10 2026-12-15: real-4 rows 235 to 247, 13 rows
1898ed3a 2026-12-15: real-4 rows 240 to 252, 13 rows
c6f2778b 2026-12-20: real-4 rows 240 to 268, 29 rows
53edd58f 2026-12-21: real-4 rows 247 to 276, 30 rows
```

What catalog-4d2 changes for real-4, in the merge commit:

- Over catalog@4 the pilot's records are proposed (ADR-030, decision 7),
  and real-4's 50 join the list the build writes in its manifest
  (csr-real-4a.jsonl to csr-real-4d.jsonl: 15, 13, 9 and 13 records, all
  custom:, none with a review). D18's pin, `PILOT_UNCONFIRMED` in
  tests/defects/test_defects.py, adds them by name: 126 entries, 125
  records and the rule adae.population-flags. D18 read the records of
  safety.jsonl and efficacy.jsonl alone; it now reads every decision file
  of the kit, safety's and efficacy's first, since its plants take two of
  safety's records.
- tests/unit/test_pilot_v4.py counts the pilot's items of the review list
  as 57 + 18 + 15 + 13 + 9 + 13.
- tests/unit/test_arm_map.py: the stubs of `csr_against` and
  `judge_texts` take real-4's parameters (`order`, `pages`, `kit_cells`;
  keyword arguments), and the test of `csr_comparison` stubs
  `references.read`, through which real-4 reads a reference (format 2,
  ADR-044), and gives its kit no documents.
- The gate real-4's check "P1 determinism" names `P1_COMMAND`, as the
  other gates do; `_p1` already built with `--allow-proposed`.
- Every grid a proposed record reaches carries the stamp as its last
  footnote: all 26 grids of the pilot (their 26 shells carry none). The
  comparisons leave it out, so the verdicts do not move (below).

real-4c's SME point on the rows of 14-3.10 (custom:r4c-adas-visits) was
SME-120 in real-4c's report and is renumbered SME-145, because gen-2c
holds SME-120 on main (ADR-048; the base session, 2026-12-21). The list
of section "The SME points of real-4" and the state file write SME-145;
real-4c.md and real-4.review.md keep their words, and so does the dated
section "The merge of real-4c". No kit file names SME-120, so nothing is
re-locked. SME-121 to SME-129 stay real-4d's. For the merge into main:
no item of that list names a record of safety.jsonl or efficacy.jsonl in
backticks (both commands: "The final review's findings", F5), so the check of tests/unit/test_pilot_v4.py on the headings
that name the pilot's decisions (`NAMED_OTHERWISE`) does not move when
they enter docs/state/sme-review.md.

The light set on the merge before its commit (lint, ASCII, lessons,
BACKLOG, the engine manifest, and the test files the merge touches). One
test failed: main's stub of `judge_texts` took no keyword arguments, and
real-4 passes `values` and `kit_cells`. The stub was fixed in the merge
commit, and the file passes. The first run took 6.5 minutes outside a
slot, over the line of 5 minutes for one (misjudged; the later runs of
that length hold a slot):

```
start 2026-12-21T07:33:39Z at c6f2778b plus the merge of origin/main (uncommitted)
$ make lint; make ascii; python -m specfirst.lessons
All checks passed!
ASCII check: 2301 files checked, 0 with non-ASCII bytes
lessons: 275 rows, numbered 1 to 275
$ python -c "...backlog.problems(Path(.))"
0 BACKLOG problems
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ python -m pytest -q -p no:cacheprovider tests/unit/test_arm_map.py tests/unit/test_pilot_v4.py tests/unit/test_gates.py tests/unit/test_kit.py tests/unit/test_build.py tests/unit/test_lessons.py tests/unit/test_versions.py tests/unit/test_unconfirmed.py tests/unit/test_recompute.py tests/unit/test_viewer.py tests/unit/test_csr_rows_order.py tests/unit/test_csr_texts_flag_unmarked.py tests/unit/test_csr_texts_quoted.py tests/unit/test_real4_*.py
FAILED tests/unit/test_arm_map.py::test_the_comparison_with_a_csr_is_given_the_arm_map
1 failed, 503 passed in 389.55s (0:06:29)
exit 1
end 2026-12-21T07:40:51Z
```

```
$ make lint
All checks passed!
$ python -m pytest -q -p no:cacheprovider tests/unit/test_arm_map.py
.....                                                                    [100%]
5 passed in 2.49s
```

The build and the kit check on `28dd692d`, then the tests of the kit, the
parts and the gates in the same slot; then the grids against those of the
build before the merge (at `4a00f9b8`), the stamp left out, and the
manifest's list against D18's pin:

```
start 2026-12-21T07:42:05Z at 28dd692d
$ specfirst build cdiscpilot01 --allow-proposed
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
build cdiscpilot01: unconfirmed (126): custom:eff-analysis-set, custom:eff-visit-record, custom: ... (126 names, D18's pin)
build cdiscpilot01: 12 datasets, 39131 nodes, 50796 edges, 152 files in /mnt/d/trial_work/specfirst-real4/build/kits/cdiscpilot01
build exit 0 at 2026-12-21T07:43:55Z
$ python -m specfirst.resources hold real4-mcheck -- bash inner.sh
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
$ specfirst check cdiscpilot01
TOTAL cells=9119605 mismatched=0
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
trace: complete
results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
results csr-real-4c, engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
results csr-real-4d, engines: 18603 results in both, 0 disagree; largest relative difference 7.0e-13 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 3.8e-20 of it)
grids: 26 outputs, pass
references: 21 records for 21 outputs with a reference; 21 of them signed off at their present grid (grid sign-offs by role: reviewer 21; by a person's role: 0); 0 cells signed off by a person's role; pass
check exit 0 at 2026-12-21T07:47:04Z
$ pytest -q tests/unit/test_kit.py tests/unit/test_gates_real4.py tests/unit/test_real4_real-4a.py tests/unit/test_real4_real-4b.py tests/unit/test_real4_real-4c.py tests/unit/test_real4_real-4d.py tests/unit/test_gates.py tests/unit/test_pilot_v4.py tests/unit/test_arm_map.py
254 passed in 251.86s (0:04:11)
kit pytest exit 0 at 2026-12-21T07:51:23Z
held job exit 0 at 2026-12-21T07:51:23Z
$ python stampblind.py grids-before (the grids of the build at 4a00f9b8)
grids: 52 files; 52 equal to the build before the merge with the stamp left out; 26 carry the stamp
manifest: 126 unconfirmed (125 records, 1 rules); D18's pin 126; added []; removed []
end 2026-12-21T07:51:24Z
```

The 335 verdict lines of the check, with timings and the largest
relative differences taken out, are those of the check on `4a00f9b8`
(section "The lead review and its fixes"), line for line (`diff`: no
output; the command: "The final review's findings", F5).

Next, as the base session set the package end (2026-12-21): every gate on
clean clones of the tip that holds this section, catalog-4d2's list of 38
with real-4 and real-2 (whose check "planted defects" runs the whole of
tests/defects strictly, D16 to D18 among them), in two chains; A5; the
final fresh review of the merge's hunks and of `03cc5057` to the tip;
"ready".

### The strict runs before the push (2026-12-21)

The checks of the release, the engines, the lessons and A5 on `cf41dd14`,
then the tests the merge's files reach:

```
start 2026-12-21T07:53:22Z at cf41dd14, 0 changed
$ python -m specfirst.lessons --against origin/main
lessons: 275 rows, numbered 1 to 275, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ specfirst methods
methods: 22 entries
$ make -s lint
All checks passed!
$ make -s ascii
ASCII check: 2301 files checked, 0 with non-ASCII bytes
$ python -c "...backlog.problems(Path(.))"
0 BACKLOG problems
$ env SPECFIRST_STRICT=1 python -m pytest -p no:cacheprovider tests/pilot -k A5-adapted -s -q
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 423 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 11.81s
$ python -m pytest -p no:cacheprovider -q tests/unit/test_reviewlist.py tests/unit/test_lessons.py tests/unit/test_versions.py tests/unit/test_release.py tests/unit/test_recompute.py tests/unit/test_unconfirmed.py tests/unit/test_planned_arm_warning.py
FAILED tests/unit/test_reviewlist.py::test_the_list_is_written_as_markdown - ...
FAILED tests/unit/test_reviewlist.py::test_every_point_of_the_repository_is_a_heading_of_its_review_file
3 failed, 114 passed in 214.84s (0:03:34)
```

The last command's output is cut to its last three lines, so one of the
three FAILED lines is not shown; all three are in
tests/unit/test_reviewlist.py. The three failures were its pins of the pilot's
records nobody confirmed (75 over catalog@3's view): over catalog@4
real-4's 50 records join them, so the list has 130 items from the data,
125 of them records, 97 not named by a point of sme-review.md.
`93af9f73` sets the pins to those counts; the strict unit suite below
runs the file again (passed).

The whole of tests/defects strictly, in a slot, on `93af9f73`:

```
start 2026-12-21T08:02:20Z at 93af9f73
$ python -m specfirst.resources hold real4-defects6 -- env SPECFIRST_STRICT=1 python -m pytest -p no:cacheprovider tests/defects -s -q
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
--- D1-arms
--- D2-set
--- D3-quantile
--- D4-subset
--- D5-engines
--- D6-proofs
--- D7-display
--- D8-trace
--- D9-efficacy
--- D10-trace-model
--- D11-efficacy-5b
--- D12-cmh-engines
--- D13-review
--- D14-vital-signs
--- D15-texts
--- D16-completeness
--- D17-references
--- D18-unconfirmed
unchanged: the build lists 126 unconfirmed decisions (125 records, 1 rules); 0 problems
117 passed in 791.87s (0:13:11)
exit 0 at 2026-12-21T08:15:57Z
```

The unit suite strictly, in a slot, on `93af9f73`:

```
start 2026-12-21T08:02:20Z at 93af9f73, 0 changed
$ python -m specfirst.resources hold real4-unit -- env SPECFIRST_STRICT=1 python -m pytest -p no:cacheprovider -m "not evidence" -q
heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
FAILED tests/unit/test_r_guard.py::test_no_test_guards_the_r_engine_on_rscript_alone
1 failed, 5300 passed, 112 deselected in 9708.73s (2:41:48)
exit 1 at 2026-12-21T10:50:17Z
```

The failure is the merge's. fix-1 (issue #63, on main from `c1e09c41`,
brought in by this merge) has a test hold that no test guards the R
engine on `rengine.available()`, which asks for Rscript alone: a test
that runs the engine calls `r_engine.need()`, which also loads the
pinned library, skips with the reason, and fails under
SPECFIRST_STRICT=1. real-4's tests/unit/test_count_records_house.py
(the house's event counts on both engines) still had the old guard. It
now calls `r_engine.need()`, as main's test_count_records.py does. The
guard's test is the planted defect: it failed on the old line and passes
on the new one. Lesson 276 records it.

```
start 2026-12-21T10:51:20Z
$ SPECFIRST_STRICT=1 python -m pytest -p no:cacheprovider -q -rsf tests/unit/test_r_guard.py tests/unit/test_count_records_house.py tests/unit/test_count_records.py
10 passed in 34.16s
$ ruff check tests/unit/test_count_records_house.py
All checks passed!
$ make lint
All checks passed!
$ make ascii
ASCII check: 2301 files checked, 0 with non-ASCII bytes
end 2026-12-21T10:52:11Z
```

The fix changes one test's guard and nothing it runs. The suite's other
5300 tests passed on `93af9f73`, so it is not run whole again. The gates
on clean clones of the pushed tip run their own test sets again.

### The final review's findings (2026-12-21)

The final fresh review at `53edd58f` (docs/reports/real-4.review.md,
"Final review at 53edd58f") passed with conditions F1 and F2; the notes
F3 to F10 are the lead's to take or leave. What the commit after
`53edd58f` does with each:

- F1 (should fix): the Status names lessons 247 to 276, the strict runs,
  the guard's fix, the push and this review; the subsection "The strict
  runs before the push" names lesson 276.
- F2 (should fix): the rule for the lesson numbers of dated sections is
  bounded by section, with real-4's rows at each merge and the command
  that lists them (section "The merge of main f5ccd41f", the table).
- F3 (note): the docstring of scripts/real4_rule4_scan.py says the diff
  is of commits and the files are read from the working tree, so it runs
  on a clean tree, and what `--since 5da260d` and `--since f5ccd41f` mark
  after the merge. The code is left: the report's run on a tree with 7
  changed files gave the split of the delta review's run on a clean
  tree, as the review found.
- F4 (note): the docstring's build is `specfirst build cdiscpilot01
  --allow-proposed`.
- F5 (note, R8): the cut of the run with 3 failures is marked; the
  commands of the 335 verdict lines, of "No kit file names SME-120" and of
  the SME list's backticked records stand below, and so does the lessons
  check after lesson 276.
- F6 (note): left. The four part tests call `csr_against` without the arm
  map; on the pilot the map changes no verdict (the 335 verdict lines are
  the same before the merge, when real-4's check gave no map, and after
  it). Passing it would change four test files the gate real-4 runs, after
  its gates started; it is named for the base session.
- F7 and F10 (notes for the base session): docs/state/sme-review.md's
  reservation of SME-120 to SME-129 for gen-rest on main, and ADR-030's
  count of D18's records (75 then, 125 now), at the merge into main. Sent
  to the base session with "ready".
- F8 (note): SME-117's laboratory bullet names the recommended reading:
  the build's, the rule of the Define-XML's comment on AENTMTFL, which the
  pilot's own laboratory records follow. The record custom:r4d-lab-end is
  left: its statement says what gold builds and that a person decides;
  a change of a kit file needs a new lock and the gates again.
- F9 (note): lesson 276 says that the first whole run of the unit suite
  on the merge found it, and that the guard's test fails in any run of
  the suite.

The commands F5 names. The verdict lines of the check on `4a00f9b8`
(check3.txt) and on the merge (mcheck.txt), timings and largest relative
differences taken out:

```
$ norm() { grep -v "cell:" "$1" | sed -n '/^\$ specfirst check cdiscpilot01/,/^check exit/p' | grep -v -E "^check exit|resources:|heavy lock|in [0-9.]+ s|seconds|memory|MB|GB" | sed -E 's/[0-9]+\.[0-9]+ s\b//g; s/largest relative difference [0-9.e+-]+//g'; }; norm check3.txt > r8_before.txt; norm mcheck.txt > r8_after.txt; wc -l r8_before.txt r8_after.txt; diff r8_before.txt r8_after.txt; echo "diff exit $?"
  335 r8_before.txt
  335 r8_after.txt
  670 total
diff exit 0
$ git grep -n "SME-120" -- kits/; echo "git grep exit $?"
git grep exit 1
$ python smeids.py .   (backticked tokens of the SME list against the IDs of safety.jsonl and efficacy.jsonl)
SME list: lines 3742 to 3929; items 29; backticked tokens 9; records of safety and efficacy 63; tokens that name one: []
```

After this commit's edits (lesson 276 reworded, the scan's docstring):

```
$ python -m specfirst.lessons --against origin/main
lessons: 276 rows, numbered 1 to 276, and none of the new ones is on origin/main
$ python -m pytest -p no:cacheprovider -q tests/unit/test_lessons.py
20 passed in 2.26s
$ ruff check scripts/real4_rule4_scan.py
All checks passed!
$ make -s ascii
ASCII check: 2301 files checked, 0 with non-ASCII bytes
```

No code that a gate runs changes here: docs/reports/, docs/state/,
docs/lessons.md (read by the lessons check, above) and the docstring of
scripts/real4_rule4_scan.py, which no gate, test or CI job runs. The
12 gates that passed on clean clones of `53edd58f` stand for this commit
too; the others ran on it and on `9d300b97` ("The package end: 40 gates
on clean clones").

## The package end: 40 gates on clean clones (2026-12-22)

Every gate the base session asked for at the package end, catalog-4d2's
list of 38 with real-4 and real-2, passed on a clean clone
(`scripts/clean_clone_gate.sh <gate> "" <commit>`): 40 of 40, every check
of every gate, no test skipped, none left out. The logs are in
build/gates/<gate>/clone/gate.log of this worktree; they are not in git,
as catalog-4d2's are not. Gate, the first eight digits of the commit,
"clean", the verdict, the checks passed, the unit suite's total, and the
start of the log's SHA-256:

```
$ for g in real-4 real-2 real-3 real-3a real-5a real-5b real-6 issue-29 issue-31 issue-32 issue-39 issue-43 std-2a std-2b std-2c1 std-2d std-3 catalog-4c gen-1a gen-1b gen-2a gen-2b gen-2c gen-3a gen-3b read-1a read-1b read-1c read-1d read-1e read-2a read-2b read-2c read-3a exam-1 exam-2 site-1 site-2 repo-1 base-0; do
  f=build/gates/$g/clone/gate.log
  printf '%-10s %s %s %s of %s, %s, %s\n' $g "$(head -n 1 $f | sed -E 's/.*commit ([0-9a-f]{8})[0-9a-f]{32} \((.*)\)/\1 \2/')" \
    "$(grep -a "^GATE $g:" $f | cut -d' ' -f3)" $(grep -a -c '^-- PASS' $f) $(grep -a -c -E '^-- (PASS|FAIL)' $f) \
    "$(grep -a -o -E '^[0-9]+ passed, [0-9]+ deselected' $f | sort -n | tail -n 1)" $(sha256sum $f | cut -c1-16)
done
real-4     53edd58f clean PASS 13 of 13, 5301 passed, 112 deselected, aceba25676376dbc
real-2     53edd58f clean PASS 15 of 15, 5301 passed, 112 deselected, eee67bffbcd56fcd
real-3     53edd58f clean PASS 19 of 19, 5301 passed, 112 deselected, e0f644ec19542da8
real-3a    53edd58f clean PASS 16 of 16, 5301 passed, 112 deselected, 77e0776c57d3fb86
real-5a    53edd58f clean PASS 18 of 18, 5301 passed, 112 deselected, 1ac80efd52f4e306
real-5b    53edd58f clean PASS 19 of 19, 5301 passed, 112 deselected, b4953d4d6706a27b
real-6     9d300b97 clean PASS 10 of 10, 5345 passed, 112 deselected, 65c129af038d59a7
issue-29   53edd58f clean PASS 12 of 12, 5301 passed, 112 deselected, 1ab4221196a20a5d
issue-31   53edd58f clean PASS 14 of 14, 5301 passed, 112 deselected, cb9edcdd827b959c
issue-32   9d300b97 clean PASS 11 of 11, 5345 passed, 112 deselected, 725ce719db27dba7
issue-39   53edd58f clean PASS 11 of 11, 5301 passed, 112 deselected, 135a116ae6ac8a1f
issue-43   53edd58f clean PASS 15 of 15, 5301 passed, 112 deselected, abfd902fe58af31d
std-2a     9d300b97 clean PASS 11 of 11, 5345 passed, 112 deselected, d9142f7988fed1f5
std-2b     53edd58f clean PASS 9 of 9, 5301 passed, 112 deselected, 11b3d1fec55acd2e
std-2c1    9d300b97 clean PASS 19 of 19, 5345 passed, 112 deselected, 50bc9c6ad4663077
std-2d     56a60487 clean PASS 11 of 11, 5301 passed, 112 deselected, f2b92bdd1b49a331
std-3      53edd58f clean PASS 10 of 10, 5301 passed, 112 deselected, 7af14a85750ab9cc
catalog-4c 9d300b97 clean PASS 20 of 20, 5345 passed, 112 deselected, cd07baef9c56658a
gen-1a     9d300b97 clean PASS 8 of 8, 5345 passed, 112 deselected, 4317d0ece7fc48d0
gen-1b     9d300b97 clean PASS 8 of 8, 5345 passed, 112 deselected, 85ab3e16a4d735ff
gen-2a     56a60487 clean PASS 13 of 13, 5301 passed, 112 deselected, a2f2088cd5e7b312
gen-2b     56a60487 clean PASS 13 of 13, 5301 passed, 112 deselected, a31d12eef5ba4c33
gen-2c     56a60487 clean PASS 12 of 12, 5301 passed, 112 deselected, 3906c478e0f18236
gen-3a     9d300b97 clean PASS 15 of 15, 5345 passed, 112 deselected, 4064f03ce8820969
gen-3b     9d300b97 clean PASS 20 of 20, 5345 passed, 112 deselected, 4cc8b647fde1880c
read-1a    56a60487 clean PASS 14 of 14, 5301 passed, 112 deselected, 12e679829e64e09f
read-1b    9d300b97 clean PASS 10 of 10, 5345 passed, 112 deselected, e242794d7a447cb8
read-1c    9d300b97 clean PASS 12 of 12, 5345 passed, 112 deselected, 9e2fe096f594077d
read-1d    9d300b97 clean PASS 10 of 10, 5345 passed, 112 deselected, 9724ce2272f255d0
read-1e    56a60487 clean PASS 12 of 12, 5301 passed, 112 deselected, 808a4a9966e41def
read-2a    56a60487 clean PASS 19 of 19, 5301 passed, 112 deselected, d16e0715bca5a181
read-2b    9d300b97 clean PASS 15 of 15, 5345 passed, 112 deselected, e2fb14a248ae60c4
read-2c    9d300b97 clean PASS 18 of 18, 5345 passed, 112 deselected, 7996eab1862a05b3
read-3a    9d300b97 clean PASS 18 of 18, 5345 passed, 112 deselected, 4b8da2e77e643e11
exam-1     9d300b97 clean PASS 11 of 11, 5345 passed, 112 deselected, 7e7bb713e3159e37
exam-2     9d300b97 clean PASS 12 of 12, 5345 passed, 112 deselected, db550102f10b3d5d
site-1     9d300b97 clean PASS 8 of 8, 5345 passed, 112 deselected, ee630a0615616935
site-2     9d300b97 clean PASS 11 of 11, 5345 passed, 112 deselected, de1600d855f9690f
repo-1     9d300b97 clean PASS 12 of 12, 5345 passed, 112 deselected, 00a46857acd6917b
base-0     9d300b97 clean PASS 7 of 7, 5345 passed, 112 deselected, a1ad6e9e535339ab
```

Three commits, one after the other on this branch:

- `53edd58f`, 12 gates, 2026-12-21 10:56Z to 21:18Z, two chains. An
  update of the app ended the session's process at 22:06Z and both chains
  with it; gen-2a and gen-2b were cut off and ran again from the start.
- `56a60487`, 7 gates, 2026-12-21 22:11Z to 2026-12-22 07:44Z. The commit
  changes docs and one docstring ("The final review's findings"). From
  here the chains ran outside the session's process.
- `9d300b97`, 21 gates, 2026-12-22 03:40Z to 14:13Z: `56a60487` and four
  commits of ops-3 (docs/reports/ops-3.review.md). A gate runs its unit
  suite in parts at the same time, 5345 tests with ops-3's 44 own, in 30
  to 43 minutes where it took 73 to 122. The base session confirmed the
  commit on 2026-12-22 (the gate ops-1 on a clean clone, CI, the signed
  review); this branch is fast-forwarded to it.

The 19 gates on the first two commits stand for `9d300b97`. Of what
ops-3 changes, a gate reads four things: how the unit suite is started,
the suite's own new tests, the lists of the gate ops-1, and one new open
record of standard/BACKLOG.yaml. The checks "lint" and "ASCII" read
every file; the gates on `9d300b97` passed them. The check that reads the
backlog runs in catalog-4c and std-2c1, and both ran on `9d300b97`:

```
$ grep -l "^standard/BACKLOG.yaml: " build/gates/*/clone/gate.log
build/gates/catalog-4c/clone/gate.log
build/gates/std-2c1/clone/gate.log
```

One line is reported, not failed (the base session, 2026-12-11): the kept
run that read-2b checks was made by an older machine. read-2a prints no
such line; the state named the wrong gate of the two.

```
$ grep -n "machine: not current" build/gates/*/clone/gate.log
build/gates/read-2b/clone/gate.log:221:  run R-task-6cfc8b16badb: machine: not current (older code)
```

CI on `9d300b97`, pushed to this branch: ci 50972433583 and reader
50972433416, both success.

Main moved after the 40th gate: `f8482cf0` merges `9d300b97`, and
`b3cb91f2` brings what the base session held for the merge: SME-100 to
SME-119, SME-121 to SME-129 and SME-145 in docs/state/sme-review.md with
the note on SME-120's block (F7), ADR-030's count of D18's records (F10),
and the owner's decision on the two footnotes (I1; the amendment of
2026-12-21 of ADR-032 there). The same amendment records that the public
history, with I2's test sentence in it, is not rewritten (the owner,
2026-12-21). Open: F6, the arm map in the four part tests.
