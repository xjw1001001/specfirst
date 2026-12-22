# real-4c Statistics by visit (14-3.10, 14-7.01, 14-7.02, 14-7.03): report

Date: 2026-12-16. Branch: `track/real4c`, cut from `origin/track/real4`
`3ba519f`. Part real-4c of work package real-4 (ADR-044;
docs/reports/real-4.md, "Plan: the fan-out").

## Status

Done on `track/real4c`; the full `make test` passes (4925 passed, 109
deselected; below, "The full test run"). CSR Tables 14-3.10, 14-7.01, 14-7.02 and 14-7.03 are built from our own
reporting event, four layouts and nine decision records, with ADVSEOT, a
dataset of our own for the end of treatment (real-4's answer of 2026-12-16).
`specfirst check cdiscpilot01` passes (exit 0): each of the four grids has
every cell equal to the CSR's or classed with a proof that holds (531 cells,
all decimals, other_pattern), every text identical or accepted, the R
engine's grid the same, 0 problems; the four reference records are locked
and signed off by the reviewer against the page images (17 of 17). Two
decisions are asked, with the build's value recommended: the end of
treatment (three readings of SAP 11.6, measured) and the baseline of a row
of 14-3.10. The fresh-context review signed in two passes (below, "The
review"). Every domain point is "(Recommended, pending SME review)".

## What was read

CLAUDE.md; docs/state/real4.md; docs/reports/real-4.md (status, the tables,
the layout kinds K1 and K4, the parser, the fan-out and what each part
touches); docs/reports/real-4a.md and real-4b.md as worked examples; kit.yaml;
the layout spec v0 (specfirst.machine.layout, K1 and K4) and its tests;
tests/unit/test_real4_real-4b.py, tests/unit/test_csr_wide_pages.py (the
readings of the four pages); the catalog@3 entries bds.eot.record,
tfl.decimals.rule, tfl.vs.layout and tfl.vs.scope; the pilot's records of
gold/decisions/safety.jsonl (custom:advs-baseline-visit,
custom:advs-nominal-visits, custom:advs-eot-last-visit) and efficacy.jsonl
(custom:eff-visit-record, custom:eff-baseline-rows,
custom:eff-display-decimals). The SAP was read in poppler's text (sections 8,
8.1, 8.2, 10.1, 11.6; templates 9, 21, 22 and 23); the CSR's pages 58 and 139
to 148 through the wide reader, into a scratch folder outside every checkout.
No CSR text is in git.

Not read: the folder reference/ of the parent folder of the checkouts. No
listing or search went above this checkout.

## The four tables

| Table | Pages | Output | Reads | Lines of the CSR | Body rows of the grid |
| --- | --- | --- | --- | --- | --- |
| 14-3.10 | 58 | Out14-3-10 | ADQSADAS, ADSL | 21 | 21 |
| 14-7.01 | 139 to 143 | Out14-7-01 | ADVSEOT (ours), ADSL | 90, 9 of them the rest of a wrapped label | 117 (81 of statistics) |
| 14-7.02 | 144 to 147 | Out14-7-02 | ADVSEOT (ours), ADSL | 63, 9 of them the rest of a wrapped label | 90 (54 of statistics) |
| 14-7.03 | 148 | Out14-7-03 | ADVSEOT (ours), ADSL | 16, 1 the rest of a wrapped label | 21 (15 of statistics) |

The wide reader reads 14-3.10 with `{stub: 0, words: [1] * 13}`, 14-7.01 and
14-7.02 with `{stub: 5, footnotes: 2}`, 14-7.03 with `{stub: 4, footnotes:
1}`, as tests/unit/test_csr_wide_pages.py holds.

## ADVSEOT, a dataset of our own

SAP section 11.6 makes the end of treatment the last visit on or before the
Week 24 visit, section 8 the Week 24 visit or the early termination visit, and
the note of templates 21 to 23 the last on-treatment visit. The reference ADVS
has its own End of Treatment records (AVISIT End of Treatment, AVISITN 99),
which repeat the latest visit, Week 26 included (custom:advs-eot-last-visit,
gold/decisions/safety.jsonl, status conflict; SME-37). Measured in scratch on
the reference ADVS from the fetch cache, by scripts outside every checkout
(`$S` is the scratch folder):

    $ python $S/w26.py
    EOT records 2496 matched 2496
    {4.0: 199, 6.0: 218, 8.0: 187, 12.0: 275, 16.0: 208, 20.0: 133, 24.0: 56, 26.0: 1220}
    vitals SYSBP DIABP PULSE EOT 2043 from Week 26 999 subjects 111
    WEIGHT EOT 226 from Week 26 111 subjects 111
    all EOT 2496 from Week 26 1220 subjects 111
    params ['DIABP', 'HEIGHT', 'PULSE', 'SYSBP', 'TEMP', 'WEIGHT']

