# Issue #39 A frozen record of each reference, append-only sign-offs, a cause for another method (items 1, 2 and 4): report

Date: 2026-12-07. Branch: `track/real`. Issue #39 of `xjw1001001/specfirst`:
"[kit] A frozen record of each reference: what it says, as read by a named
parser version, with append-only sign-offs; engines kept apart from kits".
This work covers items 1, 2 and 4; item 3 (engines in a content-addressed,
write-once cache) is not part of it (BACKLOG `i39.engine-cache`, waits).
Decisions: docs/decisions/ADR-032.md, decisions 5 to 8, approved
2026-12-07 by the owner's standing answer, through the base session; the
first sign-offs are the fresh-context reviewer's (the owner's answer of the
same day).

## Verdict

- Item 1: each of the five reference outputs of the pilot has a record in
  kit.yaml, as hashes only: the source (file, page, table, the PDF's
  SHA-256), the parser (module, the SHA-256 of
  src/specfirst/machine/csrparse.py, poppler's version) and the SHA-256 of
  the parsed grid's canonical JSON. `specfirst check` parses again and
  fails when the grid's hash is another, naming what moved; when only the
  parser, poppler or the source moved and the grid is the same, it fails
  too and says that the sign-offs stand. `specfirst kit lock <kit>
  --references --reason TEXT` rewrites the block and appends one line per
  changed record to gold/references.log.jsonl.
- Item 2: gold/signoffs.jsonl, append-only, one line per sign-off (the
  reference, the grid hash, a role, what was compared). The check holds
  every version of the file in git history against the file, a line's
  role (`owner`, `clinical-sme`, `reviewer`; never a person), its
  reference, and that every record is signed at its present grid. A
  shallow clone cannot show the history, and the check fails on one. The
  log of re-pins is held the same way.
- Item 4: `reference.produced_by` records the producing engine where the
  reference says it (`{engine: SAS, release: not stated}` for the five
  tables). The class `method_not_in_registry` (PLAN.md 4.8, amended) is
  counted apart, and its proof `printed_counts` runs the registry's test on
  the reference's own printed counts. The pilot has no difference of this
  class; the class is held by unit tests.
- The gate issue-39 holds all of it and passed on a clean clone of
  `36c343a`; the planted defect D17 fails on every plant there, and again
  on the final code after the merge of main `377713d`. The gate runs on
  clean clones are in "The gates".

## What the issue asks for, and where it stands

| The issue asks | Where |
| --- | --- |
| 1. A reference record per reference output in kit.yaml, as hashes only: source pin, parser (content hash and poppler's version), SHA-256 of the parsed grid's canonical JSON | the block `references` of kit.yaml (`kit.ReferenceRecord`); `references.record` (ADR-032, decision 6) |
| `specfirst check` fails when a parse made now has another hash | `references.problems`, run by `specfirst check` and by the gate check "references" |
| `specfirst kit lock --references` re-pins it, with a line in the kit's change log | `specfirst kit lock <kit> --references --reason TEXT`; `references.lock`; gold/references.log.jsonl (`build.reference_log`), held append-only like the sign-offs (decision 6) |
| 2. Sign-offs in an append-only file: reference, grid hash, role, what was compared | gold/signoffs.jsonl (`build.signoffs`); `references.signoff_problems` (decision 7) |
| A gate check holds that earlier lines never change in git history | `references.append_only_problems`: every version of the file in `git rev-list --full-history HEAD` is a subsequence of the file; a shallow clone fails |
| A re-pin needs a new sign-off | a record without a sign-off of its present grid fails the check |
| 4. Record the producing engine per reference output where it is known | `reference.produced_by` of an output in kit.yaml (decision 8) |
| A class counted apart, not a miss of the reader and not a data difference; first test the method on the reference's own printed counts | `method_not_in_registry` with the proof `printed_counts` (`csr._printed_counts`); counted apart in the check's line; PLAN.md 4.8 (decision 8) |
| The invented example: a parser fix moves "p-value [1]" from a row label into a cell | D17, "a cell of the parsed grid changed", on Table 14-3.13; `test_a_reference_that_moved_fails_and_says_what_moved` |
| 3. Engines in a content-addressed cache | not in this work |

## The records of the pilot

The block of kit.yaml, written by `specfirst kit lock cdiscpilot01
--references --reason "the first records: ..."` (the reason in full is in
each line of the log):

| Output | CSR table | Page | Grid (SHA-256, first 12) |
| --- | --- | --- | --- |
| Out14-3-01 | 14-3.01 | 49 | `bb796f877f7e` |
| Out14-3-03 | 14-3.03 | 51 | `eab44485ab6d` |
| Out14-3-05 | 14-3.05 | 53 | `3622626110ec` |
| Out14-3-11 | 14-3.11 | 59 | `d08558c106ab` |
| Out14-3-13 | 14-3.13 | 61 | `3417b204c4ce` |

All five named the same source, the PDF of SHA-256 `0cab016c76ab...` the
kit already pins, and the same parser: `specfirst.machine.csrparse`, file
SHA-256 `86eb4387f744...`, poppler 24.02.0; gold/references.log.jsonl got
five lines, one per record, each `{"output", "was": null, "now", "reason"}`.
Review pass 1 changed csrparse.py (F7: a message of the completeness
check names only the words with a digit), so the parser's hash became
`d15e7bab7c46...` and the parse stayed the same. `specfirst kit lock
cdiscpilot01 --references --reason "csrparse.py changed (review of issue
#43, F7: ...); the parse is the same"` re-pinned the five records and
appended five lines, each with its `was` and `now` (`73289dd`; ten lines
now). The grids did not move, so the sign-offs, which name the grid,
stand.

Any change of csrparse.py, a comment too, moves the parser's hash and
fails the check until the lock is run again with its reason: the record
says which parser read the reference, not only which parse it gave.

## The check on the pilot

`specfirst check cdiscpilot01` on the worktree at `34eda90`, before the
reviewer's sign-offs (build/refcheck.check.log):

```text
references: Out14-3-01: no sign-off of its present grid bb796f877f7e; a re-pin needs a new sign-off: a line in signoffs.jsonl with the reference, the grid, a role and what was compared
references: Out14-3-03: no sign-off of its present grid eab44485ab6d; a re-pin needs a new sign-off: a line in signoffs.jsonl with the reference, the grid, a role and what was compared
references: Out14-3-05: no sign-off of its present grid 3622626110ec; a re-pin needs a new sign-off: a line in signoffs.jsonl with the reference, the grid, a role and what was compared
references: Out14-3-11: no sign-off of its present grid d08558c106ab; a re-pin needs a new sign-off: a line in signoffs.jsonl with the reference, the grid, a role and what was compared
references: Out14-3-13: no sign-off of its present grid 3417b204c4ce; a re-pin needs a new sign-off: a line in signoffs.jsonl with the reference, the grid, a role and what was compared
references: 5 records for 5 outputs with a reference; 0 of them signed off at their present grid (sign-offs by role: none; by a person's role: 0); FAIL
```

The five parses made now are the records (no line says a grid moved); the
check fails because nobody had signed them. The run after the sign-offs
is added below.

## The sign-offs

The first five are the fresh-context reviewer's (role `reviewer`), each
parsed grid held against an image of its page made with poppler's
pdftoppm (not pdftotext): docs/reports/issue-39.review.md. No person has
signed a grid; the check's line says so ("by a person's role: 0"), and a
person's sign-off is one more line. The count of cells a person's role
signed off, on the same line, is held by a unit test with a cell line
(review pass 4, F18).

## What git history can and cannot hold

- It holds: a line changed, removed or moved after a commit that had it,
  in the history of HEAD, merges included (`--full-history`); two branches
  that both appended merge to a file that holds every earlier version. It
  holds the path too: every committed kit.yaml must name the file where
  kit.yaml names it now, so a file moved to another name (which would have
  a history of its own) fails (review, F2; planted in D17 and in
  `test_an_append_only_file_never_moves`).
- "Append-only" means that no earlier line changes, goes or moves. A new
  line may stand anywhere, not only at the end: a merge puts one branch's
  lines among the other's (review, F3).
- It cannot hold: an edit made before the first commit of the line; a
  history rewritten and force-pushed (the check sees only the new
  history); a shallow clone, which has lost the earlier versions, or a
  partial clone that cannot reach the remote holding them: the check
  fails there (a version git lists and cannot show is no deletion; review
  pass 2, F12), and the clean-clone gates run on full clones
  (scripts/clean_clone_gate.sh, `git clone --no-local`). CI's test job
  checks out at depth 1 and runs no history check of this repository: the
  unit tests make repositories of their own (review pass 3, F17). Replace
  refs are not followed, and no grafts file is read (`.git/info/grafts`,
  `GIT_GRAFT_FILE`), so a commit replaced or grafted in one clone does not
  hide an edit (F13; pass 3, F15). Each is a unit test of
  tests/unit/test_references.py.

## The class method_not_in_registry

`tests/unit/test_csr_method.py`, on an invented 2 x 3 table of counts: the
proof holds when the test is the registry method of the cell's own
analysis, our counts are the printed ones, the test on them is our raw
result and our text, and no test of the proof (`test.chisq`,
`test.fisher.exact`) gives the reference's value at the reference's own
decimals. It fails when a count differs ("the inputs differ, which is no
difference of method"), when the cell's analysis is made by another
method (a CMH test) or by no method the registry names, when the named
cells are not the counts the analysis reads, when the reference prints
our value with fewer decimals, when another test of the registry gives
the reference's value (Fisher's exact), when the test gives neither text,
when the cell shows more than one result, and when the test cannot be
run. Pass 1's C1 and C2 are among them. Its C3 is our grid showing a
chi-square by our own error where the reference has the CMH test on
strata the page does not print (pass 1, F1, third case; pass 2, P1);
the cell whose analysis is made by the CMH test is a case of the authors'
unit tests (review pass 3, F17). Nothing the page shows tells C3 from a
method outside the registry, so the proof also needs a sign-off of the
cell by the owner or a clinical SME (ADR-032, decision 8); without it, or
with a sign-off of another text of the cell, it fails. The message of a
missing sign-off says what the computation did not try (the CMH test with
strata or without, a model, a printed row or column the named cells leave
out, rows or arms pooled, another population or visit) and gives the hash
the line must hold, the SHA-256 of the CSR's text without its blanks
(review pass 3, F14, F17; a unit test with a text that holds a blank
fails on the hash as printed, pass 4, F18). After pass 2 (F8 to F11) the
tests also run on every table of two or more of the named rows by two or
more of the named columns (a test of two arms, a category left out, each
a planted case), a test of the registry that cannot be run fails the
proof (the exact test past its limit, as on the pilot's counts of Table
14-3.13), the reference's text must be one p-value, and named counts
that are no table say so. The tables are counted before they are listed
(pass 3, F16), and a hit is worded as what it shows: a test of the
registry gives the CSR's text, which may be a coincidence of rounding,
and the proof fails closed. The class and the proof go together both ways
in the exceptions file. `test_the_proof_runs_every_value_of_every_option_the_registry_lists`
holds that each of the two tests has one value per option in the
registry: a new value fails it until the proof runs that value too.

## Planted defects

`SPECFIRST_STRICT=1 python -m pytest tests/defects -s -q -k "D15 or D16 or D17"`
on the worktree at `3ab771f` (the review's fixes, merged with main's
read-2c; 2026-12-08, lock taken 08:49:34): `3 passed, 113 deselected in
55.00s`. The same run's full unit suite: `2312 passed, 80 deselected in
3263.03s`; `ruff check .`: `All checks passed!`; `python -m
specfirst.asciicheck`: `1342 files checked, 0 with non-ASCII bytes`. D17, as printed (long
lines cut here):

```text
--- D17-references
unchanged, Out14-3-01: grid bb796f877f7e, 0 problems
unchanged, Out14-3-03: grid eab44485ab6d, 0 problems
unchanged, Out14-3-05: grid 3622626110ec, 0 problems
unchanged, Out14-3-11: grid d08558c106ab, 0 problems
unchanged, Out14-3-13: grid 3417b204c4ce, 0 problems
unchanged: 5 records, 5 signed off at their present grid, by role {'reviewer': 5}; 0 problems
planted, a cell of the parsed grid changed: 1 problems, for example: reference grid of Out14-3-13 changed (grid 3417b204c4ce -> 4a490df4eeba; nothing the record names moved: the parser's file, poppler's version and the source a ...
planted, another parser behind the same grid: 1 problems, for example: the reference record of Out14-3-13 is not the parse made now (parser 000000000000 -> d15e7bab7c46); the grid is unchanged: re-pin with `specfirst kit lock c ...
planted, another poppler behind the same grid: 1 problems, for example: the reference record of Out14-3-13 is not the parse made now (poppler 0.0.0 -> 24.02.0); the grid is unchanged: re-pin with `specfirst kit lock cdiscpilot0 ...
planted, another source behind the same grid: 1 problems, for example: the reference record of Out14-3-13 is not the parse made now (source 000000000000 -> 0cab016c76ab); the grid is unchanged: re-pin with `specfirst kit lock c ...
planted, a record of another page: 1 problems, for example: the reference record of Out14-3-13 is not the parse made now (page 1 -> 61); the grid is unchanged: re-pin with `specfirst kit lock cdiscpilot01 --references --reason ...
planted, the record left out: 1 problems, for example: Out14-3-13 has no reference record in kit.yaml; write it with `specfirst kit lock cdiscpilot01 --references --reason ...`
planted, an earlier sign-off changed: 1 problems, for example: kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit c2d7341aaf is changed or removed ({"compared": "the parsed grid of CSR Table 14-3.01 (header, ...); the file ...
planted, an earlier sign-off removed: 1 problems, for example: kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit c2d7341aaf is changed or removed ({"compared": "the parsed grid of CSR Table 14-3.01 (header, ...); the file ...
planted, a sign-off by a person's name: 1 problems, for example: signoffs.jsonl, sign-off 6: the role is one of owner, clinical-sme, reviewer, never a person
planted, a sign-off for no reference: 1 problems, for example: signoffs.jsonl, sign-off 6: 'Out0' is no output with a reference
planted, a re-pinned grid without a new sign-off: 1 problems, for example: Out14-3-01: no sign-off of its present grid 111111111111; a re-pin needs a new sign-off: a line in signoffs.jsonl with the reference, the grid, a role a ...
planted, the sign-offs moved to another file: 1 problems, for example: kit.yaml of commit c2d7341aaf names gold/signoffs.jsonl as the sign-offs (build.signoffs), kit.yaml now gold/signed.jsonl: an append-only file never moves, ...
```

The first plant is the issue's invented example on Table 14-3.13: a cell
the parser read as empty now holds a p-value, and the check says which
grid moved and that the parser, poppler and the source are the record's.
The sign-off plants run in a checkout of their own (a temporary git
repository with the kit in one commit; commit `c2d7341aaf` is that
temporary commit, and its hash changes from run to run).

The gate issue-39 on a clean clone of `36c343a` (2026-12-10) printed the
same lines, the temporary commit aside: `SPECFIRST_STRICT=1 pytest
tests/defects -s -q`: `116 passed in 185.16s`, after its unit tests
(`2783 passed, 99 deselected in 1044.09s`). After the merge of main
`377713d`, on the worktree at `b911b6d`, D17 ran again with D9, D11, D15
and D16: `5 passed, 111 deselected in 126.69s` (2026-12-11), its D17
lines the same as on `36c343a`, the temporary commit aside
(docs/reports/issue-43.md, "Planted defects").

## The gates

`scripts/clean_clone_gate.sh issue-39 "" 36c343ad36b9a6ae75052908bc3293ca43b6c53b`
exited 0 (2026-12-10, ended 05:55:11Z): 11 of 11 checks PASS,
"references" (5 records, 5 signed off at their present grid, role
`reviewer`) and "method class" among them; the log names the commit and
`(clean)`. The other fourteen gates of this work, nine on `36c343a` and
six on `b911b6d` (the merge of main `377713d`, its test and F38), with
the merge and its review, are in docs/reports/issue-43.md, "The gates"
and "The merge of main 377713d". After the merge of main `2327578`
(`4d15138`) the gate issue-39 failed in one unit test, catalog-4b's;
the fix `71eebd6` touches the comparison of the CSR's footnotes, not the
records, the sign-offs or the class `method_not_in_registry`. On a clean
clone of `71eebd6` (2026-12-13, ended 05:53:12Z) issue-39 exited 0, 11
of 11 checks PASS, planted defects `116 passed`, with nine other gates
(docs/reports/issue-43.md, "The merge of main 2327578").

## CI on the first push

The first push of this work, track/refcheck at `2b425d3` (2026-12-12),
failed CI in the job `checks`, step "Unit tests": `2 failed, 3106
passed, 36 skipped, 99 deselected in 1285.94s`, the cases `data4` ('Out2'
is no output with a reference) and `data5` (output 'Out1' has two
records) of `test_a_manifest_of_another_shape_is_refused`
(tests/unit/test_references.py). `make test` had passed on the same code
in WSL. Their manifests held a reference record made in the
`parametrize` list, that is when pytest collected the tests, before the
fixture `poppler` stood in for the version of pdftotext: the record
named the machine's pdftotext, 24.02.0 in WSL and none on CI's machine,
where the shape check refused the record before the check under test.

In WSL with pdftotext off the PATH (the virtual environment's folder
alone), `python -m pytest tests/unit/test_references.py -q -k
manifest_of_another_shape`, before the fix: `2 failed, 9 passed, 35
deselected in 2.27s`, the same two cases. With each manifest made in the
test: `11 passed, 35 deselected in 2.02s` without pdftotext and `11
passed, 35 deselected in 2.21s` with it; the whole file `46 passed in
5.77s`; ruff `All checks passed!`. Lesson 219.

Four more cases of the test (`data0` to `data3`, "a reference record
has exactly") passed on CI without testing their own defect: the record
was refused for the pdftotext it named, whatever the case changed; the
fix covers them too (the review's addendum to pass 5, F-A2, with a plant
of `change()` that changes nothing: those cases fail now with or without
pdftotext). The cases are now named by pytest `<lambda>-<message>`, no
longer `data0` to `data10` (F-A1); `data4` and `data5` above are CI's
names. The addendum to pass 5 in docs/reports/issue-39.review.md:
SIGNED.

## Not done here

- Item 3 (engines in a content-addressed cache).
- A person's sign-off of the five grids.
