# spike-csr: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-14. Subject: `git diff 27b8869 7f0fabc`
on `track/spike` (commits `1d682b2` and `7f0fabc`). File and line numbers are
those of `7f0fabc` unless named otherwise. The report is a draft: its
placeholders for `make test` and the clean-clone gate base-0 are not findings.

## Scope and method

Read in full: CLAUDE.md, the diff, evidence/csr_hylaw_spike.py (new and, from
`git show 27b8869:...`, old), tests/unit/test_csr_hylaw_spike.py,
docs/reports/spike-csr.md, the changed parts of tests/evidence_cases.py,
evidence/README.md, docs/state/base.md and docs/state/sme-review.md; also
`csrparse.page_text`, `paths.repo_root` and `paths.cache_dir`,
`fetch.sha256_of`, tests/evidence/test_evidence.py and PLAN.md section 3.1.
Not read: track/real4 (condition 4 is checked as a line of the report only).

Commands (Windows git in the checkout; Python under WSL after
`. scripts/env.sh`; nothing heavy, nothing written to the checkout or the
cache):

```text
$ git log --oneline -3; git status --short; git diff --stat 27b8869 7f0fabc
7f0fabc, 1d682b2, 27b8869; tree clean; 7 files changed, 1048 insertions(+), 32 deletions(-)
$ python -m pytest -q -p no:cacheprovider -rs tests/unit/test_csr_hylaw_spike.py
29 passed in 5.39s            (no skip: the test on the CSR's own page ran)
$ ADAM=<cache>/p7/cdiscpilot01/data/adam; python evidence/csr_hylaw_spike.py "$ADAM"
the three lines of the report: equal 38, 45 and 51 of 51; exit 0
$ cd /tmp && python <checkout>/evidence/csr_hylaw_spike.py "$ADAM" | head -1
the first of those lines; exit 0
$ old spike (git show 27b8869:..., copied to <scratch>) and new spike, same ADaM, cmp
outputs identical byte for byte
$ parsed page against the old file's typed dictionary, in memory
parsed equal old typed: True
$ typed_values (the test's check) on the old file; on the old file with its dictionary cut out
39 findings, all on the lines of the dictionary; []
$ ruff check --no-force-exclude evidence/csr_hylaw_spike.py
E501 at 385, 401, 415, 421, 432; B905 at 444 (6, all on lines the change does not touch)
$ ruff check tests/unit/test_csr_hylaw_spike.py
All checks passed!
$ python -c '... csrparse.read_table(<cache>/p6/documents/CSR.pdf, 138, "14-6.06")' | tail -1 (label masked)
specfirst.machine.csrparse.CsrError: Table 14-6.06: the line of counts has '<label> (N=<n>)' between two counts
$ pdftotext -v
pdftotext version 24.02.0
$ each changed file at 7f0fabc: bytes above 0x7F, lines with CR, last byte
all 7 files: 0, 0, LF; no user path, e-mail address or token in the diff
```

Probes, by scripts in a scratch folder outside the checkout (`<scratch>`),
on the test's made-up page (built with its own helpers) and on the CSR's
page held in memory; they print counts only:

```text
typed_values on plants with made-up numbers (found?):
  one string "11 10 1 2 0 2" no | multi-line string no | comment no | f-string text no
  module docstring no | (0, 2) no | bytes no | "11( 91%)" no | "0.123 0.456" no
made-up page, N (30, 29, 29), arm labels in the order One, Three, Two:
  read_page accepts; arms_of -> First, Second, Third
CSR page, the labels of arms 2 and 3 swapped on the arm line:
  read_page accepts; arms_of maps the columns as before; blocks equal
made-up page, a stray "7" on an empty line above block 1, label column:
  read_page accepts, block label "7 Analyte A 2 x ULN", printed_cells 52 (as without it);
  parameters_of refuses
made-up page, a whole row moved one column right:     refused (no cell in arm 1, normal)
made-up page, block 2, one column moved into the next: refused (two cells in one column)
1 to 4 random blanks inserted or deleted in body rows, 4000 runs a page:
  made-up page 1760 accepted with the same values, 2240 refused; CSR page the same
  (the made-up page has the CSR page's geometry); the "used" count fired 0 times
one random character edit in a body line (digit inserted, replaced, deleted;
'.' or '(' inserted), 6000 runs a page:
  made-up page: 4500 refused, 152 same values, 1348 a value or label edited in place
  CSR page:     4580 refused, 116 same values, 1304 a value or label edited in place
  in every accepted run the parse holds exactly the numbers right of the labels;
  the "used" count fired 0 times
```

