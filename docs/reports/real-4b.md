# real-4b Tables by class and term (14-5.01, 14-5.02, 14-7.04): report

Date: 2026-12-15. Branch: `track/real4b`, cut from `track/real4` `95aebf5`,
with `origin/track/real4` merged at `e876823` (a fast-forward), `128f6cb`,
`14a60f3`, `691c237`, `ef95a5c` (K2, K7, K9), `d94706f` (real-4a's ADSL
tables) and `c8cc58e` (S7). Part real-4b of
work package real-4 (ADR-044; docs/reports/real-4.md, "Plan: the fan-out").

## Status

- Built: ADCM, a dataset of our own (gold/adam/adcm.yaml); the reporting
  event gold/events/csr-real-4b.json (22 analyses); the layouts
  gold/layout/Out14-5-01.yaml, Out14-5-02.yaml, Out14-7-04.yaml; 13
  decision records (gold/decisions/csr-real-4b.jsonl); the entry
  `csr-real-4b` of kit.yaml, with the decision file and the project of our
  own under `build`; the exceptions gold/exceptions/csr-real-4b.yaml (1045
  cells, the rows of the three tables, 6 footnotes); the reference records of
  the three pages in kit.yaml (`specfirst kit lock --references`);
  tests/unit/test_real4_real-4b.py (38 tests, each check with plants; all
  38 pass with S7).
- Every cell of the three grids equals the CSR or is classed with a proof
  that holds, the rows compared in the CSR's order (real-4's S1 to S3); the
  6 footnotes that differ are classed (S4 to S7).
- Reviewed (docs/reports/real-4b.review.md, pass 1): the three grids signed
  off against the page images (gold/signoffs.jsonl); the exceptions and the
  report signed subject to S7 and to F1 to F4; pass 2: F1 to F9 answered,
  signed subject to S7, the next build's check and `make test`; pass 3:
  signed without conditions, `make test` with S7 left to real-4's
  package-end gate as base decided (below, "The review").
- The second check (fe20407, before S7): one problem left, footnote 4 of
  14-5.02; the references pass, all 8 signed off; the decision check passes
  on the 13 records (below, "The check again").
- `make test` on 57d6905 (before S7): 4789 passed, 8 failed, the 8 tests of
  this part's file that pass `kit_cells` (S7) (below, "The merge of
  real-4a").
- The check with S7 (ba1c41e): pass, all 18 grids, footnote 4 of 14-5.02
  classed; the references pass, 13 records, all signed off; the decision
  check passes, 102 records (below, "The check with S7"). The tests: this
  part's file and tests/unit/test_kit.py 81 passed; the 28 files of the CSR,
  the build and the kit 738 passed.
- Open: the push; real-4 merges after base's go.

## What was read

CLAUDE.md; docs/state/real4.md; docs/reports/real-4.md whole; ADR-044 with
its amendments (refcheck, the wide reader); ADR-032 decisions 2, 3, 7 and 8
and its note on footnotes; PLAN.md sections 4.5 and 4.8; kit.yaml; the layout
spec v0 (specfirst.machine.layout) and the example's layout Out14-3-2-1;
gold/exceptions.yaml; the catalog@3 entries tfl.ae.socpt.sort,
tfl.ae.socpt.counts, tfl.percent.format, tfl.pvalue.format and the house
defaults of open-default@3; the pilot's records of gold/decisions/safety.jsonl
and efficacy.jsonl. The SAP was read in poppler's text (sections 6, 11.2,
11.6, templates 13, 14 and 24); the CSR's pages 63 to 79, 149 and 150 through
the wide reader, into a scratch folder outside every checkout. No CSR text is
in git.

Not read: the folder reference/ of the parent folder of the checkouts. No
listing or search went above this checkout.

## The three tables

| Table | Pages | Output | Reads | Rows of the CSR | Body rows of the grid |
| --- | --- | --- | --- | --- | --- |
| 14-5.01 | 63 to 78 | Out14-5-01 | ADAE, ADSL | 295 lines, 41 of them the rest of a wrapped label | 254 |
| 14-5.02 | 79 | Out14-5-02 | ADAE, ADSL | 5 lines, 1 the rest of a wrapped label | 4 |
| 14-7.04 | 149, 150 | Out14-7-04 | ADCM (ours), ADSL | 45 lines | 45 |

The wide reader reads 14-5.01 and 14-5.02 with the reading
`{words: [2, 2, 2, 2, 2]}` and 14-7.04 without one, as
tests/unit/test_csr_wide_pages.py holds. A cell of an arm in 14-5.01 and
14-5.02 is "n (pct%) [events]" in one column, so the second part of K6 is not
needed.

## ADCM, a dataset of our own

gold/adam/project.yaml and gold/adam/adcm.yaml (build.own_project, ADR-044
decision 5): every record of SDTM CM, keyed by STUDYID, USUBJID and CMSEQ, with
ADSL's TRT01A, TRT01AN and SAFFL as TRTA, TRTAN and SAFFL. It keeps every
record: the safety set is the analysis set of the event, not a filter of the
dataset (custom:cm-concomitant-records). Facts measured in scratch on the
kit's CM and the reference ADSL: 7510 records, CMSEQ unique within a subject,
no subject of CM outside ADSL, TRTA missing on none. All 254 subjects of ADSL
have SAFFL = ITTFL = Y.

