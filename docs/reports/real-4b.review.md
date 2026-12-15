# real-4b: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-15. Subject: `git diff
origin/track/real4...HEAD` on `track/real4b` (merge base `691c237`), limited to
the part's files: docs/reports/real-4b.md; kits/cdiscpilot01/gold/events/
csr-real-4b.json, gold/layout/Out14-5-01.yaml, Out14-5-02.yaml, Out14-7-04.yaml,
gold/decisions/csr-real-4b.jsonl, gold/exceptions/csr-real-4b.yaml,
gold/adam/project.yaml and adcm.yaml; the real-4b lines of kit.yaml (the
results entry `csr-real-4b`, build.decisions, build.own_project, the three
reference records) and their three lines in gold/references.log.jsonl;
tests/unit/test_real4_real-4b.py. HEAD `4b612d5`. File and line numbers are
those of `4b612d5`. The merges of origin/track/real4 (S1 to S6) are not
reviewed except where they meet these files. Footnote 4 of 14-5.02 (waits for
S7) and the seven tests that pass `kit_cells=` are known state, checked below
for an honest description only.

## Scope and method

Read: CLAUDE.md, the report, the twelve records, the three layouts (in full);
the event's outputs, list of contents, subsets, sets, methods and footnotes; the
exceptions file (the comments, the rows and texts sections, the cell entries
by script), adcm.yaml and project.yaml, the kit.yaml and log diff, the test
file; also `specfirst.machine.references`, the parts of `csr`, `accepted`,
`layout` and `grid` that the entries and the rows proof use, and
docs/reports/spike-csr.review.md for the form. The SAP (kit document `sap`,
SHA-256 `210b7f1f...`, matches kit.yaml) was read in poppler's text, page by
page: sections 6, 11.2, 11.3, 11.6 and templates 13, 14 and 24 (PDF pages 9,
15 to 18, 32, 33, 43). The pilot's define-adam.xml (kit document) was read for
ADAE.TRTEMFL only.

Commands: Windows git in the checkout; Python under WSL after
`. scripts/env.sh`; scripts in a scratch folder outside the checkout
(`<scratch>`), the fetch cache as `<cache>`. Nothing heavy: no build, check,
gate, `make test` or clean-clone run. Nothing written to the checkout but the
two files of this review.

```text
$ git log --oneline origin/track/real4..HEAD; git rev-parse HEAD
12 commits (3 merges of origin/track/real4); HEAD 4b612d5
$ for c in 95aebf5 e876823 128f6cb 14a60f3 691c237 76e0883 bdaa9d6: git merge-base --is-ancestor
all 7 commits the report names are ancestors of HEAD
$ python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4b.py
7 failed, 28 passed   (the 7: TypeError, csr_against() has no keyword kit_cells)
$ ... -k "not pilot and not list_of_contents and not exceptions_is_found"
28 passed, 7 deselected
$ pytest --co: the first 28 test IDs against the report's list (lines 155 to 182)
equal, in order
$ <scratch> copy of the test file with ", kit_cells=cells)" replaced by ")", a conftest
  giving the checkout as root; SPECFIRST_STRICT=1 pytest -k "pilot or list_of_contents or
  exceptions_is_found"
1 failed, 6 passed: test_the_grids_of_the_pilot_hold_against_the_csr[Out14-5-02],
footnote 4 (the proof does not hold); its first assertion, the list of contents
against the grid (listed == []), passed
$ ruff check tests/unit/test_real4_real-4b.py
All checks passed!
$ each changed file at HEAD (blob and worktree): bytes above 0x7F, CR, last byte,
  home or Windows user paths, e-mail addresses, tokens
12 files: 0, 0, LF, none; worktree equals blob
```

Task 1, the grids. In `<scratch>`: the parsed grids 14-5.01.json, 14-5.02.json
and 14-7.04.json, and images of pages 63 to 79, 149 and 150.

```text
$ references.read(<cache>/p6/documents/CSR.pdf, display.reference) for the three
  outputs of csr-real-4b, against the scratch grids