No run lost, added or moved a number. An edit of a printed percent or
p-value in its own cell is accepted, as it must be: the parse reads what is
printed and the spike's comparison judges it.

## Findings

### F1 (blocking): the typed-value check misses the forms a typed value most likely takes

`typed_values` (tests/unit/test_csr_hylaw_spike.py:333-356) flags a string
that is wholly a number, a literal with three numbers or more, and a number
outside ALLOWED_NUMBERS. It skips docstrings by design and cannot see
comments, which are not in the AST. It does not flag a string that holds a
number among other text, or several numbers. On plants with made-up numbers
it finds none of these: a row pasted as one string, the same as a multi-line
string, a comment, numbers in the text of an f-string, a count with its
percent as a string, two p-values in one string, a new number in a
docstring, bytes (probes above).

The spike's own history is the plainest case. The old file typed the two
printed p-values into the text of its output line, an f-string (old line
156). Cut its dictionary out and the check finds nothing in it. So "a test
fails if a printed value is typed in again" holds for the form of the old
dictionary and for bare scalars only. The test names
(`test_the_spike_holds_no_typed_value`) and the module note (test:1) claim
more than that. The report describes the check correctly
(spike-csr.md:173-177), but presents it as the guard of rule 4.

Fix, tried in `<scratch>` on the spike as it is (about 25 lines). Keep
`typed_values` and add a scan of number tokens,
`(?<![\w.])\d+(?:\.\d+)?(?![\w.])`:
- in every string constant, f-string text included, and in every comment
  (`tokenize`);
- each token held to ALLOWED_NUMBERS, with two exact texts allowed: the
  table number and "SHA-256";
- in docstrings, only the tokens the module docstring holds now (its expected
  output and the SAP references, all already in the repository).

On the current spike this finds nothing. On the old file without its
dictionary it finds the two p-values of the output line. It finds every plant
above. Add those plants to the parametrized test (test:365-373).

Optional, stronger where the cache is present: the test parses the real page
and refuses any run of three consecutive body numbers of the page, in page
order, among the source's number tokens. This commits nothing.

### F2 (not blocking): arms are matched by order, and the N check cannot tell arms 2 and 3 apart here

`arms_of` (spike:336-351) takes the arms of the data in TRTAN order and holds
each to the page's N. The labels read from the arm line appear only in
messages. On page 138 arms 2 and 3 print the same N, so for them the N check
proves nothing. With the two labels swapped on the arm line (CSR page, in
memory), `read_page` accepts and `arms_of` maps the columns as before.

The PDF is pinned, so a real swap is unlikely, and E26's 51 of 51 would fail
on one. The evidence is not fail-open. But the report's "each held to the
page's N ...; refused otherwise" (spike-csr.md:90-92) reads as a check of the
mapping, which it is not for those two arms. The test of the mapping
(test:283-285) uses three distinct N.

Fix: hold each page label to its TRTA without naming an arm: every word of
the page label, with a trailing "." removed, is a prefix of the word of TRTA
at the same place. This holds on this page and data. Plant the swap with
equal N. Or say in the report that the TRTAN order is an assumption, and the
N check confirms it for arm 1 only.

### F3 (not blocking): the "used exactly once" count can never fail; the label column is outside it

spike:307-311 compares `found` (the numbers right of the labels) with `used`.
They cannot differ, so `used == found` whenever line 309 is reached:
- every non-blank character right of the labels is part of a cell (224);
- each cell goes into exactly one column (232-241);
- each column of an arm takes exactly one cell (270-271);
- the p-value column takes one cell on row n and none on the other rows
  (261-266).

The probes never fired it (20000 runs), and no test plants it; none can. By
rule R5 it is not a checker. Condition 1's "every number of the body used
exactly once" holds, but by the four checks above, not by this one.