Each End of Treatment record matched the record of an analysis visit with the
same subject, parameter, time point and date; the dictionary counts them by
that visit. In a table:

| ADVS's End of Treatment records | All | SYSBP, DIABP, PULSE | WEIGHT |
| --- | --- | --- | --- |
| records | 2,496 | 2,043 | 226 |
| of them a repeat of Week 26 | 1,220 (111 subjects) | 999 (333 per parameter) | 111 |

The SAP's words leave two things open: whether the last visit is the
subject's or that of the parameter and time point, and whether a visit
without a value counts (section 8.1 imputes no missing safety data). On the
safety set and the four parameters the tables show:

    $ python $S/readings.py
    keys with a record from Week 2 to Week 24: 2496
    keys with a value (ours, the flagged records): 2493
    keys whose latest record has no value: 5
    keys whose record is not at the subject's latest visit: 13 of 3 subjects

(the last line: 13 keys, of 3 subjects). The rows of the CSR each rule gives,
every row of the three statistics tables rebuilt from ADVS (only the 27, 27
and 6 end-of-treatment rows depend on the rule) in
scratch (a row counts when all its six cells equal the CSR's, at the CSR's
decimals; counts only):

    $ python $S/eot3.py
    advs_eot {'14-7.01': 54, '14-7.02': 27, '14-7.03': 9} of 81, 54, 15
    last_sched_le24 {'14-7.01': 81, '14-7.02': 54, '14-7.03': 15} of 81, 54, 15
    last_visitnum_3_12 {'14-7.01': 56, '14-7.02': 29, '14-7.03': 15} of 81, 54, 15
    last_visitnum_3_12_or_201 {'14-7.01': 55, '14-7.02': 27, '14-7.03': 15} of 81, 54, 15
    last_ontrt {'14-7.01': 54, '14-7.02': 27, '14-7.03': 9} of 81, 54, 15
    last_ontrt_le12 {'14-7.01': 54, '14-7.02': 27, '14-7.03': 9} of 81, 54, 15
    last_sched_le24_ontrt {'14-7.01': 54, '14-7.02': 27, '14-7.03': 9} of 81, 54, 15
    key_last_visit_value_or_not {'14-7.01': 79, '14-7.02': 52, '14-7.03': 15} of 81, 54, 15
    subject_last_visit {'14-7.01': 69, '14-7.02': 42, '14-7.03': 13} of 81, 54, 15

| Rule of the end of treatment (script's name) | 14-7.01 (81 rows) | 14-7.02 (54) | 14-7.03 (15) |
| --- | --- | --- | --- |
| ADVS's End of Treatment record (advs_eot) | 54 (every end-of-treatment row differs) | 27 (the same) | 9 (the same) |
| the latest visit from Week 2 to Week 24 with a value, per subject, parameter and time point (last_sched_le24; the build's) | 81 | 54 | 15 |
| the same, the latest visit with a value or not (key_last_visit_value_or_not) | 79 | 52 | 15 |
| the subject's latest visit from Week 2 to Week 24 (subject_last_visit) | 69 | 42 | 13 |
| the latest by VISITNUM after 3 up to 12, with or without 201, retrieval (last_visitnum_3_12, _or_201) | 56, 55 | 29, 27 | 15, 15 |
| the latest on or before the treatment end date: by date, by date up to VISITNUM 12, by visit up to Week 24 (last_ontrt, _le12, last_sched_le24_ontrt) | 54 each | 27 each | 9 each |

So the build's rule is one reading of SAP 11.6, the one the pilot's own
AENTMTFL of ADLBC and ADLBH means and the CSR's footnote words (it names the
parameter); the SAP's words alone also allow the other two. custom:r4c-vs-eot
is therefore `asked` (source none), the build's value recommended, pending SME
review (review pass 1, F1); its statement names the two other readings and
their rows.

So the part asked real-4 for a dataset of its own, outside the brief. real-4's
answer of 2026-12-16, with base's acceptance the same day ("(Recommended,
pending SME review)"): the brief's "no dataset of your own" is lifted for
exactly three things, under ADR-044 decision 5: the specification
gold/adam/advseot.yaml, its entry in gold/adam/project.yaml right after
ADCM's, and its line in kit.yaml `build.own_project.specs` right after
adcm's; nothing else of gold/adam/, the project's header or other lines. The
specification reads ADVS from the first project by its file name and leaves it
as it is, takes no dataset name of the first project, traces to SDTM through
the build's trace, and P2 lists it as "no reference". The tests (below) plant
a subject whose last visit is Week 26 and one without a value at Week 24.