pinned sha256 holds: True; Out14-5-01, Out14-5-02, Out14-7-04: parse now equals scratch grid: True
$ pdftoppm -v; pdftoppm -png -r 110 -f P -l P on the pinned CSR, P = 63..79, 149, 150; cmp
pdftoppm version 24.02.0; images byte-identical: 19; differ: 0
$ references.record(display, sha256_of_CSR, grid) against kit.references
Out14-5-01 1b145d8d14cf... grid equal: True, record equal: True
Out14-5-02 585a7f18edd8... grid equal: True, record equal: True
Out14-7-04 0b2cf374c8c4... grid equal: True, record equal: True
```

Each grid was then read against its page images, page by page, every line and
every cell: the page headers (16, 1 and 2, numbered in order), the population
line, both titles, the column labels with their counts (14-5.02's first count
with its doubled parenthesis, its third label without a blank, as printed),
the spanner over columns 4 and 5, the stub, the footnotes (five on 14-5.01 and
14-5.02, the same on every page; none on 14-7.04) and the source line.
14-5.01: lines 1 to 18 on page 63, 19 to 36 on 64, 37 to 56 on 65, 57 to 76
on 66, 77 to 97 on 67, 98 to 115 on 68, 116 to 135 on 69, 136 to 155 on 70,
156 to 174 on 71, 175 to 193 on 72, 194 to 213 on 73, 214 to 233 on 74, 234
to 252 on 75, 253 to 272 on 76, 273 to 290 on 77, 291 to 295 on 78: 295 lines,
41 of them a label's rest without cells, every line with 5 cells, an empty
p-value cell where the page has none. 14-5.02: 5 lines, 1 without cells.
14-7.04: lines 1 to 25 on page 149, 26 to 45 on 150, 3 cells each. No
difference found in any of the three. The three sign-off lines were appended
(below), then:

```text
$ references.checks(<checkout>, "cdiscpilot01")
references: 8 records for 8 outputs with a reference; 8 of them signed off at their present
grid (grid sign-offs by role: reviewer 8; by a person's role: 0); 0 cells signed off by a
person's role; pass
```

Task 2, probes on the pilot's data (the scratch copy's `pilot` fixture: the
reference ADSL and ADAE, ADCM from our project, the CSR parsed now; counts
only):

```text
each cell entry: gold's row r (1-based, r1 the line of counts) and column c, the CSR's
line of the same label (a label woven with its lines without cells), its cell c
  Out14-5-01: 987 entries (other_pattern 417, other_build pvalue 225, other_build "{n}" 345);
              csr text differs from the parsed CSR: 0; labels not matched: 0
  Out14-5-02: 13 (as_printed 1, other_build "{n}" 5, other_pattern 7); 0; 0
  Out14-7-04: 45 (other_build "{n}" 45); 0; 0
20 sampled entries (every proof kind, every output) read on the page images: all as stated
the texts entries: csr_sha256 against text_sha256 of the parsed footnote, ours_sha256
against the event's footnote
  6 of 6 hold; footnotes 2 and 3 of both tables identical without blanks
the exceptions plants of the test file, the problems they give
  a cell entry dropped (14-7.04): 1, the cell with no class
  no rows entry (14-5.01): 1222, the lines out of order and their cells
  p-values without the flag (14-5.01): 36, cells and footnote 4
the SAP quotes of the 12 records, whitespace folded, page by page
  18 of 18 stand in the SAP (pages 9, 15, 16, 18, 19, 32, 33 and 43; the population line
  of template 13 stands on the 13 pages from 31 to 44)
gold's 14-5.02 rows (A to Z): r4 is the first term of the only organ class, 0 in placebo
  and the low dose, its p-value against the low dose empty; r5 has both p-values
the pilot's serious TEAE records: 3 (one term in the high dose; the other in the low and
  the high dose)
Fisher's exact test, 8 of 86 against 26 of 84: p = 0.0004807430 (the report: 0.00048074)
ADSL: 254 subjects, SAFFL = Y 254, ITTFL = Y 254; CM: 7510 records, 0 subjects outside
  ADSL, CMSEQ unique per subject
ADAE: organ classes longer than 40 characters: 6 (lengths 42, 46, 47, 47, 52, 67; one more
  of exactly 40); terms longer than 38: 3
CM records starting before the subject's first dose (CMSTDTC < TRTSDT, full dates): 784
define-adam.xml, ADAE.TRTEMFL: Y when ASTDT >= TRTSDT, else N
records test (record_problems): problems filtered as committed 9, all of efficacy records;
  with custom:r4b-ae-fisher, custom:r4b-ae-sort or custom:r4b-cm-percent dropped: 0 seen