"Every number of the body" also means only the numbers right of the labels.
A stray number on a line of label text alone, above a block, joins the
block's label. `read_page` accepts it and `printed_cells` does not change;
only `parameters_of` refuses it later, because no PARAM matches (probe
above).

Fix: say both in the report (spike-csr.md:86-87 lists the count as a refusal)
and in the docstring of `read_page`. Keep the count as an assert with a
comment saying it is an invariant, or remove it.

### F4 (not blocking): most refusals have no planted defect

The 13 plants of the test file reach these refusals:
- one heading (spike:135); three groups on the arm line (141); the words
  Normal and High (191); NOTES (209);
- a cell in no column (234), or over two columns (237); the row label
  (257); a cell in the p-value column off row n (265); a missing cell (271);
- n = Normal + High (296); the count of blocks (283).

No plant reaches these:
- no arm line (138); the rules (148); an arm off its rule (152);
- a header word under no arm (166); the count of sub-column headers (177);
  no p-value header (183); an arm without headers (187); overlapping header
  columns (199);
- a label right of a cell (218); text that is no cell (224); two cells in
  one column (240); a line without cells inside a block (245);
- the row n at the start of a block (250); no parameter label (254); no
  p-value on row n (263); a percent on row n, or a decimal count (273); a
  body that ends inside a block (281);
- `arms_of`'s count of arms (341).

Base's three plants are there (condition 3), but rule R5 asks for one per
checker. With the page builder each is a test of two lines; a parametrized
table of (edit, expected words) would cover them all.

### F5 (not blocking): the made-up page copies the page's column headings

The header lines of `page_lines` (test:98-102) hold the page's column
headings word for word, footnote marks included. Before this change none of
these headings was in the repository (`git grep` at `27b8869`). The arm
labels, parameter labels, title and numbers are made up; test:41-47 hold the
page's geometry, positions only.

The test's note (test:9-11) and the report (spike-csr.md:154-156: "no CSR
text or value is a fixture") say the page is made up except for its
geometry. The headings are generic and are not study data, so rule 4 is not
really at stake. But condition 3 says no CSR text, and the task asks the
report to say which labels stay.

Fix:
- keep the words the parse needs: Normal and High, which are also the row
  labels in ROWS;
- make up the rest: the stub's heading and its mark, the p-value heading and
  its mark, and the words after Normal and High;
- list in the report what the tests take from the page: the geometry and the
  words Normal and High.

The real-4 line of the report (spike-csr.md:37-38) quotes two of the headings
too; they can go there as well.

### F6 (not blocking): a refusal quotes page text, and a gate log would carry it

The refusals quote what they found: the whole arm line (spike:143), header
words (166, 179, 193), the text of a row (225), block labels (228, 251, 297,
330) and page arm labels (347). Condition 1 asks for exactly that.

But under `specfirst gate base-0`, E26's stderr goes into the failure
message (tests/evidence_cases.py:63-65) and from there into the gate log.
Gate logs are copied to docs/reports/ and committed, as base-0.gate.log was.
A refused page would then put page text into a file meant for git. The
report had to mask csrparse's message by hand for the same reason
(spike-csr.md:30-31).

Fix, either of:
- name positions, kinds and counts in the messages, and give a label by its
  length or hash;
- or say in the report and in evidence/README.md that a failing E26 log must
  be masked before it is committed.

### F7 (not blocking): details

- (a) spike-csr.md:195-196 says the check "found 40 typed values in the old
  spike". The committed check finds 39 in
  `git show 27b8869:evidence/csr_hylaw_spike.py`, all on the lines of the
  dictionary; the first is the string at old line 47. The output shown is
  probably from an earlier version of the test. Show the run of the
  committed one (rule R8).
- (b) spike-csr.md:6-7 says the second commit holds "the logs". `7f0fabc`
  holds the report and two state files. Correct this when the logs are
  added.
- (c) The spike now imports specfirst (spike:46-48), so it runs only in the
  repository's environment (`. scripts/env.sh`). Without it, Python stops
  with an ImportError traceback, not the spike's message. PLAN.md section
  3.1 shows `.venv/bin/python evidence/csr_hylaw_spike.py ...` in the folder
  of the sources. Add this beside the pdftotext note in "For base"
  (spike-csr.md:266-269).