gold/adam/advseot.yaml: every record of ADVS, keyed by STUDYID, USUBJID,
VSSEQ and AVISIT, with the columns the event reads and AENTMTFL = Y on the
record of the latest analysis visit from Week 2 to Week 24 with a value, per
subject, parameter and time point (an intermediate keyed by USUBJID, PARAMCD
and ATPT, ordered by AVISITN descending, first kept). The flag's name: ADaMIG
v1.3, cited by the catalog (sources.yaml `adamig`), is not among the fetched
sources, and a public search did not show an end-of-treatment flag in it; the
name and its meaning are those of the pilot's own ADLBC and ADLBH
(define-adam.xml, ADLBC.AENTMTFL: the last observed value of the treatment
phase, Visit 12 or the last before it), which ADVS lacks. So the name is the
pilot's, not ADaMIG's.

The full build (below) runs it after the pinned project:

    built ADVSEOT    32139 rows x  19 columns from ADVS

and on the dataset it built (build/kits/cdiscpilot01/gold/data/adam/advseot.parquet):

    $ python $S/flags.py
    ADVSEOT 32139 records, 2743 flagged; 0 keys flagged twice; AVISITN of the flagged 2 to 24 ; without a value 0
    the rule on ADVS: 2743 records; 2743 of them flagged in ADVSEOT; 0 flagged and not by the rule

2,743 flags, one per subject, parameter and time point (of every parameter of
ADVS and every subject) with a value from Week 2 to Week 24, the same records
as the rule computed on the reference ADVS directly (by USUBJID and VSSEQ).

## The reporting event

gold/events/csr-real-4c.json, our own (MIT), 11 analyses, all of method
summary.continuous but the four counts of N:

- 14-3.10: the efficacy set (ADSL.EFFFL = Y); the records of ADQSADAS with
  PARAMCD ACTOT and ANL01FL = Y; the planned treatment (ADSL.TRT01PN) and a
  grouping of seven visits: Baseline, Weeks 8, 16 and 24 windowed (AVISIT and
  DTYPE not LOCF), Weeks 8, 16 and 24 LOCF (AVISIT). Three analyses of the
  same records: AVAL, BASE and CHG.
- 14-7.01, 14-7.02: the safety set (ADSL.SAFFL = Y); ADVSEOT's records of
  SYSBP, DIABP and PULSE; groupings of the measure, the position (ATPTN 815
  to 817), the actual treatment (ADSL.TRT01AN) and the time (Baseline:
  ABLFL = Y; Week 24: AVISIT; End of treatment: AENTMTFL = Y, groups that
  overlap). AVAL (14-7.01) and CHG (14-7.02); N counts the safety set by arm
  on ADSL, once per output, since an analysis stands in one block of a
  layout.
- 14-7.03: the same for WEIGHT, without the position; AVAL and CHG each with
  its N.

The footnote of the three vital-sign outputs is the note of SAP templates 21
to 23. The list of contents names each output's analyses in the order its
grid first shows them.

## The decisions

What a decision governs follows the documents (decision 17 of PLAN.md section
4.8): the SAP decides, then the reference ADaM, then the house default. What
no decision governs follows the CSR page: the column labels, the composition of
a cell and the row labels. The four domain points of the brief (the end of
treatment, the LOCF rows, the visit windows, which subjects the baseline of a
row counts) are decided by recommendation, each "(Recommended, pending SME
review)"; two of them, which no document settles (the end of treatment and the
baseline of a row), are `asked`, with the build's value recommended, as the
pilot's custom:eff-baseline-rows is.