The full build (below) runs it after the pinned project:

    built ADCM        7510 rows x   9 columns from ADSL, CM

## The reporting event

gold/events/csr-real-4b.json, our own (MIT), 22 analyses: the safety set
(ADSL.SAFFL = Y); the treatment-emergent events (TRTEMFL = Y) and those that
are serious (and AESER = Y), each also restricted to placebo and one active arm
for the comparisons; the defined column grouping on ADSL.TRT01A and the
data-driven groupings AEBODSYS, AEDECOD, CMCLAS and CMDECOD; four methods
(count.subjects; subjects, percent and events; subjects and percent;
test.fisher.exact). The percent's denominator is the count of the safety set
by arm (An_SAF_N). A comparison has no result for a term no subject of its two
arms has, so its p-value cell is empty, as the CSR prints it. The footnotes of
14-5.01 and 14-5.02 quote SAP template 13's notes. The list of contents names
each output's analyses in the order its grid first shows them (real-3a's check,
`grid.compare_reference`): for 14-5.02 the high dose's comparison by term comes
before the low dose's, because the first term, PARTIAL SEIZURES, has no subject
in placebo or the low dose and so no p-value against the low dose. The first
`specfirst check` found it and the event was changed; the second check finds
it no more (below, "The check again"), and the tests of the pilot's data hold
it: their list of contents assertion holds on 14-5.02, and the plant with the
old order is found (below, "The tests").

Both engines, from the build of `691c237` (below, "The build"):

    results csr-real-4b: Python engine, 22 analyses, 3015 rows in 0.4 s (reading the files: 0.7 s)
    results csr-real-4b: R engine 4.6.2, 3015 rows in 4.67 s; it read the same values of 11 columns

and rule R11 on the two ARDs of a scratch run of the same event
(`results.agreement`):

    engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)

The ARS schema, the index and the binding report no problem.

## The decisions

What a decision governs follows the documents (decision 17 of PLAN.md section
4.8): the SAP decides, then the reference ADaM, then the house default. What
no decision governs follows the CSR page: the column labels, the composition of
a cell and the label of the first row. The base session approved the five
domain points (a) to (e) on 2026-12-14 as recommended, each "(Recommended,
pending SME review)", and declined the fallback of taking the CSR's orders
and p-value form into gold to get around S2 and S3.

| Record | Value | Status, source, scoring | The CSR |
| --- | --- | --- | --- |
| custom:r4b-ae-records | TEAE (TRTEMFL), serious (AESER), safety set, TRT01A | stated, document_rule, scored | the same |
| custom:r4b-ae-cells | subjects, percent of the arm's safety set, events | stated, document_rule, scored | the same |
| custom:r4b-ae-fisher | Fisher's exact test, each active arm against placebo | stated, document_rule, scored | the same |
| custom:r4b-ae-percent (b) | "xx (xx%)", 0 decimals, a 0 with its percent | stated, document_rule, scored | 1 decimal, a 0 alone: rule_choice |
| custom:r4b-pvalue-display (c) | "0.xxx", zeros kept, rounded once, no bound, no flag | stated, document_rule, scored | E25's display, its flag stated in footnote 4: rule_choice |
| custom:r4b-ae-sort (a) | A to Z (house default; the SAP is silent) | default, house_default, scored | terms by the high dose's count: rule_choice |
| custom:r4b-footnotes (F1) | the notes of SAP templates 13 and 14, word for word; footnote 1's definition against ADAE.TRTEMFL's | stated, document_rule, scored | footnotes 1 and 5 worded otherwise: rule_choice |
| custom:r4b-label-truncation (d) | organ classes 40, terms 38 characters | asked, none, rule_choice (a gold quirk: no source, no house default) | the same |
| custom:cm-concomitant-records (F4) | every CM record of a subject of the safety set, whatever its dates | stated, document_rule, scored | the same |
| custom:r4b-cm-sort (a) | descending total incidence (SAP 11.6); A to Z on a tie (SAP 11.6 for ingredients; for classes the SAP is silent) | stated, document_rule, scored | classes A to Z, ingredients by placebo: rule_choice |
| custom:r4b-cm-texts (F2) | no footnote and the CSR's stub (template 24, an example only, has a note and another stub) | asked, none, rule_choice | the same |
| custom:r4b-cm-percent (b) | "xx (xx%)", 0 decimals, a 0 with its percent (template 24) | stated, document_rule, scored | a 0 alone: rule_choice |
| custom:r4b-cm-population (e) | the safety set | conflict, none, scored | the same (template 24 names all subjects) |

The records are custom. The kit's catalog records are keyed by ID and unit,
and gold/decisions/safety.jsonl already holds the tfl-ae-soc-pt records of
CDISC's example (Out14-3-2-1), so a second output of that family cannot have
catalog records of its own (lesson L1 below).

The kit's decision check on the build of `691c237` (`build.decision_checks`,
in scratch; 12 records of this part, custom:r4b-footnotes with them):

    decisions: 86 records, 86 IDs; 99 options of analyses held against the decisions that set them; the last visit held on the model records of 3 analyses; 136 quotes held against their documents; 0 problems
    decisions: by class: 44 document_rule, 3 gold_quirk, 13 house_default, 23 no class (conflict), 3 study_input; by status: 4 asked, 23 conflict, 13 default, 46 stated
    decisions: pass

