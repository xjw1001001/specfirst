# real-4b Tables by class and term (14-5.01, 14-5.02, 14-7.04): report

Date: 2026-12-14. Branch: `track/real4b`, cut from `track/real4` `95aebf5`,
with `origin/track/real4` `e876823` merged (a fast-forward). Part real-4b of
work package real-4 (ADR-044; docs/reports/real-4.md, "Plan: the fan-out").

## Status

- Built: ADCM, a dataset of our own (gold/adam/adcm.yaml); the reporting
  event gold/events/csr-real-4b.json (22 analyses); the layouts
  gold/layout/Out14-5-01.yaml, Out14-5-02.yaml, Out14-7-04.yaml; 12
  decision records (gold/decisions/csr-real-4b.jsonl); the entry
  `csr-real-4b` of kit.yaml, with the decision file and the project of our
  own under `build`; tests/unit/test_real4_real-4b.py (21 tests, each check
  with plants).
- Open: the comparison with the CSR and the exceptions (they wait for real-4's
  shared pieces S1 to S3 and base's ruling on S4, below); the review.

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
14-5.01 and 14-5.02 quote SAP template 13's notes.

Both engines, from the full build:

    results csr-real-4b: Python engine, 22 analyses, 3015 rows in 0.6 s (reading the files: 0.9 s)
    results csr-real-4b: R engine 4.6.2, 3015 rows in 3.96 s; it read the same values of 11 columns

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
| custom:r4b-pvalue-display (c) | "0.xxx", zeros kept, rounded once, no bound, no flag | stated, document_rule, scored | E25's display: rule_choice |
| custom:r4b-ae-sort (a) | A to Z (house default; the SAP is silent) | default, house_default, scored | terms by the high dose's count: rule_choice |
| custom:r4b-footnotes | the notes of SAP templates 13 and 14, word for word | stated, document_rule, scored | footnotes 1, 4, 5 worded otherwise: rule_choice |
| custom:r4b-label-truncation (d) | organ classes 40, terms 38 characters | asked, none, rule_choice (a gold quirk: no source, no house default) | the same |
| custom:cm-concomitant-records | every CM record of a subject of the safety set | stated, document_rule, scored | the same |
| custom:r4b-cm-sort (a) | descending total incidence, A to Z on a tie (SAP 11.6) | stated, document_rule, scored | classes A to Z, ingredients by placebo: rule_choice |
| custom:r4b-cm-percent (b) | "xx (xx%)", 0 decimals, a 0 with its percent (template 24) | stated, document_rule, scored | a 0 alone: rule_choice |
| custom:r4b-cm-population (e) | the safety set | conflict, none, scored | the same (template 24 names all subjects) |

The records are custom. The kit's catalog records are keyed by ID and unit,
and gold/decisions/safety.jsonl already holds the tfl-ae-soc-pt records of
CDISC's example (Out14-3-2-1), so a second output of that family cannot have
catalog records of its own (lesson L1 below).

The kit's decision check on the full build (before custom:r4b-footnotes,
added after S4's approval; the record tests pass with it and its two quotes
stand in the SAP's text; the check runs again on the next build):

    decisions: 85 records, 85 IDs; 99 options of analyses held against the decisions that set them; the last visit held on the model records of 3 analyses; 134 quotes held against their documents; 0 problems
    decisions: by class: 43 document_rule, 3 gold_quirk, 13 house_default, 23 no class (conflict), 3 study_input; by status: 4 asked, 23 conflict, 13 default, 45 stated
    decisions: pass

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

    $ python -m pytest -p no:cacheprovider tests/unit/test_real4_real-4b.py -v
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
    test_adcm_keeps_every_record_with_the_actual_treatment PASSED
    test_adcm_with_a_planted_defect PASSED
    test_the_kit_builds_the_three_tables_from_their_pages PASSED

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

## The build and the comparison with the CSR

    $ specfirst build cdiscpilot01
    built ADCM        7510 rows x   9 columns from ADSL, CM
    results csr-real-4b: Python engine, 22 analyses, 3015 rows in 0.6 s (reading the files: 0.9 s)
    results csr-real-4b: R engine 4.6.2, 3015 rows in 3.96 s; it read the same values of 11 columns
    display Out14-5-01: 255 rows x 5 columns, 1275 cells; its mock shell; a page for each
    display Out14-5-02: 5 rows x 5 columns, 25 cells; its mock shell; a page for each
    display Out14-7-04: 46 rows x 3 columns, 138 cells; its mock shell; a page for each
    build cdiscpilot01: 11 datasets, 14671 nodes, 23529 edges, 89 files in .../build/kits/cdiscpilot01

The comparison (`build.csr_against`, in scratch, no entries yet) pairs the
lines in order and stops at the first row whose order differs:

    grid Out14-5-01 against CSR Table 14-5.01: 25 cells, 23 of them printed in the CSR; 9 equal the CSR, 16 differ, 0 of them with one class and a proof that holds
    grid Out14-5-02 against CSR Table 14-5.02: 15 cells, 13 of them printed in the CSR; 8 equal the CSR, 7 differ, 0 of them with one class and a proof that holds
    grid Out14-7-04 against CSR Table 14-7.04: 12 cells, 12 of them printed in the CSR; 8 equal the CSR, 4 differ, 0 of them with one class and a proof that holds

The titles and the column labels are identical, 14-5.02's "XanomelineHigh"
too (blanks do not count). 14-7.04's population line is accepted. Footnotes 2
and 3 of 14-5.01 and 14-5.02 are identical; 1, 4 and 5 differ (S4).

### What real-4's shared pieces would leave (simulated)

In scratch, each grid built in the CSR's order and each CSR line without
cells joined to the label of the line before it (S1 and S2 as proposed):

    Out14-5-01: lines grid 254, CSR joined 254; 1275 cells, 288 equal, 987 differ
    Out14-5-02: lines grid 4, CSR joined 4; 15 cells, 8 equal, 7 differ
    Out14-7-04: lines grid 45, CSR joined 45; 138 cells, 93 equal, 45 differ

and with one entry per differing cell, by the proofs the check has today
(other_pattern with the percent "XX.X"; other_build with the template "{n}"
for a count printed alone; as_printed for "((N=86)"):

    Out14-5-01: 987 differ, 762 classed with a proof that holds; open {'p-value (S3)': 225}
    Out14-5-02: 7 differ, 7 classed with a proof that holds
    Out14-7-04: 45 differ, 45 classed with a proof that holds

Under E25's display (display.pvalue with `above: ">0.99"`, a flag "*" below
0.15, trailing zeros dropped, rounded twice) 224 of the 225 p-values are the
CSR's. The one left: PRURITUS, high dose against placebo, p = 0.00048074,
shown "0.001*" where the CSR prints "0.000*". Statement 4 of display.pvalue
rounds every number twice, E25's spike (evidence/csr_ae_spike.py, `pfmt`)
only numbers of 0.001 or more. Reported to real-4, which owns the registry.