| Record | Value | Status, source, scoring | The CSR |
| --- | --- | --- | --- |
| custom:r4c-adas-records | ACTOT, ANL01FL = Y, efficacy set, TRT01P | stated, document_rule, scored | the same |
| custom:r4c-adas-visits | Baseline; Weeks 8, 16, 24 windowed (not carried forward); the same weeks LOCF (template 9) | stated, document_rule, scored | the same |
| custom:r4c-adas-baseline | the baseline and change columns of a row on the row's own records; none on the baseline row (as custom:eff-baseline-rows, SME-20) | asked, none, scored | the same |
| custom:r4c-adas-display | template 9: n 0, mean 2, SD 3, median 2, min and max 1; the columns in the CSR's form (template 9 has the baseline mean (SD) in one column and an n of the change) | stated, document_rule, scored | one decimal fewer each: rule_choice |
| custom:r4c-vs-records | SYSBP, DIABP, PULSE by ATPT; safety set, TRT01A; baseline ABLFL, Week 24 AVISIT; N the safety set by arm | stated, document_rule, scored | the same |
| custom:r4c-vs-eot | the latest visit from Week 2 to Week 24 with a value, per subject, parameter and time point, flagged by ADVSEOT.AENTMTFL; not ADVS's End of Treatment record | asked, none, scored | the same |
| custom:r4c-wt-records | WEIGHT; safety set, TRT01A; Baseline, Week 24, end of treatment; change at the last two | stated, document_rule, scored | the same |
| custom:r4c-vs-display | templates 21 to 23: n 0, mean 1, SD 2, median 1, min and max 0 | stated, document_rule, scored | min and max with 1 decimal: rule_choice |
| custom:r4c-footnotes | the note of templates 21 to 23, word for word; no footnote on 14-3.10 | stated, document_rule, scored | worded otherwise: accepted, footnote_reworded |

The records against the record schema of catalog@3, the event and the texts
of the documents they cite (`decisions.problems` and `decisions.Quotes`, the
check's own, run by a scratch script; poppler's text of the SAP and the text
of define-adam.xml):

    $ python $S/rcheck.py
    problems: []
    unbound: []
    records 9 by status {'asked': 2, 'stated': 7}
    quotes found on their document: {'sap': 21, 'define-adam': 1} of 22
    pending-SME mark on 9 of 9

The test file holds the first two lines (below).

## The layouts

gold/layout/Out14-3-10.yaml: K1, thirteen statistics columns (n, mean, SD,
median, min, max, the baseline mean and SD, and five of the change under one
spanner), one `group_rows` block by the planned treatment and the visit (the
arm is the section of its rows, as the CSR prints the arm on the first line
of its rows), `skip` for the baseline and change on the row of the baseline.
gold/layout/Out14-7-01.yaml and Out14-7-02.yaml: K1 and K4, seven columns (N,
n, mean, SD, median, min, max), one block by measure, position, arm and time,
the arm's N `at` the arm's heading row; 14-7.02 `only` Week 24 and the end of
treatment. gold/layout/Out14-7-03.yaml: two blocks by arm and time, one per
measure (`section`), the change `only` at Week 24 and the end of treatment.
The column labels and the row labels are the CSR's; the patterns are minimal
masks ("X.XX"), so that no number is padded.

## The tests

