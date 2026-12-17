# real-4d: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-16. Subject: `git diff
origin/track/real4...HEAD` on `track/real4d` (merge base `692854c`), limited to
the part's files: docs/reports/real-4d.md; kits/cdiscpilot01/gold/events/
csr-real-4d.json, gold/layout/Out14-6-01.yaml to Out14-6-04.yaml,
gold/decisions/csr-real-4d.jsonl (13 records), gold/exceptions/csr-real-4d.yaml;
the real-4d lines of kit.yaml (build.decisions, the results entry
`csr-real-4d`, the four reference records); their four lines in
gold/references.log.jsonl and four in gold/signoffs.jsonl; the pins of
tests/unit/test_kit.py; tests/unit/test_real4_real-4d.py. HEAD `56fbb89`. File
and line numbers are those of `56fbb89`. The merges of origin/track/real4
(S-lab1, S-lab2) are not reviewed except where they meet these files.

Known state, checked for an honest description only: S-lab3 (an ADR-002
amendment for R11 on a mean that is 0 up to floating error) has not landed,
so the check fails "results" on one mean; the check of `67805a3` (check3) is
queued; the report's final test run, decision check and check are OPEN.

## Scope and method

Read: CLAUDE.md; PLAN.md sections 4.3, 4.5, 4.8, 5.2 (rule 4, silence and
ambiguity), 9.1 (the reading score) and 17 (decision 17); ADR-044 with its amendments (E28
after real-4d in full); ADR-032 decisions 3, 7, 8 and the cell-proof and
footnote amendments; ADR-003 points 13 and 14 (K10); docs/reports/
real-4b.review.md for the form. The report, the 13 records, the four layouts
and the test file in full; the event's outputs, analyses, subsets, groupings,
methods and footnotes; the exceptions file (comments, then every entry by
script); the kit.yaml, log, sign-off and test_kit diffs. The SAP (kit document
`sap`) in poppler's text: sections 8, 8.3, 11.5, 11.6, 13.1.3 and templates 15
to 18 (PDF pages 10, 12, 17, 19, 34 to 37). The pilot's define-adam.xml (kit
document `define-adam`, decoded as cp1252): the analysis results metadata of
Tables 14-6.02 to 14-6.04 and the comments of ABLFL, AENTMTFL, ANL01FL (plain
and `_<PARAMCD>` parameters), ALBTRVAL, ANRIND, BNRIND and LBNRIND.

Commands: Windows git in the checkout; Python under WSL after
`. scripts/env.sh`; scripts in a scratch folder outside the checkout
(`<scratch>/review/`), the fetch cache as `<cache>`. Nothing heavy: no build,
check, gate, `make test` or clean-clone run. Nothing written to the checkout
but this file; no line appended to gold/signoffs.jsonl.

```text
$ git rev-parse --short HEAD; git merge-base HEAD origin/track/real4
56fbb89  692854c
$ git log --oneline origin/track/real4..HEAD
8 commits (2 merges of origin/track/real4)
$ for c in 3ba519f c0da64e 692854c 67805a3: git merge-base --is-ancestor $c HEAD
all 4 are ancestors of HEAD (the report's lines 3, 171, 178)
$ git status --short; git diff --quiet HEAD -- <the 13 files>
clean; worktree equals HEAD for all 13
$ python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4d.py
.....................................................                    [100%]
53 passed in 188.24s (0:03:08)
$ ruff check tests/unit/test_real4_real-4d.py tests/unit/test_kit.py
All checks passed!
$ python <scratch>/review/hygiene.py <checkout> <the 13 files>
13 files: bytes>0x7F 0, CR 0, ends LF True, user path 0, e-mail 0, token 0
$ python -c "references.checks(<checkout>, 'cdiscpilot01')"
references: 17 records for 17 outputs with a reference; 17 of them signed off at their present
grid (grid sign-offs by role: reviewer 17; by a person's role: 0); 0 cells signed off by a
person's role; pass
```

The test run took the cache, so the pilot section ran too (53 passed, none
skipped).

### 1. The grids against the page images

```text
$ python <scratch>/review/reparse.py   (references.read from <cache>, the kit's records)
parser sha256 4a5efd76...; pdftotext 24.02.0
Out14-6-01 .. Out14-6-04: pinned CSR file holds True; parse now equals the scratch grid True;
  grid_sha256 equals the record True; record now equals kit.yaml's True
lines and pages: 362 (80-94), 43 (95-96), 43 (97-98), 611 (99-131); reading {}
$ python <scratch>/review/pagemap.py   (each grid line found in order in its page's text)
14-6.01: p80 lines 1-23 ... p94 339-362; 14-6.02: p95 1-26, p96 27-43;
14-6.03: p97 1-24, p98 25-43; 14-6.04: p99 1-20 ... p115 307-324, p116 325-342 ... p131 600-611
every line found
$ bash <scratch>/review/images.sh   (pdftoppm 24.02.0 -png -r 110, CSR sha256 0cab016c...)
pages 80, 94, 95, 96, 97, 98, 99, 115, 116, 131: byte-identical to the sign-off images 10; differ 0
```

I read those ten pages as images against the flat grids, every line and cell:
page headers (numbered as printed), titles, population line, column labels
and spanners, the stub, the footnote, the source line. 14-6.01's first and
last page; both pages of 14-6.02 (one row's p-value cell empty, as printed)
and of 14-6.03 (the hematology heading at the top of page 98); 14-6.04's first
page, the two pages either side of the join of its two sign-off halves
(lines 324/325: no line lost or doubled) and its last page. No difference.
The four sign-off lines name the role reviewer, the pages and line counts
above, and the grid hashes of the records. I append none.

### 2. The exceptions

```text
$ python <scratch>/review/exc.py   (an independent label map of the part's built grids, whose
  layouts and event equal HEAD's, against the parsed CSR; then csr.compare)
Out14-6-01: 183 entries (other_build display.pattern.signed 182, half_in_floating_error 1 at
  r322/c2); 330 data rows paired with 330 CSR lines; entries whose csr is not the CSR's
  text 0; entries on a cell that does not differ 0; differing cells without an entry 0;
  csr.compare: cells 3249, printed 2880, equal 3066, differing 183 (the same set, the same
  csr texts), problems 0
Out14-6-02: 45 entries (other_build template "{n}", custom:r4d-freq-display); cells 310,
  printed 302, equal 265; all hold
Out14-6-03: 45 entries (the same); printed 303, equal 265; all hold
Out14-6-04: 0 entries; 5418 cells, all equal
csr fields: characters only from " ()-.0-9"; in 14-6.02 and 14-6.03 only one value; duplicates 0
sections: exceptions 0, results {}, cells only (no texts, rows or formats)
```

The part's check log of `ca9287d` (`<scratch>/check2.log`, before S-lab2):
"results" fails on one result alone, the placebo mean of the change of
creatinine at Week 8 (`An_LBC_CHG`, `Vis_LBC_8`), about -1.95e-16 in both
engines, relative difference 1.9e-03; Out14-6-01 has one problem, r322/c2
with no class, which `67805a3` classes by half_in_floating_error; the texts
are identical or accepted (footnote_reworded, same_analysis_set); references
pass. No log of check3 exists yet.

### 3. The decisions

```text
$ python <scratch>/review/quotes.py   (each citation, whitespace folded, in its document)
33 of 33 found; SAP: 8 at p10, 8.3 at p12, 11.5 at p17, 13.1.3 at p19, templates 15 to 18 at
  p34 to p37; define-adam: each quote in the entry of its anchor (Table_14-6.02.R.1 to
  Table_14-6.04.R.1, ADLBC.ABLFL, ADLBC.AENTMTFL, ADLBC.ANRIND)
$ python <scratch>/review/facts.py; facts2.py; flag.py   (the reference ADaM in <cache>)
ADSL safety set 254; TRT01P != TRT01A in it 0                      (r4d-freq-test)
ADLBH parameters without "_": 17, five not shown, each AVAL 1 and ANRIND H, no range
                                                                   (r4d-lab-records)
ABLFL = Y exactly at AVISITN 0 (ADLBC 4527, ADLBH 2955)            (r4d-lab-baseline)
records per subject, parameter and AVISITN: no duplicate
AVISITN 99 copies the AENTMTFL record of Weeks 2 to 24: 4428 of 4428, 2961 of 2961;
  none of Week 26; ADLBC AVISITN 99 without AVAL 4                 (report 77-79)
the last of Weeks 2 to 24 with a value differs from AENTMTFL: 3 pairs, all BILI
  (2 placebo, 1 low dose); pairs with no value on treatment 1      (report 80-87)
ANRIND follows 0.5*LLN / 1.5*ULN: 0 exceptions; ADLBC records with ANRIND and no AVAL 10
                                                                   (r4d-lab-shift)
BNRIND values: empty, H, N; never L                                (r4d-lab-texts)
ANL01FL = Y at AVISITN 2..24 and 99; one per pair at Weeks 2 to 24 (r4d-freq-normal)
14-6.02: flagged record N with H at another week 47, with L 1; pairs with both L and H 0
                                                                   (report 204-208)
14-6.03 ("_" codes): pairs with both L and H 126; flagged N while another record is L or H 0
                                                                   (r4d-freq-previous)
14-6.04: (parameter, week) with both an H and an L row 0           (r4d-lab-order)
ANL01FL against define-adam's rule, plain codes (largest ALBTRVAL in Visits 4 to 12, the
  first on a tie): agree 4427 and 2961, disagree 0
ANL01FL against define-adam's rule, "_" codes (largest |AVAL| in Visits 4 to 12, the first):
  agree 4424 and 2946, disagree 0
```

Statuses against PLAN.md section 4.3 and decision 17: nine stated with
document_rule and scored, three asked with source none and rule_choice
(r4d-shift-display, r4d-lab-order, r4d-lab-texts: the CSR's form, copied,
not ruled), one conflict with source none and scored (r4d-freq-normal, two
citations that contradict). All 13 end "(Recommended, pending SME review.)".
The 13 records together bind every element of the event (the test's
`record_problems`, run above). See F1, F2 and F4.

### 4. The spec does what the records say

Checked in the event and the layouts: the safety set and TRT01A; ADLBC and
ADLBH as two sections, chemistry first; 18 and 12 parameters as defined
groups in the order of each table; the visits 0 to 26 and 99 of 14-6.01 (the
change skipped at baseline) and the weeks 2 to 26 of 14-6.04; the subsets of
14-6.04 on BNRIND N or H with an ANRIND that week, the row n through
`referencedAnalysisOperations` as the denominator of the percents; the
subsets of 14-6.02 and 14-6.03 on ANL01FL = Y, AVISITN 2 to 24 and LBNRIND, or
ANRIND of the `_` codes; Fisher's exact test split by parameter
(resultsByGroup true) over the arm by the category (false); the patterns
(mean "XX.X", SD "XX.XX", percent "XXX", p-value "X.XXX"), half away from zero;
the column of the p-values in `columns.extra` (K10), and the one empty
p-value of 14-6.02 where `fisher_exact_p` gives none (a reduced table of one
row), shown as the layout's `missing` text. The analyses of 14-6.01 read
AVISITN 0 and 99, not ABLFL and AENTMTFL; on the data they are the same
records (section 3). 33 analyses, 17 groupings, 20 subsets, 4 methods, as the
report's line 12 says.

### 5. The tests (R5)

Expected grids worked out by hand on invented data (six subjects; ALT,
`_ALT`, HGB and one morphology parameter), a p-value below one, 15 plants of
the event, 12 of the layouts, 5 of the records and 6 of the exceptions, each
changing a table or giving a problem, and the pilot section against the CSR.
53 passed. See F5 and F6.

Not checked: base's approvals of S-lab2 and S-lab3 (not in git); the build
and check of HEAD (no heavy job); the order "tests before the file" (tests
and files came in the same commits).

## Findings

### F1 (should fix): the ANL01FL derivations of the Define-XML are not cited; they state the window and the pick the part calls unstated

decisions/csr-real-4d.jsonl lines 10 and 11; real-4d.md lines 193 to 195 and
215 to 217.

define-adam (a document of the kit) states what both records and the report
treat as undocumented. Its comment on ANL01FL for the plain parameters gives
the window, Visits 4 to 12 inclusive (Weeks 2 to 24), and the pick: the
record whose ALBTRVAL is the largest, the first on a tie; the comment on
ALBTRVAL defines it on the threshold range (the larger of the value less 1.5
times the upper limit and half the lower limit less the value). Its comment
on ANL01FL for the `_<PARAMCD>` parameters gives the same window and the
record with the largest absolute AVAL, the first on a tie. The data follow
both in every pair (section 3). So:

- the value `weeks: [2, 24]` of both records has a document; no citation
  gives it, and the lesson (lines 193 to 195) presents the window as found
  in the data;
- the 48 pairs of 14-6.02 have a stated cause: the flag is chosen on the
  threshold range, the table counts the normal range (LBNRIND); the record
  states the 48 without it;
- r4d-freq-previous is stated by document_rule, but none of its three
  citations states the pick it relies on for the 126 pairs; the SME
  candidate (lines 215 to 217) says "the SAP gives no rule", which is true
  of the SAP and leaves out that the Define-XML gives one.

Change: cite the two ANL01FL comments and the ALBTRVAL comment in
custom:r4d-freq-normal and custom:r4d-freq-previous; say in r4d-freq-normal
that the flagged record is the one furthest beyond the threshold range while
the table counts LBNRIND, which is why 48 pairs differ from the SAP's rule;
reword the SME candidate of 14-6.03 (the SAP is silent on a subject with
both; the Define-XML's flag takes the largest absolute change, the first on a
tie) and the lesson (the window is the Define-XML's, Visits 4 to 12). No cell
changes.

### F2 (should fix): custom:r4d-lab-end is marked stated where the part itself names a second reading

decisions/csr-real-4d.jsonl line 4; real-4d.md lines 80 to 89 and 209 to 212.

The record is `stated`, `document_rule`, `scored`. Its own statement names
the other reading (the last scheduled visit with a value would be Week 20),
the report's lines 80 to 81 call that reading "the SAP's rule", and the SME
candidate (lines 209 to 212) says template 15's wording could be read so.
Template 15's footnote and SAP 8.3 speak of the last value observed, the last
observation, on treatment; the AENTMTFL comment of define-adam, of which the
record cites only the first clause, flags the record of Visit 12 (Week 24)
whatever its value, and the last assessment for a subject who stops earlier.
In 3 pairs these give different values. PLAN.md section 5.2 rule 4 and the
reading score of section 9.1 ("questions") make a wording with more than one known reading,
or two documents that disagree, a decision to ask; as `stated`, a reader who
asks is scored wrong and one who silently picks the ADaM's reading right.
r4d-freq-normal, the same kind of case (the SAP against the Define-XML's
derivation), is marked conflict.

Across parts: real-4c reads SAP 11.6's end of treatment of the vital signs
(the last visit on or before Week 24) as the last scheduled visit with a
value and built a spec of its own for it (ADR-044, amendment of 2026-12-16,
use 2). real-4d reads the laboratory wording, which speaks of an observed
value, the other way. The two may well differ for a reason, but no record
says which.

Change: mark the record `conflict` (or `asked`), source none, scoring scored;
name the two places that contradict (template 15's footnote with SAP 8.3,
against the AENTMTFL comment cited in full, its Visit 12 clause included);
keep the build (the CSR's cells equal it) and say, as r4d-freq-normal does,
that gold builds the ADaM's record and a person decides. If instead the part
holds that SAP section 8 settles the reading (end of treatment is the Week
24 visit), say so in the statement as the thing that settles it (rule 4's
"unless something else in the documents settles the reading") and drop the
second reading from the SME candidate. Either way, tell real-4 so that the
final review sees real-4c's and real-4d's readings side by side. Also fix
the evidence: "one record per subject and parameter with a value on
treatment" is inexact; the 4428 include the 3 pairs whose record has no
value and the 1 pair with no value on treatment at all (the 4 without AVAL).

### F3 (should fix): the quote claim has no command or output (R8)

real-4d.md lines 129 to 130.

"0 of 33 citations not found" stands without the command that gives it or
its output. I confirm the count independently (33 of 33, section 3), but R8
asks the report to show it.

Change: show the command (the decision check's quote step, or the
`decisions.Quotes` call) and its output line, or point to the OPEN decision
check of line 132 and fill both from one run.

### F4 (note): custom:r4d-freq-normal names the conflict but not why gold takes the flagged record

decisions/csr-real-4d.jsonl line 10.

The record says what gold builds and that a person decides; the reason given
is that the CSR's counts follow the flagged record, which is evidence, not a
rule of decision 17. A sentence would let N2 see the reasoning: for example,
that the table's own analysis results metadata (and, with F1, the ANL01FL
derivation) are the specific statement, against a template note that SAP
13.1.3 calls an example; the SAP's "any" rule stays the alternative.

### F5 (note): the test file's docstring names two of the four tables

tests/unit/test_real4_real-4d.py lines 1 to 6.

It names Tables 14-6.01 and 14-6.04 and their two layouts; the file covers
all four tables and layouts. Change: name 14-6.02 and 14-6.03, their layouts
and the invented `_ALT` and morphology records.

### F6 (note): two definitions of the event are held by the pilot test alone

tests/unit/test_real4_real-4d.py lines 98 to 100 and 402 to 417.

No plant touches the Fisher analyses (their subset, or the grouping split by
parameter), and none removes the Weeks window of the PRV subsets: the
invented `_ALT` records have no AVISITN 99 copy, so the window changes
nothing on them. The pilot section against the CSR would catch both on the
real data, and it passed. Change, if cheap: an `_ALT` copy at AVISITN 99
with another category and a plant "the end of treatment too" for Out14-6-03;
a plant "Fisher not split by parameter" (or over every record) for
Out14-6-02.

### F7 (note): the layouts cite "decision 17 of ADR-044"

layout/Out14-6-01.yaml line 7; Out14-6-02.yaml, Out14-6-03.yaml and
Out14-6-04.yaml line 8.

Decision 17 is PLAN.md's (section 17, cited in section 4.8); ADR-044 has no
decision 17 and itself writes "PLAN.md decision 17" (line 184). The wording
comes from real-4b's layouts (Out14-5-01.yaml, Out14-5-02.yaml and
Out14-7-04.yaml line 7), outside this subject. Change: "PLAN.md decision
17", here and, by real-4, in real-4b's three.

### F8 (note): integration and wording

- tests/unit/test_kit.py line 143: `kit.results[5]` is this part's entry
  only while real-4c's entry, which stands before it in kit.yaml, is absent;
  after the merge it is index 6. Change: find the entry by its id.
- kit.yaml line 66: the comment keeps "its line follows", which real-4b
  dropped from its own (line 63) when its line came in.
- decisions/csr-real-4d.jsonl line 8: "no parameter reaches both high and
  low in the same week and arm column" is weaker than what the claim needs,
  since a row of 14-6.04 spans every column; the stronger fact holds too
  (no parameter and week has both an H and an L row). Change: "in the same
  week, in any column".

### F9 (note, outside the subject): ADR-044's amendment gives 14-6.03 59 p-values

docs/decisions/ADR-044.md, amendment of 2026-12-16, "The finding".

It says 14-6.03's "59 p-values stand in the column of S-lab1". 14-6.03
prints 30 p-values; 14-6.02 prints 29 and one empty cell; 59 is the two
tables together. The report (line 68) says 30, rightly. For real-4.

## What holds

- The four grids: re-parsed equal to their records and to kit.yaml's, every
  line on its page, ten page images byte-identical to the sign-off images and
  read against the grids with no difference; the sign-off lines match the
  records, and the references check passes (17 of 17).
- The exceptions: 182 plus 1, 45, 45 and 0 entries, each on a cell that
  differs, each csr field the CSR's text, no differing cell without one; the
  file holds no CSR word.
- The 33 quotes, and every ADaM fact the records and the report state (254,
  0, the five morphology parameters, ABLFL at AVISITN 0, 4428 and 2961, the
  3 bilirubin pairs and the 1 with no value, the 10 records, BNRIND never L,
  48 = 47 + 1, 126, no parameter and week with both H and L).
- E28 for 14-6.03: 270 counts and 30 p-values reproduced from the reference
  `_<PARAMCD>` parameters, with no spec of our own.
- The spec does what the records say (section 4); the K10 column and the
  empty p-value as designed.
- The tests: 53 passed in 188 s; R5 plants of every kind; `record_problems`
  holds every element of the event to a record of the part.
- The report describes the known state honestly: S-lab3 and the one mean it
  is for, the final check, the test run and the decision check marked OPEN;
  14-6.01's 183 and 14-6.02/03's 45 classed cells; the cross-check after
  real-4c.
- Hygiene: ASCII, LF, no user path, e-mail or token in the 13 files; no CSR
  text in git but the csr fields of the exceptions.

## Verdict

Not signed yet. Before I sign: F1, F2 and F3 (texts of the records and the
report; no cell, grid or entry changes, unless F2 is answered by following
the SAP, in which case the new entries come back to me). Then the known
state alone: S-lab3 landed and a check of the tip that passes "results", and
the report's OPEN sections filled with their commands and output (the
decision check, the final test run, the check). F4 to F9 are notes; F7's
other half and F9 are for real-4. The four grids stay signed off as they
are.