event elements bound by no record of the part: 0; bound by custom:r4b-ae-fisher alone: 17
```

Not checked: base's approvals of points (a) to (e) and of S7 (not in git), the
build and check outputs of the report (not run again: no heavy job), and the
order "tests before the file" for the exceptions (the tests and the file came
in one commit, `9a6c529`).

## Findings

### F1 (should fix): footnote 1 and the treatment-emergent rule: a conflict of the SAP and the reference ADaM that no record names

decisions/csr-real-4b.jsonl lines 1 and 8; exceptions/csr-real-4b.yaml lines
5280 to 5285; real-4b.md lines 264 to 268.

Gold's footnote 1 of 14-5.01 and 14-5.02 is the note of SAP template 13: an
event is treatment-emergent when it starts, worsens or recurs on or after the
start of treatment (SAP 11.2 lists the three cases). Gold's counts take
ADAE.TRTEMFL (custom:r4b-ae-records), which the pilot's define-adam.xml derives
from the start date alone (ASTDT >= TRTSDT). The CSR's footnote 1 states the
start-date case only, which is what both its counts and ours follow (every
count cell equals the CSR's apart from the display). So gold's footnote states
a rule its own counts do not apply, and the CSR's wording is the one that fits
the data. The texts comment "neither holds a fact" holds for the catalogue's
facts (set, method, arm, dose, n, number), not in substance: footnote 1 is the
derivation rule. custom:r4b-ae-records cites SAP 11.2 for the cross-tabulation
but not its definition, and custom:r4b-footnotes has no "(Recommended, pending
SME review)" mark.

Change: name the conflict in a record (custom:r4b-ae-records, or a record of
its own, status conflict, with the define-adam comment and SAP 11.2's three
cases as evidence); mark custom:r4b-footnotes "(Recommended, pending SME
review)"; ask the SME which footnote 1 gold prints (a new SME point from
real-4); reword the texts comment and the report's sentence so that they say
footnote 1 states the rule. No cell, rows entry or hash changes until the SME
decides.

### F2 (should fix): 14-7.04 leaves out SAP template 24's note, and follows the CSR's stub, without a record

layout/Out14-7-04.yaml lines 7 to 9; event output Out14-7-04 (no Footnote
section); decisions/csr-real-4b.jsonl line 8.

The part's rule is that what the documents govern follows the SAP
(custom:r4b-footnotes takes the notes of templates 13 and 14 word for word).
Template 24 (SAP PDF page 43) has one note under its table; gold's 14-7.04 has
no footnote. The CSR has none either, so the check sees nothing (0 texts
differ). The row-label header follows the CSR too (template 24 names another);
the layout's comment lists only the column labels and the first row's label
as following the CSR.

Change: decide 14-7.04's footnote in a record (extend custom:r4b-footnotes to
template 24, or a record of its own), "(Recommended, pending SME review)",
and either print the note (and class the CSR's lack of it, if the texts
comparison can) or state why gold leaves it out; add the stub to the
comment's list of what follows the CSR.

### F3 (should fix): the test output of the report is not the output of its command (R8)

real-4b.md lines 154 to 183.

The block shows `python -m pytest ... tests/unit/test_real4_real-4b.py -v`
and ends "28 passed". That command runs 35 tests and ends "7 failed, 28
passed"; the seven failures are cut out of the block and named after it. The
28 IDs and their order are right.

Change: show the command that gives the block, `-k "not pilot and not
list_of_contents and not exceptions_is_found"` (28 passed, 7 deselected), or
keep the whole-file command with its real last line.

### F4 (should fix): two domain points without the mark

decisions/csr-real-4b.jsonl lines 8 and 9.

custom:r4b-footnotes (F1) and custom:cm-concomitant-records carry no
"(Recommended, pending SME review)". The second decides what a concomitant
medication is: every CM record counts, also the 784 records that start before
the subject's first dose. SAP 11.6 does not say which records are concomitant;
the choice equals the CSR's counts. It is a domain point, and "stated,
document_rule" overstates what the cited quotes say.

Change: add the mark to both; for custom:cm-concomitant-records say that the
SAP is silent on the dates and that gold counts every record, as the CSR does
(status and source as the schema allows for a silent document).

### F5 (note): the record of the label truncation miscounts the organ classes

decisions/csr-real-4b.jsonl line 7, evidence "adam".

"7 organ classes ... are longer than that": ADAE has 6 organ classes longer
than 40 characters (lengths 42, 46, 47, 47, 52, 67); the seventh is exactly
40 and is printed whole. Change "7" to "6", or say "40 characters or more".

### F6 (note): citations that do not carry their point

decisions/csr-real-4b.jsonl lines 8, 10 and 12.

- custom:r4b-cm-population (a conflict on the population) quotes template
  24's title; the line that carries the conflict is template 24's population
  line on the same page. Quote that.
- custom:r4b-footnotes quotes template 14's title, not one of its notes; quote
  a note of template 14 (page 33).
- custom:r4b-cm-sort says "A to Z on a tie" for the classes and the
  ingredients as a document rule. SAP 11.6 gives the alphabetical tie rule for
  ingredients only. The pilot has a tie of two classes (one subject each over
  the arms; CSR 14-7.04 lines 13 and 25), which the layout spec's own rule (A
  to Z) breaks. Say that the class tie follows the layout spec, not the SAP.

### F7 (note): the tests: a dropped record goes unseen; one rows case is vacuous; one plant is loose

tests/unit/test_real4_real-4b.py lines 245 to 255, 336 to 356, 573 to 587.