## Open: real-4's shared pieces

Sent to real-4 on 2026-12-14; real-4 answered the same day (about 22:30Z)
and scheduled them. The part is "ready" only when every cell is classed with
a proof.

- S1, wrapped labels: in real-4's `76e0883` (K4, third part): a row's label
  is woven over its line and the lines without cells after it, counted as
  `continued`. real-4 measured it on these pages: 14-5.01 41 continued lines,
  1275 of 1275 cells equal; 14-5.02 1 line, 35 of 35. The grid keeps whole
  labels (no layout key); the truncation at 40 and 38 (SME-108) is the
  label's text, not its wrap, and stays. To check on our build after the
  merge.
- S2, rows in another order: a `rows` proof `other_order` (an ADR-032
  amendment, base to approve): one entry per output, `{class: rule_choice,
  decision, proof: {kind: other_order, sort: descending_in_column, by: n,
  column}}`, the CSR following the other alternative of the sort decision;
  ties stand in the CSR's order, counted apart; rows then pair by label.
  14-5.01 and 14-5.02: custom:r4b-ae-sort (a house_default record; real-4:
  a rule_choice may cite one), column "Xanomeline High n(%) [AEs]" (14-5.02's
  SYNCOPE / PARTIAL SEIZURES passes as a tie); 14-7.04: custom:r4b-cm-sort,
  column "Placebo". Lands with K3 and S3.