## What holds

Base's four conditions:

1. Fail closed: holds. The parse refuses a page unless all of these hold:
   - exactly one heading line;
   - an arm line of exactly three groups `<label> (N=<n>)`, each over one of
     exactly three rules;
   - per arm, two sub-column headers per header line, the left with Normal
     and not High, the right the reverse;
   - a p-value header right of the arms, and columns that do not overlap;
   - blocks of a label ending in `n`, then Normal and High, exactly two of
     them;
   - n = Normal + High for every arm and baseline status;
   - a NOTES line.

   In the body every number right of the labels lands in exactly one column,
   and every column is filled as the layout says (F3: by those checks, not by
   the final count). No probe found a page that is accepted with a number
   lost, added or moved. Each refusal names the kind, the block, the row, the
   column and the text it found. Caveats: F2 (the arm order), F3 (the label
   column is held only by the PARAM match), F4 (untested branches).
2. Holds. `csr_pdf` (spike:75-88) finds the pin of `p6/documents/CSR.pdf` in
   third_party/sources.yaml and refuses a missing pin, a missing file and
   another SHA-256, all before `page_text` runs (spike:358-359). The cache
   is `paths.cache_dir` of the checkout the script lies in. `page_text`
   sends pdftotext's output to a pipe (`-`); nothing is written to the cache
   or the checkout. The test of the hash (test:301-314) plants all three
   refusals. Caveat: F6.
