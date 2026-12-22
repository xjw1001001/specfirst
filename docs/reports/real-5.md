# real-5 The nine remaining model-based CSR tables (delivery D2): report

Date: 2026-12-21. Branch: `track/real5`, cut from `56a60487`, the final
commit of track/real4. This file holds the inventory and the plan of step 1,
as sent on 2026-12-21, and below it the report, which grows with the work. In
the plan every number was measured in scratch, outside every checkout.

Rule 4: this file quotes no word and no cell of the CSR. Tables are named by
their number, texts by what they do. Words in quotes are the SAP's or the
Define-XML's.

## What was read, and how

- PLAN.md sections 2.2 to 2.4, 3, 4.3 to 4.8, 7.3, 7.4, 13.3 and appendix D;
  ADR-003 from the amendment of real-5a on, ADR-012, ADR-015, ADR-021,
  ADR-032, ADR-044, ADR-050; docs/reports/real-4.md (its inventory),
  real-5a.md, real-5b.md, real-5b-answers.md; docs/state/real4.md.
- The kit: kit.yaml, the events, records, layouts and exceptions of the
  efficacy tables and of real-4d; the code of `layout`, `csr`, `csrparse`,
  `ard`, `decisions` and `recompute`.
- The SAP and the analysis results metadata of the Define-XML, which exist
  for 14-3.02, 14-3.12, 14-6.05 and 14-6.06 and for none of the other five.
- The 14 CSR pages (50, 52, 54 to 57, 60, 132 to 138), read by
  `specfirst.machine.csrparse` from the pinned PDF into scratch.
- The numbers: the reference ADaM of Pilot 7 (ADSL, ADQSADAS, ADQSCIBC,
  ADQSNPIX, ADLBC, ADLBH, ADLBHY), least squares and summaries in numpy, CMH
  by the registry's own `cmh_p`. The build with both engines will check them
  again.

## Plan: the inventory

### In short

- The nine tables have 847 cells, 698 of them printed.
- Every one of them can be reached from public data. We expect 810 cells
  equal to the CSR and 37 classified differences, all `rule_choice`: 21
  confidence limits (decimals) and 16 cells where the CSR takes other
  records than the documents say.
- No new method and no new method option. Two small layout and comparison
  rules, two small parser rules, one new proof kind for cells and one for
  texts are missing.
- Three datasets of our own are needed (ADR-044, decision 5).
- One finding on the reference ADaM: the mean NPI-X score of ADQSNPIX is not
  the mean its own documentation describes (section "The NPI-X mean").

### Per table

"Pop." is the analysis set; every column is the planned treatment (TRT01PN)
for the efficacy tables and the actual one (TRT01A) for the laboratory
tables. F1 is the one-page reader of real-5a (format 1), F2 the wide reader
of real-4 (format 2). "Differs" is what we expect.

| Table | Page | Pop. | Records | Method | Layout | Reader | Cells (printed) | Differs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 14-3.02 | 50 | efficacy | ADQSCIBC, CIBICVAL, Week 24, ANL01FL = Y (LOCF in) | summary, ANCOVA of AVAL: treatment, SITEGR1, no covariate | as 14-3.01, one summary section | F1 | 33 (22) | 3 |
| 14-3.04 | 52 | efficacy | the same, Week 8 | the same | the same | F1 | 33 (22) | 3 |
| 14-3.06 | 54 | efficacy | the same, Week 16 | the same | the same | F1 | 33 (22) | 3 |
| 14-3.07 | 55 | completers, COMP24FL = Y | ADQSADAS, ACTOT, Week 24, ANL01FL = Y, DTYPE not LOCF | as 14-3.01 | as 14-3.01 | F1, one parser rule | 51 (40) | 3 |
| 14-3.08 | 56 | efficacy, SEX = M | as 14-3.01 | as 14-3.01 | as 14-3.01 | F1 | 51 (40) | 3 |
| 14-3.09 | 57 | efficacy, SEX = F | as 14-3.01 | as 14-3.01 | as 14-3.01 | F1 | 51 (40) | 3 |
| 14-3.12 | 60 | efficacy | a dataset of our own from ADQSNPIX: the mean total score of Weeks 4 to 24 | summary, ANCOVA of AVAL: treatment, SITEGR1, BASE | as 14-3.01, two summary sections | F1 | 42 (31) | 3 + 7 |
| 14-6.05 | 132 to 137 | safety | ADLBC and ADLBH, 18 and 12 parameters, Weeks 2 to 24, ANL01FL = Y; categories BNRIND and ANRIND | count, percent, CMH general association, stratum BNRIND | group_rows under `within` as 14-6.04, one rule missing | F2, `{}` | 504 (440) | 3 |
| 14-6.06 | 138 | safety | a dataset of our own from ADLBHY (TRANSHY, HYLAW): the worst status of Weeks 2 to 24 | the same, stratum BASE | the same, and one comparison rule | F2, `{}`, one parser rule | 49 (41) | 6 |

