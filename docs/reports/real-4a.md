# real-4a The ADSL tables of the CSR (14-1.01, 14-1.02, 14-1.03, 14-2.01, 14-4.01): report

Date: 2026-12-15. Branch: `track/real4a`, cut from `track/real4` at
`e876823` (shared piece 2 and the amendments after refcheck), with
`track/real4` merged at `13cc222` and at `14a60f3` (K3, the reader rules
(a), (b) and (1c), S2, S3 and S4 of real-4). Part
`real-4a` of real-4 (ADR-044; docs/reports/real-4.md, section "Plan: the
fan-out"). Nothing was spent: no model was called.

## Status

Done; `specfirst check cdiscpilot01` passes (exit 0). Both engines build the five tables from
the reference ADSL and agree on all 749 results (largest relative
difference 5.0e-13). Of 695 cells, 677 equal their pages of the CSR and
the other 18 are `rule_choice` differences, each with one class, a record
and a proof that holds; every text (titles, column labels, population
line, footnotes) is identical or accepted by the catalogue. Every cell
with a result has a complete path to SDTM columns. The five reference
records are written (`specfirst kit lock --references`); their grids are
signed off by the reviewer against images of the pages (section
"Review"). Every domain point is per recommendation, pending SME review
(SME-100 to SME-104 and SME-111 to SME-113).

## What real-4a writes

| File | What |
| --- | --- |
| `kits/cdiscpilot01/gold/events/csr-real-4a.json` | our reporting event (ARS v1): 3 analysis sets, 8 data subsets, 12 groupings, 6 methods, 79 analyses, 5 outputs |
| `kits/cdiscpilot01/gold/layout/Out14-1-01.yaml` ... `Out14-4-01.yaml` | a layout per table |
| `kits/cdiscpilot01/gold/decisions/csr-real-4a.jsonl` | 15 decision records, `custom:real4a-*` |
| `kits/cdiscpilot01/gold/exceptions/csr-real-4a.yaml` | the classified differences |
| `kits/cdiscpilot01/kit.yaml` | the result set `csr-real-4a` and its outputs; the line of the decisions file under `build.decisions` |
| `tests/unit/test_real4_real-4a.py` | the tests, written first, with plants |

The event embeds no result. It is written from the SAP (sections 6, 9.1,
9.2 and 11.1, templates 1 to 4 and 12), the analysis results metadata of
the Define-XML of the ADaM data (Table_14-1.01, Table_14-1.02,
Table_14-2.01) and the shells of the CSR (which rows and columns a page
has). Every footnote is in our own words, except those that take the
words of the SAP's templates: two that the catalogue of accepted text
differences reads no fact in, and so accepts only identical
(`custom:real4a-footnotes`), and the two of 14-4.01 (template 12).

## Per table

Each table is built by both engines from the reference ADSL and compared
cell by cell and text by text with its pages of the CSR (`specfirst
check`, `build.csr_against`), read by the wide reader with its reading
(ADR-044, decision 3, and its amendment (2)).

| Table | Output | Pages | Reading | Cells | Printed | Equal | Classified | Texts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 14-1.01 populations | Out14-1-01 | 43 | `{stub: 0}` | 24 | 24 | 24 | 0 | 7 identical, 1 accepted |
| 14-1.02 end of study | Out14-1-02 | 44 | `{stub: 0}` | 70 | 59 | 67 | 3 rule_choice | 9 identical, 1 accepted |
| 14-1.03 subjects by site | Out14-1-03 | 45 | `{words: [1] x 12}` | 228 | 220 | 228 | 0 | 19 identical, 1 accepted |
| 14-2.01 demographics | Out14-2-01 | 46 to 48 | `{stub: 0}` | 295 | 248 | 280 | 15 rule_choice | 9 identical, 1 accepted |
| 14-4.01 planned exposure | Out14-4-01 | 62 | `{stub: 0}` | 78 | 78 | 78 | 0 | 11 identical, 2 accepted |

The cells a page does not print (a count's percent where the page prints
the count alone, the empty cells of a heading) are counted, not printed.

### 14-1.01, populations

Every subject of ADSL (the analysis set All Subjects: screen failures are
not in the analysis datasets, SAP section 6) by planned treatment
(TRT01PN), and of them the ITT, safety and efficacy populations, the
subjects who completed Week 24 and those who completed the study, each
with its percent of N (`custom:real4a-populations`; the code of the
analysis results metadata, Table_14-1.01). All 24 cells equal the page;
the footnote is in our own words and the catalogue accepts it
(footnote_reworded).

### 14-1.03, subjects by site

A row per site under its pooled site (SITEGR1 and SITEID together: a
group of the grouping per pair, 17 groups), a total row, and under each
planned treatment and the total three columns: ITT, efficacy, completed
Week 24 (`custom:real4a-sites`). All 228 cells equal the page.

### 14-2.01, demographics

The ITT population by planned treatment and in total
(`custom:real4a-demog-rows`): age, age group, sex, race as origin (E15,
`custom:real4a-origin`), MMSE, duration of disease and its group, years
of education, baseline weight, height and BMI and the BMI group
(`custom:real4a-bmi-group`). A one-way ANOVA for each continuous
characteristic and Pearson's chi-square test for each categorical one
(`custom:real4a-demog-tests`); the MMSE by the one-way ANOVA, a conflict
with SAP section 9.2 (`custom:real4a-mmse-test`): the one-way ANOVA gives
the page's p-value.

The 15 classified differences are `rule_choice` (`custom:real4a-display`):

- 12 p-values: gold shows 3 decimals as SAP template 3 does, the page 4.
  Proof `other_pattern` with the pattern X.XXXX: our result under it is
  the page's text.
- 2 counts of 0 (Race, Other, the placebo and low dose): gold shows "0
  (0%)" as the template's "xx (xx%)", the page the count alone. Proof
  `other_build` with the template "{n}".
- 1 count of 1 (Race, Other, the total): gold shows "1 (0%)", its
  percent rounded to a whole percent, the page a bound below 1 percent.
  Proof `other_build` with display.pvalue's bound "<1%" on the percent
  part (real-4's S3, key `pvalue`); the template is unchanged.

The reader joins footnote 1's word broken at its hyphen at a line end
(real-4's reader rule (1c)): our footnote is then accepted
(footnote_reworded).

### 14-1.02, end of study

The ITT population by planned treatment and in total
(`custom:real4a-eos-status`): the completion status at Week 24 (COMP24FL),
with the Fisher exact test of the treatments on its first row; and the
subjects who terminated before Week 24 (COMP24FL not Y and VISNUMEN below
12) by their reason (DCREASCD; `custom:real4a-reason-terms`), with the
Fisher exact test of the subjects who ended early for that reason
against all other ITT subjects on the rows of an adverse event and of
lack of efficacy (`custom:real4a-eos-tests`, SME-101). Every percent is
of N. The page is read with real-4's reader rules (a), the labels of a
header without rules, and (b), a body line that ends in a colon is a
heading without cells.

The 3 classified differences are `rule_choice`
(`custom:real4a-eos-display`): gold shows the p-values with 3 decimals as
SAP template 2 does, and a value below 0.001 as <0.001.

- 1 p-value (lack of efficacy): the page 4 decimals. Proof
  `other_pattern` with the pattern X.XXXX.
- 2 p-values below 0.0001 (the completion status, an adverse event): the
  page "<.0001". Proof `other_build` with the pattern X.XXXX and
  display.pvalue's bound "<.0001" on the part `p` (S3).

Footnote 1 is in our own words and accepted (footnote_reworded); footnote
2 holds no fact and is the words of SAP template 2, identical to the
page.

### 14-4.01, planned exposure

The average daily dose (ADSL.AVGDD) and the cumulative dose at the end of
study (ADSL.CUMDOSE) by planned treatment, in the safety population: first
of its subjects who completed Week 24, then of all of them; n, mean, SD,
median, minimum and maximum, the decimals of SAP template 12
(`custom:real4a-exposure`; SAP section 11.1). Two column sets (real-4's
K3): the safety population's analyses, and their twins with the suffix
`_C24` on the data subset COMP24FL = Y, in the same analysis set. All 78
cells equal the page. The two footnotes are the words of template 12 and
each holds a fact (the completers; Week 26): the catalogue accepts them
(footnote_reworded). TRT01PN equals TRT01AN for every subject, so planned
and actual treatment give the same columns.

## Decisions (per recommendation, pending SME review)

The base session approved the plan and these points as recommended on
2026-12-14, each marked "(Recommended, pending SME review)" where a
person must still decide it. The 15 records of
`gold/decisions/csr-real-4a.jsonl` (decision record schema v1; every
quote held against its document by the test
`test_every_quote_stands_in_its_document`):

| Record | Unit | Status | What |
| --- | --- | --- | --- |
| `custom:real4a-populations` | tfl-populations | stated | 14-1.01: every ADSL subject, by TRT01PN; ITTFL, SAFFL, EFFFL, COMP24FL, DISCONFL not Y; percent of N (SAP template 1, section 6; Table_14-1.01) |
| `custom:real4a-sites` | tfl-subjects-by-site | stated | 14-1.03: site under pooled site, ITT, efficacy, completed Week 24, a total row (SAP section 7.1, template 4) |
| `custom:real4a-eos-status` | tfl-disposition | stated | 14-1.02: completion status at Week 24 over ITT; the reasons of those who discontinued before Week 24 (COMP24FL not Y, VISNUMEN below 12; Table_14-1.02) |
| `custom:real4a-reason-terms` | tfl-disposition | asked | the values of DCREASCD as the rows of SAP template 2: no document maps them |
| `custom:real4a-eos-tests` | tfl-disposition | stated | Fisher's exact test of the completion status, and of each of the two reasons against all other ITT subjects (SAP section 9.1); the analysis results metadata's code reads otherwise |
| `custom:real4a-demog-rows` | tfl-csr-demographics | stated | 14-2.01: the characteristics of SAP section 9.2 and template 3 over ITT |
| `custom:real4a-origin` | tfl-csr-demographics | asked | race as origin, Hispanic first (E15, E24): no document names the categories |
| `custom:real4a-bmi-group` | tfl-csr-demographics | stated | ADSL.BMIBLGR1, which puts the one subject without a baseline BMI in <25 |
| `custom:real4a-demog-tests` | tfl-csr-demographics | stated | one-way ANOVA and Pearson's chi-square (SAP section 9.2; Table_14-2.01) |
| `custom:real4a-mmse-test` | tfl-csr-demographics | conflict | SAP section 9.2: treatment and site; the analysis results metadata and the page: one-way. Gold builds one-way |
| `custom:real4a-pvalue-row` | tfl-csr-demographics | asked | the p-value on the n row, where template 3 shows age's on its Mean row |
| `custom:real4a-display` | tfl-csr-demographics | stated | SAP templates 1 to 3: whole percents, a 0 with its percent, 3-decimal p-values, <0.001 (house tfl.pvalue.format) |
| `custom:real4a-eos-display` | tfl-disposition | stated | SAP template 2: 3-decimal p-values, <0.001 |
| `custom:real4a-footnotes` | tfl-disposition | stated | the two footnotes with no fact the catalogue reads take the words of SAP templates 2 and 3 |
| `custom:real4a-exposure` | tfl-exposure | stated | 14-4.01: AVGDD and CUMDOSE in the safety population and its completers at Week 24, the decimals and footnotes of SAP template 12 (section 11.1) |

The records take `custom:real4a-*` IDs: the catalog IDs such as
`tfl.pvalue.format` already stand in the kit's other records for CDISC's
example tables, and an ID stands in one record.

## SME points

real-4 numbered five of them (its answers of 2026-12-14); real-4 adds them
to docs/state/sme-review.md at the integration of the parts:

- SME-100, the MMSE test: SAP section 9.2 names a model with treatment
  and site; the analysis results metadata and the page take the one-way
  ANOVA. The registry has no ANOVA with a site term.
  `custom:real4a-mmse-test`.
- SME-101, the Fisher tests of 14-1.02: each reason against all other ITT
  subjects (what reproduces the page: lack of efficacy 0.3281), or the
  reasons in one table among those who terminated early (the analysis
  results metadata's code; lack of efficacy then 0.0114), against SAP
  section 9.1. `custom:real4a-eos-tests`.
- SME-102, the BMI group of a subject without a baseline BMI: ADSL's
  BMIBLGR1 puts the one such subject in <25, as the page prints it.
  `custom:real4a-bmi-group`.
- SME-103, race as origin: the categories and the rule (Hispanic first,
  then RACE), from RACE and ETHNIC (E15). `custom:real4a-origin`.
- SME-104, the output identity: the CSR's demographics take the family
  `custom:csr-demographics` with the axes of CDISC's example (here the
  intent-to-treat population); shared with real-4b.

Three more, numbered by real-4 at the merge of real-4a (2026-12-15):

- SME-111, the reasons for early termination: which value of DCREASCD is
  which row of SAP template 2 (Withdrew Consent as "subject decided to
  withdraw", Physician Decision as "physician decided to withdraw
  subject", I/E Not Met as "protocol criteria not met").
  `custom:real4a-reason-terms`.
- SME-112, where the p-value of a continuous characteristic stands: its n
  row (the page) or its Mean row (template 3, for age).
  `custom:real4a-pvalue-row`.
- SME-113, the display of counts and p-values: the templates' whole
  percents with a 0 shown with its percent and 3-decimal p-values, against
  the page's 4 decimals, a 0 alone and a bound below 1 percent.
  `custom:real4a-display`, `custom:real4a-eos-display`.

## Lessons (numbered by real-4: 248 to 254 of docs/lessons.md, in this order)

- The total column needs a twin of every analysis the group columns show
  (the same method, the grouping of all treatments in place of the
  treatment grouping), the lead and total rows' analyses included
  (`layouts.problems` names each missing one). An event written by script
  makes the twins with their analyses.
- `specfirst check` holds the event's list of contents to the order the
  rows show the analyses (`grid.compare_reference`); `build.csr_against`
  does not. A part's table test calls both.
- A footnote with no number, set, method or dose that the catalogue reads
  is accepted only when identical: rule 4 keeps the CSR's words out of
  git, so such a footnote needs a document's words that are the page's
  (here two of the SAP's templates), or a fact added.
- The catalogue reads method wordings as whole words: "categorical
  variables" names no method, "continuous variable" does.
- In Python, `open(path, "w", newline=...)` with an invalid `newline`
  truncates the file before it raises. It emptied two files of this part
  (one in git, rewritten; one scratch script, replaced by a patch of the
  event). Write with `Path.write_bytes` or check the argument first.
- display.pvalue's bound replaces the whole part it is given to. A percent
  part whose pattern carries the "%" ("XX%") needs the bound "<1%", not
  "<1": with "<1" the other build gave "1 (<1)" and the proof failed.
- A test that leaves out the total twins by their name ("_Tot") does not
  see the twins of column sets (K3). Count the twins a layout shows by its
  suffixes (the total's and each set's) instead: the same test then holds
  both, and finds a twin no layout shows.

## Commands and outputs

Under WSL (Ubuntu 24.04), in the checkout, after `. scripts/env.sh`.

At `16e29e0`, `specfirst build cdiscpilot01` (the lines of this part, and
the last two; the checkout's path in the last line shortened):

```text
results csr-real-4a: Python engine, 79 analyses, 749 rows in 0.0 s (reading the files: 0.8 s)
results csr-real-4a: R engine 4.6.2, 749 rows in 1.4 s; it read the same values of 26 columns
display Out14-1-01: 6 rows x 4 columns, 24 cells; its mock shell; a page for each
display Out14-1-02: 14 rows x 5 columns, 70 cells; its mock shell; a page for each
display Out14-1-03: 19 rows x 12 columns, 228 cells; its mock shell; a page for each
display Out14-2-01: 59 rows x 5 columns, 295 cells; its mock shell; a page for each
display Out14-4-01: 13 rows x 6 columns, 78 cells; its mock shell; a page for each
build cdiscpilot01: 10 datasets, 11704 nodes, 18374 edges, 95 files in build/kits/cdiscpilot01
exit 0
```

At `16e29e0`, `specfirst check cdiscpilot01`, before the reference records
(the lines of this part only, grouped: the schema and engine lines, the
lines of the paths to SDTM, then the comparison with the CSR; left out:
the line that lists the 749 results the reference does not list, and the
two indented lines of csr-real-4a that count the results "reproduced as
printed, but not at the precision of the result pattern", 0 for each
engine). The
only problem of each grid is its missing reference record:

```text
ARS schema (gold/spec/ars/ars_ldm.schema.json): gold/events/csr-real-4a.json fits; gold/ars/csr-real-4a.json fits
results csr-real-4a, Python engine: 0 embedded results, 0 reproduced as printed, 0 with another value, 0 without a result of ours
results csr-real-4a, Python engine: 0 unexplained
results csr-real-4a, R engine: 0 embedded results, 0 reproduced as printed, 0 with another value, 0 without a result of ours
results csr-real-4a, R engine: 0 unexplained
results csr-real-4a: gold/ars/csr-real-4a.json carries the 749 results of the Python ARD as raw values
results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
grid Out14-1-01: 24 cells, 24 print a number; 24 of the 24 cells with results have a complete path to SDTM columns
grid Out14-1-02: 70 cells, 59 print a number; 59 of the 59 cells with results have a complete path to SDTM columns
grid Out14-1-03: 228 cells, 220 print a number; 220 of the 220 cells with results have a complete path to SDTM columns
grid Out14-2-01: 295 cells, 248 print a number; 248 of the 248 cells with results have a complete path to SDTM columns
grid Out14-4-01: 78 cells, 78 print a number; 78 of the 78 cells with results have a complete path to SDTM columns
grid Out14-1-01 against CSR Table 14-1.01: 24 cells, 24 of them printed in the CSR; 24 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-01: 8 texts (titles, column labels, population line, footnotes): 7 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
  footnote 1: accepted, footnote_reworded
grid Out14-1-01: 1 problems
  grid Out14-1-01: Out14-1-01 has no reference record in kit.yaml; write it with `specfirst kit lock cdiscpilot01 --references --reason ...`
grid Out14-1-02 against CSR Table 14-1.02: 70 cells, 59 of them printed in the CSR; 67 equal the CSR, 3 differ, 3 of them with one class and a proof that holds
  cell:Out14-1-02/r2/c5: ours '<0.001', CSR '<.0001' (rule_choice)
  cell:Out14-1-02/r5/c5: ours '<0.001', CSR '<.0001' (rule_choice)
  cell:Out14-1-02/r7/c5: ours '0.328', CSR '0.3281' (rule_choice)
grid Out14-1-02: 10 texts (titles, column labels, population line, footnotes): 9 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
  footnote 1: accepted, footnote_reworded
grid Out14-1-02: 1 problems
  grid Out14-1-02: Out14-1-02 has no reference record in kit.yaml; write it with `specfirst kit lock cdiscpilot01 --references --reason ...`
grid Out14-1-03 against CSR Table 14-1.03: 228 cells, 220 of them printed in the CSR; 228 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
grid Out14-1-03: 20 texts (titles, column labels, population line, footnotes): 19 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
  footnote 1: accepted, footnote_reworded
grid Out14-1-03: 1 problems
  grid Out14-1-03: Out14-1-03 has no reference record in kit.yaml; write it with `specfirst kit lock cdiscpilot01 --references --reason ...`
grid Out14-2-01 against CSR Table 14-2.01: 295 cells, 248 of them printed in the CSR; 280 equal the CSR, 15 differ, 15 of them with one class and a proof that holds
  cell:Out14-2-01/r11/c5: ours '0.141', CSR '0.1409' (rule_choice)
  cell:Out14-2-01/r14/c5: ours '0.648', CSR '0.6477' (rule_choice)
  cell:Out14-2-01/r18/c1: ours '0 (0%)', CSR '0' (rule_choice)
  cell:Out14-2-01/r18/c2: ours '0 (0%)', CSR '0' (rule_choice)
  cell:Out14-2-01/r18/c4: ours '1 (0%)', CSR '1 ( <1%)' (rule_choice)
  cell:Out14-2-01/r19/c5: ours '0.595', CSR '0.5947' (rule_choice)
  cell:Out14-2-01/r2/c5: ours '0.593', CSR '0.5934' (rule_choice)
  cell:Out14-2-01/r25/c5: ours '0.153', CSR '0.1530' (rule_choice)
  cell:Out14-2-01/r31/c5: ours '0.789', CSR '0.7885' (rule_choice)
  cell:Out14-2-01/r33/c5: ours '0.388', CSR '0.3875' (rule_choice)
  cell:Out14-2-01/r39/c5: ours '0.003', CSR '0.0030' (rule_choice)
  cell:Out14-2-01/r45/c5: ours '0.126', CSR '0.1262' (rule_choice)
  cell:Out14-2-01/r51/c5: ours '0.013', CSR '0.0133' (rule_choice)
  cell:Out14-2-01/r57/c5: ours '0.233', CSR '0.2326' (rule_choice)
  cell:Out14-2-01/r8/c5: ours '0.144', CSR '0.1439' (rule_choice)
  9 section headings stand on the line of their first row in the CSR, each read as the heading and the row
grid Out14-2-01: 10 texts (titles, column labels, population line, footnotes): 9 identical, 1 accepted (footnote_reworded 1), 0 differ, 0 of them with one class and a proof that holds
  footnote 1: accepted, footnote_reworded
grid Out14-2-01: 1 problems
  grid Out14-2-01: Out14-2-01 has no reference record in kit.yaml; write it with `specfirst kit lock cdiscpilot01 --references --reason ...`
grid Out14-4-01 against CSR Table 14-4.01: 78 cells, 78 of them printed in the CSR; 78 equal the CSR, 0 differ, 0 of them with one class and a proof that holds
  2 section headings stand on the line of their first row in the CSR, each read as the heading and the row
grid Out14-4-01: 13 texts (titles, column labels, population line, footnotes): 11 identical, 2 accepted (footnote_reworded 2), 0 differ, 0 of them with one class and a proof that holds
  footnote 1: accepted, footnote_reworded
  footnote 2: accepted, footnote_reworded
grid Out14-4-01: 1 problems
  grid Out14-4-01: Out14-4-01 has no reference record in kit.yaml; write it with `specfirst kit lock cdiscpilot01 --references --reason ...`
```

`python -m pytest tests/unit/test_real4_real-4a.py` at `16e29e0`:

```text
18 passed
```

`make lint` (ruff check) and `make ascii` at `16e29e0`:

```text
All checks passed!
ASCII check: 2118 files checked, 0 with non-ASCII bytes
```

`specfirst kit lock cdiscpilot01 --references --reason ...` (commit
`b9e9073`):

```text
kit cdiscpilot01: Out14-1-01: grid none -> 524c38603446
kit cdiscpilot01: Out14-1-02: grid none -> cfaf6987b6a9
kit cdiscpilot01: Out14-1-03: grid none -> 80fa5bcfdac1
kit cdiscpilot01: Out14-2-01: grid none -> b500778f800e
kit cdiscpilot01: Out14-4-01: grid none -> a44aae8dfc67
kit cdiscpilot01: reference records rewritten from a parse of the fetch cache; 5 changed; a changed grid needs a new sign-off
```

After the sign-offs, at `4b2fa92`: `specfirst build cdiscpilot01` (exit 0,
the same lines as above but the R engine's time, 1.08 s) and `specfirst check cdiscpilot01`, which passes
(its summary lines and the lines of this part's grids; the cells and
texts of each grid are those above):

```text
P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
ARS schema (gold/spec/ars/ars_ldm.schema.json): gold/events/csr-real-4a.json fits; gold/ars/csr-real-4a.json fits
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
exit 0
```

## Review

docs/reports/real-4a.review.md (rule R7), by an independent agent with a
fresh context, at `00ade55`: pass with minor findings.

- Grids against the page images: pass. The five parsed grids hash to
  their records; the reviewer rendered the seven pages again from the
  pinned PDF, byte for byte the images it read, and found every field of
  each grid on its page and nothing more. It signed the five grids in
  gold/signoffs.jsonl (role reviewer).
- The 18 exceptions: pass. Each CSR value is the page's; each proof gives
  the page's text from the raw value of the ARS file.
- The report and the gold: pass with minor findings, F1 to F5 minor, F6
  to F11 notes. Fixed in `4b2fa92`: F1 (the count of the records), F2
  (the pooling of sites is SAP section 7.1), F3 (the MMSE p-value is on
  page 46), F4 (the house's p-value rule named as the bound of the
  demographics table; both display records pending SME review), F5 (the
  record a layout comment names), F6 (the event's description), F7 (this
  report says how its check excerpt is cut), F9 (real-4 adds the SME
  numbers to the review list), F11 (how "entered in study" is read). F8
  is the check after the sign-offs, above. F10 is a note for real-4's
  review: two footnotes in git are words of the SAP's templates that the
  CSR also prints; they come from the SAP, a public document of the kit.

Pass 2, at `531d57e`: pass. Its two wording points on F7 (the two lines
the first check excerpt leaves out; the R engine's time of the second
build) are fixed in the commit after it; no number changed.