- `record_problems` filters every "no record, and the reporting event needs
  it". As committed those 9 problems are all of efficacy records, as its
  docstring says. But nothing in the file holds which records the part has:
  with custom:r4b-ae-fisher, custom:r4b-ae-sort or custom:r4b-cm-percent
  dropped, `record_problems` returns nothing, and with custom:r4b-ae-fisher
  dropped (the only record of 17 elements of the event, none cited by an
  entry) no test of the file fails. Today every element of the event is bound
  (0 unbound). Add a test that every analysis, method, grouping, subset and
  set of the event is bound by a record of the part, with the plant "a record
  dropped".
- `test_the_rows_entries_give_the_csr_order[Out14-5-02]` cannot fail on the
  invented data: 14-5.02 has one organ class and one term there, so every
  order gives CSR_ORDER, and no plant covers it. 14-5.02's order is held by
  the pilot test (2 rows moved, 1 tie) once S7 lands; say so, or add a second
  serious term to the invented data.
- The plant "p-values without the flag" asserts only `problems != []`; its 36
  problems include footnote 4's. Assert that a cell of the p-values is among
  them.

### F8 (note): the report: two runs called the full build, a check from before the fix, S7's status, the SME numbers

real-4b.md lines 87 to 93, 214 to 217, 270 to 305, 334 to 341, 371 to 386.

- Lines 90 to 93 ("Both engines, from the full build", 0.6 s and 3.96 s) and
  lines 214 to 217 (`specfirst build`, 0.4 s and 4.67 s) are two runs; say
  which build each is, before or after the event's order was changed.
- The check output (lines 274 to 299) predates the change of the event, as
  the report says. The change holds on the data: the scratch copy's pilot
  test passes its first assertion (the list of contents against the grid) for
  all three outputs. Say that this is the evidence until the check runs again.
- Lines 334 to 341 say S7 waits for approval; base has approved it (not yet
  recorded on the branch). Bring the section up to date when S7 lands.
- SME-104 to SME-109 are not in docs/state/sme-review.md on this branch;
  real-4 numbers them, so they come in with real-4's merge. Nothing for this
  part to change if that is the plan.

### F9 (note): lesson L3 counts the label's width without its indent

real-4b.md lines 363 to 365.

"The CSR wraps a label after 27 characters": the width counts the indent. In
14-5.01 a term of 26 characters wraps (grid line 19, its rest on line 20)
and an organ class of 27 does not (grid line 32): 27 columns with the term's
indent of 2. Say so, so that real-4 numbers a rule that holds.

## What holds

- The three parsed grids equal their pages, line for line and cell for cell;
  a parse made now equals the scratch grids, the images are the pinned PDF's,
  and each grid's hash and record are those of kit.yaml and the log.
- The exceptions: 1045 cell entries, one per differing cell (987, 13, 45), each
  with the CSR's text at its cell by gold's row numbering; classes and proofs
  fit their records (the percent and the zero under custom:r4b-ae-percent and
  custom:r4b-cm-percent, the p-values under custom:r4b-pvalue-display with
  E25's display, the doubled parenthesis as printed). The rows entries state
  the CSR's orders (read on the pages: the organ classes and classes A to Z,
  the terms by the high dose's count, the ingredients by placebo's), with
  14-5.02's one tie in the CSR's order. The texts entries carry hashes only,
  each the hash of the right footnote; `quoted` cites the template pages of
  the right table (PDF pages 32 and 33).
- The event-order fix: the report's reason is right on the data (F8 for its
  evidence).
- The report's numbers match the files and my runs: 22 analyses, 12 records,
  1045 cells, 6 footnotes, 35 tests, the lines and rows of the three tables,
  the cells by proof, the decision counts' sums, the facts of ADSL and CM, the
  p-value of the example, the run of the seven tests without `kit_cells`.
  Footnote 4 of 14-5.02 is described as it stands.