What was measured, per table (body cells; confidence limits shown with the
CSR's decimals, so that the count shows the other differences alone):

- 14-3.02, 14-3.04, 14-3.06, 14-3.08, 14-3.09: 0 differ.
- 14-3.07: 0 differ. With the LOCF records 24 differ, and without the
  completers' flag 33 (both counted with the 3 limits). All 118 completers
  are in the efficacy set; 2 have no assessment in the window of Week 24:
  they count in the header and not in the rows.
- 14-3.12: section "The NPI-X mean".
- 14-6.05: 3 differ, all of one parameter and one arm: one subject whose only
  record on treatment has a category and no value. The reference does not flag
  it, the CSR counts it as normal. With each subject's worst category in
  place of the flagged record 0 differ. Read as template 19's note words it
  (any visit that differs from baseline) 15 differ.
- 14-6.06: 6 differ, as E26 found by hand (evidence/csr_hylaw_spike.py): with
  the last value before the first dose as the baseline 0 differ. Read as
  template 20's note words it 13 differ.

### The methods

Every method and option exists: `summary.continuous`, `count.subjects`,
`percent.subjects`, `model.ancova.pairwise` and `.dose_response` (R only),
`test.cmh` with `general_association` (Python and R). `standard/methods/` and
the registry do not change, so no generated kit and no reader task changes.
The tables print no LS mean, so no LS-mean analysis is added.

Two vectors are missing and are added first (tests/methods, no registry
change): the pairwise and the dose-response entries with a factor and no
covariate, the model of the three CIBIC+ tables. `general_association` has
its vectors; the pilot uses it here for the first time.

### Layout and comparison: what is missing

1. **An extra cell on the lead row** (amendment of ADR-003, K10). In a
   group_rows block under `columns.within` the extra columns are filled on
   the rows of the last grouping and left empty on the lead row. The two
   laboratory tables print the p-value on the lead row. New key
   `lead.extra`, of the form of `extra`: the analysis compares the column
   grouping, is split by the row groupings above the last, and may compare
   one grouping more. Both laboratory tables use it.
2. **A label that begins above the line of its cells** (amendment of
   ADR-003, item 11; `csr._paired`). Today a row label may go on below the
   line of its cells and must begin on it. In 14-6.06 the label of the second
   parameter begins one line above. New: lines without cells directly above
   a line with cells are read with it when together they are exactly the
   texts of our heading and row, in order. The 80 lines of 14-6.05 pair
   without it (tried with the comparison's own code).

Rows of 14-6.05 are shown only where a category occurs (K7); the rows of
14-6.06 always.

### The pages: what is missing in the parser

Both rules were tried on a changed copy in scratch: the 21 pinned references
of the kit give the same grid hash, and the 14 pages parse with every word
placed.

1. Wide reader: a word that ends left of a field of the row labels belongs to
   the row label. Today a number in a row label (14-6.06) starts the cells.
2. Page reader of real-5a: a line that begins with the word "Note" is a
   footnote of its own, with or without a colon. Today the last line of
   14-3.07 is read as the end of the footnote before it.

After the change: `specfirst kit lock cdiscpilot01 --references --reason
TEXT`, and a sign-off line (role `reviewer`) for the nine new grids only.

### Records

"As it is" means: the same record, with the new analyses added to its
`binds`, no other word changed. That keeps one decision in one record; the
other way, a copy per part, would let two records drift apart.

| Record of efficacy.jsonl | Applies as it is to |
| --- | --- |
| `custom:eff-analysis-set` | 14-3.02, .04, .06, .08, .09, .12 |
| `custom:eff-visit-record` | 14-3.08, .09 |
| `custom:eff-cibic-records` | 14-3.02, .04, .06 |
| `custom:eff-model-terms` | 14-3.07, .08, .09 |
| `custom:eff-dose-response`, `custom:eff-pairwise`, `custom:eff-display-decimals` | all seven (templates 6, 7, 8 and 11 show the decimals of template 5) |
| `custom:eff-baseline-rows` (asked, SME-20) | 14-3.07, .08, .09 |

New records, each "(Recommended, pending SME review)", source in brackets:

| Record | Value | Status |
| --- | --- | --- |
| `custom:r5c-cibic-model` | ANCOVA of the CIBIC+ value: treatment and SITEGR1, no covariate (SAP 3.3, 10.1.2, template 6; Define-XML 14-3.02 R.1, R.2) | stated |
| `custom:r5c-completers` | the set is COMP24FL = Y, the records those observed in the window of Week 24, no LOCF (SAP 6, 8.2, template 7) | stated |
| `custom:r5c-sex` | the efficacy subjects of one sex; the header counts them (SAP 7.2, template 8) | stated |
| `custom:r5c-npi-mean` | the mean of the total scores flagged for Weeks 4 to 24 (SAP 8.2, 10.2.1; Define-XML) | stated, SME-150 |
| `custom:r5c-npi-model` | ANCOVA of the mean: treatment, SITEGR1, BASE (SAP 10.2.1, template 11; Define-XML 14-3.12 R.2) | stated |
| `custom:r5c-npi-baseline` | the Baseline rows summarize BASE of the subjects with a mean (Define-XML 14-3.12 R.1) | stated, SME-151 |
| `custom:r5c-texts` | labels of the CSR page, title and notes of the SAP templates | asked, SME-155 |
| `custom:r5d-shift-record` | 14-6.05: the record flagged ANL01FL = Y of Weeks 2 to 24 (SAP 11.5; Define-XML 14-6.05 R.1), where template 19's note counts any change | conflict, SME-152 |
| `custom:r5d-hy-record` | 14-6.06: the subject's worst status of Weeks 2 to 24 (SAP 11.5; Define-XML 14-6.06 R.1), where template 20's note counts any change | conflict, SME-153 |
| `custom:r5d-hy-baseline` | the status at Visit 1 (SAP 11.5; ADLBHY) | stated, SME-154 |
| `custom:r5d-hy-criteria` | transaminase and bilirubin above 1.5 times the upper limit (SAP 8.3), where template 20 heads the second block with another bilirubin limit; rows by status, where template 20 has change or no change | conflict, SME-156 |
| `custom:r5d-cmh` | general association, stratum the status at baseline (SAP 11.5, templates 19 and 20), where the metadata text of both tables names Fisher's test and the code of 14-6.05 gives CMH | conflict, SME-157 |
| `custom:r5d-display` | percent of the row n without decimals, a count of 0 alone, p with 3 decimals; parameters and sections in the order of 14-6.04 | asked, with SME-106 |
| `custom:r5d-texts` | labels and notes | asked, SME-155 |

SME-158 to SME-169 stay free. `decisions.PARAMETERS` gets the three records
that set options (`r5c-cibic-model`, `r5c-npi-model`, `r5d-cmh`).

### The NPI-X mean

SAP 10.2.1: "the mean of all available total scores between Weeks 4 and 24,
inclusive"; SAP 8.2 takes one assessment per window, the closest to its
target day. The Define-XML says the same of PARAMCD NPTOTMN. The reference
ADQSNPIX does otherwise: its value is the mean of the flagged total scores
with AVISITN 5 to 12, that is Weeks 6 to 12, for 214 of 214 subjects. 5 and
12 are the visit numbers of Weeks 4 and 24 in SAP 8.2, so the likely cause is
a filter of visit numbers put on week numbers.

| Reading, 14-3.12, 39 body cells | Subjects | Cells that differ from the CSR |
| --- | --- | --- |
| the reference's NPTOTMN, Baseline rows on every efficacy subject | 210 | 19 |
| the documents' mean, Baseline rows on the subjects with a mean (Define-XML; gold) | 222 | 7 |
| the documents' mean, Baseline rows on every efficacy subject | 222 | 0 |

So gold is the documents' mean, from a dataset of our own, and the reference
ADQSNPIX stays as it is: P2 reproduces it, the kit's results do not read its
NPTOTMN. Telling Pilot 7 about it would be the owner's act; nothing is sent.

The tables disagree on SME-20: in 14-3.07 the CSR's Baseline rows are those
of the subjects with a Week 24 record (the other reading: 4 cells differ), in
14-3.12 those of every efficacy subject. In 14-3.08 and 14-3.09 both readings
give the same cells. That goes into the point as new evidence.

### The differences we expect

| Table | Cells | What | Class, proof |
| --- | --- | --- | --- |
| the seven efficacy tables | 21 | the confidence limits: 2 decimals in the templates, 1 in the CSR | `rule_choice`, `other_pattern`, as in 14-3.01 |
| 14-3.12 | 7 | the Baseline rows on other subjects | `rule_choice`, new proof `other_records` |
| 14-6.05 | 3 | a category without a value counted | `rule_choice`, `other_records` |
| 14-6.06 | 6 | the baseline before the first dose, unscheduled values in it (E26) | `rule_choice`, `other_records` |

Texts: every title, column label, population line and footnote was held
against `accepted@1` as far as our text exists: identical or accepted, but
for three. The title of 14-3.07 shortens a word that the SAP writes out; the
last note of 14-3.07 and one sentence of the notes of 14-6.06 stand in no
document of the kit.

### What needs a text of its own

**ADR-053, "Records of another alternative, and texts no document states"**,
for what goes beyond the existing records:

1. *Three datasets of our own* (further uses of ADR-044, decision 5; none
   replaces a dataset of Pilot 7): ADNPIMN (one mean per subject, from
   ADQSNPIX), ADLBHYW (one record per subject, parameter and baseline type,
   from ADLBHY and ADLBC, told apart by BASETYPE) and ADLBCW (the records of
   ADLBC on treatment with a second flag, the worst category). ADLBCW serves
   the proof of 14-6.05 only; gold of 14-6.05 reads the reference ADLBC and
   ADLBH.
2. *Proof kind `other_records`, class `rule_choice`.* PLAN.md 4.8 asks for "a
   build with that alternative, in which the cells equal the reference".
   `other_build` cannot give one here: an other analysis may differ in
   options only, never in its records (K1, the owner's answer of 2026-11-20),
   and K1 stays as it is. The new proof is held tighter in two ways: the
   pairs of dataset and data subset are a closed table beside
   `decisions.PARAMETERS`, one pair per record and table, not a choice of
   the entry; and the whole table is built again with the pair in every
   analysis the record binds, and every cell must equal the CSR or have an
   entry of another decision whose proof holds. All three uses pass that
   today in scratch.
3. *Texts.* `quoted` also for a title, when the verdict finds no differing
   fact and our title stands on the page the proof names. New kind
   `in_no_document`: the CSR has a note, or a sentence, beyond ours; the
   check searches every document of the kit but the CSR for it and finds
   none. The entry names it by hash, and no word of it enters git.
4. *The two parser rules* above (they amend ADR-044, decision 3, and
   ADR-032, decision 5).

**Amendments**: ADR-003 (the two layout and comparison rules), ADR-015 (the
records above, the NPI-X mean, the baseline rows), ADR-032 (a pointer to
ADR-053 for the proofs). No change of PLAN.md, a schema, the catalog, a house
or `env/`.

### Events, and what `recompute` covers

Recommended: events of their own, `csr-real-5c` (the seven efficacy tables)
and `csr-real-5d` (the two laboratory tables), with `decisions/`,
`exceptions/` and `layout/` files of the same names. Expected: 40 analyses,
one of them for a proof only, and 26, ten of them for proofs only. The
letters follow real-5a and real-5b, which are taken. Joining `efficacy-adas`
and `efficacy-cibic` would change the count 69 that the gates issue-29,
real-3 and issue-31 hold, and the bytes real-5a and real-5b were gated on.

`COVERED_EVENTS` then stays at three events and 69 analyses, the owner's
answer in ADR-021. The two events are named as left out, beside real-4's four
(145 analyses), and the BACKLOG item `i29.recompute-real4` gets them. The line
of `recompute/generate.py` that says the kit has no analysis of 14-6.06 is
corrected, since it no longer holds. For the owner's later answer: 34 of the
40 analyses of `csr-real-5c` read the reference ADaM with methods that have a
template, so they could be covered with no new code but the scope and the
count; 14-3.12 and 14-6.06 read datasets of our own, and general association
has no template.

### Order of work, one session

One session, this one. Both parts change kit.yaml, `gates.py`, `csr.py`, the
reference records and sign-offs, `decisions.py` and the same pinned tests, so
two sessions would write the same files.

1. The parser rules, their tests with invented sentences, the lock of the
   references.
2. `csr-real-5c` without 14-3.12: six tables on the reference ADaM.
3. ADNPIMN, `other_records`, 14-3.12.
4. `lead.extra`, 14-6.05, with ADLBCW for its proof.
5. ADLBHYW, the comparison rule, 14-6.06.
6. The text proofs, the gate `real-5`, the planted defects, the pinned lists.
7. Review by a fresh-context agent, report, docs/state/real5.md, clean
   clones, CI, "ready".

PLAN.md 13.3 says to start with 14-6.06, since E26 had reproduced it; ADR-012
put the efficacy tables first, and 14-6.06 now needs the most new parts.

Each step: tests first, shown failing (R5). Planned plants: gold on the
reference's NPTOTMN; LOCF records in 14-3.07; the baseline covariate in the
CIBIC+ model; the wrong sex; row mean scores in place of general association;
no stratum; the status at the last visit in place of the worst; a pair of
`other_records` that is not the record's; a proof whose table still differs in
one cell; a note that does stand in a document; and a parser that drops a
word.

The gate `real-5` holds all 14 tables: environment, pins, lint, registry, unit
tests, method vectors, kit, P1, P2, trace, results, the 14 tables with their
texts under `accepted@1`, the hint of E22, CMH by both engines for 14-3.13,
14-6.05 and 14-6.06 (R11), decisions, pilot tests, planted defects, cache,
ASCII. Its table list and checks go in one new block of `gates.py`, away from
the parts ops-3 changes.

### Open points for the base session

1. **The plan and the outline of ADR-053.** The full texts of ADR-053 and of
   the amendments come for approval before the code that needs them; steps 1
   and 2 of the order need the parser rules only.
2. **A text of the CSR in 14-6.05 and 14-6.06.** The first note of 14-6.05 is
   character for character the text `Fn_LB_Shift` of 14-6.04, the owner's
   exception, and the first sentence of 14-6.06's note is its first sentence.
   No document of the kit states it. Recommended: use the text that is
   already in git for these two tables too. Otherwise both tables leave it
   out, under `in_no_document`.
3. **Two notes no document states.** The last note of 14-3.07 (on which
   assessments a visit takes) and one sentence of 14-6.06 (on one subject; it
   holds on the public data). Recommended: gold leaves them out, as templates
   7 and 20 have no such note, and the difference is classified under
   `in_no_document`.
4. **The CSR's text in `cells` entries.** Every entry so far carries the
   CSR's cell in `csr:`, as ADR-012 asks. The brief for real-5 says that no
   value of a CSR cell goes into git. Recommended: the new entries name it by
   `csr_sha256`, as `texts` entries do, a second form the loader accepts;
   the old entries stay. Gate logs that print cells then stay in the ignored
   build/ folder, and the report gives counts.
5. **14-6.05, one subject.** Gold follows the flag the documents name, at the
   price of 3 differences and the dataset ADLBCW. The other way, gold by the
   worst category, equals the CSR in every cell and needs the same dataset,
   for both laboratory domains; it would set the table's own metadata aside.
   Recommended: the flag.

## Report

### The answer to the plan (2026-12-21, the base session for the owner)

Approved, with changes: the order, the events and the three datasets as
proposed; the notes no document states stay out of gold (point 3); `cells`
entries keep the CSR's cell in `csr:`, the only place in git for one (point
4); 14-6.05 follows the flag (point 5). Point 2, the text of 14-6.04's note
under two more tables: the owner said yes on 2026-12-21, through the base
session. 14-6.05 prints that note and 14-6.06 its first sentence, the words of
csr-real-4d.json unchanged, and tests/unit/test_kit.py holds them equal; the
second sentence of 14-6.06's own note stays out. The full texts of
ADR-053 and of the four amendments were sent and, with four changes, approved
on 2026-12-21.

What differs from the plan since:

- SME-158 is used: `custom:r5c-cibic-model` is a conflict, not stated. The
  metadata's text of 14-3.02 R.2 has a baseline covariate that its own code,
  the SAP and the data have not.
- `quoted` for a title is narrower than outlined: the same words in the same
  order, where a word of the CSR's may be a shortening of ours.
- In the parameters of 14-6.05 no subject has both a low and a high category in
  Weeks 2 to 24, so ADLBCW's rule for such a subject decides nothing. In the
  change-from-previous parameters of the same datasets 98 (ADLBC) and 28 (ADLBH)
  pairs of subject and parameter have both; no table reads them.
- 14-6.05 has 714 cells, not 504: under a section line the heading of a
  parameter is a row of its own in our grid, with empty cells. The 440 cells
  the CSR prints are as planned.
- The note of template 20 read as worded gives 10 cells of 14-6.06 that
  differ, not 13: the plan counted single values, as E26 does.
- The metadata of 14-6.06 lists Week 26 among the visits on treatment; the SAP
  stops at Week 24. ADLBHY has no record of a criterion at Week 26, so the
  table is the same. It stands in `custom:r5d-hy-record` and SME-153.
- The CMH test has two records, `custom:r5d-cmh` (14-6.05) and
  `custom:r5d-hy-cmh` (14-6.06), both under SME-157: their strata are other
  columns, and a record sets the option for every analysis it binds.
- A pair of records names several data subsets and analysis variables and
  states the conditions of each subset, and a twin on another dataset takes
  that dataset's own groupings (ADR-053, decisions 2 and 3).
- The Baseline rows of 14-3.07 have a record of their own,
  `custom:r5c-completers-baseline` (SME-159). The plan bound them to
  `custom:eff-baseline-rows`, whose text says that the other reading gives the
  same cells: it does in 14-3.08 and 14-3.09, not in 14-3.07.

### Where each table stands

Both engines on the pinned ADaM, each grid against its CSR page, through
`build.csr_against`, as `specfirst check` holds them. The gate on `b1af0d7a`
gives the same numbers ("The gate's runs").

| Table | Cells (printed) | Equal | Classified | Texts |
| --- | --- | --- | --- | --- |
| 14-3.02, 14-3.04, 14-3.06 | 33 (22) each | 30 each | 3 each | all identical or accepted |
| 14-3.07 | 51 (40) | 48 | 3 | the title and one note classified |
| 14-3.08, 14-3.09 | 51 (40) each | 48 each | 3 each | all identical or accepted |
| 14-3.12 | 42 (31) | 32 | 10 | all identical or accepted |
| 14-6.05 | 714 (440) | 711 | 3 | all identical or accepted |
| 14-6.06 | 49 (41) | 43 | 6 | one sentence of a note classified |

The cells are those of the grid, the counts under the column header
included. In all: 1057 cells, 1020 equal, 37 classified, none without a class.

The two engines agree on the CMH test (R11): `csr-real-5d` has 52 results, 23
with a value, whose largest relative difference is 8e-16, and 29 without one
in either engine (a parameter with one category on treatment).

### For N2

N2 asks for the class of every difference and for each place where the CSR
and the reference ADaM follow different rules (PLAN.md 2.3 and 4.8). All 14
tables of delivery D2:

| Table | Cells that differ | Class | Why | Proof |
| --- | --- | --- | --- | --- |
| 14-3.01, .03, .05 | 3 each | `rule_choice` | decimals of the confidence limits: the SAP's templates show two, the CSR one | `other_pattern` |
| 14-3.02, .04, .06, .07, .08, .09 | 3 each | `rule_choice` | the same | `other_pattern` |
| 14-3.12 | 3 | `rule_choice` | the same | `other_pattern` |
| 14-3.12 | 7 | `rule_choice` | the Baseline rows: gold on the subjects who have a mean, the CSR on every efficacy subject with a baseline score | `other_records` |
| 14-3.11 | 12 | `rule_choice` | least squares means at Week 24 (gold) or averaged over three weeks (CSR); in 4 of the cells the decimals too | `other_build` |
| 14-3.13 | 24 | `rule_choice` | a count of 0 with its percent, and the decimals of the p-values | `other_build` (21), `other_pattern` (3) |
| 14-6.05 | 3 | `rule_choice` | a category on a record without a value: the CSR counts it | `other_records` |
| 14-6.06 | 6 | `rule_choice` | the baseline: Visit 1 (gold) or the last values before the first dose (CSR) | `other_records` |

Together 82 cells, all `rule_choice`. No cell is a `reference_error` or
without a class. Four texts have a class: one `reference_error` (a note of
14-3.13 names a test its own numbers do not follow) and three `rule_choice`
(the shortened title of 14-3.07, and a note of 14-3.07 and a sentence of
14-6.06 that no document states).

Where the CSR and the reference ADaM follow different rules:

1. **The mean NPI-X score (14-3.12).** The CSR's table follows the mean of
   Weeks 4 to 24. The reference ADQSNPIX holds the mean of Weeks 6 to 12, for
   every one of its 214 mean records. The SAP and the Define-XML ask for
   Weeks 4 to 24, so gold sides with the documents and the CSR, on a dataset
   of our own (ADNPIMN). The reference stays as it is, and P2 reproduces it.
2. **The category on treatment (14-6.05).** The reference flags a record only
   when it has a value. The CSR also counts a category that stands on a record
   without one: one subject, one parameter. The SAP asks for the most extreme
   value and the Define-XML selects the flagged record, so gold follows them
   and the reference.
3. **The baseline of Hy's Law (14-6.06).** The reference takes the status at
   Visit 1. The CSR gives two subjects without a Visit 1 result the status of
   their last values before the first dose. The SAP names Visit 1, so gold
   follows it and the reference.

Two more places are the CSR against the documents, with no rule of the
reference in question: the least squares means of 14-3.11 (E22), and the
Baseline rows of 14-3.12.

### The gate and its planted defects

`specfirst gate real-5` (src/specfirst/gates.py) has the checks of real-5b's
gate, with three changed and one added: "tables" holds all 14 tables, their
texts and the sign-offs of the reference records, and pins for each table the
classified cells by kind of proof and the classified texts (82 and 4); "CMH"
counts the results of the three tables, those without a value too; "planted
defects" asks for D15 to D18 by name as well; "table tests" runs the tests of
the nine tables and of the proofs strictly, so none may be skipped, and asks
for them and their planted defects by name; a test holds that each of those
names exists. Its runs: "The gate's runs".

Where each defect the plan names is planted:

| Defect | Where |
| --- | --- |
| gold on the reference's mean NPI-X score | test_real5_5c.py |
| values carried forward in 14-3.07; every efficacy subject for the completers | test_real5_5c.py |
| a covariate in the CIBIC+ model; the site left out; the other sex | test_real5_5c.py |
| other conditions of a data subset of a pair; a table that shows the other side, or anything on the other dataset | test_csr_other_records.py |
| a pair that is not the record's, or none; a twin that differs in more than its records | test_real5_5c.py, test_csr_other_records.py |
| a proof whose table still differs in one cell | test_real5_5c.py, test_csr_other_records.py |
| a note that does stand in a document | test_csr_texts_absent.py |
| a parser that drops a part of a page | D16 (a line, a column, a footnote) on every page the kit names; test_csrparse.py and test_csr_wide.py for the two new rules |
| 14-6.05 and 14-6.06: another CMH statistic, no stratum, the last visit in place of the worst status | test_real5_5d.py; another status than the worst also test_real5_adam_lab.py |
| one twin for two analyses of gold | test_csr_other_records.py |
| another value of gold in an explained cell; gold read by a set, a group or a denominator of the other side | test_csr_other_records.py, test_real5_5d.py |

No case of its own was added to tests/defects: D16, D17 and D18 read every
table with a CSR page, every sign-off and every record, and the others change
the event or an entry, which the tests above do with both engines.

### Records of before with new `binds`

Six records of `efficacy.jsonl` got elements of `csr-real-5c` in their
`binds`; nothing else in them changed, and the elements they had stand in
their order (compared key by key).

| Record | Added |
| --- | --- |
| `custom:eff-visit-record` | 2 |
| `custom:eff-model-terms` | 9 |
| `custom:eff-dose-response` | 7 |
| `custom:eff-pairwise` | 14 |
| `custom:eff-baseline-rows` | 2 |
| `custom:eff-cibic-records` | 6 |

`csr-real-5d` changed no record of before: its eight records are new, and the
safety set, the arms and the header counts are bound by real-4's
`custom:r4d-lab-records` under the same IDs, a file this track leaves alone.

### The page images

A fresh-context agent read the images of all 14 pages of the nine tables
against the parsed grids before the sign-off lines were written: every line and
cell agreed. Its one remark, that two unmarked lines of the notes of 14-6.05 and
14-6.06 are one footnote of the grid, stands in the lines of both tables. The
reviewer of the package read 6 of the 14 again (55, 60, 134, 135, 136, 138) and
agreed.

### The review, first pass

A fresh-context agent reviewed `4a89eab9` with code of its own, from the
documents and the reference ADaM. It found no wrong value in the nine tables:
364 results of the efficacy tables, 2064 of 14-6.05 and all of 14-6.06 equal
gold's. It found 14 points, four of them important:

| Finding | Settled by |
| --- | --- |
| F1 a pair held its data subsets by ID alone, so gold cut to fewer records was explained by the record | the pair states the conditions, in code; the comparison holds them |
| F2 gold on the CSR's rule and no entry left passed every table check | the comparison refuses a table that shows the other side; the gate pins the classified cells by proof |
| F3 no test file for 14-6.05 and 14-6.06 | tests/unit/test_real5_5d.py, 51 tests; "The eight defects of F3" |
| F4 `custom:eff-baseline-rows` was untrue for 14-3.07 | a record of its own, SME-159 |
| F5 a quoted title lost its signs | words and signs are compared |
| F6 ADR-053 said more was tested than is | the sentences say what is held, and where |
| F7, F8, F11, F12 options and sources missing in SME-150, 154, 156, 157 | added |
| F9 who read the page images | the section above |
| F10 four conditions without a test | a planted case for three; the fourth, the order of rows, is refused |
| F13 the proof of 14-6.05 covers the chemistry parameters only | as ADR-053, decision 2, says; no change |
| F14 a stale count and a date in two tests | corrected |

The attacks of the review were run again on the changed code: each is refused.

The base session read the change and closed one more gap: an analysis on the
other dataset of a pair fails whatever its data subset. Three planted cases;
none was caught before.

### The review, second pass

Another fresh-context agent reviewed the fixes on `21ea29b0` and the tests of
`2d2093e0`. It found today's numbers right wherever it recomputed them, F2 to F14
settled, and F1 settled for data subsets only. Six findings and three notes:

| Finding | Settled by |
| --- | --- |
| G1 gold's own value in a cell a record explains was held by nothing: gold cut by a group, by the analysis set, by a denominator or by the spec of our own dataset passed every check with the kit's own entries | the entry names gold's text by its hash (`ours_sha256`, 16 entries); a pair refuses a set, a group or a reference that reads one of its datasets by another way |
| G2 two conditions could read alike | the values are written as JSON |
| G3 an analysis by a variable the pair does not name, or a kit without the record, was not refused | both are |
| G4 the gate did not ask for the tests that read the kit as it is, nor for those of the proofs | it asks for a test by its name too, and for five more files |
| G5 a record could say the opposite of its pair | the pair states the record's value |
| G6 two thresholds of test_real5_5d.py were met without a plant | the test counts the texts that the plant changes |
| G7 seven binds that another record has too were not missed | the test names them |
| G8 two branches of `conditions` without a test | tested |
| G9 SME-152 did not say which pairs it counts | it gives both counts |

Each change of code has a planted case that fails on the code before it. The
plants by a group, by the analysis set and by a denominator stand in
test_real5_5d.py on the pilot's own event; they show that the rules refuse
them. The plant by the spec stands there as another value of gold in an
explained cell, whatever made it.

### The review, third look

The same reviewer checked the fixes on `1c01a78a` and `7c2407a6`: ready. Every
plant of the second pass is refused with the kit's own entries, and no rule
refuses a right table. The text of each of the 805 cells of 14-3.12, 14-6.05 and
14-6.06 was changed alone: 802 changes were refused, and the other three cells are
those of H4. Two minor findings and four notes:

| Finding | Settled by |
| --- | --- |
| H1 with entries taken out as well, a spec or a third dataset can still bring the CSR's rule past `specfirst check` | ADR-053, decision 2, says so; the gate's pins stop it |
| H2 the gate could miss the test that holds the cells of 14-6.05 and 14-6.06, since another test has the same parameters | it asks for the cell test of each of the nine tables by its whole name |
| H3 three small mutants survived | two more cases; each mutant now fails one |
| H4 `other_pattern` holds a confidence limit to the one decimal the CSR prints, not to gold's second | a follow-up, below |
| H5 two sentences of the second pass were not exact | corrected |
| H6 the follow-up stood in the report only | in docs/state/real5.md too |

The gate does not ask for every test of the seven files: a test that vanishes
from them shows in the diff only. That holds for the other gates too.

**Follow-up, not of this package.** Two older proofs do not hold gold's own text:

- `other_build` where it names another analysis: each of the 12 classified cells
  of 14-3.11 stays classified when gold's value is changed, and the check "E22
  hint" does not hold the values either. The 21 cells of 14-3.13 are safe, since
  that proof starts from gold's value (0 of 21 stay classified).
- `other_pattern` on the confidence limits: gold prints two decimals, the CSR
  one, and another second decimal of gold passes (21 of 21 such cells of the
  seven new efficacy tables).

`ours_sha256` would close both.

### The eight defects of F3

The first review planted eight defects at once in a copy, and the unit tests saw
none. Each was planted alone in a clone of `2d2093e0`, and test_real5_5d.py ran
strictly on it (without a plant: 43 passed). Every one fails a test that the file
runs on the kit as it is; the tests whose own plant starts from the changed kit
often fail too.

| Defect, planted alone | Seen by (test_real5_5d.py) |
| --- | --- |
| 1 another CMH statistic in 14-6.05 | the engine stops: every test on the pilot's data; and `test_the_records_fit_and_bind_every_element` |
| 2 no stratum in 14-6.06 | `test_every_cell_equals_the_csr_or_has_its_entry[Out14-6-06]`, `test_the_records_fit_and_bind_every_element` |
| 3 Week 26 in the subsets: chemistry | `test_every_cell_equals_the_csr_or_has_its_entry[Out14-6-05]`, by the pair's conditions: no cell changes |
| 3 Week 26 in the subsets: hematology | `test_hematology_reads_the_records_chemistry_reads`; hematology has no pair |
| 4 a key the ARS schema does not know | `test_the_event_fits_the_ars_schema` |
| 5 a quote that does not stand in the SAP | `test_every_quote_stands_in_its_document` |
| 6 a bind dropped from a record | `test_the_records_fit_and_bind_every_element` |
| 7 an exception entry dropped | `test_every_cell_equals_the_csr_or_has_its_entry[Out14-6-06]` |
| 8 a layout that reads ADLBCW | `test_every_cell_equals_the_csr_or_has_its_entry[Out14-6-05]`, `test_the_event_and_its_layouts_fit` |

One plant of the file found a defect of `other_records`: with two analyses of gold
on one twin the proof stopped with an error of the grid. It now says that the two
have the same twin (ADR-053, decision 3).

### What CI found

CI of `21ea29b0` failed on one test of 5372, tests/unit/test_arm_map.py: the
comparison took the ID of the output from its layout, and that test compares a
grid without one. It takes the grid's own ID now. The file had not been run here,
since it was not on the list of files that read the comparison; the list is now
made by a search for the callers of `csr_against`.

### The merges

`aad0f683` took in `9d300b97` (real-4's code, ops-3's unit suite in parts), and
the merge after `83273df6` took in `track/base` at `76f1ae63` (the texts of real-4
and ops-3, and read-3d). The conflicts were texts: standard/BACKLOG.yaml in the
first; the ends of ADR-032 and ADR-044 and docs/lessons.md in the second. Both
sides are kept, and the lessons of real-5 are 280 to 287. ADR-032 says, in the
amendment on rule 4, that a test holds the notes of 14-6.05 and 14-6.06 to the
note of 14-6.04. There was none; it is
`test_the_owners_exception_holds_no_word_more` in test_real5_5d.py, with three
plants, each found.

### The gate's runs

| Commit | Result | Cause |
| --- | --- | --- |
| `d4b6d339`, 2026-12-22 | FAIL: 19 of 20 checks pass, "planted defects" fails in D9-efficacy and D11-efficacy-5b (115 passed, 2 failed) | a gap of the two tests, not of the results: they held the first of eight decisions files against two of the nine events. 41 problems: 37 of the new `binds` of six efficacy records name elements of csr-real-5c, and four records of real-5 that the check asks for stand in the files not read. The build's check reads every file and event, and passes |
| `b1af0d7a`, 2026-12-22 | PASS: 20 of 20 checks, 121 passed in "planted defects" | the two tests mended; its output is below |

The two cases now hold the records as `build.decision_checks` does: 0 problems
unchanged. Each of their five plants must be named by problems of its own record
and of no other (9 for the ANCOVA without the baseline, 3 for each of the four of
D11). Before, a plant counted as seen when there was any problem, so the 41 that
stood without a plant would have hidden one that no longer worked; none had
stopped. `test_a_plant_counts_by_its_own_record_alone` holds that. The same gap
fails the gates real-5a, real-5b and issue-43, which ask for the two cases.

The other evidence tests were read for the same gap, not run, and none has it:
tests/edit, tests/rebuild and tests/score read the safety records, the first
result set or generated kits; tests/separation and tests/byresult hold catalog
records, and every record of real-5 is a custom one; tests/recompute covers the
three events of before (ADR-021); tests/survival brings its own event.

Follow-up for another package: two plants of D11 ("gold's week 8 p-value is week
16's", G1 and H1 of real-5b) no longer reach the proof they were made for. Since
real-3 (`70dc552c`) a layout refuses an analysis that stands in two blocks, and
that stops them first. The plants beside them still hold the proof on gold as it is.

The gate that passed ran on a clean clone of `b1af0d7a`, with its own install and
fetch: queued at 08:19Z on 2026-12-22, in its slot after 42 minutes, ended at
10:14Z with exit code 0. Its output, whole lines, with `...` where lines are left
out; none of them holds a value of the CSR:

```
$ scripts/clean_clone_gate.sh real-5
commit:     b1af0d7aa7cd1590806476926cea3b79ba8e7b9c
...
gate real-5 at commit b1af0d7aa7cd1590806476926cea3b79ba8e7b9c (clean)
...
5663 passed, 116 deselected in 2564.46s (0:42:44)
...
P1 determinism: 200 of 200 files have the same SHA-256 in both builds
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
...
trace: complete
...
results csr-real-5c, engines: 282 results in both, 0 disagree; largest relative difference 2.0e-16 (allowed 1e-09)
results csr-real-5d, engines: 2191 results in both, 0 disagree; largest relative difference 7.9e-16 (allowed 1e-09)
...
grids: 35 outputs, pass
efficacy: 14 tables, 1334 cells; 1252 equal the CSR; classified differences: 82 rule_choice
references: 30 records for 30 outputs with a reference; 30 of them signed off at their present grid (grid sign-offs by role: reviewer 30; by a person's role: 0); 0 cells signed off by a person's role; pass
...
E22: the LS means of Table 14-3.11 are averages over the weeks: the hint holds
CMH: 55 results in both engines, 29 of them without a value in either; largest relative difference 9.7e-16 (allowed 1e-09)
decisions: pass
...
121 passed in 667.45s (0:11:07)
...
PASS  environment          1.2 s
PASS  pins                 2.4 s
PASS  lint                 0.3 s
PASS  registry             0.2 s
PASS  unit tests        2564.5 s
PASS  method vectors      52.8 s
PASS  table tests        109.2 s
PASS  kit                  0.9 s
PASS  P1 determinism     385.7 s
PASS  P2 reproduction      1.6 s
PASS  trace               42.2 s
PASS  results             32.4 s
PASS  tables              57.0 s
PASS  E22 hint            35.9 s
PASS  CMH                  0.0 s
PASS  decisions            5.5 s
PASS  pilot tests        163.5 s
PASS  planted defects    669.0 s
PASS  cache untouched      1.1 s
PASS  ASCII                0.9 s
GATE real-5: PASS

clean clone gate real-5: PASS (clone: /tmp/specfirst-clean-UOON64/specfirst)
...
clone deleted: /tmp/specfirst-clean-UOON64
```

Counted from the lines per table of that log:

| Tables | Cells | Equal | Classified | Cells with results | of them with a complete trace |
| --- | --- | --- | --- | --- | --- |
| the 14 of delivery D2 | 1334 | 1252 | 82 | 930 | 930 |
| all 30 with a CSR page | 14657 | 12708 | 1949 | - | - |
| all 35 grids of the pilot | - | - | - | 15025 | 15025 |

No cell differs without a class. A run of D9 and D11 alone with
`SPECFIRST_STRICT=1`, on the same code and with a build of its own, passed
before the gate (6 passed in 357.84 s). CI succeeds on `b1af0d7a`: checks,
pushcheck and the reader's replay.

### SME points

SME-150 to SME-159 stand in docs/state/sme-review.md, "Track real, work package
real-5", each added with its records. SME-160 to SME-169 are free.
