# real-4c: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-16. Subject: `git diff
origin/track/real4...HEAD` on `track/real4c` (merge base `3ba519f`), one
commit, HEAD `df14a53`: docs/reports/real-4c.md; kits/cdiscpilot01/gold/
events/csr-real-4c.json, gold/layout/Out14-3-10.yaml, Out14-7-01.yaml,
Out14-7-02.yaml, Out14-7-03.yaml, gold/decisions/csr-real-4c.jsonl,
gold/exceptions/csr-real-4c.yaml, gold/adam/advseot.yaml and its line in
gold/adam/project.yaml; the real-4c lines of kit.yaml (the results entry
`csr-real-4c` between its markers, the line under the real-4c marker of
build.decisions, the line in build.own_project.specs, the four reference
records) and their four lines in gold/references.log.jsonl;
tests/unit/test_real4_real-4c.py and the pins added to tests/unit/test_kit.py.
File and line numbers are those of `df14a53`.

## Scope and method

Read: CLAUDE.md, the report, the nine records, the four layouts, the event
(sets, subsets, groupings, methods, the 11 analyses, the list of contents,
the footnote, the outputs), the exceptions file (comments, the 531 cell
entries by script), advseot.yaml, project.yaml, the kit.yaml and log diff,
the test file and the test_kit.py diff; also `specfirst.machine.references`,
`build.csr_against`, `csr.judge` and `Comparison.lines`, the record schema
(status and scoring), the catalog entry bds.eot.record, the related records
of efficacy.jsonl and safety.jsonl, and docs/reports/real-4b.review.md for
the form. The SAP (kit document `sap`, SHA-256 `210b7f1f...`, matches
kit.yaml) was read in poppler's `pdftotext -layout` text, page by page:
sections 8, 8.1, 8.2, 10.1.1, 11.6 and 13.1.3, templates 5, 9, 21, 22 and 23
(PDF pages 10, 11, 14, 17, 19, 24, 28, 40 to 42). define-adam.xml (kit
document) was read for ADLBC.AENTMTFL and ADVS.AVISIT, AVISITN and ANL01FL.

Commands: Windows git in the checkout; Python under WSL after
`. scripts/env.sh`; scripts in a scratch folder outside every checkout
(`<scratch>`), the fetch cache as `<cache>`. Nothing heavy: no build, check,
gate, `make test` or clean-clone run. Nothing written to the checkout but
this file and four lines of gold/signoffs.jsonl. No CSR word or value below:
parts and counts only.

```text
$ git rev-parse HEAD; git merge-base origin/track/real4 HEAD; git log --oneline origin/track/real4..HEAD
df14a53...; 3ba519f...; 1 commit
  (origin/track/real4 is now 11c5f16: ADR-044's amendment of 2026-12-16, which names
  ADVSEOT as decision 5's second use; not on this branch yet)
$ SPECFIRST_STRICT=1 python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4c.py
42 passed in 13.45s
$ python -m pytest --co -q ... tests/unit/test_real4_real-4c.py, against the report's list (lines 173 to 214)
42 IDs, equal, in order
$ SPECFIRST_STRICT=1 python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4c.py tests/unit/test_kit.py
85 passed in 43.03s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4b.py -k "adcm or kit"; ... tests/unit/test_own_project.py
3 passed, 35 deselected; 17 passed   (real-4b's ADCM test copies the shared project.yaml,
                                      which now also lists advseot.yaml)
$ ruff check tests/unit/test_real4_real-4c.py tests/unit/test_kit.py
All checks passed!
$ specfirst pushcheck commits origin/track/real4..HEAD
pushcheck: origin/track/real4..HEAD: 1 commit, 14 files, 5525 lines scanned; 0 findings
$ each of the 14 changed files at HEAD (git show): bytes above 0x7F, CR, last byte, home or
  Windows user paths, e-mail addresses, tokens; worktree against blob
14 files: 0, 0, LF, none; worktree equals blob
$ every 5-word run of the added lines against the parsed CSR texts (titles, footnotes,
  source, stub, row labels) and the SAP's text
15948 runs; 34 shared with the CSR's texts, 0 of them outside the SAP's text
```

### Task 1, the grids

In `<scratch>`: the parsed grids Out14-3-10.json, Out14-7-01.json,
Out14-7-02.json and Out14-7-03.json, and images of pages 58 and 139 to 148.

```text
$ python <scratch>/grids.py <scratch>
  (kits.load_kit(root, "cdiscpilot01"); the kit file entry gold/reference/csr/CSR.pdf;
   references.read(cache_dir(root) / entry.source / entry.origin, display.reference) for the
   four displays of csr-real-4c; csrparse.grid_sha256; references.record and
   references.problems against kit.yaml)
csr pdf: <cache>/p6/documents/CSR.pdf pinned 0cab016c76ab file 0cab016c76ab equal True
Out14-3-10 grid e96881cc5a524625adcf0adea9439edb75fb8d60fcb7c66f21b14ec5c8a26da9 kit.yaml True record equal True problems []
Out14-7-01 grid 6986773cf527ba655f4f0eb38a37e68e5e5982daa590472086ca3341e8cea4ae kit.yaml True record equal True problems []
Out14-7-02 grid 7515a5dc987170097e91ace57b37b43b3edca7a83d23e0499f950161c8fbcbd9 kit.yaml True record equal True problems []
Out14-7-03 grid 5f78cdfc7e96329dc85a64eea89f168db1cb3ffdab4420928698c45c9b1c5b30 kit.yaml True record equal True problems []
$ pdftoppm -v; pdftoppm -png -r 110 -f 58 -l 58 <pdf> <scratch>/img/p; ... -f 139 -l 148 ...
pdftoppm version 24.02.0; 11 images (p-058, p-139 to p-148)
```

`csrparse.grid_sha256` is `canonical.content_hash` of the grid, the hash
`references.record` writes; each of the four equals the `grid` of its
record in kit.yaml and its line in the log, and `references.problems` finds
nothing.

Each grid was then read against its page images, page by page, every line
and every cell: the page headers (1 of 1; 1 to 5 of 5; 1 to 4 of 4; 1 of 1,
in order), the population line, both titles, the column labels (13 on
14-3.10 with the spanner over columns 9 to 13; 6 on each of the others, the
N standing in the stub), the stub (none on 14-3.10; five levels on 14-7.01
and 14-7.02, four on 14-7.03), the footnote (none on 14-3.10; one, of two
lines on the page, on 14-7.01 and 14-7.02; one on 14-7.03) and the source
line. 14-3.10: lines 1 to 21 on page 58, 13 cells each, 7 empty on the three
baseline lines. 14-7.01: lines 1 to 22 on page 139, 23 to 44 on 140, 45 to
65 on 141, 66 to 87 on 142, 88 to 90 on 143; 90 lines, 9 of them the rest of
a wrapped label without cells, 6 cells on every other line. 14-7.02: 1 to 20
on 144, 21 to 40 on 145, 41 to 59 on 146, 60 to 63 on 147; 63 lines, 9
without cells. 14-7.03: 16 lines on page 148, 1 without cells. No
difference found in any of the four. The four sign-off lines were appended
(below), then:

```text
$ python <scratch>/refchecks.py      (references.checks(root, "cdiscpilot01"))
references: 17 records for 17 outputs with a reference; 17 of them signed off at their present
grid (grid sign-offs by role: reviewer 17; by a person's role: 0); 0 cells signed off by a
person's role; pass
```

### Task 2, probes

On copies of the test file's fixtures (`<scratch>/probe/`, a conftest giving
the checkout as root; the pilot's reference ADSL, ADQSADAS, ADVS and ADVSEOT
built by our project; the CSR parsed now; prints only):

```text
$ python <scratch>/advs_probe.py     (reference ADVS; ADVSEOT run by runner.run_project)
ADVS records 32139; AVISITN 99 (End of Treatment): 2496 (SYSBP, DIABP, PULSE 681 each, TEMP 227,
  WEIGHT 226); of them a copy of the Week 26 record (same AVAL and ADT): 1220, 111 subjects
  (333 for each vital sign, WEIGHT 111, TEMP 110)
ATPT of WEIGHT: the empty string on all 2276 records (the key of LAST24 joins on it)
records of one subject, parameter, position and visit 2 to 24 twice: 0; AVAL null at visits 2
  to 24: 5
ADVSEOT rows 32139, columns 19; flags 2743, one per subject, parameter and position, equal to
  the rule computed on ADVS directly; flagged at Week 24: 1272 (every Week 24 record)
$ pytest -s <scratch>/probe/test_probe4c.py
the plant "ADVS's own End of Treatment record" on the pilot: grid rows with a problem
  Out14-7-01 27, Out14-7-02 27, Out14-7-03 6      (so 54 of 81, 27 of 54, 9 of 15 hold)
the plants "vital signs under the planned treatment" and "every subject, not only the safety
  set" on the pilot: 0 grid rows with a problem (TRT01A equals TRT01P and every subject is in
  the safety set); only the invented data see them, as the test file intends
the exceptions plants of the test file, the problems they give
  a cell entry dropped (14-7.03): 1, a difference with no class
  the template's decimals (14-3.10): 1, the proof does not hold
  the minimum without a decimal (14-7.01): 1, the proof does not hold
  an entry for a cell that does not differ (14-7.02): 1, an exception for a cell that does
    not differ
record_problems with one record dropped: 5, 2, 1, 1, 9, 2, 4, 1, 1 problems (records 1 to 9);
  without RECORDS: 4, 1, 0, 0, 8, 1, 3, 0, 0 (r4c-adas-baseline, -adas-display, -vs-display
  and -footnotes are held by the ID list; the two display records also by the entries)
$ pytest -s <scratch>/probe/test_probe4c_b.py
Comparison.lines() of the four grids, without the per-cell lines: as in the report's check
  excerpt, plus "39 headings and heading rows ... 9 lines" for 14-7.02 and "8 ... 1 lines"
  for 14-7.03 and one line per accepted text (population on all four, footnote 1 on the
  three vital-sign tables)
ADVSEOT, the plant "from baseline" (AVISITN >= 0): flags differ from ENDS (S3's baseline
  flagged); the plant "no bounds in the case": flags equal ENDS (the case's bounds repeat
  LAST24's filter)
$ pytest -s <scratch>/probe/test_probe4c_c.py   (ADVSEOT's flag replaced by the SAP's literal
                                                  readings, the event run again, against the CSR)
the last visit of each subject, parameter and position, value or not: 7 flags change; grid
  rows with a problem 2, 2, 0
the subject's last visit (any of SYSBP, DIABP, PULSE, WEIGHT): 23 flags change; grid rows
  with a problem 12, 12, 2
gold's rule (the last visit with a value of each subject, parameter and position): 0, 0, 0
$ python <scratch>/eot_readings.py  (the 2496 keys of the four parameters in the safety set)
the key's last visit (any record) is not its last visit with a value: 5
the subject's last visit is not the key's last visit with a value: 16 (5 of each vital sign,
  1 of weight)
$ python <scratch>/quotes.py <records> <scratch>/sap.txt <scratch>/define-adam.xml
9 records, 9 IDs; 21 citations: 20 SAP quotes, each in the SAP's text (whitespace folded) on
  the page of its anchor (pages 10, 11, 14, 17, 28, 40 to 42; template 9's population line
  on 7 pages, template 21's on 13), 1 define-adam quote (ADLBC.AENTMTFL), found; the mark
  "(Recommended, pending SME review.)" on 9 of 9
```

By hand: every cell of the three hand-worked grids of the test file
(TABLE_3_10, VITALS with CHANGES, WEIGHT) was worked again from the invented
data: the means, the sample SDs (one value: empty), the medians, the
roundings half away from zero (60.25, 61.5, 80.5, 79.75, 1.25, -0.75), S4
under its planned arm in 14-3.10 and its actual arm in 14-7.x, S7 left out,
S2's end of treatment at Week 8, S3's weight at Week 12, S5 and S6's empty
or missing cells. All hold. The ARD's 1470 rows (378 ADAS, 12 counts, 486
and 486 vital signs, 54 and 54 weight) and the grid sizes (22, 118, 91 and
22 rows with the header; 286, 826, 637 and 154 cells; 252, 513, 351 and 96
printed in the CSR) are those of the report.

Not checked: the build and check outputs of the report beyond the lines the
probes give again (not run: no heavy job); the report's rules 3 and 4 of
its table of rules (lines 64 and 65, measured in scratch, not given again
here); the order "tests before the file" (one commit).

## Findings

### F1 (should fix): the end of treatment: gold's rule is not the SAP's words, and the footnote prints the words

decisions/csr-real-4c.jsonl lines 6 and 9; events/csr-real-4c.json line
1015; real-4c.md lines 46 to 65, 140, 286 to 287 and 353 to 362.

custom:r4c-vs-eot is "stated, document_rule": the end of treatment is the
record of the latest visit from Week 2 to Week 24 with a value, per subject,
parameter and position. The SAP says "last visit on or before Week 24
visit" (11.6), calls the end of treatment "the subject's Week 24 visit or
early termination visit" (8) and says "missing safety data will not be
imputed" (8.1). Two parts of gold's rule are not in those words: the visit
is chosen per parameter and position, not per subject, and a visit without
a value is passed over for an earlier one with a value. They are the reading
of define-adam's ADLBC.AENTMTFL (the record cites it) and of the CSR's own
footnote, which names the assessment of the measure, not the visit. On the
pilot the readings differ: 5 keys have a last visit without a value, 16 have
another last visit when it is the subject's; with the SAP's literal readings
2, 2 and 0 rows (per key, value or not) or 12, 12 and 2 rows (per subject)
of 14-7.01 to 14-7.03 differ from the CSR, against 0 with gold's rule (probes
above). Gold's footnote (the SAP's note of templates 21 to 23, word for
word) says "visit"; the check accepts the CSR's footnote as a rewording
(footnote_reworded), though it is the one that states gold's rule. The
report's table of rules (lines 60 to 65) leaves the two literal readings
out, and the SME candidate (lines 353 to 362) calls gold's rule "the SAP's
rule". This is the shape of real-4b's F1.

Change: in custom:r4c-vs-eot say that the SAP's words name the subject's
visit and do not impute, that gold reads them per parameter and position
with a value (define-adam's AENTMTFL; the CSR follows it), with the counts
above as evidence; status as base decides (stated with the reading named,
or conflict). In custom:r4c-footnotes say that gold prints the SAP's note
while its rule is the assessment with a value, and that the CSR's footnote
states that rule. Add the two literal readings to the table of rules and
put the question in the SME candidate: which reading, and which footnote
gold prints. No cell, hash or sign-off changes until the SME decides.
real-4's amendment of ADR-044 (on origin/track/real4) also calls it "the
SAP's rule"; real-4 may want the same words.

### F2 (should fix): measurements and an excerpt without their command or in part (R8)

real-4c.md lines 50 to 65, 95 to 97, 145 to 147 and 289 to 318.

- The two tables of the ADVSEOT section (End of Treatment records; the rows
  each rule gives) and the 2,743 flags measured on ADVS directly are "measured
  in scratch" with no command and no output. My probes give the first table,
  the 2,743 and rows 1 and 2 of the second table again; rows 3 and 4 are not
  checked. These counts are the evidence of decision 5's second use and of
  the SME candidate.
- "The quotes of all nine records stand in the SAP's text (`Quotes.found`, in
  scratch)": no command or output (and see F3).
- The check excerpt says it shows "the lines of the four grids and the
  verdicts, each cell's own line left out", but it lacks the line of the
  headings and wrapped labels for 14-7.02 (39, 9) and 14-7.03 (8, 1), which
  the comparison writes (`Comparison.lines`, my run; the text at lines 280 to
  283 gives the counts), and the lines of the accepted texts.

Change: give each measurement with its command (the scratch script by name
and how it was run) and its output, counts only; give the quote check's
command and line; show the two missing lines of the check or say which kinds
of line the excerpt leaves out.

### F3 (note): two statements of the report that the files do not bear out

real-4c.md lines 143 and 145.

- Line 143, custom:r4c-footnotes, column "The CSR": "worded otherwise:
  rule_choice". The texts section is empty; the CSR's footnote is accepted
  under footnote_reworded (lines 285 to 287 of the report, the record and the
  check say so). Write "worded otherwise: accepted (footnote_reworded)".
- Line 145: of the 21 citations, 20 are SAP quotes and one is define-adam's
  (custom:r4c-vs-eot, ADLBC.AENTMTFL). Say "in the SAP's text and in
  define-adam.xml".

### F4 (note): template 9's second N and its baseline column are left out, said only in the layout's comment

layout/Out14-3-10.yaml lines 11 to 12; decisions/csr-real-4c.jsonl lines 3
and 4.

Template 9 (SAP PDF page 28) prints a change block with its own N and the
baseline as one column, mean and SD in parentheses. Gold prints the CSR's 13
columns: no N of the change, the baseline mean and SD in two columns. The
layout's comment says so; no record does, and custom:r4c-adas-baseline even
uses the template's second N as evidence for its reading. The check holds a
grid's columns to the CSR's, so gold cannot print the template's columns
today (as for template 24's note and stub in real-4b, F10 there).

Change: say in custom:r4c-adas-display (or -baseline) that gold follows the
CSR's columns, without the change's N and with the baseline mean and SD
apart, because the check holds the columns to the CSR's; "(Recommended,
pending SME review)"; a candidate for real-4's list (a kind that classes a
column the CSR lacks).

### F5 (note): two records of the kit answer one question with two statuses

decisions/csr-real-4c.jsonl line 3; efficacy.jsonl line 7.

custom:r4c-adas-baseline (stated, document_rule) and custom:eff-baseline-rows
(asked, none: "No document says it") both decide which subjects a baseline
summary describes: those of the row's own records. The r4c record reads it
off template 9's layout (a baseline mean on every row of a week, none on the
baseline row), which template 5 does not have; that is a fair reason, but the
record does not say it, nor point to the other record. Change: add one
sentence naming custom:eff-baseline-rows and why template 9 settles here
what template 5 left open; or make the record asked, as that one is.

### F6 (note): the tests: one bound of ADVSEOT and one pin of the entries without a plant

tests/unit/test_real4_real-4c.py lines 581 to 594 and 638 to 646.

- The lower bound of the end of treatment (AVISITN >= 2, so baseline is not
  the end of treatment) has no plant. The data catch it (my probe: the plant
  "from baseline" flags S3's baseline, so the first test fails), so a plant
  costs one line. Add "from baseline" to test_advseot_with_a_planted_defect.
- test_the_entries_cite_the_records_of_the_part also asserts that every entry
  is rule_choice, cites its output's display record and is other_pattern, and
  that there is no rows entry; only the citation part has a plant (the pilot
  test covers the proofs). Optional: a plant with one entry of another class
  or decision.

## Notes (not blocking)

- The display records (custom:r4c-adas-display, custom:r4c-vs-display) are
  "scoring: scored", which the schema reads as "the reference follows the
  value"; the CSR does not, and the cells are classed rule_choice one by one.
  This is the kit's practice (custom:real4a-display, custom:r4b-ae-percent,
  custom:eff-display-decimals), so nothing for this part to change; real-4
  may want one rule for it.
- The report's Status and The review are still to be filled in, as planned.
- origin/track/real4 has moved to `11c5f16` (ADR-044's amendment that names
  ADVSEOT); merge it before the part goes up.

## What holds

- The four parsed grids equal their pages, line for line and cell for cell;
  a parse made now gives the hashes of kit.yaml and the log, and the records
  are those `references.record` writes.
- The exceptions: 531 cell entries (231, 162, 108, 30), all rule_choice and
  other_pattern, each citing its output's display record; the pilot test
  (strict) holds every entry to the CSR's text at its cell and every proof
  (`csr.judge`), with 0 problems, every differing cell classed and no entry
  for an equal cell; the counts by pattern (96, 57, 78 on 14-3.10; 162, 108,
  30 minimum and maximum) are those of the report. No rows entry: no row
  moves. No texts entry: the population line and the footnote are accepted.
- The records: the nine quotes' places are right; every record carries the
  mark; they bind every element of the event; values, event and layouts
  agree (sets, subsets, the seven ADAS visits, ATPTN 815 to 817, ABLFL,
  AVISIT Week 24, AENTMTFL, TRT01PN against TRT01AN, the patterns of
  templates 9 and 21 to 23, the footnote of templates 21 to 23 word for
  word, no footnote on 14-3.10).
- ADVSEOT: the spec does what its header and the report say (every ADVS
  record, 19 columns, one flag per subject, parameter and position, ADVS's
  own End of Treatment records not read); the header quotes the SAP (11.6,
  8.2) and define-adam, no CSR word; its test fails on each of its three
  plants; the shared project.yaml leaves real-4b's ADCM test passing.
- The test file: the hand-worked grids are right; every event, layout,
  record, ADVSEOT and exceptions plant changes what it should (probes above).
- kit.yaml: the results entry between its markers, the decision line under
  its marker, the spec line after adcm's, the four records in order; the
  test_kit.py pins (the six results IDs, kit.results[5] and its pages, the
  decision files, 22 outputs and their families, the cut "2 of 22") pass.
- The report: its numbers match the files and my runs (the four tables' lines
  and rows, 32139 rows of ADVSEOT, 2743 flags, 1470 ARD rows, the cells, the
  42 tests in order, 85 with test_kit.py, 2496 and 1220 records, 54, 27 and 9
  rows with ADVS's own record); rule 4 holds (parts and counts; no CSR word or
  value); ASCII, LF, no user path.

## Sign-offs appended

Four lines appended to kits/cdiscpilot01/gold/signoffs.jsonl (lines 14 to
17), role `reviewer`: Out14-3-10 at grid `e96881cc5a52...`, Out14-7-01 at
`6986773cf527...`, Out14-7-02 at `7515a5dc9871...`, Out14-7-03 at
`5f78cdfc7e96...`, each naming what was compared with what.

## Verdict

Signed subject to F1 and F2. The grids of 14-3.10, 14-7.01, 14-7.02 and
14-7.03 are signed off (signoffs.jsonl lines 14 to 17). The exceptions file
is signed without conditions. The records, ADVSEOT and the report are
signed subject to F1 and F2 being done before the part is called ready;
neither changes a cell, an entry, a hash or a sign-off today (F1 may later,
by the SME's answer). F3 to F6 are notes.

## Pass 2

Reviewer: the same fresh-context agent, 2026-12-16. Subject: `git diff
15ba161 b24dff88` on `track/real4c`: `a19dd418` (pass 1's findings F1 to
F6: the report, advseot.yaml's header, the records, the event's
description, the test file) and `b24dff88` (the report: the last build, the
check's lines, the test list). The merges `fb39c29` and `2205cf10` bring
origin/track/real4 (`11c5f16`: PLAN.md and ADR-044; `c0da64e`: K10,
grid.py, layout.py and their tests) and touch no file of this part. HEAD
`b24dff88`. Line numbers are those of `b24dff88`. I ran no build, check or
gate; the check's lines are held to its log in scratch (`$S` is the report's
scratch folder, `<scratch>` mine).

### Method

    $ git diff --stat fb39c29 a19dd418
     docs/reports/real-4c.md                            | 166 ++++++++++++++++-----
     kits/cdiscpilot01/gold/adam/advseot.yaml           |   5 +-
     kits/cdiscpilot01/gold/decisions/csr-real-4c.jsonl |   8 +-
     kits/cdiscpilot01/gold/events/csr-real-4c.json     |   2 +-
     tests/unit/test_real4_real-4c.py                   |  32 +++-
     5 files changed, 162 insertions(+), 51 deletions(-)
    $ git diff --stat 2205cf10 b24dff88
     docs/reports/real-4c.md | 53 ++++++++++++++++++++++++++++++++++++++-----------
     1 file changed, 41 insertions(+), 12 deletions(-)
    $ git diff --stat a19dd418 b24dff88 -- kits tests
     tests/unit/test_layout_kinds.py        |   6 +-
     tests/unit/test_layout_within_extra.py | 390 +++++++++++++++++++++++++++++++++
     2 files changed, 394 insertions(+), 2 deletions(-)       (K10's, by the merge)
    $ git rev-parse b24dff88:docs/reports/real-4c.review.md b24dff88:kits/cdiscpilot01/gold/signoffs.jsonl
    17b796610a21656607bbba0453e44adad4efbf12      (pass 1's version, as committed in 15ba161)
    61f73d9b9afac96d0dfeb20045d866a22a605b94      (as in 15ba161: lines 14 to 17 are pass 1's)

The exceptions file and the four layouts are as at `df14a53`.

The tests (WSL, `. scripts/env.sh`, on the tree of `2205cf10`; `b24dff88`
changes only the report):

    $ SPECFIRST_STRICT=1 python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4c.py
    46 passed in 14.58s
    $ SPECFIRST_STRICT=1 python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4c.py tests/unit/test_kit.py
    89 passed in 38.11s
    $ SPECFIRST_STRICT=1 python -m pytest -q -p no:cacheprovider tests/unit/test_own_project.py
    17 passed in 3.48s
    $ ruff check tests/unit/test_real4_real-4c.py
    All checks passed!
    the 46 collected IDs equal the report's list (lines 239 to 284), in order

The records:

    $ python <scratch>/quotes.py kits/cdiscpilot01/gold/decisions/csr-real-4c.jsonl <scratch>/sap.txt <scratch>/define-adam.xml
    custom:r4c-vs-eot  8.1  folded-on-pages [10]    (new; under the heading 8.1, before 8.2 on page 11)
    every other citation on the pages of pass 1
    9 records, 9 ids; 22 citations, 22 found (folded); mark on 9

The record schema (standard/schemas/decision-record.v1.schema.json lines 105
to 107 and 111 to 114) asks of an asked record only the source `none`; an
asked record with a value has precedents in the kit (custom:eff-baseline-rows
in efficacy.jsonl, the asked records of csr-real-4a and csr-real-4b).

The report's five scratch scripts, run by me with the report's run.sh; each
output equals the report's block line for line:

    $ python $S/w26.py        6 lines, equal to the block at line 55
    $ python $S/readings.py   4 lines, equal to the block at line 77
    $ python $S/eot3.py       9 lines, equal to the block at line 88
    $ python $S/flags.py      2 lines, equal to the block at line 145
    $ python $S/rcheck.py     5 lines, equal to the block at line 206

My own counts against them:

    $ python <scratch>/eot_readings2.py      (pass 1's script, the keys with a value apart)
    keys 2496 ; with a value in the window 2493 ; without any 3
    keys with a value whose latest value is not at the subject's latest visit (4 parameters): 13 of 3 subjects
    the same, the subject's latest visit over every parameter: 13 of 3 subjects
    $ cd <scratch>/probe && SPECFIRST_STRICT=1 python -m pytest -q -s -p no:cacheprovider --rootdir=. test_probe4c_c.py
    [last visit of the key, value or not] flags changed: 7
       Out14-7-01: rows with a problem 2
       Out14-7-02: rows with a problem 2
       Out14-7-03: rows with a problem 0
    [the subject's last visit] flags changed: 23
       Out14-7-01: rows with a problem 12
       Out14-7-02: rows with a problem 12
       Out14-7-03: rows with a problem 2
    2 passed in 7.10s

Pass 1's "16 keys" counted the 3 keys with no value in the window too; the
record's 13 keys of 3 subjects is the count of keys with a value. The probe
compares through the event and the machine's own comparison with the CSR:
its rows are eot3.py's 79, 52, 15 and 69, 42, 13 of 81, 54, 15, counted the
other way.

The check's lines (report lines 368 to 414) against the check's log
(`$S/check2.log`, 1,933 lines, ending `exit 0`):

    $ python <scratch>/excerpt_check.py <the report at b24dff88> $S/check2.log
    excerpt lines 47 ; log lines 1933
    excerpt lines not found in order in the log: 0
    log lines naming this part and left out: 531        (every one a cell line: the 531 entries)
    $ python <scratch>/excerpt_check2.py <the report at b24dff88> $S/check2.log
    indented non-cell lines under this part's lines: 17 ; not in the excerpt: 2
      (the zero sub-line under each engine's results line, see P2-2)
    excerpt lines whose log line belongs to another output: []

Hygiene:

    $ specfirst pushcheck commits df14a53..b24dff88
    pushcheck: df14a53..b24dff88: 9 commits, 17 files, 1331 lines scanned; 0 findings
    $ python <scratch>/refchecks.py
    references: 17 records for 17 outputs with a reference; 17 of them signed off at their present grid (grid sign-offs by role: reviewer 17; by a person's role: 0); 0 cells signed off by a person's role; pass
    the files changed since 15ba161, at b24dff88: 0 bytes over 0x7F, 0 CR, LF at the end, no user path or e-mail
    5-word runs of the added lines: a19dd418 2459, 6 shared with the CSR's pages, 0 of them outside the SAP;
      b24dff88 453, 0 shared

### The findings of pass 1

- F1 (should fix): holds. custom:r4c-vs-eot (line 6) is asked, source none,
  scored, the build's value recommended, with the mark. Its statement names
  the open points (the subject's visit or that of the parameter and
  position; a visit without a value), cites SAP 8.1 (page 10, under its
  heading) beside 11.6, 8, template 21 and define-adam, and gives the rows of
  the two literal readings (2, 2, 0 and 12, 12, 2), which my probe gives
  again; the second evidence entry (2,496 keys, 5, 13 keys of 3 subjects)
  is right. custom:r4c-footnotes (line 9) ties the footnote to the asked
  question. The report has the readings in its table (lines 99 to 106), says
  why the record is asked (lines 108 to 113), and the SME candidate (lines
  455 to 473) asks both questions, SME-37's (the CSR follows its option B)
  and the reading, with the footnote. The event's description and
  advseot.yaml's header say "as read" and "asked", no CSR word. One slip of
  counting: P2-1.
- F2 (should fix): holds. Each measurement has its command and its output
  (w26.py, readings.py, eot3.py, flags.py, rcheck.py), equal to my runs; rows
  3 and 4 of the rules table, unchecked in pass 1, are eot3.py's lines. The
  check excerpt (`b24dff88`) is the log's own, 47 lines in order, with the
  heading and wrapped-label lines of all four grids and the accepted-text
  lines; only the cell lines and two zero sub-lines are left out (P2-2).
- F3 (note): holds. The decisions table says "accepted, footnote_reworded"
  (line 199); the quote sentence is now rcheck.py's output, 21 SAP and 1
  define-adam of 22.
- F4 (note): holds. custom:r4c-adas-display (line 4) says the columns follow
  the CSR's form and what template 9 prints instead; custom:r4c-adas-baseline
  no longer leans on the template's second N; the SME candidate on the
  decimals says it too.
- F5 (note): holds. custom:r4c-adas-baseline (line 3) is asked, source none,
  scored, names custom:eff-baseline-rows (SME-20) and recommends the build's
  value. Residual, not this part's file: SME-20 in docs/state/sme-review.md
  names only efficacy.jsonl line 7; when real-4 numbers the candidates it may
  add this record to its "Where".
- F6 (note): holds. The plant "from the baseline" drops `ADVS.AVISITN >= 2
  AND ` from both places (advseot.yaml lines 69 and 172), so S3's baseline is
  flagged and the flags differ from the expected (pass 1's probe, the same
  data). `misclassed` holds each entry to its class, display record and kind
  of proof; each of its three plants finds exactly the planted entry, and the
  pin now reads `misclassed(cells) == []`.

### New findings

#### P2-1 (should fix, wording): "end-of-treatment rows" counts every row

decisions/csr-real-4c.jsonl line 6 (custom:r4c-vs-eot's statement);
real-4c.md lines 83 to 84.

The statement says that with the two literal readings 2, 2 and 0, or 12, 12
and 2, "of the 81, 54 and 15 end-of-treatment rows" of 14-7.01 to 14-7.03
would differ. 81, 54 and 15 are all the statistics rows of the three
tables, as eot3.py counts them (for each parameter, position and arm the
baseline, Week 24 and end-of-treatment rows of 14-7.01 and the two change
rows of 14-7.02; nine value rows and six change rows of 14-7.03). The
end-of-treatment rows are 27, 27 and 6, the rows ADVS's own record makes
differ (pass 1's probe: 27, 27 and 6). So the readings change 2 of 27, 2 of
27 and 0 of 6, or 12 of 27, 12 of 27 and 2 of 6 end-of-treatment rows: the
statement shows the share about three times smaller than it is. The
report's sentence before eot3.py (lines 83 to 84, "the three statistics
tables' end-of-treatment rows rebuilt from ADVS") has the same slip; its
table (header "81 rows") and the SME candidate are right.

Change: in the statement, "of the 27, 27 and 6 end-of-treatment rows (81, 54
and 15 rows in all)"; in the report, "every row of the three statistics
tables rebuilt from ADVS (only the 27, 27 and 6 end-of-treatment rows depend
on the rule)". No value, cell, entry, hash or sign-off changes. real-4's
ADR-044 (line 481, their file, from `11c5f16`) has the same "81, 54 and 15
end-of-treatment rows" beside "the SAP's rule"; relay it with F1's word to
real-4.

#### P2-2 (note): two lines of this part left out of the excerpt without saying

real-4c.md lines 364 to 366 and 368 to 414. The excerpt says it holds every line of this
part, each cell's own line left out; the log also has, under each engine's
results line, a sub-line of zero results reproduced only at another
precision, which the excerpt leaves out. Both are zero. Optional: add them,
or say "and the two zero sub-lines of the results". Not blocking.

#### P2-3 (note): the report's Status and The review are still placeholders

real-4c.md lines 7 to 9 and 421 to 423: fill them from this verdict.

### Verdict (pass 2)

F1 to F6 are answered and hold, so the conditions of pass 1 (F1 and F2)
are met; F2's last item, the check excerpt, is met by `b24dff88`: its 47
lines are the log's own, in order, exit 0, grids 22 pass, references 17 of
17 signed off. The grids of 14-3.10, 14-7.01, 14-7.02 and 14-7.03 stay
signed off (signoffs.jsonl lines 14 to 17, unchanged); the exceptions file
stays signed without conditions. The records, ADVSEOT, the event, the tests
and the report are signed subject to P2-1 only: one phrase of
custom:r4c-vs-eot's statement and one sentence of the report, wording that
changes no value, cell, entry, hash or sign-off. The pending check excerpt
no longer stands between the part and "signed without conditions"; P2-1
alone does. Once P2-1 is committed as worded above, the part is signed
without conditions, with no further pass (its diff can be held to this
text). P2-2 and P2-3 are notes.

## Final

Reviewer: the same fresh-context agent, 2026-12-16. Subject: `git diff
b24dff88 e1ec00af`. In csr-real-4c.jsonl the only field that changed is the
statement of custom:r4c-vs-eot, and in it only the phrase P2-1 names, now
"of the 27, 27 and 6 end-of-treatment rows (81, 54 and 15 rows in all)"; the
report's sentence before eot3.py reads as P2-1 words it. The excerpt now has
the two zero sub-lines (P2-2): 49 lines, all in check2.log in its order, and
of this part's lines only the 531 cell lines are left out. Status and The
review are filled in (P2-3). This file's pass 2 is committed unchanged. The
event, the exceptions, the layouts and signoffs.jsonl are unchanged (lines
14 to 17 as in pass 1). The quotes are found, 22 of 22, and every record
carries the mark; `specfirst pushcheck commits b24dff88..e1ec00af` gives 0
findings; the three changed files are ASCII and LF and name no user path;
the added lines share no 5-word run with the CSR's pages that is not also in
the SAP. I ran no pytest here (the full `make test` was running; this
commit changes one statement's words and the report, which no test pins);
that run is the report's to record under "The full test run", and is not a
condition of this review. Verdict: real-4c at `e1ec00af` is signed without
conditions.
