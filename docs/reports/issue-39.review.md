# Issue #39, items 1, 2 and 4: review (rule R7)

- Package: issue #39 of `xjw1001001/specfirst`, items 1 (a record per
  reference), 2 (append-only sign-offs) and 4 (a cause for another
  method); item 3 is not part of this work. ADR-032, decisions 6, 7 and 8
  (approved 2026-12-07, section "The owner's answers"), track real.
- Commits reviewed: `34eda90` (the work) and `52548be` (the reports),
  against `ba9e1bb`, main at the start (`git log --oneline ba9e1bb..52548be`;
  `git diff --stat ba9e1bb 52548be`: 37 files, 4561 insertions, 185
  deletions). HEAD of `track/real` was `52548be` throughout.
- Reviewer: a fresh context (reviewer B of the brief; issue #43 is reviewed
  apart by reviewer A in docs/reports/issue-43.review.md)
- Date: 2026-12-07

## What was read

- CLAUDE.md; PLAN.md sections 2 and 4.8 and the layout of section 8;
  ADR-032 in full; the issue (`gh issue view 39 --repo
  xjw1001001/specfirst`, read only); docs/reports/issue-39.md; the part
  "Handed over by issue #39" of docs/state/real.md; the form of
  docs/reports/std-2d.review.md.
- Line by line: src/specfirst/machine/references.py; csrparse.py
  (`parser_sha256`, `grid_sha256`, `poppler_version`, `read_table`, and
  the parser as far as the hash depends on it); kit.py (`CsrTable`
  `engine`/`release`, `ReferenceRecord`, the parse of `references`,
  `build.signoffs`, `build.reference_log`, `standard.accepted`,
  `reference.produced_by`; `lock`, to see that it keeps the block);
  cli.py (`kit lock --references --reason`); build.py (`csr_comparison`,
  `csr_against`, `display_checks`, `_built`, `check`); csr.py (`CLASSES`,
  `PROOFS`, `OTHER_METHOD`, `TABLE_TESTS`, `load_exceptions`, `judge`,
  `_printed_counts`, `Comparison.lines`, `compare` as far as it maps lines
  and columns); canonical.py (`json_text`, `content_hash`); paths.py
  (`git_env`); gates.py (`_references`, `_method_class`, `_defects_39`,
  the gate issue-39); kits/cdiscpilot01/kit.yaml (the block `references`,
  `build`, `standard`, `produced_by`), gold/references.log.jsonl,
  gold/signoffs.jsonl; tests/unit/test_references.py,
  test_csr_method.py, the new part of test_kit.py and of test_gates.py;
  tests/defects/test_defects.py (D17 and its docstring); .github/workflows/ci.yml.

SHA-256 of the files at `52548be` whose text the findings quote (working
tree, LF; `sha256sum`):

| File | SHA-256 |
| --- | --- |
| src/specfirst/machine/references.py | `5d93ded1b2d07c1b4439f48adad65e1d36503df0a9bf0c0df892302fb6e10274` |
| src/specfirst/machine/csr.py | `3065235810073695c1b39cf6f0eb3e5ad555ae187883cf57db084c572468b4db` |
| src/specfirst/machine/csrparse.py | `86eb4387f74474018c58278b76d21c686ce4d21c58a131d5d6901f089f66d84e` |
| src/specfirst/kit.py | `918e8477ad3b0d5ea0bda89ca61bb8b897140681489d304b03b0323b71a3419d` |
| src/specfirst/machine/build.py | `c4a5bc33ad636e8da61c57b9276b2b3a1c662d2378b3d1997b8634e3b33cea7d` |
| src/specfirst/gates.py | `65f4ed7f99c1f84ba86e16448b565ebb6092e29f02ecedfc538bd63b649ec7b5` |
| tests/unit/test_csr_method.py | `733c4680ff8139fd44c130769d85d6c994e56e35f381097f2e3de128ead6d805` |
| tests/unit/test_references.py | `b78dbafe57247f4cc1124ed2537f6906ce53c17fc84f2dfc5e82db1f5ec0462d` |
| kits/cdiscpilot01/kit.yaml | `fe4e824b89e60c91e84f579f9331d021e5afd1ddf9ad624e4afc4e77865e512d` |
| kits/cdiscpilot01/gold/references.log.jsonl | `9946e34332209a6bec25c68f8783211f7c4c6eb27bbeab140d251c8caffed208` |
| docs/decisions/ADR-032.md | `5ea5a813dfb13cf82eb121a309a0b0a19ac06687c0fbd5182a42809b8ae18d3f` |
| docs/reports/issue-39.md | `4f5f125a55b00d7d5ad7e189bdbadf72e48f01091b0aad9c715b1db3fdfa8b28` |
| docs/state/real.md | `72101c3d73161a67b70dc30a706ef76012a53379f3fbd27139a79c2e17ec1753` |
| PLAN.md | `710ba61652191ae9259ca1ecc00d5d11de385adc1d2662d5ddd27ad4790b3476` |
| kits/cdiscpilot01/README.md | `a5ffc8ca2ea40fb487cc9d3d010ee64c3fae52d29a855b380a6732e036cc7b53` |