- No CSR text in git: the cells' `csr` fields are numbers and marks, the
  texts entries hashes; the titles and column labels in the layouts and the
  event follow the practice of ADR-032 (the titles and column labels are the
  CSR's). ASCII, LF, no user paths.

## Sign-offs appended

Three lines appended to kits/cdiscpilot01/gold/signoffs.jsonl, role
`reviewer`: Out14-5-01 at grid `1b145d8d14cf...`, Out14-5-02 at `585a7f18edd8...`,
Out14-7-04 at `0b2cf374c8c4...`, each naming what was compared with what.

## Verdict

Signed: the grids of 14-5.01, 14-5.02 and 14-7.04 (signoffs.jsonl lines
added); the exceptions (cells, rows and texts) and the report, subject to S7
classing footnote 4 of 14-5.02 and the check passing after it, and to F1 to F4
being done before the part is called ready (none of them changes a cell, a
rows entry or a hash today; F1 may later, by the SME's answer). F5 to F9 are
notes.

## Pass 2

Reviewer: the same fresh-context agent, 2026-12-15. Subject: `git diff
4b612d5 d7a94e7` on `track/real4b` (the records, the exceptions' comment on
the texts, the test file, the report; this file and the three lines of
gold/signoffs.jsonl as committed). HEAD `d7a94e7`. Line numbers are those of
`d7a94e7`. The kit is not rebuilt (it waits for S7 and base's rule of two
heavy jobs), so the decision check on the 13 records runs at the next build;
here the records are held by the record tests and my own quote check.

### Method

    $ git diff --stat 4b612d5 d7a94e7
     docs/reports/real-4b.md                            | 141 ++++++---
     docs/reports/real-4b.review.md                     | 330 +++++++++++++++++++++
     kits/cdiscpilot01/gold/decisions/csr-real-4b.jsonl |  11 +-
     kits/cdiscpilot01/gold/exceptions/csr-real-4b.yaml |  11 +-
     kits/cdiscpilot01/gold/signoffs.jsonl              |   3 +
     tests/unit/test_real4_real-4b.py                   |  29 +-

    $ git hash-object docs/reports/real-4b.review.md; git rev-parse d7a94e7:docs/reports/real-4b.review.md
    b568ad891d987b71f08291fdf9b6200455590f26
    b568ad891d987b71f08291fdf9b6200455590f26     (pass 1's last version)
    signoffs.jsonl at d7a94e7: lines 1 to 5 those of 4b612d5, lines 6 to 8 byte for byte pass 1's

The exceptions: the diff touches only the comment over `texts` (lines 5280
to 5288); no cell entry, rows entry or hash changed.

The tests, in the checkout and on a scratch copy without `kit_cells` (the same
`sed` as in pass 1):

    $ python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4b.py
    8 failed, 29 passed
      the 8: E TypeError: csr_against() got an unexpected keyword argument 'kit_cells'
    $ python -m pytest -q -p no:cacheprovider tests/unit/test_real4_real-4b.py -k "not pilot and not list_of_contents and not exceptions_is_found"
    29 passed, 8 deselected        (the 29 IDs equal the report's list, in its order)
    $ ruff check tests/unit/test_real4_real-4b.py
    All checks passed!
    $ sed 's/, kit_cells=cells)/)/' tests/unit/test_real4_real-4b.py > <scratch>/nos7/test_real4b_nos7.py
    $ SPECFIRST_STRICT=1 python -m pytest -q -p no:cacheprovider <scratch>/nos7/test_real4b_nos7.py
    FAILED test_the_grids_of_the_pilot_hold_against_the_csr[Out14-5-02]   (footnote 4, as before)
    1 failed, 36 passed

Probes on the scratch copy (<scratch>/nos7/test_probe4.py, prints only):

    Out14-5-02 with the kit's rows entry:  1 problem (footnote 4)
    Out14-5-02 without a rows entry:      10 problems, 9 besides footnote 4 (its lines against the CSR's)
    record_problems with one record dropped:
      custom:r4b-ae-records 3, custom:r4b-ae-cells 4, custom:r4b-ae-fisher 16,
      custom:cm-concomitant-records 3, custom:r4b-cm-percent 1; each of the other 8: 0

The records and their facts:

    $ python <scratch>/quotes.py kits/cdiscpilot01/gold/decisions/csr-real-4b.jsonl <scratch>/sappages
    13 records, ids unique; 20 citations: 19 SAP quotes, each in the SAP's text on
    the pages of its anchor (new: template 24's note and its population line,
    PDF page 43; SAP 13.1.3, page 19; template 14's MedDRA note, page 33; SAP
    11.6's tie sentence in full, page 18), 1 house quote
    the mark: on 10 records; not on custom:r4b-ae-records, -ae-cells, -ae-fisher (as in pass 1)
    define-adam.xml, ADAE.TRTEMFL: its comment sets Y when ASTDT >= TRTSDT > ., otherwise N
    SDTM CM: 7510 records; 784 start before ADSL.TRTSDT, 1251 on or after it,
      5475 without a full CMSTDTC; every subject of ADSL has TRTSDT
    SAP p43 (template 24): the stub's two lines and one note; SAP p19 (13.1.3): templates are examples
    csr.py 1036 to 1037: a grid's footnotes held to the CSR's number;
      1092 to 1094: the header of the row labels held to the CSR's stub; no entry classes either

Lesson L3, on every label of 14-5.01 (<scratch>/l3.py: the indents from
`pdftotext -layout` of pages 63 to 78, the labels and their wraps from the
parsed grid, a wrapped label taken whole):

    labels checked: 253 | against the rule 'indent + length > 27 wraps': 0
    widest not wrapped: 27 | narrowest wrapped: 28

The rules:

    $ specfirst pushcheck commits 4b612d5..d7a94e7
    pushcheck: 4b612d5..d7a94e7: 1 commit, 6 files, 477 lines scanned; 0 findings
    the six files at d7a94e7: 0 bytes outside ASCII, 0 CR
    CSR words: every run of 5 words the added lines share with a footnote of
      the three CSR tables also stands in the SAP (8 with footnote 1 of 14-5.01
      and of 14-5.02, 2 with footnote 2 of each: the SAP's notes, quoted)
    references.checks (<scratch>/refchecks.py): 8 records for 8 outputs with a
      reference; 8 of them signed off at their present grid (reviewer 8); pass

### The findings of pass 1

- F1 (should fix): holds. custom:r4b-footnotes now names the conflict:
  the SAP's definition (starts, worsens or recurs) against ADAE.TRTEMFL, read
  by the counts, which define-adam.xml derives from the start date alone; it
  has the define-adam evidence (right: Y when ASTDT >= TRTSDT, otherwise N),
  the mark, and C1 in the report. The texts comment names the catalogue's
  facts (those of `QUOTED_FACTS`, csr.py line 1169) and the conflict. Two
  small residuals, neither blocking: the report's texts paragraph (lines 287
  to 289) is as before, which is fine now that the decisions table (line 127)
  and C1 carry the point; and custom:r4b-ae-records, the record that governs
  the counts, has no mark and no pointer to C1. If the SME's answer to C1 can
  change what is counted, and not only footnote 1's words, give that record
  the mark and a pointer to C1.
- F2 (should fix): holds. custom:r4b-cm-texts records the missing note and
  the stub against template 24, asked, with the mark and C3; its two SAP
  quotes stand (page 43, page 19), and its claim on the check is right (csr.py
  line 1036). One residual: the layout's comment (layout/Out14-7-04.yaml
  lines 7 to 9) still lists only the column labels and the first row's label
  as following the CSR, and does not cite the new record; change it with the
  next change of the layout. See F10 for the record's reason.
- F3 (should fix, R8): holds. The block shows its `-k` command and its real
  last line; the 29 IDs equal my run's; the 8 are named apart, and the scratch
  run (1 failed, 36 passed) is mine too.
- F4 (should fix): holds. custom:cm-concomitant-records gives 784 and 5475
  (my counts: 784 before TRTSDT, 5475 without a full CMSTDTC), says that SAP
  11.6 is silent on dates, has the mark and C2. Its status stays stated,
  document_rule; acceptable, since the record's main rule (subjects with a CM
  record, by class and ingredient) is SAP 11.6's and the silent part is
  named.
- F5 (note): holds: 6 organ classes over 40 characters, a seventh of 40, and
  3 terms over 38, as I counted.
- F6 (note): holds. custom:r4b-cm-population quotes template 24's population
  line, custom:r4b-footnotes a note of template 14 (also template 13's), and
  custom:r4b-cm-sort cites SAP 11.6's tie sentence in full and says the class
  tie is gold's (the report puts it under SME-105).
- F7 (note): holds. `record_problems` now adds every element of the event that
  no record binds; with custom:r4b-ae-fisher dropped it gives 16 problems (12
  analyses, 4 data subsets; pass 1 said 17: Mth_Fisher is bound by
  custom:r4b-pvalue-display too), and the old function gave none, so the plant
  failed first. The rows plant on 14-5.02 finds 9 problems besides footnote
  4, so it holds also after S7; with the pilot test of 14-5.02, which holds
  the kit's entry to no problems once S7 lands, the pair is sound. The flag plant's new assertion
  parses the cell ID correctly and passes on the scratch copy. See F11 for
  what the record test still does not see.
- F8 (note): holds. Both engine blocks now show the build of `691c237` (the
  same numbers, lines 99 to 100 and 237 to 238); the evidence for the event's
  order until the next check is named (lines 92 to 95); S7's section says base
  approved it and that it is not yet on the branch (origin/track/real4 at
  ef95a5c has no `kit_cells` argument to `csr_against`, as the 8 failures
  show); the SME list notes sme-review.md. One stale line: line 328 lists
  the three grids' sign-offs among the failures still to clear; they are
  done (pass 1), as lines 23 to 26 and "The review" say.
- F9 (note): holds. L3 now counts the indent; the rule holds on all 253
  labels of 14-5.01 (none wraps at 27 or fewer, every one of 28 or more does).

### New findings

#### F10 (note): custom:r4b-cm-texts gives a reason that would cover more than it means to

decisions/csr-real-4b.jsonl line 12.

The record leaves out template 24's note and stub partly because template
24 is "an example only (SAP 13.1.3)". SAP 13.1.3 says this of every
template, and gold follows template 13 and 14's notes word for word
(custom:r4b-footnotes, stated) and template 24's own percent pattern
(custom:r4b-cm-percent, stated, in the same table). What actually forces the
choice is the check: it holds a grid's footnotes to the CSR's number (csr.py
lines 1036 to 1037) and the header of the row labels to the CSR's stub (lines
1092 to 1094), and no entry can class either. The record names the first and
not the second (it says gold's stub follows the CSR as for what no decision
governs). Change: give the check as the reason for both, drop "example only"
or say that it does not decide here, and make C3 ask the real question:
should gold print template 24's note and stub, which needs a way for the
check to class a note or stub the CSR lacks (a kind for real-4's list)? No
cell, rows entry or hash changes.

#### F11 (note): three records can still be dropped unseen

tests/unit/test_real4_real-4b.py lines 245 to 265; the exceptions.

custom:r4b-label-truncation, custom:r4b-cm-texts and custom:r4b-cm-population
bind no element alone, and no entry cites them: with any one of them dropped,
`record_problems` returns nothing (probe above), and the check's "no decision
record" (csr.py lines 390 and 1465, build.py line 760) never fires. The other ten
are covered: five bind an element alone, and the other five are cited by
entries. Each of the three carries an SME point (SME-108, SME-109, C3).
Change (optional): hold the set of the part's 13 record IDs in the record
test, with a plant that drops one.

### Verdict (pass 2)

F1 to F9 are answered; F1 to F4 hold, so the conditions of pass 1 on them
are met. Signed: the grids of 14-5.01, 14-5.02 and 14-7.04 stay signed off
(signoffs.jsonl lines 6 to 8, unchanged); the exceptions (cells, rows and
texts) and the report, subject to S7 classing footnote 4 of 14-5.02 and to
the next build's `specfirst check` passing, its decision check on the 13
records included, with `make test`. F10 and F11 are notes and do not block;
the residuals under F1, F2 and F8 can go with the next change of those
files.

## Pass 3

Reviewer: the same fresh-context agent, 2026-12-15. Subject: the conditions of
pass 2, on `track/real4b` at `610a9f0` (not pushed): the merge of S7
(`ba1c41e`, origin/track/real4 `c8cc58e`), the build and check on it, the
decision check, the tests, `make test` before S7 (`57d6905`), and the report
(`git diff 5d04178..610a9f0 -- docs/reports/real-4b.md`). Also the answers
to F10, F11 and the pass-2 leftovers (`e7ec5e8`). No build, check or
`make test` run by me; the heavy runs are read from their logs in scratch
(maketest4b.log, build4b-3.log, check4b-3.log, tests_s7.log).

### Method

    $ git diff --stat ba1c41e 610a9f0
     docs/reports/real-4b.md | 97 ++++++++++++++++++++++++++++++++++++++++++-------
    $ git diff --stat 57d6905 ba1c41e      (what S7 brings after the make test run)
     docs/decisions/ADR-032.md, docs/reports/real-4.md, docs/reports/real-4b.md,
     docs/state/real4.md, src/specfirst/machine/build.py, src/specfirst/machine/csr.py,
     tests/unit/test_csr_texts_flag_unmarked.py      (7 files)

The build's copies against HEAD: build/kits/cdiscpilot01/kit.yaml and
gold/decisions/, gold/exceptions/, gold/events/csr-real-4b.* are byte for
byte those of `610a9f0` (so of `ba1c41e`, since only the report changed
after it).

The check log (check4b-3.log), this part's grids and the verdicts:

    grid Out14-5-01: 14 texts ...: 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 3 of them with one class and a proof that holds
    grid Out14-5-02: 14 texts ...: 10 identical, 1 accepted (same_analysis_set 1), 3 differ, 3 of them with one class and a proof that holds
      footnote 4: differs (number) (rule_choice)
    grid Out14-5-02: the R engine's rows give the same grid; the mock shell and the two pages hold; 0 problems
    grid Out14-7-04: ... 0 problems
    grids: 18 outputs, pass
    references: 13 records for 13 outputs with a reference; 13 of them signed off at their present grid (grid sign-offs by role: reviewer 13; ...); pass
    no line with FAIL; P2 10 of 10, trace complete, results pass

The 19 check lines of the report's "The check with S7" are all lines of
that log (its 20th, 738 passed, is tests_s7.log's), and its build lines are those of build4b-3.log (16194 nodes,
25475 edges, 112 files). The list-of-contents problem of the first check
and footnote 4's problem are gone.

The decision check, run again by me on that build (light, 17 s):

    $ python <scratch>/deccheck.py /mnt/d/trial_work/specfirst-real4b
    decisions: 102 records, 102 IDs; 99 options of analyses held against the decisions that set them; the last visit held on the model records of 3 analyses; 173 quotes held against their documents; 0 problems
    decisions: pass
    (the build's decision files: csr-real-4a 15, csr-real-4b 13, efficacy 18, safety 56)

`make test` before S7 (maketest4b.log; run from about 11:01 to 14:05 local
time, between `57d6905` at 10:22 and the report on it, `6501173`, at 14:07):

    8 failed, 4789 passed, 109 deselected in 11038.01s (3:03:58)
    the 8: tests/unit/test_real4_real-4b.py, the pilot's grids (3), the list of
      contents, four plants of the exceptions; 8 times
      TypeError: csr_against() got an unexpected keyword argument 'kit_cells'

S7's code change is additive: `csr_comparison` and `csr_against` take an
optional `kit_cells=None`, `judge_texts` new keywords; no other caller
changes. The tests at HEAD (code of `ba1c41e`):

    $ SPECFIRST_STRICT=1 python -m pytest -q tests/unit/test_real4_real-4b.py tests/unit/test_csr_texts_flag_unmarked.py
    59 passed      (38 + 21)
    $ python -m pytest -q tests/unit/test_kit.py tests/unit/test_references.py
    94 passed
    tests_s7.log (the 28 files the report names): 738 passed in 300.78s

Every other test file that imports specfirst.machine.csr or .build, not in
those 28 (11 files), run by me, each set under 5 minutes:

    $ python -m pytest -q -m "not evidence" tests/unit/test_grid.py tests/unit/test_count_records_house.py tests/unit/test_pending.py tests/unit/test_soc_pt_pairs.py tests/unit/test_two_scores.py tests/unit/test_viewer.py
    174 passed in 87.65s
    $ python -m pytest -q -m "not evidence" tests/unit/test_efficacy.py tests/unit/test_efficacy_5b.py tests/unit/test_gates.py tests/unit/test_gates_real4.py tests/unit/test_sdtm_gaps.py
    134 passed in 54.57s

(real-4's own run with S7's modules, in docs/reports/real-4.md at
`c8cc58e`, adds test_layout_lab.py and test_layout_kinds.py: 401 passed in
11 files.)

The F10, F11 and leftover answers: custom:r4b-cm-texts now gives the
check as the reason for both the footnote and the stub, and calls SAP 13.1.3
true of every template; `RECORDS` in the test file holds the 13 IDs, with
the plant "the record of 14-7.04's texts dropped" (my pass-2 probe: the old
function gave 0 problems for that drop, so it failed first);
custom:r4b-ae-records carries the mark and points to custom:r4b-footnotes;
layout/Out14-7-04.yaml's comment cites custom:r4b-cm-texts and the tie rule;
report line on the sign-offs put right.

    $ python <scratch>/quotes.py kits/cdiscpilot01/gold/decisions/csr-real-4b.jsonl <scratch>/sappages
    19 of 19 SAP quotes in the SAP's text; the mark on 11 records (not on
    custom:r4b-ae-cells and custom:r4b-ae-fisher, document rules without a choice)
    my three sign-off lines: unchanged, now lines 11 to 13 of signoffs.jsonl
      (real-4a's five came before them in the merge 7610cc5; references pass)
    $ specfirst pushcheck commits d7a94e7..610a9f0
    pushcheck: d7a94e7..610a9f0: 33 commits, 84 files, 11509 lines scanned; 0 findings
    the part's six changed files: 0 bytes outside ASCII, 0 CR; in the report,
      records, exceptions, layout and tests, every run of 5 words they add
      that a CSR footnote has also stands in the SAP

### The conditions of pass 2

- S7 classing footnote 4 of 14-5.02: met. The check with S7 classes it
  (rule_choice, 3 of 3 differing texts with a proof that holds), 0 problems.
- The next build's `specfirst check`, its decision check on the 13 records
  included: met. Grids 18 outputs pass, references 13 of 13 signed off, pass;
  the decision check passes on 102 records with this part's 13, 0 problems
  (run again by me).
- `make test`: met as base decided. The full suite ran once, before S7, and
  failed only the 8 tests that S7's argument fixes; those 8 now pass. Base
  ruled that no full rerun comes before the push, because this branch merges
  into track/real4, whose package-end gate runs the whole unit suite on a
  clean clone before anything reaches main. I accept that. S7 changed only
  build.py and csr.py, and only by adding an optional argument. After S7,
  every test file that imports either module has passed on this code: the
  28 files (738), S7's own file (21), and the other 11 (308, my run). What
  is left is for real-4: its full run on the tip with S7, which real-4's
  report already promises, and the package-end gate.

### Notes (not blocking)

- SME-114 to SME-116 stand only in this part's report so far. Neither
  docs/state/sme-review.md nor real-4's report at `c8cc58e` has them, nor
  SME-116's candidate (a way for the check to class a note or stub the CSR
  lacks). They come in with real-4's numbering at the merge, as the report
  says.
- Pass 2's verdict names the sign-off lines "6 to 8"; after the merge of
  real-4a they are lines 11 to 13, unchanged.

### Verdict (pass 3)

Signed. The grids of 14-5.01, 14-5.02 and 14-7.04 stay signed off. The
exceptions (cells, rows and texts) and the report are signed without
conditions. F1 to F11 are answered. The full `make test` with S7 is left
to real-4's package-end gate, as base decided.