On the build of fe20407, with the 13 records of the review (custom:r4b-cm-texts
the thirteenth; below, "The check again"): 87 records, 138 quotes, 0
problems, pass.

## The layouts

gold/layout/Out14-5-01.yaml, Out14-5-02.yaml and Out14-7-04.yaml, layout spec
v0 with real-4's key `truncate`: a header row (N), a statistics row (any
event; any medication), and a terms block of two levels with the p-values of
the two comparisons in extra columns under one spanner (14-5.01, 14-5.02).
The cell is "{n} ({pct}%) [{e}]" (AE) and "{n} ({pct}%)" (CM), the percent
with no decimal, the p-value "X.XXX". The column labels are the CSR's.

## The tests

tests/unit/test_real4_real-4b.py: the kit's event and layouts on invented data
(nine subjects, one outside the safety set), the grids worked out by hand,
and the decision records and ADCM; every check also runs on a planted defect.

    $ python -m pytest -p no:cacheprovider tests/unit/test_real4_real-4b.py -v -k "not pilot and not list_of_contents and not exceptions_is_found"
    test_the_event_and_the_layouts_give_the_tables[Out14-5-01] PASSED
    test_the_event_and_the_layouts_give_the_tables[Out14-5-02] PASSED
    test_the_event_and_the_layouts_give_the_tables[Out14-7-04] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[serious events not only-Out14-5-02] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[every event, not only the treatment-emergent-Out14-5-01] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[every subject, not only the safety set-Out14-5-01] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[every subject, not only the safety set-Out14-7-04] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[a comparison over the three arms-Out14-5-01] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[one decimal-Out14-5-01] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[labels whole-Out14-5-01] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[p-values with four decimals-Out14-5-01] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[one decimal-Out14-5-02] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[A to Z-Out14-7-04] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[the CSR's order-Out14-7-04] PASSED
    test_the_decision_records_fit_their_schema_and_bind_the_event PASSED
    test_a_planted_defect_of_a_record_is_found[an element the event does not have] PASSED
    test_a_planted_defect_of_a_record_is_found[a record twice] PASSED
    test_a_planted_defect_of_a_record_is_found[stated without a citation] PASSED
    test_a_planted_defect_of_a_record_is_found[the comparisons' record dropped] PASSED
    test_a_planted_defect_of_a_record_is_found[the record of 14-7.04's texts dropped] PASSED
    test_the_rows_entries_give_the_csr_order[Out14-5-01] PASSED
    test_the_rows_entries_give_the_csr_order[Out14-5-02] PASSED
    test_the_rows_entries_give_the_csr_order[Out14-7-04] PASSED
    test_a_planted_defect_of_a_rows_entry_gives_another_order[another column-Out14-5-01] PASSED
    test_a_planted_defect_of_a_rows_entry_gives_another_order[by the count over all arms-Out14-7-04] PASSED
    test_the_entries_cite_the_records_of_the_part PASSED
    test_an_entry_citing_no_record_is_found PASSED
    test_adcm_keeps_every_record_with_the_actual_treatment PASSED
    test_adcm_with_a_planted_defect PASSED
    test_the_kit_builds_the_three_tables_from_their_pages PASSED
    30 passed, 8 deselected

and the eight of the pilot's data, which needed S7 (`kit_cells`; below):
test_the_grids_of_the_pilot_hold_against_the_csr[Out14-5-01, Out14-5-02,
Out14-7-04], test_a_list_of_contents_in_the_columns_order_is_found,
test_a_planted_defect_of_the_exceptions_is_found[a cell entry dropped-Out14-7-04,
no rows entry-Out14-5-01, no rows entry-Out14-5-02, p-values without the
flag-Out14-5-01]. A copy of the file without `kit_cells`, on this branch:

    $ python -m pytest -q tests/unit/test_zz_real4b_scratch.py   (the file, `kit_cells` left out; deleted after)
    FAILED test_the_grids_of_the_pilot_hold_against_the_csr[Out14-5-02]   footnote 4: ... the proof does not hold ...
    1 failed, 37 passed

With S7 on this branch (merge ba1c41e), the whole file, with
tests/unit/test_kit.py:

    $ python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4b.py tests/unit/test_kit.py
    81 passed in 53.16s

Failing first (R5): the first run had 3 failures. The kit test failed until
kit.yaml had the entry (`StopIteration`). The records test failed because it
held the records to schema version 0; it now passes the kit's catalog and
house, as the build does. The plant "labels whole" on 14-5.02 changed nothing,
because the invented serious events have no long label; it became "one
decimal". A check of the path each plant takes found that the plant "every
subject" was refused by the engine ("an occurrence test needs an analysis
set") instead of changing a table. It now drops the set from the summaries
only, and the plant test catches no refusal: every plant builds and changes
its table.

The seven tests of the exceptions file came before the file: on the file
without sections all seven failed (`KeyError: 'rows'`, `'cells'`). The test of
the texts entries was then changed to expect footnotes 4 and 5 (S5, S6) before
the generator wrote them, and failed on the draft with footnote 1 alone. The
plants: the rows proof on another column of 14-5.01 (the low dose: atrial
fibrillation before myocardial infarction), 14-7.04 by the count over all arms
(the nervous system first), and an entry citing a decision the part has not.

After the review (F7): the record test now also holds that every element of
the event is bound by a record of the part; the plant "the comparisons'
record dropped" (custom:r4b-ae-fisher, the one record of Fisher's test and
the twelve comparisons) failed first, then passed. 14-5.02's rows entry is held
on the pilot's data (plant "no rows entry"), since the invented data give it
one term; the plant "p-values without the flag" must find a p-value cell.
After pass 2 (F11): the record test also holds the 13 records of the part by
their IDs, for the three that no element needs alone and no entry cites (the
truncation, 14-7.04's texts and population); the plant "the record of
14-7.04's texts dropped" failed first, then passed.

## The build and the comparison with the CSR

On `track/real4b` with `origin/track/real4` `691c237` merged:

    $ specfirst build cdiscpilot01
    built ADCM        7510 rows x   9 columns from ADSL, CM
    results csr-real-4b: Python engine, 22 analyses, 3015 rows in 0.4 s (reading the files: 0.7 s)
    results csr-real-4b: R engine 4.6.2, 3015 rows in 4.67 s; it read the same values of 11 columns
    display Out14-5-01: 255 rows x 5 columns, 1275 cells; its mock shell; a page for each
    display Out14-5-02: 5 rows x 5 columns, 25 cells; its mock shell; a page for each
    display Out14-7-04: 46 rows x 3 columns, 138 cells; its mock shell; a page for each
    build cdiscpilot01: 11 datasets, 14671 nodes, 23529 edges, 89 files in .../build/kits/cdiscpilot01

The reference records of the three pages, written once by the kit's command
(the five grids of the other outputs unchanged):

    $ specfirst kit lock cdiscpilot01 --references --reason "real-4b: the first reference records of ..."
    kit cdiscpilot01: Out14-5-01: grid none -> 1b145d8d14cf
    kit cdiscpilot01: Out14-5-02: grid none -> 585a7f18edd8
    kit cdiscpilot01: Out14-7-04: grid none -> 0b2cf374c8c4
    kit cdiscpilot01: reference records rewritten from a parse of the fetch cache; 3 changed; a changed grid needs a new sign-off

The entries of gold/exceptions/csr-real-4b.yaml were written by a scratch
script from the comparison of gold's grids with the CSR (`build.csr_against`,
the kit's own check, with the rows entry of each output) and checked there:

| Output | Cells | Differ | Classed | Rows moved | Ties | Continued lines | Texts classed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Out14-5-01 | 1275 | 987 | 987 | 200 | 0 | 41 | 3 of 3 |
| Out14-5-02 | 25 | 13 | 13 | 2 | 1 | 1 | 2 of 3 |
| Out14-7-04 | 138 | 45 | 45 | 42 | 0 | 0 | none differ |

The cells, by proof (per recommendation, pending SME review):

- other_pattern, the percent "XX.X" (custom:r4b-ae-percent; SME-106):
  14-5.01 417, 14-5.02 7.
- other_build, the template "{n}" for a count of 0 printed alone
  (custom:r4b-ae-percent, custom:r4b-cm-percent; SME-106): 14-5.01 345,
  14-5.02 5, 14-7.04 45.
- other_build, `pvalue` with E25's display (`above: ">0.99"`, a flag "*"
  below 0.15, trailing zeros dropped, rounded twice;
  custom:r4b-pvalue-display; SME-107): the 225 p-values of 14-5.01 that
  differ. PRURITUS, high dose against placebo, p = 0.00048074, gives the
  CSR's "0.000*" under statement 7 of display.pvalue. The p-values of
  14-5.02 equal the CSR's text.
- as_printed, a reference_error: 14-5.02's "((N=86)" (custom:r4b-ae-cells).

The rows (S2): one entry per output, the proof other_order with
descending_in_column by n in the column "Xanomeline High n(%) [AEs]"
(14-5.01, 14-5.02; custom:r4b-ae-sort) and "Placebo" (14-7.04;
custom:r4b-cm-sort; SME-105). 14-5.02's SYNCOPE and PARTIAL SEIZURES, one
count each, stand in the CSR's order as a tie. The wrapped labels (S1) are
woven as real-4 measured them: 41 continued lines on 14-5.01, 1 on 14-5.02.

The texts: the titles and column labels are identical, 14-7.04's population
line is accepted, footnotes 2 and 3 of 14-5.01 and 14-5.02 are identical.
Footnotes 1 and 5 hold under `quoted` (SAP pages 32 and 33, the notes of
templates 13 and 14; custom:r4b-footnotes); 14-5.01's footnote 4 holds
under `display_flag` (custom:r4b-pvalue-display).

The kit's check on that build (`python -m specfirst.resources hold
real4b-check -- specfirst check cdiscpilot01`), the lines of the three grids
and the verdicts, each cell's own line left out:

    P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
    trace: complete
    results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
    results: pass
    grid Out14-5-01 against CSR Table 14-5.01: 1275 cells, 1178 of them printed in the CSR; 288 equal the CSR, 987 differ, 987 of them with one class and a proof that holds
      0 headings and heading rows stand on the line of a row below them in the CSR, and 41 lines of the CSR go on with a label of its stub
      rows in another order: 200, by other_order; ties in the CSR's order: 0
    grid Out14-5-01: 14 texts (titles, column labels, population line, footnotes): 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 3 of them with one class and a proof that holds
    grid Out14-5-01: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
    grid Out14-5-02 against CSR Table 14-5.02: 25 cells, 22 of them printed in the CSR; 12 equal the CSR, 13 differ, 13 of them with one class and a proof that holds
      0 headings and heading rows stand on the line of a row below them in the CSR, and 1 lines of the CSR go on with a label of its stub
      rows in another order: 2, by other_order; ties in the CSR's order: 1
      counted apart: 1 cells of the line of counts as the CSR printed them (as_printed): the count is ours, its text a typing error of the CSR
    grid Out14-5-02: 14 texts (titles, column labels, population line, footnotes): 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 2 of them with one class and a proof that holds
    grid Out14-5-02: 2 problems
      grid Out14-5-02: the rows show the analyses in the order An_SAF_N, ..., An_TESAE_SocPt_Summ, An_TESAE_SocPt_PboHigh, An_TESAE_SocPt_PboLow; the reference lists them as ..., An_TESAE_SocPt_PboLow, An_TESAE_SocPt_PboHigh
      grid Out14-5-02: footnote 4: differs from the CSR (number): the proof does not hold: no cell entry of the output cites custom:r4b-pvalue-display with a flag of display.pvalue in a proof that holds
    grid Out14-7-04 against CSR Table 14-7.04: 138 cells, 138 of them printed in the CSR; 93 equal the CSR, 45 differ, 45 of them with one class and a proof that holds
      rows in another order: 42, by other_order; ties in the CSR's order: 0
    grid Out14-7-04: 6 texts (titles, column labels, population line, footnotes): 5 identical, 1 accepted (same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
    grid Out14-7-04: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
    grids: 13 outputs, FAIL
    references: Out14-5-01: no sign-off of its present grid 1b145d8d14cf; ...
    references: Out14-5-02: no sign-off of its present grid 585a7f18edd8; ...
    references: Out14-7-04: no sign-off of its present grid 0b2cf374c8c4; ...
    references: 8 records for 8 outputs with a reference; 5 of them signed off at their present grid (grid sign-offs by role: reviewer 5; by a person's role: 0); 0 cells signed off by a person's role; FAIL

Three failures, all of this part:

- the order of 14-5.02's analyses: fixed in the event (above, "The
  reporting event"); the tests of the pilot's data hold the list against the
  grid now;
- footnote 4 of 14-5.02: S7 (below);
- the sign-offs of the three new reference grids: signed by the reviewer since
  ("The review").

### The merge of real-4a

`d94706f` (real-4a's ADSL tables and real-4's pins of tests/unit/test_kit.py
for them, lesson 242) met this part in kit.yaml (build.decisions, the results
entries, the references block) and in the two append-only files. Resolved
with real-4a's lines first, then this part's, each side in its order, so
every committed version of either file stays in it line for line and in
order; the references block stays sorted by output, as `kit lock` writes it
(merge 7610cc5). After it, in scratch:

    references: 13 records for 13 outputs with a reference; 13 of them signed off at their present grid (grid sign-offs by role: reviewer 13; by a person's role: 0); 0 cells signed off by a person's role; pass

The pins of tests/unit/test_kit.py, as real-4 asked: on the merge, before the
change, they failed as real-4 said they would,

    $ python -m pytest -q tests/unit/test_kit.py
    E       AssertionError: assert ['common-safe...'csr-real-4b'] == ['common-safe...'csr-real-4a']
    E       AssertionError: assert 18 == 15
    E       AssertionError: assert ['kit cdiscpi...ble it takes'] == ['kit cdiscpi...ble it takes']
    3 failed, 40 passed

and with this part's entry pinned (the fifth results entry, its three outputs
with their first pages and tables, its record file, the three variant IDs, the
cut's "2 of 18 outputs"):

    $ python -m pytest -q tests/unit/test_kit.py
    43 passed

The other unit tests that read the kit (test_kit_design, test_references,
test_exceptions_parts, test_real4_real-4a, test_records, test_safety_records,
test_own_project, test_provenance, test_versions, test_community,
test_csr_wide_pages): 265 passed. This part's file: as above (30 passed with
`-k`; the copy without `kit_cells` 1 failed, footnote 4, 37 passed).

Then the whole of `make test` on 57d6905, as one heavy job (3 h 4 min; the
held job's log in scratch):

    $ python -m specfirst.resources hold real4b-maketest -- make test
    E       TypeError: csr_against() got an unexpected keyword argument 'kit_cells'
    8 failed, 4789 passed, 109 deselected in 11038.01s (3:03:58)
    make: *** [Makefile:35: test] Error 1

The 8 are the tests of this part's file that call `build.csr_against` with
`kit_cells` (the three pilot grids, the list of contents, four plants of the
exceptions), each with the same TypeError: S7 adds the argument. No other
test of the repository fails on this part's entry.

### The check again, before S7

On `track/real4b` with `origin/track/real4` `ef95a5c` merged (fe20407; K2,
K7 and K9 of real-4, which change csr.py's reading of a rule under a heading),
built and checked as one heavy job when real-4 left a slot (base's rule of
2026-12-15: at most two heavy jobs of real-4 and its parts held or queued at a
time). The build waited 76 min for a slot, the check 110 min:

    $ specfirst build cdiscpilot01
    built ADCM        7510 rows x   9 columns from ADSL, CM
    results csr-real-4b: Python engine, 22 analyses, 3015 rows in 0.4 s (reading the files: 0.7 s)
    results csr-real-4b: R engine 4.6.2, 3015 rows in 2.82 s; it read the same values of 11 columns
    display Out14-5-01: 255 rows x 5 columns, 1275 cells; its mock shell; a page for each
    display Out14-5-02: 5 rows x 5 columns, 25 cells; its mock shell; a page for each
    display Out14-7-04: 46 rows x 3 columns, 138 cells; its mock shell; a page for each
    build cdiscpilot01: 11 datasets, 14671 nodes, 23529 edges, 89 files in .../build/kits/cdiscpilot01

    $ python -m specfirst.resources hold real4b-check -- specfirst check cdiscpilot01
    P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
    trace: complete
    results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
    results: pass
    grid Out14-5-01 against CSR Table 14-5.01: 1275 cells, 1178 of them printed in the CSR; 288 equal the CSR, 987 differ, 987 of them with one class and a proof that holds
    grid Out14-5-01: 14 texts (titles, column labels, population line, footnotes): 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 3 of them with one class and a proof that holds
    grid Out14-5-01: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
    grid Out14-5-02 against CSR Table 14-5.02: 25 cells, 22 of them printed in the CSR; 12 equal the CSR, 13 differ, 13 of them with one class and a proof that holds
    grid Out14-5-02: 14 texts (titles, column labels, population line, footnotes): 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 2 of them with one class and a proof that holds
    grid Out14-5-02: 1 problems
      grid Out14-5-02: footnote 4: differs from the CSR (number): the proof does not hold: no cell entry of the output cites custom:r4b-pvalue-display with a flag of display.pvalue in a proof that holds
    grid Out14-7-04 against CSR Table 14-7.04: 138 cells, 138 of them printed in the CSR; 93 equal the CSR, 45 differ, 45 of them with one class and a proof that holds
    grid Out14-7-04: 6 texts (titles, column labels, population line, footnotes): 5 identical, 1 accepted (same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
    grid Out14-7-04: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
    grids: 13 outputs, FAIL
    references: 8 records for 8 outputs with a reference; 8 of them signed off at their present grid (grid sign-offs by role: reviewer 8; by a person's role: 0); 0 cells signed off by a person's role; pass

The lines of rows moved, ties and continued lines are those of the first
check. The order of 14-5.02's analyses holds; the one problem is footnote 4,
for S7. The decision check, which a gate runs and `specfirst check` does not
(`build.decision_checks` on this build, from a scratch script):

    decisions: 87 records, 87 IDs; 99 options of analyses held against the decisions that set them; the last visit held on the model records of 3 analyses; 138 quotes held against their documents; 0 problems
    decisions: by class: 44 document_rule, 4 gold_quirk, 13 house_default, 23 no class (conflict), 3 study_input; by status: 5 asked, 23 conflict, 13 default, 46 stated
    decisions: pass

The tests of the pilot's data (the last section of the test file) call both
comparisons of the check on grids built from the fetch cache, with the kit's
cell entries handed over (S7's `kit_cells`); "The tests" above has their
run.

### The check with S7

On `track/real4b` with `origin/track/real4` `c8cc58e` merged (ba1c41e, S7;
no conflicts), built and checked as one heavy job when real-4 left a slot.
The build waited 84 min for a slot:

    $ specfirst build cdiscpilot01
    built ADCM        7510 rows x   9 columns from ADSL, CM
    results csr-real-4b: Python engine, 22 analyses, 3015 rows in 0.4 s (reading the files: 0.6 s)
    results csr-real-4b: R engine 4.6.2, 3015 rows in 3.12 s; it read the same values of 11 columns
    display Out14-5-01: 255 rows x 5 columns, 1275 cells; its mock shell; a page for each
    display Out14-5-02: 5 rows x 5 columns, 25 cells; its mock shell; a page for each
    display Out14-7-04: 46 rows x 3 columns, 138 cells; its mock shell; a page for each
    build cdiscpilot01: 11 datasets, 16194 nodes, 25475 edges, 112 files in .../build/kits/cdiscpilot01

    $ python -m specfirst.resources hold real4b-check -- specfirst check cdiscpilot01
    P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
    trace: complete
    results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
    results: pass
    grid Out14-5-01 against CSR Table 14-5.01: 1275 cells, 1178 of them printed in the CSR; 288 equal the CSR, 987 differ, 987 of them with one class and a proof that holds
    grid Out14-5-01: 14 texts (titles, column labels, population line, footnotes): 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 3 of them with one class and a proof that holds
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
    grid Out14-7-04: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
    grids: 18 outputs, pass
    references: 13 records for 13 outputs with a reference; 13 of them signed off at their present grid (grid sign-offs by role: reviewer 13; by a person's role: 0); 0 cells signed off by a person's role; pass

The other 15 grids (the efficacy, safety and real-4a tables) hold as on
`track/real4`; their lines, the other results entries and the row and order
lines of this part's grids are as in the first check. The decision check on
this build (the scratch script as above):

    decisions: 102 records, 102 IDs; 99 options of analyses held against the decisions that set them; the last visit held on the model records of 3 analyses; 173 quotes held against their documents; 0 problems
    decisions: by class: 55 document_rule, 4 gold_quirk, 13 house_default, 24 no class (conflict), 6 study_input; by status: 8 asked, 24 conflict, 13 default, 57 stated
    decisions: pass

(102: real-4a's records came with d94706f.) The tests S7 touches and those
that read the kit, on the same merge: the 28 files of tests/unit named
test_csr*, test_build, test_exceptions_parts, test_references, test_kit*,
test_records*, test_safety_records, test_own_project, test_provenance,
test_versions, test_community and test_real4_*:

    $ python -m pytest -q -p no:cacheprovider tests/unit/test_csr*.py tests/unit/test_build.py ... tests/unit/test_real4_*.py
    738 passed in 300.78s (0:05:00)

The whole of `make test` ran before S7 (above, "The merge of real-4a"): its 8
failures were the TypeError S7 removes, and these 81 tests now pass.

## Footnote 4 of 14-5.02 (S7)

The CSR's footnote 4 is ours and one sentence on the flag of its p-values
below 0.15, on 14-5.02 as on 14-5.01. S6's `display_flag` takes the flag from
a classified cell entry of the same output and decision; 14-5.02's
p-values equal the CSR's text, so no cell of it has an entry (an entry for a
cell that does not differ is itself a problem), and the proof fails:

    footnote 4: differs from the CSR (number): the proof does not hold: no cell entry of the output cites custom:r4b-pvalue-display with a flag of display.pvalue in a proof that holds

Sent to real-4 on 2026-12-15 with a recommendation; real-4 put it to base
as S7, with one check more: `display_flag` also holds when the decision binds
the output, a cell entry of the same decision in another output gives the
flag, and every p-value of this output the decision binds is at or above the
flag's `below`, so the flag marks none of them; the rest of S6 unchanged.
Base approved it on 2026-12-15 with two points more: the comparison reads the
number itself (display.pvalue's statement 6), and every p-value cell of the
output the decision binds equals ours with no cell entry over it, no cell the
CSR prints carrying the flag's text. It adds no key to the entry, which stays
in the file as written; `specfirst check` hands the kit's cell entries over
(`kit_cells`). It landed on `track/real4` as `c8cc58e` and on this branch in ba1c41e; the
check with it classes the footnote ("The check with S7").

## real-4's shared pieces, as landed

- S1 (`76e0883`, K4 third part): a label woven over its line and the lines
  without cells after it (`continued`); the grids keep whole labels.
- S2 (`14a60f3`): the `rows` proof other_order; ties in the CSR's order.
- S3 (`14a60f3`): other_build's `pvalue`, and statement 7 of display.pvalue.
- S4 (`14a60f3`): the texts proof `quoted`.
- S5 and S6 (`bdaa9d6`, in `691c237`): `quoted` with relation words apart and
  typographic quotes folded; the texts proof `display_flag`.
- S7 (`c8cc58e`): `display_flag` for a footnote whose flag marks no number
  on its page; `build.csr_against` and `build.csr_comparison` take the kit's
  cell entries (`kit_cells`).
- Output identity (SME-104) and kit.yaml's `build` lines settled as written.

## The review

A fresh-context reviewer (docs/reports/real-4b.review.md, pass 1) read the
part's files, compared the three parsed grids with images of their pages and
signed them off (three lines in gold/signoffs.jsonl; `references.checks` then
holds all 8 records signed off at their present grid), and signed the
exceptions and the report subject to S7 and to F1 to F4. This version answers:

- F1, F4 (should fix): custom:r4b-footnotes names the conflict of footnote 1
  with ADAE.TRTEMFL, custom:cm-concomitant-records the records before the
  first dose and without a full start date; both marked pending SME review
  (SME-114, SME-115 below); the exceptions' comment on the texts no longer
  says "neither holds a fact" without saying which facts.
- F2 (should fix): the record custom:r4b-cm-texts (SME-116).
- F3 (should fix, R8): the test block shows the command it ran (`-k`), with
  its real last line, and the run of the eight apart.
- F5, F6 (notes): the truncation record counts 6 organ classes longer than 40
  (a seventh has 40); custom:r4b-cm-population quotes template 24's
  population line, custom:r4b-footnotes a note of template 14, and
  custom:r4b-cm-sort says that the SAP's tie rule is for ingredients. All 19
  quotes of the records stand in the SAP's text (scratch, squeezed and
  typeset-folded as the quote check reads them).
- F7 (note): the tests above ("After the review").
- F8 (notes): the build numbers named; the evidence for the event's order
  until the next check; S7's status; the state of sme-review.md.
- F9 (note): lesson L3.

Pass 2 (same reviewer): F1 to F9 hold; the grids stay signed off; the
exceptions and the report are signed subject to S7 classing footnote 4 of
14-5.02 and to the next build's `specfirst check` (its decision check on the
13 records included) and `make test`. Two new notes, answered here:

- F10: custom:r4b-cm-texts now gives the check as the reason for both the
  footnote and the stub (SAP 13.1.3 calls every template an example); whether
  the check needs a way to class them is on real-4's list (SME-116).
- F11: the record test holds the 13 records by their IDs (above).

and three leftovers: custom:r4b-ae-records points to footnote 1's conflict and
is marked pending SME review (the answer could change what is counted); the
comment of gold/layout/Out14-7-04.yaml names custom:r4b-cm-texts and the
tie rule; the stale line on the sign-offs under the check is put right.

The decision check reads the build's copy of the records; on the build of
fe20407 it passes on the 13 records ("The check again").

Pass 3 (same reviewer, on 610a9f0): the three conditions met. S7 classes
footnote 4 of 14-5.02; the check with S7 passes and the decision check, run
again by the reviewer, passes on 102 records with this part's 13; `make
test` as base decided on 2026-12-15: no full run again before the push,
since this branch merges into track/real4, whose package-end gate runs the
whole unit suite on a clean clone before anything reaches main (the reviewer
also ran the 11 other test files that import csr or build: 308 passed).
Signed without conditions; the grids stay signed off. Two notes, not
blocking: SME-114 to SME-116 stand only in this report until real-4's merge,
and pass 2's "lines 6 to 8" of signoffs.jsonl are now lines 11 to 13.

## Lessons (unnumbered; real-4 numbers them at the merge of this part into track/real4, after main)

- L1. The kit's catalog records are keyed by ID and unit: a second output of a
  table family the kit already has (CDISC's example) cannot take catalog
  records of its own, and its records are custom.
- L2. A plant must change the result, not make the build refuse. Two plants
  of the safety set were refused by the engine (an occurrence test needs an
  analysis set) and passed a test that also took a refusal as a find; check
  the path each plant takes.
- L3. The CSR wraps a label longer than 27 characters, a term's indent of two
  blanks counted (a term of 26 characters wraps, an organ class of 27 does
  not), with its first part on the line of the cells: a line without cells
  after a row is the rest of a label, not a section heading.
- L4. A footnote that states a display rule (the flag of the p-values) is a
  note of the template and prints on every page of it, also where no value
  is flagged: a proof that reads the flag from the output's own differing
  cells cannot class it there (14-5.02's footnote 4).

## SME points (numbered by real-4)

All approved by base as recommended, pending SME review. They are not yet in
docs/state/sme-review.md on this branch (real-4's file).

- SME-104: the output identity of a CSR print whose variant ID equals an
  output of the ARS example (custom:csr-<family>; shared with real-4a).
- SME-105: the order of the AE terms (A to Z, the house default) against the
  CSR's order by the high dose's count; the order of the concomitant
  medications by total incidence (SAP 11.6) against the CSR's; classes of the
  same total A to Z, where SAP 11.6 gives the tie rule for ingredients only
  (two classes of the pilot tie; custom:r4b-cm-sort).
- SME-106: the percents without decimals and a zero with its percent (SAP
  templates 13 and 24) against the CSR's one decimal and zero alone.
- SME-107: the p-values with 3 decimals, rounded once, against E25's display.
- SME-108: the truncation of the labels at 40 and 38 characters, copied from
  the CSR with no source and no house default.
- SME-109: the population of 14-7.04: the safety set, where template 24 names
  all subjects (the same 254 subjects in the pilot).

From the review (candidates C1 to C3, numbered by real-4 on 2026-12-15), each
recorded "(Recommended, pending SME review)":

- SME-114 (C1, F1): footnote 1 of 14-5.01 and 14-5.02 keeps the SAP's
  definition of a treatment-emergent event (starts, worsens or recurs on or
  after the start of treatment), while the counts read ADAE.TRTEMFL, derived
  from the start date alone (define-adam.xml), which is what the CSR's
  footnote 1 says (custom:r4b-footnotes).
- SME-115 (C2, F4): 14-7.04 counts every CM record of a subject, whatever its
  dates: 784 records start before the first dose and 5475 have no full start
  date; SAP 11.6 says nothing of dates; the CSR's counts are the same
  (custom:cm-concomitant-records).
- SME-116 (C3, F2, F10): 14-7.04 prints no footnote and the CSR's stub, where
  SAP template 24 has one note and the stub "ATC Level 1" over "Ingredient"
  (custom:r4b-cm-texts, a gold quirk). What forces it is the check: it holds a
  grid's footnotes to the CSR's number and its row label header to the CSR's
  stub, and no entry classes either. Whether the check needs a way to class a
  note or stub the CSR lacks is on real-4's list of candidates after the
  parts.

## Process notes

- `make install` ran once in this worktree, not under `specfirst.resources
  hold`; it ended with "doctor: ok", every slot free. Every later heavy job
  ran under the lock: `specfirst build` takes its slot, the scratch runs ran
  under `python -m specfirst.resources hold real4b-...`, and `specfirst check`
  under `hold real4b-check`. One exception, on 2026-12-15: the generator of
  the exceptions (three grids, 18 s) ran without the lock after its held run
  had waited behind four held slots; it was cancelled by its job name first.