The scripts of the runs below are outside the checkout (the session's
scratchpad, and /root/scratch/review-refcheck-b under WSL); the defects
were planted in copies of src/ there, never in the worktree. No script of
this review ran `eval "$(python -m specfirst.paths)"`; the WSL login shell
had no GIT_ variable set (checked, run R0 below).

During the review (seen at 19:00) the worktree gained uncommitted changes
made by another session: src/specfirst/machine/references.py (a function
`git_environment` that keeps GIT_DIR and its like out of git's
environment), build.py (the catalogue loaded only for a kit with a CSR
reference), tests/unit/test_references.py, tests/defects/test_defects.py
and the two reports. They are not reviewed here. The SHA-256 above are of
the blobs at `52548be` (`git show 52548be:<file> | sha256sum`, equal to
the working tree as read before those changes), and runs R3 to R6 ran on
copies of src/ at `52548be`.

## What was run (rule R8)

Each WSL script starts `cd /mnt/d/trial_work/specfirst-real && .
scripts/env.sh` and is run from Git Bash with `MSYS_NO_PATHCONV=1 wsl -d
Ubuntu-24.04 -- bash -l <script>`; the scripts of R3 to R6 and R8 also
`unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE` (R1 and R2 ran before that
rule and run no test). Git commands on the worktree are Windows git (a
`git check-ignore` under WSL in R1 failed with "not a git repository", the
worktree's Windows link, as CLAUDE.md says; it was run again with Windows
git).

R0. The environment of the scripts:

```text
$ env | grep -E '^GIT_' || echo "no GIT_ variables in the login shell after env.sh"
no GIT_ variables in the login shell after env.sh
$ grep -n "specfirst.paths\|GIT_DIR" /root/.bashrc /root/.profile /root/.bash_profile || echo "none in root profiles"
none in root profiles
```

R1. Hashes, poppler, and the images of the five pages (no lock: a small
read):

```text
$ sha256sum "$SPECFIRST_CACHE/p6/documents/CSR.pdf" build/kits/cdiscpilot01/gold/reference/csr/CSR.pdf
0cab016c76abb3dcaef31110611c95dbd9cd00df083b35e6d28fd69fca0d842d  /root/.local/share/specfirst/cache/p6/documents/CSR.pdf
0cab016c76abb3dcaef31110611c95dbd9cd00df083b35e6d28fd69fca0d842d  build/kits/cdiscpilot01/gold/reference/csr/CSR.pdf
$ sha256sum src/specfirst/machine/csrparse.py; grep -c $'\r' src/specfirst/machine/csrparse.py
86eb4387f74474018c58278b76d21c686ce4d21c58a131d5d6901f089f66d84e  src/specfirst/machine/csrparse.py
0
$ pdftotext -v 2>&1 | head -1; pdftoppm -v 2>&1 | head -1; dpkg -s poppler-utils | grep '^Version'
pdftotext version 24.02.0
pdftoppm version 24.02.0
Version: 24.02.0-1ubuntu9.11
$ for p in 49 51 53 59 61; do pdftoppm -png -r 110 -f $p -l $p "$CACHE_PDF" build/csr/cdiscpilot01/pages/p$p; done
p49-049.png  p51-051.png  p53-053.png  p59-059.png  p61-061.png   (1210 x 935 PNG each)
$ git check-ignore -v build/csr/cdiscpilot01/pages/p49-049.png     (Windows git)
.gitignore:20:/build/	build/csr/cdiscpilot01/pages/p49-049.png
```

Then crops of each page at 200 dpi for the small print (`pdftoppm -png
-r 200 -f $p -l $p -x 150 -y 150 -W 1900 -H 900` and `-y 1000 -H 700`),
into the same ignored folder.

R2. The grid hashes, recomputed three ways (no lock): the bytes of
build/csr/cdiscpilot01/<table>.json without the final newline, the
canonical JSON (`json.dumps(sort_keys=True, ensure_ascii=True,
separators=(",", ":"))`) of the loaded file, and `csrparse.grid_sha256` of
`csrparse.read_table` on the cache's PDF made now:

```text
parser_sha256() 86eb4387f74474018c58278b76d21c686ce4d21c58a131d5d6901f089f66d84e
poppler_version() 24.02.0
Out14-3-01 14-3.01 49 file-bytes bb796f877f7e... canonical bb796f877f7e... fresh-parse bb796f877f7e... same-dict True ends-LF True ascii True
Out14-3-03 14-3.03 51 file-bytes eab44485ab6d... canonical eab44485ab6d... fresh-parse eab44485ab6d... same-dict True ends-LF True ascii True
Out14-3-05 14-3.05 53 file-bytes 3622626110ec... canonical 3622626110ec... fresh-parse 3622626110ec... same-dict True ends-LF True ascii True
Out14-3-11 14-3.11 59 file-bytes d08558c106ab... canonical d08558c106ab... fresh-parse d08558c106ab... same-dict True ends-LF True ascii True
Out14-3-13 14-3.13 61 file-bytes 3417b204c4ce... canonical 3417b204c4ce... fresh-parse 3417b204c4ce... same-dict True ends-LF True ascii True
```

(each printed in full, 64 hex digits; each equal, in full, to the `grid`
of its record in kit.yaml and to the `now.grid` of its line in
gold/references.log.jsonl).