3. Holds for values. The page of the tests is made up, numbers and labels,
   and the one test on the real page checks counts only. The plants base
   named fail with named messages: a missing number (test:162), an extra
   number (test:169, 175, 182) and a shifted column (test:189). My own
   plants, a row moved one column and a column moved into the next, are
   refused too. Caveat: F5 (the column headings are the page's).
4. Holds: spike-csr.md:50-52, repeated in docs/state/base.md, gives the move
   to real-4's wide reader once it is on main, with the 36 cells, both
   p-values and the shift by one of the column labels.

The task's other requirements:
- The purpose, usage, the three variants and the expected output in the
  docstring are unchanged. The output is byte for byte that of the old
  spike, from the checkout and from another folder.
- Every typed CSR value is gone: the dictionary and the arm names. The only
  printed values left in the spike are the two p-values in the docstring's
  expected output. They are the spike's own result for the third variant
  and were already in the repository (PLAN.md, `E26_EXPECTED`).
- The parse gives exactly the old typed values, compared in memory.
- The report lists what the spike still names (spike-csr.md:98-108), but not
  what the tests take from the page (F5). A test shows the 51 cells
  (test:389-404; it ran here). The typed-value test is too narrow (F1).
- csrparse.py is unchanged. `tests/evidence_cases.py` adds p6 and
  pdftotext to E26's prerequisites, which fail under SPECFIRST_STRICT=1, as
  for E24 and E25.
- All changed files are ASCII with LF line ends.

## Verdict

NOT SIGNED (pass 1); blocking: F1.

F1 needs the check widened to strings, f-string text, comments and
docstrings, with the plants of the probe added, and the report's description
of the check updated. F2 to F7 are recommendations. F3, F5 and F7 (a) are
short corrections of the report and could be made in the same pass.

# Pass 2

Reviewer: the same agent, 2026-12-14. Subject: `git diff 7f0fabc c7c1ebe`
(commit `c7c1ebe`), plus docs/reports/spike-csr.md as rewritten in the
worktree (not committed). Line numbers are those of `c7c1ebe` for code and of
the worktree for the report. The placeholders MAKE_TEST_RESULT and
GATE_RESULT are still not findings.

## Scope and method

Read in full: the diff, the new spike's refusal messages one by one, and the
rewritten report. Commands (light only; nothing written to the checkout or
the cache):

```text
$ git log --oneline -4; git status --short; git diff --stat 7f0fabc c7c1ebe
c7c1ebe on 7f0fabc; 2 files changed, 409 insertions(+), 89 deletions(-);
worktree: spike-csr.md modified, this review untracked; spike and tests as in c7c1ebe
$ python -m pytest -q -p no:cacheprovider -rs tests/unit/test_csr_hylaw_spike.py
72 passed in 6.17s            (no skip)
$ python evidence/csr_hylaw_spike.py "$ADAM"; the old spike of 27b8869 on the same ADaM; cmp
exit 0; equal 38, 45 and 51 of 51; old and new outputs identical byte for byte
$ typed_values on the old file; on it without its dictionary; on the new spike
50 findings; ['line 148: 2 numbers in a text']; []
$ ruff check --no-force-exclude evidence/csr_hylaw_spike.py; ruff check tests/unit/test_csr_hylaw_spike.py
Found 6 errors (the same untouched lines as in pass 1, moved down); All checks passed!
$ the two files of c7c1ebe and the report: bytes above 0x7F, CR bytes, git ls-files --eol
0, 0, i/lf w/lf; no user path or e-mail address in the diff or the report
```

Probes, in memory, by scripts in `<scratch>` (counts and made-up text only):

```text
CSR page: arms_of accepts; completeness gives []; _names of the three page labels
  against the three TRTA is the identity (each label names its own arm only)
CSR page, the labels of arms 2 and 3 swapped: refused, "column 2 of the page: its label ...
  does not name the arm the data put there by the order of TRTAN"
one random edit a run (digit inserted, replaced or deleted; '.', '(', a blank or a word
inserted), 6000 runs each:
  made-up page, body lines:      4055 refused (8 by completeness), 931 same, 1014 a value edited
  CSR page, body lines:          4088 refused (12 by completeness), 882 same, 1030 a value edited
  CSR page, heading to NOTES:    3720 refused (9 by completeness), 1467 same, 813 a value edited
  no accepted parse fails completeness; no refusal holds a word of the page that the
  spike's source does not hold, a decimal of the page other than the table number,
  or the planted word
typed_values on forms it still lets through (found?):
  a p-value without its leading 0 no | scientific notation in text no | a dotted run no
  a row of allowed numbers only ("2 0 2 1 1 0") no | digits after an underscore no
  numbers of E26_EXPECTED in a function docstring no
```

The refusals by `completeness` in the fuzz are counts printed with a leading
zero: the parse reads them as their integer, and the recount from the text
does not find that integer.

## The findings of pass 1

- F1: settled. `typed_values` (test:563-601) now reads number tokens in
  every string, f-string text, bytes and comment against ALLOWED_NUMBERS.
  In docstrings it allows only DOCSTRING_NUMBERS, which takes the
  expected-output numbers from E26_EXPECTED. The pass-1 plants are among its
  15 (test:610-626). `test_the_spike_holds_no_typed_value_once_one_is_planted`
  puts the old output line back into the spike, and the check finds it.
  Verified: 50 findings on the old file, the output line alone once the
  dictionary is cut out, none on the new spike. What it still lets through:
  N2.
- F2: settled. `_names` (spike:385-391) holds each page label to the TRTA at
  its place, and `arms_of` refuses a label that does not name its arm
  (spike:405-407). The swap with equal N is planted (test:476-482), and the
  rule has five cases. On the real page and data the match is one to one,
  and the swap of arms 2 and 3 is refused.
- F3: settled. The count that could not fail is gone. `completeness`
  (spike:145-170) counts the numbers of the body again from the text,
  labels included, and holds them as a multiset to the parsed page. Four
  changes of the parsed page and a removed label number are planted
  (test:401-436), and its messages give counts only. Unlike the old count,
  `read_page` can trigger it: a count printed with a leading zero (fuzz
  above). The docstring of `read_page` and the report (spike-csr.md:89-93,
  101-104) say how a number on a label line is held.
- F4: settled. One plant per remaining refusal, 20 in a table
  (test:264-386), each with the words the refusal must say, plus a plant
  for the count of arms in `arms_of` (test:492-495). The branch "a label
  right of a cell" could not be reached: words come in order, so a word that
  ends left of the first column never follows one that does not. Removing
  it is right.
- F5: settled. The made-up page makes up its headings, notes and title
  (test:97-119). The test's note (test:9-14) and the report
  (spike-csr.md:178-183) name what it keeps: the geometry, the table number,
  the form `(N=<n>)`, the words n, Normal and High, and NOTES:. The real-4
  paragraph (spike-csr.md:35-40) quotes no heading.
- F6: settled. Every refusal of `read_page`, `parameters_of` and `arms_of`
  gives page text only through `_shape` (spike:94-100), or as counts and
  positions. The plant on the arm line (test:388-396) and the fuzz above
  find no page word or number in a message. One remark: `_shape` keeps the
  layout's words wherever they stand. An arm label that holds one of them
  shows it (one label on this page does). It is a generic word, not study
  data.
- F7: settled. The report now gives 39 for the first check
  (spike-csr.md:236-238), lists the commits as they are (6-9), and notes
  the specfirst package in "For base" (322-327).

Base's four conditions hold at `c7c1ebe`: 1 now without the caveats of F2
to F4; 2 with F6 settled; 3 with F5 settled; 4 at spike-csr.md:52-54.

## New in pass 2

### N1 (blocking): the report quotes a printed cell of the page

spike-csr.md:98 illustrates `_shape` with a cell of Table 14-6.06 exactly
as printed (block 1, arm 1, normal at baseline, row Normal), followed by its
shape. That puts a printed value of the CSR into a file that is to be
committed. The work package exists to take such values out of the tree, and
the very next sentence (98-100) says a refusal never quotes the page's
numbers. Fix: use a made-up cell, for example `12( 34%)` reads `##( ##%)`.

### N2 (not blocking): what the widened check still lets through

It does not see:
- a p-value written without its leading zero;
- scientific notation, or a dotted run of numbers, in text;
- digits glued to a letter or an underscore;
- a string whose numbers are all in ALLOWED_NUMBERS (small counts such as
  "2 0 2").

DOCSTRING_NUMBERS holds in every docstring, not only the module's, so a
function docstring may hold the expected-output numbers, including the two
printed p-values (already in the repository). These are forms of deliberate
evasion more than of inadvertent re-typing, and the report describes the
check as it is. If wanted: allow DOCSTRING_NUMBERS in the module docstring
only, and flag a string with three number tokens or more even when each is
allowed (the spike has none today).

## Summary of pass 2

All seven findings of pass 1 are settled. The code and tests of `c7c1ebe`
hold: the parse refuses what it should and no accepted parse loses a
number; the arms are matched by label and N; the refusals quote no page
text; the typed-value check finds the old file's typed values in both their
forms. The output is the old spike's, byte for byte. The one blocking point
is in the uncommitted report: one printed cell used as an example (N1), a
change of one token. N2 is a recommendation.

Verdict: NOT SIGNED (pass 2); blocking: N1. Once spike-csr.md:98 shows a
made-up cell instead, nothing in this review blocks a signature.

## Pass 3

Reviewer: the same agent, 2026-12-14. Subject: docs/reports/spike-csr.md in
the worktree (not committed), at the two places changed after pass 2. The
code of record is still `c7c1ebe`: the worktree's evidence/, tests/ and
src/ equal it (`git diff --quiet c7c1ebe -- evidence tests src`).

- N1: settled. spike-csr.md:98 now illustrates `_shape` with a made-up cell
  and its shape. The line is 88 characters wide, longer than its neighbours;
  that is cosmetic.
- N2: recorded. The report's Tests section (spike-csr.md:219-223) lists the
  limits of `typed_values` as review pass 2 gave them, marked not blocking.
  The code is unchanged, as agreed.
- No other printed value of the page is in the report. Checked by a script
  in `<scratch>` that holds every number of the report against the numbers
  of the page's body and arm line, read in memory:
  - its only count with a percent is the made-up cell;
  - the only two-digit numbers or decimals it shares with the page are the
    two p-values in the output lines (61, 141-153), which E26_EXPECTED,
    PLAN.md and the docstring already hold;
  - the rest are 1.5 (the rule's ULN factor, 120), 50 (a count of findings,
    249) and 100 (a line width, 278).
  The report is ASCII only, with LF line ends and no CR.

The placeholders MAKE_TEST_RESULT and GATE_RESULT are still not findings.

Verdict: SIGNED (pass 3) of `c7c1ebe`, with docs/reports/spike-csr.md as it
stands in the worktree. Nothing blocks.
