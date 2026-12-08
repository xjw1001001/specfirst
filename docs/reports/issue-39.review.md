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

## Pass 2 (ce19e7d)

- Commits reviewed: `73289dd` (the findings of pass 1), `de7e578` (a
  population line; issue #43), the merges of main `154aa89`, `c53bedc` and
  `3ab771f`, and `ce19e7d` (the reports' runs), against `52548be` (pass 1);
  the whole work against main as merged, `git diff 9d41fad ce19e7d`. HEAD
  of `track/real` was `ce19e7d` throughout and the worktree was clean
  (`git status --short`: nothing).
- Reviewer: the same fresh context as pass 1 (reviewer B; issue #43 is
  reviewer A's).
- Date: 2026-12-08

### What was read

- The brief of pass 2 and the sections "How to run things" and "Output"
  of the brief of pass 1; my pass-1 section above.
- `git diff 52548be 73289dd` for references.py, csr.py, csrparse.py,
  build.py, kits/cdiscpilot01/kit.yaml, gold/references.log.jsonl,
  gold/signoffs.jsonl, tests/unit/test_csr_method.py,
  tests/unit/test_references.py and D17 of tests/defects/test_defects.py;
  ADR-032, decisions 6 to 8 and "Amendments after the review";
  docs/reports/issue-39.md in full; docs/state/real.md, "Handed over by
  issue #39"; kits/cdiscpilot01/README.md, its section on the CSR
  references; gates.py `_references` and `_method_class`.
- Line by line at `ce19e7d`: references.py in full; csr.py `judge`,
  `_printed_counts`, `_printed_value`, `_prints`, `_registry_method`;
  results.py `state`; methods.py `chisq_p` and `fisher_exact_p` (its
  refusal past `FISHER_MAX_TABLES`); kit.py, the parse of `build.signoffs`
  and `build.reference_log` and `_relative`; build.py `csr_against` and
  `catalogue_problem`; the two unit test files and D17.

SHA-256 at `ce19e7d` of the files the findings below quote (working tree,
LF, equal to the commit: the tree was clean):

| File | SHA-256 |
| --- | --- |
| src/specfirst/machine/references.py | `325cb27885a0bf9cab55df893a58f9f45624e5cce315301792a40cfe70432073` |
| src/specfirst/machine/csr.py | `97bd05f54aaa65b010ae0f29b688db459f6cfb44c708864fb12949f143931044` |
| src/specfirst/machine/csrparse.py | `d15e7bab7c46708eb15abd4364643c6596cb1c27025be91ce088a2d110d9ae2a` |
| src/specfirst/kit.py | `918e8477ad3b0d5ea0bda89ca61bb8b897140681489d304b03b0323b71a3419d` |
| src/specfirst/machine/build.py | `4f1de14d9185d26e0ad7a01290f4d9486c35d6bccee63741c375271cca419a8a` |
| tests/unit/test_csr_method.py | `94867d390c197ccf606191096bce3fb7cdfdaef766879ed757b1785892d6263d` |
| tests/unit/test_references.py | `5fa2c1d7d092d2375357d8427ccded7f08d0e7045fba7d5e32401d9f1fddad80` |
| tests/defects/test_defects.py | `587ae2a824204c01dc34600d09887f487a641d4a55912db0a3f80dd98fa306ce` |
| kits/cdiscpilot01/kit.yaml | `c5a30a3799017244c67e2ba78cd4dc364becb740ab78a2a04cc58888ba69479c` |
| kits/cdiscpilot01/gold/references.log.jsonl | `6aa0da06364edb0474aa35f5533b1dffb2d75af67313df41a60219a29fe5094a` |
| kits/cdiscpilot01/gold/signoffs.jsonl | `f3a0f4193703b1bb9690cb830d9296e67aea2aa515d496e851c7398e4fc3b386` |
| docs/decisions/ADR-032.md | `4e29d1be79cd1d42d19c1546a4102447e579ad5c26f224f5a5f09f1e12d3432d` |
| docs/reports/issue-39.md | `0047ffde9dcb41b362c5345127f412225bb8cc8dc0b748cb3a276c4216c10d5a` |
| docs/state/real.md | `e5570f5ef41f478294641baff21ebf878bdd042ff28c1ea5cae82413a2d1ff78` |

### What was run (rule R8)

Each WSL script starts `cd /mnt/d/trial_work/specfirst-real && .
scripts/env.sh && unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE` and is run
from Git Bash with `MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash -l
<script>`; the scripts are in the session's scratchpad, the scratch
repositories under /root/scratch/review-refcheck-b-2/git. No script ran
`eval "$(python -m specfirst.paths)"`; each printed `GIT_ variables after
env.sh: 0`. P2-R1 to P2-R4 import the worktree's own src at `ce19e7d`,
unchanged (`specfirst from
/mnt/d/trial_work/specfirst-real/src/specfirst`); the plants are in the
inputs (copies of the kit, invented tables), never in the code or the
worktree. They took no lock: no build and no test suite (P2-R1 parses the
five pages, as R1 and R2 of pass 1 did); P2-R2 and P2-R3 ran under `nice
-n 10 taskset -c 4-7`, off the cores of the heavy lock.

P2-R1. The records against a parse made now, the pass-1 sign-offs and the
log (`s0_records.sh`; the table above is its first lines):

```text
parser_sha256() d15e7bab7c46708eb15abd4364643c6596cb1c27025be91ce088a2d110d9ae2a poppler_version() 24.02.0
Out14-3-01: fresh parse bb796f877f7ea143; record bb796f877f7ea143; pass-1 signed bb796f877f7ea143; signoffs.jsonl ['bb796f877f7ea143']; all equal True; record parser d15e7bab7c46 poppler 24.02.0 source 0cab016c76ab; problems []
Out14-3-03: fresh parse eab44485ab6d1e50; record eab44485ab6d1e50; pass-1 signed eab44485ab6d1e50; signoffs.jsonl ['eab44485ab6d1e50']; all equal True; record parser d15e7bab7c46 poppler 24.02.0 source 0cab016c76ab; problems []
Out14-3-05: fresh parse 3622626110eced57; record 3622626110eced57; pass-1 signed 3622626110eced57; signoffs.jsonl ['3622626110eced57']; all equal True; record parser d15e7bab7c46 poppler 24.02.0 source 0cab016c76ab; problems []
Out14-3-11: fresh parse d08558c106ab4f94; record d08558c106ab4f94; pass-1 signed d08558c106ab4f94; signoffs.jsonl ['d08558c106ab4f94']; all equal True; record parser d15e7bab7c46 poppler 24.02.0 source 0cab016c76ab; problems []
Out14-3-13: fresh parse 3417b204c4ce11e4; record 3417b204c4ce11e4; pass-1 signed 3417b204c4ce11e4; signoffs.jsonl ['3417b204c4ce11e4']; all equal True; record parser d15e7bab7c46 poppler 24.02.0 source 0cab016c76ab; problems []
references: 5 records for 5 outputs with a reference; 5 of them signed off at their present grid (sign-offs by role: reviewer 5; by a person's role: 0); pass
references.checks: True
log lines 10
  Out14-3-01: was == line 1's now: True; grid unchanged: True; only parser.sha256 moved: True (86eb4387f744 -> d15e7bab7c46); now == record: True; reason 139 chars
  Out14-3-03: was == line 2's now: True; grid unchanged: True; only parser.sha256 moved: True (86eb4387f744 -> d15e7bab7c46); now == record: True; reason 139 chars
  Out14-3-05: was == line 3's now: True; grid unchanged: True; only parser.sha256 moved: True (86eb4387f744 -> d15e7bab7c46); now == record: True; reason 139 chars
  Out14-3-11: was == line 4's now: True; grid unchanged: True; only parser.sha256 moved: True (86eb4387f744 -> d15e7bab7c46); now == record: True; reason 139 chars
  Out14-3-13: was == line 5's now: True; grid unchanged: True; only parser.sha256 moved: True (86eb4387f744 -> d15e7bab7c46); now == record: True; reason 139 chars
first five: was null: True
```

("all equal" compares the full 64 digits: the fresh parse of the cache's
PDF, the record of kit.yaml, the grid of my pass-1 table above and the one
sign-off line of the output. The reason of lines 6 to 10, read in full:
csrparse.py changed for issue #43's F7, a message of the completeness
check, and the parse is the same. `git log --oneline --
kits/cdiscpilot01/gold/signoffs.jsonl` (Windows git): `34eda90`, the empty
file, and `73289dd`, my five lines; nothing since.)

P2-R2. The proof `printed_counts`, planted (`p_counts.py`: `csr.judge` as
tests/unit/test_csr_method.py calls it, a decision record binding the
cell's analysis, the analysis's ARS method "Method registry: <name>",
pattern `X.XXXX`; the grid's counts and the CSR's are the same; the exact
test is wrapped only to time it and log a refusal):

```text
P1 analysis made by test.chisq, CSR's p-value is CMH (pass-1 C3): ours '0.5901', CSR '0.2727'; classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
   fisher on the week-8 counts: ('refused', 'test.fisher.exact: more than 10000000 tables to sum; the method does not approximate', 8.6)
P1' (authors' case) analysis made by test.cmh: ours '0.5901', CSR '0.2727'; classified {}; problems ["cell:Out1/r2/c4: ours '0.5901', CSR '0.2727': the proof does not hold: the cell's analysis A_Chi is made by test.cmh, not test.chisq"]
P2 values: chisq 3 arms 0.012588142242433998, fisher 3 arms 0.01070166476218005, chisq c1+c3 0.003288614303847933
P2 CSR = test.chisq on columns c1 and c3 only: ours '0.0126', CSR '0.0033'; classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
P2b values: chisq 3 rows 0.009846130662732678, chisq rows r2+r3 0.012588142242433998
P2b CSR = test.chisq without row r4: ours '0.0098', CSR '0.0126'; classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
P3 CSR = Fisher (registry), the exact test refused: ours '0.0126', CSR '0.0107'; classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
P3' the same, the exact test not refused (authors' C2): ours '0.0126', CSR '0.0107'; classified {}; problems ["cell:Out1/r2/c4: ours '0.0126', CSR '0.0107': the proof does not hold: test.fisher.exact on the CSR's own printed counts gives 0.01070166476218005, wh"]
P4 CSR = '<statistic> (<p at 3 decimals>)': ours '0.0126', CSR '8.75 (0.013)'; classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
P4' CSR = '<p at 3 decimals>' alone (authors' C1): ours '0.0126', CSR '0.013'; classified {}; problems ["cell:Out1/r2/c4: ours '0.0126', CSR '0.013': the proof does not hold: test.chisq on the CSR's own printed counts gives 0.012588142242433998, which the"]
P5 a named row of zeros, our raw a number: ours '0.5000', CSR '0.0200'; judge raised TypeError: must be real number, not NoneType
```

(P1 is pass 1's C3 as written: the printed counts of week 8 of CSR Table
14-3.13, seven categories by three arms, our analysis made by
`test.chisq`, and the CSR's p-value of that week, which is the CMH test
the registry has. P1' is the case the unit tests hold under that name.
P2: the invented 2 x 3 table of test_csr_method.py, the CSR's p-value
`test.chisq` of the first and the third arm. P2b: the same table with a
third row of counts that the CSR's test leaves out. P3:
`FISHER_MAX_TABLES` set to 10 for the judge only, as
tests/unit/test_csr_method.py sets it for the named test; the CSR prints
Fisher's value, computed beforehand at the real limit. P4: the CSR's cell
prints a statistic, then our chi-square p-value at three decimals. P5:
rows r2 and r3 named, r3 all zero.)

P2-R3. The history check, planted in scratch repositories that hold a
copy of kits/cdiscpilot01 with the five sign-offs (`p_history.py`; git
2.43.0; every git call with `references.git_environment`):

```text
H0 unchanged, committed: sign-off problems 0, signed 5, by role {'reviewer': 5}
H1 the source repository itself: sign-off problems 1, signed 5, by role {'reviewer': 5}
      kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit cd107128a2 is changed or removed (...); the file is ap
   full clone: shallow false, commits 2, git show <first commit>:kits/cdiscpilot01/gold/signoffs.jsonl exit 0
H1 full clone, remote gone: sign-off problems 1, signed 5, by role {'reviewer': 5}
      kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit cd107128a2 is changed or removed (...); the file is ap
   partial clone: shallow false, commits 2, git show <first commit>:kits/cdiscpilot01/gold/signoffs.jsonl exit 128
H1 partial clone, remote gone: sign-off problems 0, signed 5, by role {'reviewer': 5}
H1b the source repository itself: sign-off problems 1, signed 5, by role {'reviewer': 5}
      kit.yaml of commit 24ca018094 names gold/signoffs.jsonl as the sign-offs (build.signoffs), kit.yaml now gold/signed.jsonl: an append-only file never moves, which would st
H1b partial clone, remote gone: sign-off problems 0, signed 5, by role {'reviewer': 5}
H3 moved away, edited, moved back (three commits): sign-off problems 2, signed 5, by role {'reviewer': 5}
      kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit 68a196c033 is changed or removed (...); the file is ap
      kit.yaml of commit b5a43d9c82 names gold/signed.jsonl as the sign-offs (build.signoffs), kit.yaml now gold/signoffs.jsonl: an append-only file never moves, which would st
   parents of HEAD: 2
H4 merge (ours) that leaves out the side's committed line: sign-off problems 1, signed 5, by role {'clinical-sme': 1, 'reviewer': 5}
      kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit e4a9210baf is changed or removed (...); the file is ap
   parents of HEAD: 2
H4 merge (resolved) that leaves out the side's committed line: sign-off problems 1, signed 5, by role {'clinical-sme': 1, 'reviewer': 5}
      kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit e4a9210baf is changed or removed (...); the file is ap
```

(H1: the source repository has two commits, the second edits the first
sign-off; it is cloned with `git clone --no-local` and with `--no-local
--filter=blob:none` (the source with `uploadpack.allowFilter`), then each
clone's `origin` is pointed at a folder that does not exist. H1b: one
commit renames the file, names the new path in kit.yaml and edits the
first line; the same partial clone. H3: three commits: kit.yaml names
gold/signed.jsonl, with `git mv`; the first line edited there; kit.yaml
and the file moved back. H4: a side branch appends an owner's line, main
an SME's line; merged with `-s ours`, and merged with the conflict
resolved without the side's line. "(...)" stands for the first 60
characters of the line, which the check prints: my own sign-off text, no
word of the CSR. The first run of this script also had a case H2 that did
not test what it meant to (the edit was never in a commit); P2-R4 is that
case done right.)

P2-R4. A replace ref (`p_history_h2.py`): the first commit replaced
(`git replace <first> <the same commit with the first line edited>`), the
edit committed on top (`--allow-empty`: the index already equals the
replaced HEAD), then cloned with `git clone --no-local`:

```text
   commits listed for the path: ['72c66b8b89c96162f6b0091dd3c963fe63a6a3b9']
H2 edit committed on top of `git replace <first> <first with the edit>`: sign-off problems 0, signed 5, by role {'reviewer': 5}
   clone: replace refs none
H2 a clone of it (replace refs are not cloned): sign-off problems 1, signed 5, by role {'reviewer': 5}
      kits/cdiscpilot01/gold/signoffs.jsonl: a line of commit 72c66b8b89 is changed or removed (...); the file is ap
```

P2-R5. Scope (Windows git):

```text
$ for f in standard/schemas standard/methods standard/catalog@{1,2,3} standard/houses/open-default@{1,2,3}; do git rev-parse 52548be:$f ce19e7d:$f; done
standard/schemas 5103b93b 5103b93b same
standard/methods 795292bd 795292bd same
standard/catalog@1 a25d42c0 a25d42c0 same
standard/catalog@2 1a3dcc65 1a3dcc65 same
standard/catalog@3 4e3a7bd1 4e3a7bd1 same
standard/houses/open-default@1 7ac0f4fc 7ac0f4fc same
standard/houses/open-default@2 550cb664 550cb664 same
standard/houses/open-default@3 c2f4f545 c2f4f545 same
$ git rev-parse ce19e7d:standard/accepted@1
4ddaefd9a00c26238c971853604c6caa97dea2b9   (= standard/versions.yaml:57, versions.PINNED, tests/unit/test_versions.py:248)
$ git diff 52548be ce19e7d -- PLAN.md   (the removed and added lines)
-  arm, another dose, another N, another analysis set, another method or
-  another number is never accepted.
+  arm, dose, N or number, another analysis set or method the
+  catalogue's vocabularies name, and a negation more or less, are never
+  accepted. A word the vocabularies do not name is not read: the
+  catalogue says so, and a wording it lacks is added in a new version of
+  it.
$ git diff --check 9d41fad ce19e7d
(nothing)
$ (the added lines of 73289dd, de7e578 and ce19e7d searched for an e-mail address or a user folder)
73289dd: /root/... paths of the WSL root in the two review files, test@example.invalid in the tests; de7e578: none; ce19e7d: none
```

(The PLAN.md change is ADR-032's amended sentence, "Amendments after the
review", reviewer A's part. `git diff --check 52548be ce19e7d` names a
blank line at the end of src/specfirst/harness/answers.py and of
apigate.py, which came with main's read-2c, not with this work.)

P2-R6. The two unit test files and D17 under the shared lock (`flock
/run/lock/specfirst-heavy.lock taskset -c 0-3 bash -c ...`: `python -m
pytest tests/unit/test_csr_method.py tests/unit/test_references.py -q -p
no:cacheprovider`, then `SPECFIRST_STRICT=1 python -m pytest tests/defects
-s -q -p no:cacheprovider -k D17`): queued at 14:56:41 UTC behind five
jobs (one clean-clone gate running, four waiting, the oldest for two and
a half hours) and withdrawn at 15:05:31 before it took the lock (its
output has no "lock taken" line). This pass ran no unit test and no
planted defect of tests/defects; the authors' run of both at `3ab771f` is
in docs/reports/issue-39.md, "Planted defects", and `ce19e7d` changes no
code. The planted cases above call the code directly.

### The findings of pass 1

- F1 (blocking): open. C1 and C2 are closed: the proof now refuses a
  value of either test of `TABLE_TESTS` at the CSR's own decimals (P4' and
  P3' above are the unit tests' cases, and fail as they should). The tie
  to the cell's analysis (B2) and to our raw result holds the proof to our
  build, and that closes the case where an entry names another test than
  the cell's (P1'). It does not close C3 as pass 1 wrote it: our analysis
  is made by `test.chisq` by our own error, while the reference (and the
  SAP) use `test.cmh`, a method of the registry whose strata the page
  does not print. Then the test is the cell's own (that is the error),
  our counts are the printed ones, chi-square on them is our raw value and
  our text, and neither test gives the CSR's value: the proof holds and
  the class takes our error out of scoring (P1, on the pilot's own printed
  counts of Table 14-3.13). The case the brief and the report call C3
  (tests/unit/test_csr_method.py:103, `{"method": "test.cmh"}`) is P1',
  the cell's analysis made by CMH; docs/reports/issue-39.md, "The class
  method_not_in_registry" ("the three cases of the review, F1, are among
  them"), is not so for C3. PLAN.md's proof ("gives our value and not the
  reference's under every option of the registry") and ADR-032, decision
  8 ("When one is, the proof fails and says so: the method is in the
  registry") claim more than two tests on the printed counts can show
  when the registry has a method for the cell that cannot be run on them.
  Fix (a sketch, as in pass 1): a method of the registry that the page's
  counts cannot run (`test.cmh`, a model) cannot be ruled out by this
  proof, so either the proof also requires that no other alternative of
  the decision that chose the cell's method gives the CSR's text (an other
  build; `_other_build` already runs an analysis that differs only in its
  options), or an entry of this class needs the owner's approval, or the
  class is refused for a cell whose method decision has another
  alternative in the registry; and the report's sentence corrected. P1
  as a unit test.
- F2 (blocking): closed for what it found. `moved_problems` holds that
  every committed kit.yaml names the file where kit.yaml names it now
  (the unit test `test_an_append_only_file_never_moves` and D17's plant,
  read; H1b on the source repository and H3, a move away and back with an
  edit in between, are caught). Two other ways around the history are F12
  and F13, notes.
- F3 (note): closed. ADR-032 decision 7, the report, the kit's README and
  the state file all say that no earlier line changes, goes or moves and
  that a new line may stand anywhere.
- F4 (note): closed. `lock` parses the new kit.yaml, appends the log, then
  writes kit.yaml; a stop between the two leaves a log line that kit.yaml
  does not hold, which the check names and a lock run again mends (it logs
  the line again and writes the record); a record of an output without a
  reference is dropped through `_for_lock`, with a line whose `now` is
  null, which `log_problems` accepts. Read, with the two new unit tests.
- F5 (note): closed. The message of a moved grid behind the same record
  says that nothing the record names moved (the parser's file, poppler's
  version and the source are the record's), which is true of a patched
  build of the same version; decision 6 states the limit.
- F6 (note): closed. The report cites the record as decision 6; the state
  file says the format is a field of the grid; the README says the block
  stands before `files:`, which stays the last key; "What git history can
  and cannot hold" names the rename and the insertion; "Planted defects"
  is filled from the authors' run at `3ab771f` (`ce19e7d` changes no
  code). "The gates" waits on the clean-clone gates of the final commit,
  as the report says.
- F7 (note): closed. The state file says that no code reads the classes
  of CSR cells for scoring yet, as for `data_difference`, and hands it to
  the track score.

### New findings

#### F8 (blocking): the proof tries the two tests only on the cells our analysis reads

Where: src/specfirst/machine/csr.py:389-438 (`_printed_counts`: one table,
the named rows by the named columns, which must give our raw result).

What: the CSR's p-value can be a test of the registry on other cells of
the same printed table: two of the three arms (a pairwise comparison),
the table without a category the page prints (a "missing" row), or with
one our analysis leaves out. The proof runs `test.chisq` and
`test.fisher.exact` on the one table our analysis reads, finds neither is
the CSR's value, and holds. P2: the CSR prints chi-square of arms 1 and
3, ours is chi-square of the three arms: classified
`method_not_in_registry`, no problem. P2b: the CSR's chi-square leaves out
a printed row: the same. In both the reference is made by a method the
registry has, on another comparison or another set of categories: a
rule_choice (a decision of what is compared) or our error, not the
class. Nor can the proof see a test on counts the page does not print (a
population or a visit other than the printed counts'), which is F1's
limit again.

Why blocking: a check that passes on the defect it claims to catch
(decision 8: when a test of the registry gives the reference's value,
"the proof fails and says so"), and the class takes the cell out of
scoring.

Fix (a sketch): run both tests on the tables the registry's decisions can
make of the printed rows and columns (each pair of columns, the table
without each row, and with each printed row the analysis leaves out) and
fail when any gives the CSR's value; or require the owner's approval of
an entry of this class (F1). P2 and P2b as unit tests.

#### F9 (blocking): a test that cannot be run counts as "not the CSR's value"

Where: src/specfirst/machine/csr.py:410-418 (a `MethodError` of a test
other than the named one sets its value to None) and 433-437 (a None value
is skipped).

What: `methods.fisher_exact_p` refuses a table with more than
`FISHER_MAX_TABLES` (10,000,000) tables to sum. The proof then cannot
tell whether Fisher's exact test gives the CSR's value, and holds as if
it did not. On the pilot's own counts of week 8 of Table 14-3.13 the
exact test refuses (P2-R2: 8.6 s, "more than 10000000 tables to sum"), so
on the pilot's categorical table, the kind of table this proof is made
for, the Fisher half of the proof never runs: a CSR p-value made by
Fisher's exact test (a method of the registry) would pass as
`method_not_in_registry` with an entry naming `test.chisq`. P3 shows it
on the invented table with the limit lowered, as the unit tests lower it
for the named test: classified, no problem; P3', the same with the test
run, fails as it should.

Why blocking: as F8; it is pass-1 C2 again, on tables of the pilot's
size.

Fix: a test of `TABLE_TESTS` that cannot be run on the printed counts
fails the proof ("cannot rule out test.fisher.exact on these counts"), as
the named test already does. P3 as a unit test.

#### F10 (note): the CSR's p-value is the first number of its text

Where: src/specfirst/machine/csr.py:441-447 (`_printed_value`:
`_PRINTED.search`, the first number).

What: a CSR cell that prints another number before its p-value (a
statistic, or a footnote marker in brackets before the value) is read as
that number, and the decimals check (C1) is bypassed: P4 holds with the
CSR's p-value equal to ours at three decimals; P4', the p-value alone,
fails as it should. Our cell must show one result; the CSR's text is not
held to one. The pilot has no such cell. Fix: refuse a CSR text that is
not one number with an optional bound (and say so), or read every number
of it and fail when any is a test's value.

#### F11 (note): a named row or column of zeros stops the check with a TypeError

Where: src/specfirst/machine/csr.py:419-421 (`math.isclose(values[name],
raw, ...)`), with `methods.chisq_p` giving None for a table that has fewer
than two rows or columns once the empty ones go.

What: P5: an entry naming two rows, one all zero, with our raw result a
number: `judge` raises `TypeError: must be real number, not NoneType`
instead of reporting that the proof does not hold. It fails closed (the
check stops), on an entry that is wrong anyway. Fix: a None value of the
named test is a reason ("the named cells are no table the test reads").

#### F12 (note): an unreadable version counts as a deletion

Where: src/specfirst/machine/references.py:278-285 (`_versions`: any
failure of `git show <commit>:<path>` is read as a commit that deleted the
file, text "") and 301-305 (`moved_problems` then reads no kit.yaml).

What: in a partial clone (`--filter=blob:none`) whose promisor remote
cannot be reached, the blobs of earlier versions are not there, `git
show` fails (exit 128), each such version counts as empty, and the check
passes on an edited earlier line (H1) and on the rename F2 is about
(H1b), while the same history in a full clone fails (H1, full). The
docstring of `history` says "None when git cannot say". No gate meets it:
the clean-clone gates clone in full, and CI's checkout at depth 1 is
shallow, which fails closed. Fix: tell a deleted path from a missing
object (`git ls-tree <commit> -- <path>`, then any failure of `git show`
is None), or treat a repository with `extensions.partialClone` as one
that cannot give its history; the report's "It cannot hold" may name it.

#### F13 (note): replace refs are honoured

Where: src/specfirst/machine/references.py:251-254 (`git_environment`)
and 265-285 (`_versions`).

What: `git rev-list` and `git show` follow `refs/replace/` (and a grafts
file). A local `git replace` of the commit that brought a line, with the
edit committed on top, passes the check in that repository; a clone does
not carry replace refs and fails it (P2-R4). It is a rewritten history in
another form, which the report already says the check cannot hold, except
that HEAD's commit stays the same. Fix: `GIT_NO_REPLACE_OBJECTS=1` in
`git_environment`.

### Answers to the brief of pass 2 (reviewer B)

- F1 of pass 1: the proof's method is now the registry method of the
  cell's analysis (B2: `_registry_method` reads the description "Method
  registry: <id>" of the analysis's ARS method; `judge` takes
  `ars_methods`; `build.csr_against` passes `event.methods`, build.py:544);
  the counts are the printed ones; the named test is our raw value to
  1e-9 and our text; and no test of `TABLE_TESTS` gives the CSR's value at
  its decimals (`results.state`, a bound read as such). C1 and C2 are
  closed, C3 is not (F1 above). Cases that pass and are not the class:
  F8 (another comparison or another set of categories, by a test of the
  registry), F9 (Fisher's exact test, refused on tables of the pilot's
  size), F10 (a CSR text with another number first); F11 stops the check.
- F2 of pass 1: `moved_problems` holds it (closed). What else gets around
  the history check: a partial clone without its remote (F12), a replace
  ref or a grafts file (F13), and, as pass 1 said, a history rewritten and
  pushed, an edit before a line's first commit, and a shallow clone (which
  fails). A merge that drops a side's committed line is caught, with `-s
  ours` too (H4); a move away and back is caught (H3).
- F3 and F6, F4, F5, F7: closed.
- The sign-offs: each grid hash in the block `references` of kit.yaml is
  the one I signed in pass 1, in full, and a parse of the cache's PDF made
  now gives it (P2-R1). The re-lock's five lines of
  gold/references.log.jsonl each have `was` equal to the first record of
  the output (parser `86eb4387f744`) and `now` equal to the record of
  kit.yaml (parser `d15e7bab7c46`, the SHA-256 of csrparse.py at
  `ce19e7d`): the grid unchanged, only `parser.sha256` moved, and the
  reason given. My five lines of gold/signoffs.jsonl are unchanged (the
  file's SHA-256 is the one pass 1 recorded after them, `f3a0f419...b386`).
  No grid changed, so no new sign-off is needed, and none was added: this
  pass changes no tracked file but this one.

### What was not checked (pass 2)

- The gate issue-39 as a whole and its clean-clone runs (the authors'
  runs after the review); no unit test and no planted defect ran in this
  pass (P2-R6 was withdrawn from the lock queue): tests/unit/test_csr_method.py,
  tests/unit/test_references.py and D17 were read, and the authors' run
  at `3ab771f` (2312 passed; D15 to D17, 3 passed) is in
  docs/reports/issue-39.md; A3 of pass 1, the plant end to end through
  `build.display_checks`.
- Reviewer A's part (issue #43): the catalogue, the texts, the parser's
  completeness; csrparse.py's change was read only as far as the record
  depends on it (the five grids are the same).
- The fixes of F1 and F8: what the proof must also rule out is sketched,
  not designed; whether the registry has a decision for the comparison
  (all arms or a pair) or for a category left out was not looked up.

### Signature (pass 2)

NOT SIGNED, for three blocking findings, all in the proof
`printed_counts` of the class `method_not_in_registry` (issue #39, item
4). F1 stays open for its case C3: our own choice of chi-square where the
reference made the CMH test of the registry passes as a method outside
the registry. F8: a test of the registry on another comparison or on
another set of the printed categories passes too. F9: Fisher's exact
test, which refuses tables of the pilot's size, is then never ruled out.
In each the class takes a rule_choice or our error out of scoring. Items
1 and 2 hold: the five records are a parse made now, by every hash; the
re-lock left the grids, and my sign-offs of them, as they were; the
rename of an append-only file now fails; F12 and F13 are notes on ways
around the history that no gate meets. F3 to F7 are closed.

2026-12-08, reviewer: a fresh context (role `reviewer`).

Verdict: NOT SIGNED