R3. The issue's invented example, my way (planted A, no lock: five pages
parsed). /root/scratch/review-refcheck-b/srcA is a copy of src/ at
`52548be` with three lines added to csrparse.py after the cells of a body
line are read:

```text
>         marker = re.match(r"^(p-value.*?)\s+((?:\[\d+\])+)$", label)
>         if marker and cells[0] is None:  # planted: the marker becomes a cell
>             label, cells[0] = marker.group(1), marker.group(2)
```

`PYTHONPATH=$S/srcA python -B planted_a.py` (the kit is the worktree's;
each page parsed from the cache's PDF; `references.problems` per output):

```text
specfirst from /root/scratch/review-refcheck-b/srcA/specfirst
parser now b5bb4ddf24d0
Out14-3-01: 39 texts in cells; grid 86f8d3b3c17a
   problem: reference grid of Out14-3-01 changed (grid bb796f877f7e -> 86f8d3b3c17a; parser 86eb4387f744 -> b5bb4ddf24d0); re-pin with `specfirst kit lock cdiscpilot01 --references --reason ...` and sign off
Out14-3-03: 40 texts in cells; grid 24feea1bc10b
   problem: reference grid of Out14-3-03 changed (grid eab44485ab6d -> 24feea1bc10b; parser 86eb4387f744 -> b5bb4ddf24d0); re-pin with `specfirst kit lock cdiscpilot01 --references --reason ...` and sign off
Out14-3-05: 40 texts in cells; grid c586b0cde21c
   problem: reference grid of Out14-3-05 changed (grid 3622626110ec -> c586b0cde21c; parser 86eb4387f744 -> b5bb4ddf24d0); re-pin with `specfirst kit lock cdiscpilot01 --references --reason ...` and sign off
Out14-3-11: 12 texts in cells; grid d08558c106ab
   problem: the reference record of Out14-3-11 is not the parse made now (parser 86eb4387f744 -> b5bb4ddf24d0); the grid is unchanged: re-pin with `specfirst kit lock cdiscpilot01 --references --reason ...`; the sign-offs stand
Out14-3-13: 75 texts in cells; grid 3417b204c4ce
   problem: the reference record of Out14-3-13 is not the parse made now (parser 86eb4387f744 -> b5bb4ddf24d0); the grid is unchanged: re-pin with `specfirst kit lock cdiscpilot01 --references --reason ...`; the sign-offs stand
```

The unchanged parser gives 37, 37, 37, 12 and 75 texts in cells (A2
below). My first version had `\s*` in place of `\s+`; it split the word
`Low)[1][3]` of Table 14-3.01 and the parse was refused before any hash:
"Table 14-3.01: the parsed grid is not the whole page: 1 words of the page
(1 with a digit) are in no field of the parsed grid: Low)[1][3]; 2 words of
the parsed grid are not on the page, or stand in two fields: [1][3], Low)".

A2, srcB: a copy of src/ with one comment of csrparse.py reworded (line
54), the same script:

```text
parser now a12937dca2f1
Out14-3-01: 37 texts in cells; grid bb796f877f7e
   problem: the reference record of Out14-3-01 is not the parse made now (parser 86eb4387f744 -> a12937dca2f1); the grid is unchanged: re-pin with `specfirst kit lock cdiscpilot01 --references --reason ...`; the sign-offs stand
(the same line for Out14-3-03, -05, -11 and -13, with grids eab44485ab6d, 3622626110ec, d08558c106ab and 3417b204c4ce)
```

A3, the same plant end to end through `build.display_checks` on the
worktree's build, was queued with R8 and did not run (R8).

R4. Append-only (planted B, no lock): `PYTHONPATH=$S/srcC python -B
planted_b.py $S/git-c`, where $S is /root/scratch/review-refcheck-b and
srcC is a copy of src/ at `52548be` (references.py `5d93ded1...`,
csrparse.py `86eb4387...`). Each case copies
kits/cdiscpilot01 (with the five sign-offs of this review) into a new
repository, commits it, makes the change and calls
`references.signoff_problems` and `references.log_problems`:

```text
B0 unchanged, committed: sign-off problems 0, log problems 0, signed 5, by role {'reviewer': 5}
B1 a new line inserted between two committed lines (not at the end): sign-off problems 0, log problems 0, signed 5, by role {'owner': 1, 'reviewer': 5}
B2 two committed lines swapped: sign-off problems 1, log problems 0, signed 5, by role {'reviewer': 5}
    kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit 4a5d8b4287 is moved; the file is append-only
B3 a committed line edited: sign-off problems 1, log problems 0, signed 5, by role {'reviewer': 5}
    kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit 3b19d71b00 is changed or removed (...); the file is append-only
B4 file deleted in one commit and added again, edited, in the next: sign-off problems 1, log problems 0, signed 5, by role {'reviewer': 5}
    kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit 3b19d71b00 is changed or removed (...); the file is append-only
B5 merge exit 1 (conflict expected: both appended at the end)
B5 two branches that both appended, merged with both lines: sign-off problems 0, log problems 0, signed 5, by role {'clinical-sme': 1, 'owner': 1, 'reviewer': 5}
B6 build.signoffs renamed to a new file, an earlier line edited, committed: sign-off problems 0, log problems 0, signed 5, by role {'reviewer': 5}
B7 history rewritten (amend of the commit that had the line): sign-off problems 0, log problems 0, signed 5, by role {'reviewer': 5}
B8 a committed line of the re-pin log edited: sign-off problems 0, log problems 1, signed 5, by role {'reviewer': 5}
    kits/cdiscpilot01/gold/references.log.jsonl: a line of commit d105ff029e is changed or removed (...); the file is append-only
```