- S3, p-values: other_build takes `pvalue`, a part of the cell mapped to
  display.pvalue's keys (below, above, flag, trailing_zeros,
  rounding_steps), half away from zero; ours `{p: {above: ">0.99", flag:
  {below: 0.15, text: "*"}, trailing_zeros: dropped, rounding_steps:
  twice}}`. The statement-4 finding taken as a new statement 7 (below one
  unit of the pattern's last decimal a number is rounded once, also with
  twice), vector 0.00048074 under "X.XXX" giving "0.000". Moves the
  registry's hash. Lands with K3, after 76e0883.
- The entries: written by a scratch script from the comparison of a grid
  built in the CSR's order, checked there with build.csr_against and moved to
  gold's cell IDs by label path. Before the merge (labels joined by hand, no
  p-values): 814 entries, 0 problems (14-5.01 762, 14-5.02 7, 14-7.04 45);
  left: the 225 p-values (S3) and 14-5.02's tie (S2).
- S4, footnotes without a fact: approved by base on 2026-12-14, a texts
  proof `quoted` (our footnote, without marker and blanks, in a page of a
  pinned PDF; the footnotes differ in words alone; neither holds a set,
  method, arm, dose, N or number). It classes footnote 1 of 14-5.01 and
  14-5.02 (SAP pages 32 and 33, decision custom:r4b-footnotes). It does not
  class two others, measured with accepted.facts and sent to real-4 with a
  recommendation each:
  - footnote 5: ours (the SAP's words) holds "within", read as a relation
    word (`mark`), though neither footnote holds a number; recommended: in
    `quoted`, no relation word counts when neither footnote holds a number;
  - footnote 4: the CSR's is ours plus one sentence on the asterisk below
    0.15, the flag of its p-value display (custom:r4b-pvalue-display);
    recommended: a texts proof that the added sentence states the flag the
    cell entries' `pvalue` proof uses, and nothing else.
  real-4 took both to base for rulings as S5 (quoted also holds when the
  only marks that differ are relation words and neither footnote holds a
  number; typographic quotes and dashes folded) and S6 (a texts proof
  `display_flag`: the CSR's footnote without its last sentence equals ours
  under the catalogue, that sentence holds one number with a relation before
  it, the `below` of a pvalue flag in an other_build cell entry of the same
  output citing the same decision). Both land after K3, tests first; the four
  footnotes (4 and 5 of two tables) stay open until then.
- Output identity: settled, as proposed (SME-104, shared with real-4a's
  14-2.01): custom:csr-ae-soc-pt for 14-5.01 and 14-5.02
  ([subset=serious]), custom:cm-class-ingredient for 14-7.04.
- kit.yaml's `build`: the decision file line and `own_project`, settled as
  written; real-4 resolves kit.yaml at the merges. The references block only
  through `specfirst kit lock --references`.

## Lessons (unnumbered; real-4 numbers them)

- L1. The kit's catalog records are keyed by ID and unit: a second output of a
  table family the kit already has (CDISC's example) cannot take catalog
  records of its own, and its records are custom.
- L2. A plant must change the result, not make the build refuse. Two plants
  of the safety set were refused by the engine (an occurrence test needs an
  analysis set) and passed a test that also took a refusal as a find; check
  the path each plant takes.
- L3. The CSR wraps a label after 27 characters with its first part on the
  line of the cells: a line without cells after a row is the rest of a label,
  not a section heading.

## SME points (numbered by real-4)

All approved by base as recommended, pending SME review.

- SME-104: the output identity of a CSR print whose variant ID equals an
  output of the ARS example (custom:csr-<family>; shared with real-4a).
- SME-105: the order of the AE terms (A to Z, the house default) against the
  CSR's order by the high dose's count; the order of the concomitant
  medications by total incidence (SAP 11.6) against the CSR's.
- SME-106: the percents without decimals and a zero with its percent (SAP
  templates 13 and 24) against the CSR's one decimal and zero alone.
- SME-107: the p-values with 3 decimals, rounded once, against E25's display.
- SME-108: the truncation of the labels at 40 and 38 characters, copied from
  the CSR with no source and no house default.
- SME-109: the population of 14-7.04: the safety set, where template 24 names
  all subjects (the same 254 subjects in the pilot).

## Process notes

- `make install` ran once in this worktree, not under `specfirst.resources
  hold`; it ended with "doctor: ok", every slot free. Every later heavy job
  ran under the lock: `specfirst build` takes its slot, the scratch runs ran
  under `python -m specfirst.resources hold real4b-...`.
