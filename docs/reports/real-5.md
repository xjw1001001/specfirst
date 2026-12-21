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
under two more tables, is the owner's to say and is open. The full texts of
ADR-053 and of the four amendments were sent on 2026-12-21.

Three things differ from the plan since:

- SME-158 is used: `custom:r5c-cibic-model` is a conflict, not stated. The
  metadata's text of 14-3.02 R.2 has a baseline covariate that its own code,
  the SAP and the data have not.
- `quoted` for a title is narrower than outlined: the same words in the same
  order, where a word of the CSR's may be a shortening of ours.
- In ADLBCW no subject has both a low and a high category in one parameter (0
  of 4,386 pairs of subject and parameter in ADLBC, 0 of 2,887 in ADLBH), so
  its rule for such a subject decides nothing.

### Where each table stands

By `tests/unit/test_real5_5c.py`: both engines on the pinned ADaM, each grid
against its CSR page. No build and no gate has run yet.

| Table | Cells | Differ | Classified | Waits for |
| --- | --- | --- | --- | --- |
| 14-3.02, 14-3.04, 14-3.06 | 33 each | 3 each | 3 each | - |
| 14-3.07 | 51 | 3 | 3 | ADR-053: its title and one note |
| 14-3.08, 14-3.09 | 51 each | 3 each | 3 each | - |
| 14-3.12 | 42 | 10 | 3 | ADR-053: `other_records` for 7 cells |
| 14-6.05, 14-6.06 | - | - | - | steps 4 and 5 |

The cells are those of the grid, the counts under the column header
included.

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
| `custom:eff-baseline-rows` | 3 |
| `custom:eff-cibic-records` | 6 |

### SME points, for docs/state/sme-review.md

#### SME-150 `custom:r5c-npi-mean`: the weeks of the mean NPI-X total score

- Question: over which weeks is the mean NPI-X total score of Table 14-3.12
  taken?
- Where: csr-real-5c.jsonl; gold/adam/adnpimn.yaml; ADR-053, decision 1.
- Options: A, the total scores flagged for Weeks 4 to 24 (the SAP's words). B,
  those of Weeks 6 to 12, as the reference ADQSNPIX has it.
- Recommended: A, pending SME review. Sources: SAP 10.2.1 and 8.2, template
  11, and the Define-XML's description of NPTOTMN.
- Current state: follows A, in ADNPIMN, a dataset of our own. ADQSNPIX is not
  changed.
- Numbers: 214 of 214 mean records of ADQSNPIX equal B, 39 also equal A; 21
  subjects have a score by A and no mean record (evidence/npix_mean_spike.py).
  The CSR's rows of the mean and its model follow A.

#### SME-151 `custom:r5c-npi-baseline`: the Baseline rows of the NPI-X table

- Question: do the Baseline rows of Table 14-3.12 summarize the subjects who
  have a mean of Weeks 4 to 24, or every subject of the efficacy population
  with a baseline score?
- Where: csr-real-5c.jsonl; ADR-053, decision 2.
- Options: A, the subjects with a mean. B, every subject with a baseline score.
- Recommended: A, pending SME review. Source: the Define-XML's metadata of the
  table (14-3.12 R.1) read both from the same records.
- Current state: follows A.
- Numbers: 222 subjects by A, 234 by B; 7 cells differ from the CSR by A, none
  by B.
- With SME-20, the same question for the ANCOVA tables of ADAS-Cog: in 14-3.07
  the CSR follows A (4 cells differ by B); in 14-3.08 and 14-3.09 both give the
  same cells.

#### SME-155 `custom:r5c-texts`: the texts of the efficacy tables

- Question: is it right that these tables take their row and column labels
  from the CSR, their titles from the SAP's list of displays, and their notes
  from the SAP's templates in our words, and leave out one note of the CSR's
  Table 14-3.07 that no document states?
- Where: csr-real-5c.jsonl; ADR-053, decision 5.
- Options: A, as built. B, also print the note, which would be a text without a
  source.
- Recommended: A, pending SME review. Sources: SAP 13.1.1 and 13.1.3,
  templates 6, 7, 8 and 11.
- Current state: follows A.
- Numbers: one note of one table. It says that a week's figures rest on
  assessments made inside the week's window; our numbers follow that.

#### SME-158 `custom:r5c-cibic-model`: the model of CIBIC+

- Question: does the linear model of the CIBIC+ value (Tables 14-3.02, 14-3.04
  and 14-3.06) have a covariate?
- Where: csr-real-5c.jsonl; ADR-015, amendment of real-5.
- Options: A, treatment and pooled site group, no covariate. B, a baseline
  value as covariate too.
- Recommended: A, pending SME review. Sources for A: SAP 3.3, 10.1.2 and
  template 6, and the code of the Define-XML's metadata of 14-3.02 (R.1 and
  R.2). For B: the text of the metadata of R.2 alone.
- Current state: follows A. B cannot be built: CIBIC+ rates a change, and
  ADQSCIBC has no baseline value.
- Numbers: by A every printed cell of the three tables equals the CSR but the
  confidence limits, which differ in their decimals only.