(B6: kit.yaml's `signoffs: gold/signoffs.jsonl` changed to
`gold/signoffs2.jsonl`, `git mv` of the file, its first line edited, one
commit. The "(...)" stand for the first 60 characters of the line, which
the check prints.)

R5. The proof printed_counts (planted C, no lock): `PYTHONPATH=$S/srcC
python -B planted_c.py`, built like tests/unit/test_csr_method.py (`csr.judge` with
a decision record binding the cell's analysis, pattern `X.XXXX`):

```text
invented table: chisq 0.012588142242433998 fisher 0.01070166476218005
C1 display only (rule_choice of the decimals): ours '0.0126', CSR '0.013'; classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
C2 the reference's method is test.fisher.exact, in the registry: ours '0.0126', CSR '0.0107'; classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
C3 our own error: chi-square where the reference (and our SAP) has CMH: ours '0.5901', CSR '0.2727'; classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
```

(C1 and C2: the invented table [[3, 9, 12], [17, 11, 8]] of
test_csr_method.py. C3: the printed counts of week 8 of CSR Table 14-3.13,
seven categories by three arms, and the CSR's p-value of that week; ours
is `methods.chisq_p` of those counts.)

R6. The references part of `specfirst check` on the worktree, after the
five sign-offs (no lock: the five pages parsed and git read), with
`PYTHONPATH=$S/srcC`: `references.problems` for each output, then
`references.checks(root, "cdiscpilot01")`:

```text
references.problems Out14-3-01: []
references.problems Out14-3-03: []
references.problems Out14-3-05: []
references.problems Out14-3-11: []
references.problems Out14-3-13: []
references: 5 records for 5 outputs with a reference; 5 of them signed off at their present grid (sign-offs by role: reviewer 5; by a person's role: 0); pass
references.checks: True
```

R7. Scope (Windows git, Python):

```text
$ for f in standard/schemas standard/methods standard/catalog@{1,2,3} standard/houses/open-default@{1,2,3}; do git rev-parse ba9e1bb:$f 52548be:$f; done
standard/schemas 5103b93b... 5103b93b... same
standard/methods 795292bd... 795292bd... same
standard/catalog@1 a25d42c0... a25d42c0... same
standard/catalog@2 1a3dcc65... 1a3dcc65... same
standard/catalog@3 4e3a7bd1... 4e3a7bd1... same
standard/houses/open-default@1 7ac0f4fc... 7ac0f4fc... same
standard/houses/open-default@2 550cb664... 550cb664... same
standard/houses/open-default@3 c2f4f545... c2f4f545... same
$ git rev-parse 52548be:standard/accepted@1
9da4c739c0263deb601116626f8f25bc569ce599          (= the tree of accepted@1 in standard/versions.yaml)
$ git diff ba9e1bb 52548be -- PLAN.md | grep '^-' | grep -v '^---' | wc -l
0
$ (each piece of ADR-032's section "PLAN.md" searched, blanks normalized, in the added lines of PLAN.md, and removed)
found | | `method_not_in_registry` | The reference is made by a method, or a r
found | A text of an output (a title, a column label, a population line, a foo
found | Elements behind a `method_not_in_registry` are `no_gold` for scoring a
found | A kit with a delivered reference (ADR-032) holds one record per refere
found | signoffs.jsonl references.log.jsonl
left over: '- -'
$ git diff --check ba9e1bb 52548be; (a byte above 127, a CR or no final LF in any file of the diff)
(nothing)
```

("left over" is the two bullet marks of the two sentences.)

R8. Queued at 18:48 under the shared lock (`flock
/run/lock/specfirst-heavy.lock taskset -c 0-3 bash -c ...`): L1, `python
-m pytest tests/unit/test_references.py tests/unit/test_csr_method.py
tests/unit/test_kit.py -q -p no:cacheprovider`, and L2, A3 above. Not
run: at 19:06 the lock was still held by another session's job (29
minutes on) with 11 jobs waiting, and the batch was withdrawn before it
took the lock (its output is empty). This review ran no unit test and no
planted defect of tests/defects; it read them.

## Findings

### F1 (blocking): the proof `printed_counts` passes on differences that are not `method_not_in_registry`

Where: src/specfirst/machine/csr.py:341-403, `_printed_counts` (lines
392-403: one run of `proof["method"]` on the printed counts, shown with
the cell's own pattern, compared as text with ours and with the CSR's);
docs/decisions/ADR-032.md:210-219 (decision 8); the new row of PLAN.md
4.8.