tests/unit/test_real4_real-4c.py: the kit's event and layouts on invented data
(seven subjects; S4 planned on the low dose and treated with the high dose; S7
in neither set), the grids worked out by hand, and the decision records, the
exceptions file and ADVSEOT; every check also runs on a planted defect. The
last section reads the pilot's data and the CSR from the fetch cache.

    $ SPECFIRST_STRICT=1 python -m pytest -p no:cacheprovider -v tests/unit/test_real4_real-4c.py
    test_the_event_and_the_layouts_give_the_tables[Out14-3-10] PASSED
    test_the_event_and_the_layouts_give_the_tables[Out14-7-01] PASSED
    test_the_event_and_the_layouts_give_the_tables[Out14-7-02] PASSED
    test_the_event_and_the_layouts_give_the_tables[Out14-7-03] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[LOCF rows without the values carried forward-Out14-3-10] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[the baseline columns on AVAL-Out14-3-10] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[every record, not only those selected for analysis-Out14-3-10] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[ADAS under the actual treatment-Out14-3-10] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[every subject, not only the efficacy set-Out14-3-10] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[vital signs under the planned treatment-Out14-7-01] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[vital signs under the planned treatment-Out14-7-03] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[ADVS's own End of Treatment record-Out14-7-01] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[ADVS's own End of Treatment record-Out14-7-02] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[every subject, not only the safety set-Out14-7-01] PASSED
    test_a_planted_defect_of_the_event_changes_a_table[every subject, not only the safety set-Out14-7-03] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[the CSR's decimals-Out14-3-10] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[a baseline and a change on the baseline row-Out14-3-10] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[every time-Out14-7-02] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[minimum and maximum with a decimal-Out14-7-01] PASSED
    test_a_planted_defect_of_a_layout_changes_a_table[minimum and maximum with a decimal-Out14-7-03] PASSED
    test_the_decision_records_fit_their_schema_and_bind_the_event PASSED
    test_a_planted_defect_of_a_record_is_found[an element the event does not have] PASSED
    test_a_planted_defect_of_a_record_is_found[a record twice] PASSED
    test_a_planted_defect_of_a_record_is_found[stated without a citation] PASSED
    test_a_planted_defect_of_a_record_is_found[the end of treatment's record dropped] PASSED
    test_a_planted_defect_of_a_record_is_found[the footnotes' record dropped] PASSED
    test_advseot_flags_the_last_visit_on_or_before_week_24 PASSED
    test_advseot_with_a_planted_defect[up to Week 26] PASSED
    test_advseot_with_a_planted_defect[a visit without a value] PASSED
    test_advseot_with_a_planted_defect[the first visit] PASSED
    test_advseot_with_a_planted_defect[from the baseline] PASSED
    test_the_kit_builds_the_four_tables_from_their_pages PASSED
    test_the_entries_cite_the_records_of_the_part PASSED
    test_an_entry_of_another_class_decision_or_proof_is_found[class] PASSED
    test_an_entry_of_another_class_decision_or_proof_is_found[decision] PASSED
    test_an_entry_of_another_class_decision_or_proof_is_found[kind] PASSED
    test_an_entry_citing_no_record_is_found PASSED
    test_the_grids_of_the_pilot_hold_against_the_csr[Out14-3-10] PASSED
    test_the_grids_of_the_pilot_hold_against_the_csr[Out14-7-01] PASSED
    test_the_grids_of_the_pilot_hold_against_the_csr[Out14-7-02] PASSED
    test_the_grids_of_the_pilot_hold_against_the_csr[Out14-7-03] PASSED
    test_a_list_of_contents_in_another_order_is_found PASSED
    test_a_planted_defect_of_the_exceptions_is_found[a cell entry dropped-Out14-7-03] PASSED
    test_a_planted_defect_of_the_exceptions_is_found[the template's decimals-Out14-3-10] PASSED
    test_a_planted_defect_of_the_exceptions_is_found[the minimum without a decimal-Out14-7-01] PASSED
    test_a_planted_defect_of_the_exceptions_is_found[an entry for a cell that does not differ-Out14-7-02] PASSED
    46 passed in 16.22s

With tests/unit/test_kit.py, whose pins now name the entry (the results IDs,
`kit.results[5]` and its four pages, the decision files, 22 outputs and their
variants, the cut "2 of 22"):

    $ SPECFIRST_STRICT=1 python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4c.py tests/unit/test_kit.py
    89 passed in 44.81s

The grids worked out by hand matched the first run of the engine cell for
cell. What failed first (R5): the plant "LOCF rows without the values carried
forward" built an event the index refused (a group with a condition and a
compound expression), so it now replaces the condition; the layout plant on
the minimum named the columns by their labels (`KeyError: 'Min.'`); the three
ADVSEOT tests failed on invented ADVS columns that were all null (Arrow's type
null, which yamaa refuses, SCHEMA-12) until they were typed. real-4's two
plants of the end of treatment are "up to Week 26" (S1 has Weeks 24 and 26)
and "a visit without a value" (S1's weight has no value at Week 24): on each
planted specification the flags are not the expected ones, which is the
failure of the first test. Review pass 1 (F6) added two plants: "from the
baseline" (the bound Week 2 dropped: S3, with a baseline only, gets a flag)
and an entry of another class, decision or kind of proof (`misclassed` names
exactly that entry).

## The build and the comparison with the CSR

On `track/real4c` at `2205cf1` (review pass 1's fixes, and the merge of
`origin/track/real4` `c0da64e`, K10, which changes no grid of this part), the
last build; the first, on `3ba519f` after the exceptions file was written,
gave the same lines but for the times:

    $ specfirst build cdiscpilot01
    built ADVSEOT    32139 rows x  19 columns from ADVS
    results csr-real-4c: Python engine, 11 analyses, 1470 rows in 0.0 s (reading the files: 0.5 s)
    results csr-real-4c: R engine 4.6.2, 1470 rows in 1.25 s; it read the same values of 21 columns
    display Out14-3-10: 22 rows x 13 columns, 286 cells; its mock shell; a page for each
    display Out14-7-01: 118 rows x 7 columns, 826 cells; its mock shell; a page for each
    display Out14-7-02: 91 rows x 7 columns, 637 cells; its mock shell; a page for each
    display Out14-7-03: 22 rows x 7 columns, 154 cells; its mock shell; a page for each
    build cdiscpilot01: 12 datasets, 19291 nodes, 27954 edges, 133 files in .../build/kits/cdiscpilot01

The reference records of the four pages, written once by the kit's command
(the grids of the other outputs unchanged):

    $ specfirst kit lock cdiscpilot01 --references --reason "real-4c: the first reference records of ..."
    kit cdiscpilot01: Out14-3-10: grid none -> e96881cc5a52
    kit cdiscpilot01: Out14-7-01: grid none -> 6986773cf527
    kit cdiscpilot01: Out14-7-02: grid none -> 7515a5dc9871
    kit cdiscpilot01: Out14-7-03: grid none -> 5f78cdfc7e96
    kit cdiscpilot01: reference records rewritten from a parse of the fetch cache; 4 changed; a changed grid needs a new sign-off

The entries of gold/exceptions/csr-real-4c.yaml were written by a scratch
script from the comparison of gold's grids with the CSR (`build.csr_against`,
the kit's own check): a differing cell gets an other_pattern entry when one
minimal mask of its part gives the CSR's text. Every differing cell got one;
none was left.

| Output | Cells | Printed in the CSR | Equal | Differ | Classed | Continued lines | Texts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Out14-3-10 | 286 | 252 | 55 | 231 | 231 | 0 | 16 identical, 1 accepted |
| Out14-7-01 | 826 | 513 | 664 | 162 | 162 | 9 | 8 identical, 2 accepted |
| Out14-7-02 | 637 | 351 | 529 | 108 | 108 | 9 | 8 identical, 2 accepted |
| Out14-7-03 | 154 | 96 | 124 | 30 | 30 | 1 | 8 identical, 2 accepted |

The cells, by proof (per recommendation, pending SME review): other_pattern
only. 14-3.10: the mean and the median "X.X" (96), the SD "X.XX" (57), the
minimum and the maximum "X" (78), of the value, its baseline and its change
(custom:r4c-adas-display); the counts n equal the CSR. 14-7.01 to 14-7.03:
the minimum and the maximum "X.X" (162, 108, 30; custom:r4c-vs-display); the
N, n, mean, SD and median of every row equal the CSR. No row is in another
order. 14-3.10's three arms stand on the line of their first row in the CSR,
each read as the heading and the row; 14-7.01 and 14-7.02 have 39 headings and
heading rows on the line of a row below them and 9 wrapped labels, 14-7.03 8
and 1.

The texts: the titles and column labels are identical; the population line
is accepted (same_analysis_set); the footnote of the three vital-sign tables
is accepted as a rewording (footnote_reworded), so the texts section is empty.

The kit's check on that build (`python -m specfirst.resources hold
real4c-check2 -- specfirst check cdiscpilot01`), every line of this part and
the verdicts, each cell's own line left out:

    ADVSEOT: no reference (a dataset of our own, ADR-044 decision 5)
    P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
    ADVSEOT        19      19       0       0     0
    grid Out14-3-10: 286 cells, 252 print a number; 252 of the 252 cells with results have a complete path to SDTM columns
      through 252 ARD rows, 3 analyses, 24 ADaM columns, to 17 SDTM columns
    grid Out14-7-01: 826 cells, 513 print a number; 513 of the 513 cells with results have a complete path to SDTM columns
      through 489 ARD rows, 2 analyses, 22 ADaM columns, to 19 SDTM columns
    grid Out14-7-02: 637 cells, 351 print a number; 351 of the 351 cells with results have a complete path to SDTM columns
      through 327 ARD rows, 2 analyses, 24 ADaM columns, to 19 SDTM columns
    grid Out14-7-03: 154 cells, 96 print a number; 96 of the 96 cells with results have a complete path to SDTM columns
      through 96 ARD rows, 4 analyses, 23 ADaM columns, to 19 SDTM columns
    trace: complete
    ARS schema (gold/spec/ars/ars_ldm.schema.json): gold/events/csr-real-4c.json fits; gold/ars/csr-real-4c.json fits
    results csr-real-4c, Python engine: 0 embedded results, 0 reproduced as printed, 0 with another value, 0 without a result of ours
      reproduced as printed, but not at the precision of the result pattern: 0 (each needs a class, like the others)
    results csr-real-4c, Python engine: 0 unexplained
    results csr-real-4c, R engine: 0 embedded results, 0 reproduced as printed, 0 with another value, 0 without a result of ours
      reproduced as printed, but not at the precision of the result pattern: 0 (each needs a class, like the others)
    results csr-real-4c, R engine: 0 unexplained
    results csr-real-4c: 1470 results of ours that the reference does not list: An_ADAS_Vis_Aval 126, An_ADAS_Vis_Base 126, An_ADAS_Vis_Chg 126, An_VSC_N 3, An_VS_Aval 486, An_VS_Chg 486, An_VS_N 3, An_WTC_N 3, An_WT_Aval 54, An_WT_Chg 54, An_WT_N 3
    results csr-real-4c: gold/ars/csr-real-4c.json carries the 1470 results of the Python ARD as raw values
    results csr-real-4c, engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
    results: pass
    grid Out14-3-10 against CSR Table 14-3.10: 286 cells, 252 of them printed in the CSR; 55 equal the CSR, 231 differ, 231 of them with one class and a proof that holds
      3 section headings stand on the line of their first row in the CSR, each read as the heading and the row
    grid Out14-3-10: 17 texts (titles, column labels, population line, footnotes): 16 identical, 1 accepted (same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
      population: accepted, same_analysis_set
    grid Out14-3-10: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
    grid Out14-7-01 against CSR Table 14-7.01: 826 cells, 513 of them printed in the CSR; 664 equal the CSR, 162 differ, 162 of them with one class and a proof that holds
      39 headings and heading rows stand on the line of a row below them in the CSR, and 9 lines of the CSR go on with a label of its stub
    grid Out14-7-01: 10 texts (titles, column labels, population line, footnotes): 8 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
      footnote 1: accepted, footnote_reworded
      population: accepted, same_analysis_set
    grid Out14-7-01: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
    grid Out14-7-02 against CSR Table 14-7.02: 637 cells, 351 of them printed in the CSR; 529 equal the CSR, 108 differ, 108 of them with one class and a proof that holds
      39 headings and heading rows stand on the line of a row below them in the CSR, and 9 lines of the CSR go on with a label of its stub
    grid Out14-7-02: 10 texts (titles, column labels, population line, footnotes): 8 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
      footnote 1: accepted, footnote_reworded
      population: accepted, same_analysis_set
    grid Out14-7-02: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
    grid Out14-7-03 against CSR Table 14-7.03: 154 cells, 96 of them printed in the CSR; 124 equal the CSR, 30 differ, 30 of them with one class and a proof that holds
      8 headings and heading rows stand on the line of a row below them in the CSR, and 1 lines of the CSR go on with a label of its stub
    grid Out14-7-03: 10 texts (titles, column labels, population line, footnotes): 8 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
      footnote 1: accepted, footnote_reworded
      population: accepted, same_analysis_set
    grid Out14-7-03: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
    grids: 22 outputs, pass
    references: 17 records for 17 outputs with a reference; 17 of them signed off at their present grid (grid sign-offs by role: reviewer 17; by a person's role: 0); 0 cells signed off by a person's role; pass
    exit 0

The first check, on the first build and before the reviewer's sign-offs, gave
the same lines but one: the references failed, 13 of 17 records signed off at
their present grid, since no one had yet signed off the four new grids (below,
"The review").

## The review

docs/reports/real-4c.review.md, a fresh-context reviewer (R7), two passes.

- Pass 1, on `df14a53`: the four parsed grids read against the page images
  and signed off (gold/signoffs.jsonl, four lines, role reviewer); the
  exceptions file signed without conditions; the rest signed subject to F1
  (the end of treatment is one reading of SAP 11.6: name the others) and F2
  (every measurement with its command and output); F3 to F6 notes. All six
  answered in `a19dd41`, the check output in `b24dff8`.
- Pass 2, on `b24dff8`: F1 to F6 hold; one new finding, P2-1 (the readings'
  rows counted against all 81, 54 and 15 rows of the three tables, where the
  end-of-treatment rows are 27, 27 and 6), wording only, and two notes (P2-2:
  the two zero sub-lines of the results, now in the excerpt; P2-3: this
  section and the status). P2-1 is committed as the review words it, which
  the review names as the last condition: signed without conditions.

The last commit after the check changes the wording of one statement
(custom:r4c-vs-eot) and this report: no value, cell, entry, grid or hash.

## The full test run

On the tree of `e1ec00a` (the commits after it change only
docs/reports/real-4c.review.md and this section), in a slot of the heavy lock:

    $ python -m specfirst.resources hold real4c-maketest -- make test
    heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
    . scripts/env.sh && python -m pytest -m "not evidence" -q
    ...
    4925 passed, 109 deselected in 8549.24s (2:22:29)

## Lessons (rows 261 to 267 of docs/lessons.md, numbered at the merge)

- `specfirst check` reads the build's copy of the kit's own files (the
  exceptions files, the decision records), not the kit folder: an exceptions
  file written after a build needs a new build before the check sees it. A
  scratch comparison that reads the kit folder agrees with the check only
  after that build.
- A K1 block of two row groupings without `section` makes the first grouping
  the section of its rows, with no heading row of its own: the form of a CSR
  page that prints the arm on the first line of its rows (14-3.10), which the
  comparison reads as "section headings stand on the line of their first row".
- A pattern with a decimal point pads its number to the mask's width, the
  minus before the blanks ("- 3.3"); minimal masks ("X.XX", "X") print no
  blank, and the comparison ignores blanks anyway.
- An analysis stands in one block of a layout, so a count printed in two
  blocks (the arm's N in 14-7.03's two measures) needs an analysis for each,
  twins on ADSL.
- When a reference ADaM's derived record and the SAP disagree (ADVS's End of
  Treatment record against SAP 11.6), measure each candidate rule against the
  printed rows, counts only, before choosing; here 9 rules, one of them
  reproducing every row.
- A rule that reproduces every printed row is still one reading of the
  document: measure the literal readings too (here the subject's last visit,
  and a visit without a value), and when the words allow more than one, the
  record is `asked`, with the build's value recommended (review pass 1, F1).
- Invented data handed to yamaa need typed columns: a column of nulls only has
  Arrow's type null, which yamaa refuses (SCHEMA-12).

## SME candidates (SME-117 to SME-120 of real-4's list, numbered at the merge)

- SME-117: the end of treatment of the vital signs and the weight
  (custom:r4c-vs-eot, asked; ADVSEOT). Two questions. First, SME-37's
  (custom:advs-eot-last-visit): the reference ADVS's End of Treatment
  records repeat the latest visit, Week 26 included: 1,220 of its 2,496 such
  records repeat Week 26 (111 subjects; 999 of the three vital signs, 333
  per parameter; 111 of weight). With them 54 of 81, 27 of 54 and 9 of 15
  rows of 14-7.01 to 14-7.03 equal the CSR's (every end-of-treatment row
  differs); with the last visit on or before Week 24, as ADVSEOT flags it,
  all 81, 54 and 15 do: the CSR follows SME-37's option B. Second, which
  reading of SAP 11.6's "last visit": the latest visit with a value for each
  subject, parameter and time point (the build's; the meaning of the pilot's
  AENTMTFL in ADLBC and ADLBH, and the reading of the CSR's footnote), the
  latest visit with or without a value (5 of 2,496 keys of the safety set
  and the four parameters change; 79, 52 and 15 rows), or the subject's
  latest visit (13 keys of 3 subjects; 69, 42 and 13 rows). With it goes
  which footnote: gold prints the templates' note (the last on-treatment
  visit), the CSR words its own per parameter. Recommended: the build's
  reading, and ADVSEOT for the tables, ADVS left as it is; pending SME
  review. The treatment end date is not read (three date-based variants give
  54, 27 and 9 rows).
- SME-118: the decimals of 14-3.10 (custom:r4c-adas-display): SAP template 9
  shows the mean and median with 2 decimals, the SD with 3, the minimum and
  maximum with 1; the CSR prints one fewer each (231 cells, other_pattern).
  The columns follow the CSR's form, not the template's: the template prints
  the baseline mean (SD) in one column and an n of the change, the CSR and
  gold the baseline mean and SD in two columns and no n of the change.
  Recommended: the template's decimals, as earlier parts read the templates
  literally, and the CSR's columns, so that every cell has one to compare
  with; pending SME review.
- SME-119: the minimum and maximum of 14-7.01 to 14-7.03
  (custom:r4c-vs-display): templates 21 to 23 show none, the CSR one decimal
  (300 cells, other_pattern). Recommended: the templates; pending SME
  review.
- SME-120: the rows of 14-3.10 (custom:r4c-adas-visits, stated;
  custom:r4c-adas-baseline, asked): a windowed row reads the records of the
  week that are not carried forward (DTYPE not LOCF), a LOCF row all of
  them; the baseline columns of a row describe the subjects of that row, the
  question SME-20 (custom:eff-baseline-rows) asks of the tables at Weeks 8,
  16 and 24; template 9's layout points to it but does not say it. Every
  cell of these rows agrees with the CSR but for its decimals. Recommended
  as built; pending SME review.

## Process notes

- Heavy jobs: the three builds took their own slot; the scratch comparison
  and the two kit checks ran under `python -m specfirst.resources hold
  real4c-...`, one at a time; one queued comparison was cancelled by its name
  (`resources cancel real4c-cmp`) when the generator replaced it. real-4 was
  told when the check ended and nothing was held.
- The CSR's pages were read only through the wide reader into a scratch
  folder outside every checkout; the report names parts and counts, never the
  CSR's words or values.
- A scratch run of the event's generator with a wrong argument (the generator
  takes the vital signs dataset's name, not an output path) wrote over the
  kit's event; it was restored from a copy taken just before, and the
  generator then gave the committed file byte for byte. Nothing of it was
  committed.
- Spend: 0.