What: the proof runs the one test the entry names, shows its p-value
with our pattern, and holds that this text is ours and is not the CSR's.
That shows neither the class ("a method, or a release of one, that the
registry has no option for") nor PLAN's proof ("gives our value and not
the reference's under every option of the registry"). Three planted
cases (run R5), each `classified == {cell: "method_not_in_registry"}` with
no problem:

- C1, display only: the CSR prints the same chi-square p-value with three
  decimals, we print it with four (`0.0126` against `0.013`, both
  `methods.chisq_p` of the same counts). The registry's test gives the
  reference's value at the reference's precision; the difference is a
  rule_choice of the decimals (`other_pattern`).
- C2, another method of the registry: the CSR prints Fisher's exact test
  (`0.0107`), we print chi-square (`0.0126`); the entry names
  `test.chisq`. `test.fisher.exact`, which the proof itself can run on the
  same counts, is never tried.
- C3, our own error, on the pilot's own printed counts: CSR Table
  14-3.13, week 8, seven categories in three arms; the CSR's p-value
  (0.2727) is the CMH test, which the registry has (`test.cmh`, strata the
  pooled site group). Had our grid shown Pearson's chi-square by mistake
  (`0.5901`), an entry naming `test.chisq` on rows r2 to r8 holds: the
  check would count our error apart as "no miss of a reader and no
  difference of data", and scoring would take it out (no_gold).

In the same function: the proof does not hold that `method` is the method
of the cell's analysis (`methodId`), nor that `rows` and `columns` are
the counts that analysis reads, so the counts can be held equal on part
of the table (two rows of seven) while a row that is not named differs (a
data difference). ADR-032's sentence "When the test gives the
reference's text the proof fails and says so: the method is in the
registry" is true only of the one named test, shown with our pattern.

Why blocking: a check that passes on the defect it claims to catch: in
C1 to C3 the reference's method is in the registry, and the proof says
it is not; such cells leave scoring and are counted as no miss of the
reader.

Fix (a sketch): hold the CSR's printed value, not our text (the test's
value with the CSR's own number of decimals, or `results.same` with the
printed value: equal means display, not method); run every table test of
the registry the printed counts admit (both of `TABLE_TESTS`, every value
of every option) and fail when any gives the CSR's value; require
`method` to be the method of the cell's analysis and `rows`/`columns` the
cells of the counts it reads; and, since a test whose inputs are not
printed (the strata of `test.cmh`) cannot be ruled out on printed counts,
require that no other alternative of the decisions the entry names gives
the CSR's text (an `other_build`), or have the class need the owner's
approval as a data_difference does. C1 to C3 as unit tests in
tests/unit/test_csr_method.py.

### F2 (blocking): renaming the sign-offs file, or the log, escapes the append-only check

Where: src/specfirst/machine/references.py:210-232 (`history`: `git
rev-list --full-history HEAD -- <path>`), 275-309 (`signoff_problems`)
and 312-333 (`log_problems`), the path being the one kit.yaml names now;
src/specfirst/kit.py:327-333, the parse of `build.signoffs` and
`build.reference_log` (any `.jsonl` file of our own under gold/).

What: the history is read for the path kit.yaml names today. One commit
that changes `signoffs: gold/signoffs.jsonl` to `gold/signoffs2.jsonl`,
moves the file with `git mv` and edits the first sign-off passes: 0
problems, 5 signed (run R4, case B6). The log is held the same way. A file
deleted and added again under its name is caught (B4); under another name
it is not. ADR-032, decision 7 ("every version of the file in git history
is still in the file") and the report (docs/reports/issue-39.md:107,
"It holds: a line changed, removed or moved after a commit that had it")
claim more than the code holds.

Why blocking: the issue asks that "a gate check holds that earlier lines
never change in git history"; after a rename an earlier line changes and
the check, and with it the gate issue-39, passes.

Fix: PLAN.md section 8 already names the two files (`signoffs.jsonl`,
`references.log.jsonl` under gold/): parse_kit can refuse any other
value of the two keys (a planted case in test_references.py); or the
check holds the history of every path the two keys have named in the
history of kit.yaml. Either way the report says it.

### F3 (note): "append-only" holds presence and order, not position

Case B1: a new line inserted between two committed lines passes. That is
what a merge of two branches that both appended needs (B5), and the issue
asks only that earlier lines never change; but "append-only" in ADR-032,
the kit's README and the report reads as "new lines at the end". Fix: say
"no earlier line changes, goes or moves; a new line may stand anywhere (a
merge puts one branch's lines among the other's)".

### F4 (note): the re-pin is not atomic and has no path to repair

Where: src/specfirst/machine/references.py:126-187, `lock` (lines
179-186: the block written, the kit parsed, then the log appended).

What: (1) kit.yaml is rewritten before the log is appended, with
`kits.parse_kit` in between. If the append does not happen, a second run
finds the records equal to the parse, logs nothing, and the check fails
for good on "the last line of references.log.jsonl for it is not the
record of kit.yaml"; no command repairs it. (2) A record of an output
whose `reference` was taken out of kit.yaml makes `load_kit` refuse the
kit ("is no output with a reference"), and `lock` starts with `load_kit`:
that record can be removed only by hand, against the block's header
("never by hand"). Neither happens on the pilot. Fix: write the log line
before the block (or both after both are computed); let `lock` read the
manifest without refusing a stale record.

### F5 (note): poppler is pinned by its upstream version only

The record holds "24.02.0"; the machine has poppler-utils
24.02.0-1ubuntu9.11 (run R1). A patched build of the same version that
reads a page otherwise moves the grid's hash (the check fails, as it
should) with the reason "the parser, poppler and the source are those of
the record", which is then not so. Fix: record the package's version
(`dpkg-query -W poppler-utils`) or the SHA-256 of the pdftotext binary,
or word the reason "nothing the record names moved".

### F6 (note; docs)

- docs/reports/issue-39.md:45 cites the record as "ADR-032, decision 5";
  it is decision 6 (decision 5 is the completeness of issue #43).
- docs/state/real.md:410 lists "format" among the parser's fields of a
  record; a record holds module, sha256 and poppler (the format is a
  field of the parsed grid, under its hash).
- docs/reports/issue-39.md, "Planted defects" and "The gates": still
  placeholders at `52548be`, to be filled from a run of D17 (this review
  could not run it: "What was not checked") and from the clean-clone
  gates. The uncommitted working copy seen at 19:05 fills "Planted
  defects" from the authors' run; not reviewed.
- The report's "What git history can and cannot hold" should name the
  rename (F2, until fixed) and the insertion (F3).
- kits/cdiscpilot01/README.md:113 says "`kit.yaml` ends with one reference
  record per output"; the block stands before `files:`, which stays the
  last key (as `kit lock` needs).

### F7 (note): `no_gold` for scoring has no code yet

PLAN.md 4.8 (the new sentence) and ADR-032, decision 8 say that elements
behind a method_not_in_registry are no_gold for scoring. Nothing in src
reads the classes of CSR cells for scoring (a search of src for
`method_not_in_registry` and `data_difference` finds csr.py, results.py
and gates.py only); the same holds for data_difference today, and
docs/state/real.md hands the point to the track score. It is no
acceptance point of the issue; noted so that the sentence is not read as
done.

## Answers to the questions of the brief

1. Items 1, 2 and 4, each held by a check that fails when it does not hold?
   - Item 1 (the record): yes. `parse_kit` refuses a record of another
     shape, a second record of an output and a record of an output without
     a reference; `references.problems`, run by `csr_comparison` before the
     cells count and by the gate's check "references", fails when the grid
     moved (naming the parser, poppler or source that moved) and when only
     the parser, poppler, source, page, table, file or module moved ("the
     sign-offs stand"); `checks` fails on an output with no record; `lock`
     refuses an empty or non-ASCII reason and a cache file that is not the
     pin, and logs one line per changed record; the last line of the log
     per output must be the record (tests/unit/test_references.py and D17,
     read; runs R3 and R6). The issue's invented example, my way (run R3, A1): a
     copy of csrparse.py whose parser moves the footnote markers of a
     p-value row label into the first cell when they stand apart by a
     blank. On the real pages Out14-3-01 goes from 37 to 39 texts in cells,
     Out14-3-03 and Out14-3-05 from 37 to 40; their grids' hashes move and
     the check says "reference grid of Out14-3-01 changed (grid
     bb796f877f7e -> 86f8d3b3c17a; parser 86eb4387f744 -> b5bb4ddf24d0);
     re-pin with `specfirst kit lock cdiscpilot01 --references --reason
     ...` and sign off"; the two other outputs get "the grid is unchanged:
     re-pin ...; the sign-offs stand". The completeness check of issue #43
     does not see such a move (the same words in another field): the grid's
     hash is what catches it. My first version of the plant split a word
     (the third p-value label of Table 14-3.01 has no blank before its
     markers) and was refused by completeness before any hash was
     compared. A comment changed in the parser (A2): all five "the grid is
     unchanged ... the sign-offs stand". The same plant end to end
     through `build.display_checks` (A3) was not run (R8).
   - Item 2 (the sign-offs): yes, but for F2. The shape (exact keys, JSON,
     every field a text), the role, the reference, append-only against the
     history and a sign-off of every record's present grid each fail on
     their planted case (unit tests and D17, read; run R4).
   - Item 4: `produced_by` is parsed and refused in another shape (unit
     test), and tests/unit/test_kit.py holds `{SAS, not stated}` for every
     reference output of the pilot, so taking one out fails the unit tests;
     the class and the proof go together both ways (exceptions file and
     `judge`); the class is counted apart in `Comparison.lines`. The proof
     itself passes where it should fail (F1).
2. The record. Recomputed (runs R1, R2): the PDF in the fetch cache and
   its copy in build/kits/cdiscpilot01 both have the SHA-256 kit.yaml pins
   and the five records name, `0cab016c...842d`; csrparse.py has
   `86eb4387...d84e` (no CR in the file; `parser_sha256()` gives the same);
   poppler 24.02.0; and the canonical JSON of each grid written by the check
   at `34eda90`, the bytes of the file without its final newline, and a parse
   of the cache's PDF made now all have the record's grid hash, five for
   five, the parse equal to the file. What change would move no hash: no
   byte of the PDF, of csrparse.py or of the parsed grid can change
   without one, and page and table are both in the record and in the grid.
   Not pinned: poppler's build (F5); Python and the environment pdftotext
   runs in (any effect on the parse moves the grid's hash); and the code
   that holds the grid against our build (`csr.compare`, the catalogue's
   rules), which is P2's reading of the record, not the record: its mapping
   is positional (line n with line n, column k with column k), so a change
   there shows as differences that need entries, and the gate pins the
   cells per output. The record also pins what was parsed, not that it was
   parsed right: a word in another field of the same page passes the
   completeness check (A1); only a sign-off holds that.
3. Append-only (run R4, scratch repositories with a copy of the kit
   folder). Caught: an edited line (B3), two lines swapped (B2), the file
   deleted in one commit and added again, edited, in the next (B4), an
   edited line of the log (B8), a shallow clone (unit test), and, by the
   same reading as B3 (not run apart), a merge whose result lacks a line
   one side had committed: that side's commit stays in the history
   `--full-history` lists. Passes: a merge of two branches that both
   appended (B5, intended); a new line put between earlier ones (B1, F3); a rename
   (B6, F2); a rewritten history (B7, an amend of the commit that had the
   line; a rebase and a force-push are the same). Git can hold every
   committed version of a path reachable from HEAD; it cannot hold an edit
   made before a line's first commit, a history rewritten and pushed (the
   old commits are gone from the clone), the versions a shallow clone
   dropped, and, as the code reads it, the versions under another path. CI
   checks out at depth 1 but runs only the unit tests, which build their
   own repositories; the gates run on a full clone
   (scripts/clean_clone_gate.sh: `git clone --no-local`, no depth). A line's role is a
   claim: whoever can commit can append "owner"; git names the committer,
   the check does not hold it (ADR-032 chose roles, not persons).
4. The sign-offs: the next section. The five grids are their pages; five
   lines appended.
5. The class and its proof: F1. It can pass for a rule_choice (C1, a
   difference of decimals; C2, another method of the registry) and for our
   own error (C3, on the pilot's printed counts). For a data_difference: a
   count that differs in a named cell fails it, as it should (unit test),
   but a count outside the named rows and columns is not seen. It fails
   rightly when the named test gives the CSR's text, when it gives neither
   text, when the cell shows more than one result, when the test cannot be
   run, and when the class and the proof do not go together (unit tests).
   "Every value of every option": `TABLE_TESTS` lists one value of one
   option for each test and a unit test holds that against the registry,
   so a second value fails until the proof runs it: that part holds.
6. Roles. `ROLES` is `owner`, `clinical-sme`, `reviewer`; any other value
   fails ("never a person"). A search of the added lines of the diff finds
   no person's name, e-mail or user path: "Jane Doe" appears in the tests
   as a planted wrong role, test@example.invalid in tests (as before this
   work), the repository's slug as in earlier reports. The CSR's source
   line, which holds a path of the original study's machine, is in the
   parsed grids under build/ only, not in the diff. My five lines name the
   role `reviewer` and no person.
7. Scope. Item 3 is not started (no change of harness/binding.py or of
   any engine pin; BACKLOG `i39.engine-cache` waits). PLAN.md: 19 lines
   added, none removed, and each added piece is ADR-032's text word for
   word (the row of section 4.8, the two sentences, the line and the
   paragraph of section 8), nothing else (run R7). standard/schemas,
   standard/methods, catalog@1 to @3 and open-default@1 to @3 have the same
   trees at `ba9e1bb` and `52548be`; standard/versions.yaml only gains the
   `accepted` block, whose tree `9da4c739` is that of standard/accepted@1
   at `52548be`. Every file of the diff is ASCII with LF and a final
   newline, and `git diff --check ba9e1bb 52548be` is clean.

## The five parsed grids against their pages, and the sign-offs

For each output: the image of its page made with `pdftoppm -png -r 110 -f
<page> -l <page>` from the pinned PDF in the fetch cache (read only) into
build/csr/cdiscpilot01/pages/ (ignored: `git check-ignore -v` names
.gitignore:20 `/build/`), read as an image; for the small print, crops of
the same page at 200 dpi (`-x -y -W -H`) into the same folder, also read as
images. The grid compared is build/csr/cdiscpilot01/<table>.json, whose
canonical JSON has the record's hash (run R2; a fresh parse of the cache's
PDF gives the same dict). Compared field by field: the page's header line
(protocol, page 1 of 1), the population line, every title line, every
column label with its count, the header of the row labels where there is
one, every row label in order, every cell in its column (an empty place
in the grid where the page prints nothing), every footnote to its end,
and the source line (program and time stamp). The grid does not keep the
indentation of the row labels, joins a footnote that wraps onto one line,
and reads a section heading that shares its line with the first row
(Table 14-3.13: the week and "n") as a heading line and a row: that is the
parser's documented form, not a difference of content.

| Output | CSR table, page | What the grid holds | Result |
| --- | --- | --- | --- |
| Out14-3-01 | 14-3.01, p. 49 | header 1 line, 2 titles, population, 3 columns with N, 3 section headings, 16 rows, 37 cells (11 empty places), 3 footnotes, source | the page, every field |
| Out14-3-03 | 14-3.03, p. 51 | the same shape: 2 titles, 3 columns, 3 headings, 16 rows, 37 cells, 3 footnotes, source | the page, every field |
| Out14-3-05 | 14-3.05, p. 53 | the same shape: 2 titles, 3 columns, 3 headings, 16 rows, 37 cells, 3 footnotes, source | the page, every field |
| Out14-3-11 | 14-3.11, p. 59 | 2 titles, population, 3 columns with N, 7 rows, 12 cells (9 empty places), 1 note, source | the page, every field |
| Out14-3-13 | 14-3.13, p. 61 | 2 titles, population, header of the row labels, 4 columns (3 with N, the p-value column without), 3 week headings, 24 rows, 75 cells (21 empty places), 1 footnote, source | the page, every field |

Details checked on the images that a text comparison could miss: in Table
14-3.01 the third p-value label has no blank before its footnote markers
and the grid's label has none, while 14-3.03 and 14-3.05 print the blank
and their grids keep it; each p-value, difference and interval stands in
the column the page prints it under (the dose response p-value under the
high dose only, the pairwise ones under the low and high dose); in Table
14-3.13 the three p-values stand on the "n" line of their week in the
p-value column, the zero cells print no percentage, and every count and
percentage of the 24 rows is the page's; the source line names the
program of each page (three programs over the five pages).

All five grids are their pages. One line each was appended to
kits/cdiscpilot01/gold/signoffs.jsonl (role `reviewer`, keys sorted,
ASCII, LF; the file was empty before; SHA-256 after:
`f3a0f4193703b1bb9690cb830d9296e67aea2aa515d496e851c7398e4fc3b386`):

| Reference | Grid (the record's, in full) |
| --- | --- |
| Out14-3-01 | `bb796f877f7ea1434f02e7c086cf5b3f2fa35f625cc8ad5404b68d7f6d333a09` |
| Out14-3-03 | `eab44485ab6d1e50d4b83a6485008c703f86639daffcbdd6e0691cf69b14b50c` |
| Out14-3-05 | `3622626110eced57a5f8cfc32d97933cd3e1055ec3db537bd572716603eab5af` |
| Out14-3-11 | `d08558c106ab4f94fd6ebd090b95a62731d1aec7089d7b3bb4427d1021af8659` |
| Out14-3-13 | `3417b204c4ce11e45645b674ab7faf28d51589b8f87128368ea735082a0e7b84` |

Each line's `compared` reads: "the parsed grid of CSR Table <table>
(header, titles, population line, column labels and counts, row labels
and cells, footnotes, source line) against an image of its page <page> of
the pinned CSR PDF (pdftoppm 24.02.0, -png -r 110), read as an image".

These sign-offs are of the grids as the parser of `86eb4387f744` gives
them. They do not depend on F1 to F7; a fix of F2 or F4 changes no grid,
and a change of csrparse.py asks for a re-pin and, if a grid moves, a new
sign-off.

## What was not checked

- The gate issue-39 as a whole, and its runs on clean clones (the authors
  run them after the review); no unit test at all: the three files of R8
  were queued and never had the lock; they were read.
- The whole `specfirst check cdiscpilot01` after the sign-offs, and the
  planted defects D17 (`SPECFIRST_STRICT=1 python -m pytest tests/defects
  -s -q -k D17`): queued for the shared lock at 18:25 and withdrawn at
  18:48 with 14 jobs waiting before them (both build or read the whole
  pilot; the authors run D17 for their report, whose section "Planted
  defects" waits on it, and D17 could not pass before the sign-offs
  existed: it reads their first line). The references part of the check
  ran without the lock (R6); the rest of the check does not read the one
  file this review changed. The check of `34eda90`
  (build/refcheck.check.log) failed only on the five missing sign-offs.
  The authors' uncommitted working copy of docs/reports/issue-39.md (seen
  at 19:05) reports a run of D15 to D17 after these five sign-offs, with
  3 passed; it is their run on the worktree with uncommitted changes, not
  reproduced here.
- `specfirst kit lock cdiscpilot01 --references` on the pilot: not run,
  since it rewrites a tracked file; it is held by its unit test with a
  monkeypatched parse, and the five records equal a parse made now (R2).
- Issue #43 (the texts, the catalogue, the completeness check) beyond what
  the record and the sign-offs need: reviewer A's part.
- A merge with a side that removed a line, a rebase and a force-push were
  reasoned from B3 and B7, not run apart.
- F1's fix: what a sound proof of the class must also rule out is
  sketched, not designed.
- Whether a person's sign-off should be asked before the merge: the
  owner's answer of 2026-12-07 settles that the reviewer's stand first.

## Signature

NOT SIGNED, for two blocking findings. F1: the proof `printed_counts`
holds for a difference of decimals, for another method of the registry
and for our own choice of the wrong method, so the class
`method_not_in_registry` can take a difference that is a rule_choice or
our error out of scoring. F2: a rename of `build.signoffs` (or of
`build.reference_log`) lets an earlier line change while the
append-only check and the gate issue-39 pass. Both fixes are local
(`csr._printed_counts`; the parse of the two keys in kit.py, or the history
read in references.py), each with planted cases; F3 to F7 are notes. The
rest of items 1, 2 and 4 holds: the five records are what a parse made
now gives, by every hash, the issue's invented example fails the check
with the message the issue asks for, earlier lines that change, move or go
under the same path fail, and PLAN.md and the standard change only as
ADR-032 says.

The five sign-offs stand independently of this verdict: each parsed grid
is its page (previous section), and the lines were appended for the grids
the records name.

2026-12-07, reviewer: a fresh context (role `reviewer`).

Verdict: NOT SIGNED
