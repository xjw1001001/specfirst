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

## Pass 3 (bcc2e6e)

- Commit reviewed: `bcc2e6e` (the fixes of pass 2), against `ce19e7d`
  (pass 2): `git diff --stat ce19e7d bcc2e6e`, 12 files, 889 insertions,
  62 deletions (475 of the insertions are the pass-2 section of this
  file, appended with no line of passes 1 and 2 changed). HEAD of
  `track/real` was `bcc2e6e` when this pass began; `319dcae` (issue #43,
  committed during the pass; it changes csr.py by 5 lines and
  docs/state/real.md) is not reviewed here.
- Reviewer: a fresh context (reviewer B of the brief of pass 3). Passes 1
  and 2 above are another reviewer's; I read them as such.
- Date: 2026-12-08
- The worktree: clean at the start but for reviewer A's file. While my
  first batch waited for the lock, the coordinator reported uncommitted
  issue #43 edits in the worktree (accepted.py, `judge_texts` of csr.py,
  standard/accepted@1/, standard/BACKLOG.yaml, test_accepted.py,
  test_csr_texts.py). Before the batch took the lock its scripts were
  switched to an export of the commit (`git archive bcc2e6e`, Windows git,
  into /root/scratch/review-refcheck-b-3/export; csr.py, references.py,
  build.py, accepted.py and the two unit test files have their SHA-256 at
  `bcc2e6e`). No run of this pass read the worktree's code; the code I read
  by hand was read before those edits, and `git diff ce19e7d bcc2e6e`.
  Those files were not read or touched.

### What was read (pass 3)

- The brief of pass 3; the sections "How to run things", "Additions to
  'How to run things'" and "Output" of the briefs of passes 1 and 2;
  passes 1 and 2 of this file; the authors' run of 11:28 to 11:30
  (round5.out: ruff clean, 292 passed, D9, D11, D15, D16, D17: 5 passed).
- `git diff ce19e7d bcc2e6e` in full. Line by line at `bcc2e6e`: csr.py
  `judge`, `_printed_counts`, `MAX_SUB_TABLES`, `_sub_tables`,
  `_printed_value`, `_prints`, `_registry_method`, `text_sha256`;
  references.py `git_environment`, `history`, `_versions`,
  `moved_problems`, `append_only_problems`, `read_jsonl`,
  `signoff_problems`, `_cell_signoff_problems`, `cell_signoffs`,
  `log_problems`, `checks`; build.py `csr_comparison`, `csr_against`,
  `check`; methods.py `_reduced`, `chisq_p`, `fisher_exact_p`, `cmh_p`;
  paths.py `git_env`; registry.py `load`; the entries `test.*` of
  standard/methods/registry.json; tests/unit/test_csr_method.py and
  test_references.py; ADR-032 decisions 6 to 8, "What needs the owner",
  "The owner's answers", "Amendments after the second review pass";
  docs/reports/issue-39.md ("What git history can and cannot hold", "The
  class method_not_in_registry"); docs/state/real.md (the class);
  kits/cdiscpilot01/README.md (the references); the CLAUDE.md gotcha;
  lesson 115; .github/workflows/ci.yml (the two checkouts);
  scripts/clean_clone_gate.sh (its clone); the classes of
  kits/cdiscpilot01/gold/exceptions.yaml (146 reference_error, 49
  rule_choice, none of the class).

SHA-256 at `bcc2e6e` (`git show bcc2e6e:<file> | sha256sum`):

| File | SHA-256 |
| --- | --- |
| src/specfirst/machine/csr.py | `4daad429b2abb1f694ff85c3b894a6a47fa89b04ae603381d39cde7a2dd66f00` |
| src/specfirst/machine/references.py | `0e88a88d3992b43977f9645150b9a232e3854d63fff9c3eda2340ad9e3fb9b4c` |
| src/specfirst/machine/build.py | `3c4d5231671f476e558de162ed5537cefd19ed6f8be55d77bf6449c8a3aea0d6` |
| tests/unit/test_csr_method.py | `61ec21f5732292fab7314d43ce44a0932cd861529e2f2aa3b71db29c4de02697` |
| tests/unit/test_references.py | `0181eb6c9abc035512459b4d4c2863714607eb0ebd00e831f699007c5c301ff5` |
| kits/cdiscpilot01/kit.yaml | `c5a30a3799017244c67e2ba78cd4dc364becb740ab78a2a04cc58888ba69479c` |
| kits/cdiscpilot01/gold/references.log.jsonl | `6aa0da06364edb0474aa35f5533b1dffb2d75af67313df41a60219a29fe5094a` |
| kits/cdiscpilot01/gold/signoffs.jsonl | `f3a0f4193703b1bb9690cb830d9296e67aea2aa515d496e851c7398e4fc3b386` |
| docs/decisions/ADR-032.md | `c12d13ed0372785aa901cf8117555367ca06f1b76c73944a16b75c0441b96b69` |
| docs/reports/issue-39.md | `0eede96c5b08fb01a6ff95d0354b22f0284298e52d3e3eecb45da28670add37c` |
| docs/state/real.md | `e089b97e0f5200f3deef0663cdc4832ef77add84a4ceb9107da8370b3ddcbcd5` |
| kits/cdiscpilot01/README.md | `b0ff32e67f1e6948bbfc0b61fdf78cda0288f8189e334cb99560156ea3cab94b` |
| CLAUDE.md | `cfeb9a2c0e253e01caccc7c0d2722f19ecd9de4edc889352e684947af183d378` |
| docs/lessons.md | `cd243b1a48a09c5fc78c89c5ef9f41be0ad967838873a77283e2ddddf13ebcd3` |

### What was run (rule R8, pass 3)

The WSL scripts are in /root/scratch/review-refcheck-b-3 (proof.py,
hist.py, plant.py, plants.sh, inner.sh, run.sh; inner2.sh and run2.sh for
the second batch). Each batch is run from Git Bash as `MSYS_NO_PATHCONV=1
wsl -d Ubuntu-24.04 -- bash -l run.sh`, which starts `cd
/mnt/d/trial_work/specfirst-real && . scripts/env.sh && unset GIT_DIR
GIT_WORK_TREE GIT_INDEX_FILE`, prints `GIT_ variables after env.sh: 0`,
and runs everything else as one job under `flock
/run/lock/specfirst-heavy.lock taskset -c 0-3 bash inner.sh`, with
`PYTHONDONTWRITEBYTECODE=1`. No script ran `eval "$(python -m
specfirst.paths)"`. Every run is on the export of `bcc2e6e`: pytest from
its folder, the other scripts with `PYTHONPATH=<export>/src` (each prints
`specfirst from /root/scratch/review-refcheck-b-3/export/src/specfirst`).
Python 3.12.3, git 2.43.0. Batch 1 was queued 16:46:37 UTC, took the lock
20:56:04 and released it 20:57:20.

P3-R0. Scope (Windows git, no lock):

```text
$ git rev-parse ce19e7d:<f> bcc2e6e:<f>   for the three files of the kit the brief names
kits/cdiscpilot01/kit.yaml                    c53503f6c71f... c53503f6c71f...  same
kits/cdiscpilot01/gold/references.log.jsonl   9ba1bfd69af3... 9ba1bfd69af3...  same
kits/cdiscpilot01/gold/signoffs.jsonl         037d7893cf85... 037d7893cf85...  same
$ git diff --stat ce19e7d bcc2e6e -- kits/ standard/ PLAN.md
 kits/cdiscpilot01/README.md | 6 +++++-
$ git diff --check ce19e7d bcc2e6e; echo $?
0
$ (each file of the diff at bcc2e6e: bytes above 127, CR, final LF)
12 files: non-ascii 0, CR 0, final LF True
$ git diff ce19e7d bcc2e6e -- docs/reports/issue-39.review.md | grep -c '^-[^-]'
0
```

(The three files' SHA-256 above are the ones pass 2 recorded at
`ce19e7d`.)

P3-R1. The two unit test files of the fix, on the export:

```text
$ python -m pytest tests/unit/test_csr_method.py tests/unit/test_references.py -q -p no:cacheprovider
82 passed in 2.31s
```

P3-R2. The proof on planted inputs (`proof.py`; `csr.judge` called as
tests/unit/test_csr_method.py calls it: one p-value cell made by
`test.chisq` (B2), a decision record binding its analysis, pattern
`X.XXXX`, the grid's counts the CSR's; "a sign-off given" is the pair
(cell, `csr.text_sha256` of the CSR's text) in `signed`; problems cut at
150 characters):

```text
== Q1 pass-2 P1: the pilot's printed counts of week 8 of Table 14-3.13, a sign-off given
   7 categories x 3 arms, n 231, rows with counts 5, CSR p-value 0.2727
Q1 the 7 printed rows named: ours '0.5901', CSR '0.2727'; classified {}; problems ["test.fisher.exact cannot be run on the CSR's printed counts, so the proof cannot rule it out: test.fisher.exact: more than 10000000 tables to sum; the"] (7.8 s)
Q1 the 5 rows with counts named: ours '0.5901', CSR '0.2727'; classified {}; problems [(the same)] (7.7 s)
   on these printed counts: test.chisq 0.5900600926419437
   test.cmh, strata [] (the registry's default), general_association, table: 0.5931872930104807
   test.cmh, strata [] (the registry's default), row_mean_scores, rank: 0.19422593401161745
   test.cmh, strata [] (the registry's default), row_mean_scores, table: 0.2638454743347897
== Q2 C3 on a table the proof can run: the sign-off decides
Q2 no sign-off: ours '0.0126', CSR '0.0200'; classified {}; problems ['no sign-off of the cell by the owner or a clinical SME: the counts the page prints cannot rule out a method of the registry they cannot run (strata, a']
Q2 a sign-off of the cell and the CSR's text: ours '0.0126', CSR '0.0200'; classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
Q2 a sign-off of the cell, another text: ours '0.0126', CSR '0.0200'; classified {}; problems ['no sign-off of the cell by the owner or a clinical SME: ...']
== Q3 the CSR's value is test.cmh of the registry, strata [] (its default), on the printed counts
   test.chisq 0.06496009630685964; n 60
Q3 test.cmh general_association, table (0.06898130028183767), no sign-off: ours '0.0650', CSR '0.0690'; classified {}; problems ["cell:Out1/r2/c4: ours '0.0650', CSR '0.0690': the proof does not hold: no sign-off of the cell by the owner or a clinical SME: the counts the page prints cannot rule out a method of the registry they cannot run (strata, a model, a row, a population or a visit the page does not print); a line in the sign-offs with the cell, the class, the CSR's text by its hash (csr_sha256), the role and what was read"]
Q3 test.cmh row_mean_scores, rank (0.02762133861735135), no sign-off: ours '0.0650', CSR '0.0276'; classified {}; problems ['no sign-off of the cell by the owner or a clinical SME: ...']
Q3 test.cmh row_mean_scores, table (0.03441750743379059), no sign-off: ours '0.0650', CSR '0.0344'; classified {}; problems ["test.fisher.exact on rows r2, r4 and columns c1, c3 of the CSR's own printed counts gives 0.034425592579449195, which the CSR prints as '0.0344': the "]
Q3 the same (row_mean_scores, rank), with a sign-off: ours '0.0650', CSR '0.0276'; classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
== Q4 tables the proof does not make from the printed counts
Q4 CSR = test.chisq, the two active arms pooled: ours '0.0126', CSR '0.0052'; classified {}; problems ['no sign-off of the cell by the owner or a clinical SME: ...']
Q4 CSR = test.chisq, two categories pooled: ours '0.0650', CSR '0.0126'; classified {}; problems ['no sign-off of the cell by the owner or a clinical SME: ...']
Q5 CSR = test.chisq with a printed row our analysis leaves out (r4): ours '0.0290', CSR '0.0650'; classified {}; problems ['no sign-off of the cell by the owner or a clinical SME: ...']
Q5b CSR = test.chisq of the three arms, our cell a test of arms 1 and 2 (c3 printed): ours '0.0384', CSR '0.0126'; classified {}; problems ['no sign-off of the cell by the owner or a clinical SME: ...']
== Q6 the CSR's text read as one p-value (F10)
   '0.0200': ('', '0.0200')      '< .001': ('<', '.001')     '<.001': ('<', '.001')
   '> 0.999': ('>', '0.999')     '.05': ('', '.05')          '1.000': ('', '1.000')
   '0.0200 [1]': None   '[1]0.0200': None   '2.31 (0.013)': None   '0.02*': None
   'p=0.02': None       'NE': None          '0,020': None
== Q7 F11: a named row of zeros, our raw result a number
Q7: ours '0.0126', CSR '0.0200'; classified {}; problems ['the counts of rows r2, r3 and columns c1, c2, c3 are no table test.chisq reads']
== Q8 the tables of the named counts are listed before the bound is held
   8 rows x 3 columns: 988 tables listed, 988 by formula, 0.00 s
   12 rows x 3 columns: 16332 tables listed, 16332 by formula, 0.02 s
   16 rows x 3 columns: 262076 tables listed, 262076 by formula, 0.03 s
   20 rows x 3 columns: 4194220 tables by formula
   24 rows x 3 columns: 67108764 tables by formula
Q8 20 rows named, 18 of them zero (the grid's and the CSR's): ours '0.0126', CSR '0.0200'; classified {}; problems ['the named counts make 4194220 tables of two or more rows and columns; the proof tries at most 256'] (0.5 s)
   peak memory of the process: 829 MB before, 829 MB after
== Q9 six categories by three arms, every table tried
Q9 CSR '>.9999', a sign-off given: ours '0.9739', CSR '>.9999'; classified {}; problems ["test.fisher.exact on rows r2, r3, r4, r5, r6, r7 and columns c1, c2 of the CSR's own printed counts gives 1.0, which the CSR prints as '>.9999': the m"] (9.0 s)
   228 tables, 456 values, 12.1 s
   distinct values at 4 decimals: 187
   CSR p-values at 2 decimals that some table's test gives: 55 of 99 (56%)
   CSR p-values at 3 decimals that some table's test gives: 154 of 999 (15%)
```

(Lines that repeat a message are shortened to "..." here, timings under
a second are left out, and the Q6 lines are set three to a line. The tables: Q1 the counts of week 8 of CSR
Table 14-3.13 read from the parsed grid build/csr/cdiscpilot01/14-3.13.json
(numbers only), our analysis made by `test.chisq` by our own error, as in
pass 2's P1; Q2, Q4 (arms) and Q7 the invented 2 x 3 table of
test_csr_method.py, [[3, 9, 12], [17, 11, 8]]; Q3, Q4 (categories), Q5
and Q5b an invented 3 x 3 table of three ordered categories in three arms
of 20, [[3, 9, 12], [10, 6, 5], [7, 5, 3]], `test.cmh` run by
`methods.cmh_p` with one stratum, the arms as its groups and the
categories, scored 1 to 3, as its values; Q5 names rows r2 and r3, Q5b
columns c1 and c2, each the counts our analysis reads; Q9 an invented 6 x
3 table of 40, [[1, 2, 3], [2, 1, 2], [3, 3, 1], [2, 3, 3], [3, 2, 2], [2,
2, 3]]. The 829 MB peak was reached before Q8, in Q1 to Q7.)

P3-R3. The history and the cell sign-offs (`hist.py`: scratch
repositories under /root/scratch/review-refcheck-b-3/git made with the
helpers of tests/unit/test_references.py, a demo kit whose output Out1
has a reference; every git call with `references.git_environment`).
Batch 1 stopped in H1 on my script's error (it cloned with `check=True`);
the second batch (run2.sh, inner2.sh) was queued 20:58:11 UTC, took the
lock 01:09:48 and released it 01:09:50:

```text
git git version 2.43.0 | GIT_ variables: []
== H1 a grafts file (F13: GIT_NO_REPLACE_OBJECTS is set)
H1 an earlier line edited, committed: sign-off problems 1, signed 1, by role {'reviewer': 1}
      kits/demo/gold/signoffs.jsonl: a line of commit 7c6eea806e is changed or removed (...); th
   rev-list of the file with .git/info/grafts naming HEAD without parents: 1 commits; stderr: 'hint: Support for <GIT_DIR>/info/grafts is deprecated\nhint: and will be removed '
H1 the same repository with that grafts file: sign-off problems 0, signed 1, by role {'reviewer': 1}
   clone --no-local with the grafts file in place: exit 128; stderr: 'hint: Support for <GIT_DIR>/info/grafts is deprecated | ... (cut at 300 characters, all hint lines)'
H1 no grafts file in .git, GIT_GRAFT_FILE exported in the environment: sign-off problems 0, signed 1, by role {'reviewer': 1}
   with .git/info/grafts again: rev-list of the file under git_environment: 1 commits; with GIT_GRAFT_FILE=/dev/null added: 2 commits
== H2 replace refs (F13), another form than the unit test: replace --graft HEAD
   rev-list of the file, replace refs followed: 1 commits; not followed: 2
H2 the edit with HEAD replaced by a parentless copy: sign-off problems 1, signed 1, by role {'reviewer': 1}
      kits/demo/gold/signoffs.jsonl: a line of commit 7c6eea806e is changed or removed (...); th
== H3 partial clones without their remote (F12)
H3 full clone, remote gone: sign-off problems 1, signed 1, by role {'reviewer': 1}
      kits/demo/gold/signoffs.jsonl: a line of commit c5524db309 is changed or removed (...); th
H3 partial clone (blob:none), remote gone: sign-off problems 1, signed 1, by role {'reviewer': 1}
      kits/demo/gold/signoffs.jsonl: git cannot give its history (no repository, a shallow clone or a version it cannot show), which holds that earlier line
H3b the file renamed with kit.yaml, its line edited (source): sign-off problems 1, signed 1, by role {'reviewer': 1}
      kit.yaml of commit c5524db309 names gold/signoffs.jsonl as the sign-offs (build.signoffs), kit.yaml now gold/signed.jsonl: an append-only file never m
H3b its partial clone, remote gone: sign-off problems 1, signed 1, by role {'reviewer': 1}
      kits/demo/kit.yaml: git cannot give its history (no repository, a shallow clone or a version it cannot show), which holds that the sign-offs never mov
H3c partial clone (tree:0), remote gone: sign-off problems 2, signed 1, by role {'reviewer': 1}
      kits/demo/gold/signoffs.jsonl: git cannot give its history (...), which holds that earlier line
      kits/demo/kit.yaml: git cannot give its history (...), which holds that the sign-offs never mov
== H4 deleted in one commit, added again edited in the next
Traceback (most recent call last): ...
FileNotFoundError: [Errno 2] No such file or directory: '/root/scratch/review-refcheck-b-3/git/h4/checkout/kits/demo/gold/signoffs.jsonl'
```

(The "(...)" stand for the first 60 characters of the line, my own
invented sign-off, which the check prints. H1: two commits, the second
edits the first one's line (role owner to reviewer); a grafts file whose
one line is HEAD's ID makes HEAD a root. H2: the same two commits, then
`git replace --graft HEAD`. H3: the source has the same two commits and
`uploadpack.allowFilter`; cloned with `--no-local` and with
`--filter=blob:none` (H3c `--filter=tree:0`), then the source moved
away. H3b: one commit moves the file with `git mv`, names the new path in
kit.yaml and edits the line. H4 stopped on my script's error: `git rm` of
the only file of gold/ removes the folder, and the script then wrote into
it; H4 and H5 (a cell line end to end) did not run: "What was not
checked".)

P3-R4. The new unit tests against the fixes taken back one at a time
(`plants.sh`): a copy of src/, standard/, kits/, pyproject.toml, PLAN.md
and third_party/sources.yaml of the export, with tests/conftest.py, the
two unit test files and a test that holds that `specfirst` is imported
from the copy (it passed in every run); `plant.py` reverts one fix in
the copy (each replaced text found exactly once); then `python -m pytest
tests/unit -q -p no:cacheprovider` in the copy:

```text
base (bcc2e6e as it is)                    1 failed, 82 passed: test_the_proof_runs_every_value_of_every_option_the_registry_lists
PL1  the sign-off condition removed        4 failed: + test_a_proof_that_does_not_hold[arguments17, 18, 19] (no sign-off; another text; another cell)
PL2  a sign-off of the cell, any text      2 failed: + test_a_proof_that_does_not_hold[arguments18] (a sign-off of another text)
PL3  PERSON_ROLES with reviewer            2 failed: + test_a_cell_sign_off_that_signs_nothing[line0] (reviewer)
PL4  cell_signoffs takes every line        7 failed: + test_a_cell_sign_off_that_signs_nothing[line0 to line5]
PL5  the whole table only (F8)             5 failed: + [arguments15] (chisq c1, c3), [arguments16] (Fisher c2, c3), test_a_category_left_out_by_the_csr_is_tried, test_the_tables_a_proof_tries_are_bounded
PL6  no bound on the tables (F8)           2 failed: + test_the_tables_a_proof_tries_are_bounded
PL7  a refusal skipped, whole and part (F9) 2 failed: + test_a_test_of_the_registry_that_cannot_be_run_is_not_ruled_out
PL8  _PRINTED.search (F10)                 3 failed: + [arguments13, 14] (a statistic first; a mark after)
PL9  no None check (F11)                   2 failed: + [arguments20] (a row of zeros)
PL10 an unshown version read as deleted (F12) 2 failed: + test_a_partial_clone_without_its_remote_cannot_hold_the_history
PL11 GIT_NO_REPLACE_OBJECTS removed (F13)  2 failed: + test_a_replaced_commit_does_not_hide_an_edit
```

(The output's FAILED lines, set one plant to a line; "+" lists what fails
besides the base's one. The base's failure is the copy's, not the
commit's: `registry.load` wants each method's test vectors under
tests/methods/, which the copy lacks; on the whole export the test passes,
P3-R1. PL7 reverts both places a refusal now fails the proof; PL4 drops
`_cell_signoff_problems` from `cell_signoffs`.)

### The findings of passes 1 and 2

- F1 (blocking): closed. The approved text is true of the code: an entry
  of the class holds only when `signed` holds the pair (the cell, the
  SHA-256 of the CSR's text of the cell without blanks); `cell_signoffs`
  gives a pair only for a line with exactly the five keys whose role is
  `owner` or `clinical-sme`, whose class is the class and whose cell is a
  cell of an output with a reference; `signoff_problems` reads both kinds
  of line through `read_jsonl`, holds the cell lines to the same rules
  and to the same history (append-only, never moved); `csr_comparison`
  passes `cell_signoffs(root, kit)` to `csr_against`, and `csr.judge` to
  `_printed_counts`, where the sign-off is asked last, only when no
  computed condition failed, so a person's line never stands against a
  test that gives the CSR's value. Planted: Q2 (no line, a line of another
  text: fails; the line: holds); the unit tests of the line
  (`test_a_cell_of_another_method_is_signed_off_by_a_person_s_role`, the
  seven cases of `test_a_cell_sign_off_that_signs_nothing`; P3-R1), each
  failing when its part of the fix is taken back (PL1 to PL4). It closes C3 as
  pass 1 wrote it: on the pilot's own counts (pass 2's P1) the proof now
  fails before any sign-off is asked, because the exact test cannot be
  run on them (Q1, F9); on a table the proof can run, our own chi-square
  in place of the CMH test of the registry holds only on a person's
  statement that the reference's method is outside the registry. What
  the computation still leaves to that statement without saying so is
  F14.
- F8 (blocking): closed for what it found. Both tests run on every table
  of two or more named rows by two or more named columns, the whole table
  first, at most 256 tables (`_sub_tables`); a hit names the rows and the
  columns. Pass 2's P2 (two of three arms) and P2b (a category left out)
  are the unit tests' cases and fail when the search is taken back (PL5);
  the bound fails without it (PL6). The question of the brief: a printed
  row our analysis leaves out is left to the person's sign-off in ADR-032
  decision 8 ("a row our analysis leaves out") and in the state file ("a
  row we leave out"), but not in the message the person reads, nor in the
  docstring, which name "a row ... the page does not print". Left out
  silently as well: a printed column our analysis leaves out (Q5b: our
  cell a test of two arms, the CSR's of three), rows or arms pooled (Q4),
  and `test.cmh` with the registry's default strata (Q3): F14.
- F9 (blocking): closed. A `MethodError` of either test on the whole table
  or on any table of the search fails the proof with "cannot be run ...,
  so the proof cannot rule it out" (Q1 on the pilot's counts, 7.8 s;
  PL7).
- F10 (note): closed. `_PRINTED.fullmatch` on the text without blanks:
  one number with a bound or none; a statistic, a mark before or after,
  `p=`, a comma, a star or `NE` give None and fail the proof with the
  reason (Q6; PL8). A blank between the bound and the number is read
  (`< .001`), the text being squeezed first.
- F11 (note): closed. A named table that `chisq_p` reads as no table
  fails with "are no table test.chisq reads" (Q7; PL9). Both tests run on
  the named counts before that check and give None, not an error, on a
  table with fewer than two rows or columns once the empty ones go
  (`_reduced`), so the TypeError cannot come back through the other.
- F12 (note): closed. After a failed `git show`, `_versions` asks `git
  ls-tree --name-only <commit> -- <path>`: a path the tree lists, or a
  tree git cannot read, makes the history None, which
  `append_only_problems` and now `moved_problems` report as a history git
  cannot give. H3: pass 2's H1 (an edited line in a blob:none clone whose
  remote is gone), which passed at `ce19e7d`, now gives "git cannot give
  its history"; the full clone of the same catches the edit; pass 2's H1b
  (the rename) in such a clone gives the same for kit.yaml; a tree:0
  clone, both. PL10 fails the unit test. A commit that deleted the file
  (the tree lists nothing) still counts as a version with no line; my run
  of that case (H4) stopped on my script's error.
- F13 (note): closed for replace refs. `git_environment` sets
  `GIT_NO_REPLACE_OBJECTS=1`. H2, another form than the unit test (`git
  replace --graft HEAD`: HEAD replaced by a copy without parents), lists
  one commit with replace refs followed and two without, and the edit is
  caught; PL11 fails the unit test. A grafts file is not covered by the
  variable, and it matters as replace refs did: F15.

### New findings (pass 3)

#### F14 (not blocking): the computed proof leaves out a method of the registry and tables the printed counts make, and the message tells the person otherwise

Where: src/specfirst/machine/csr.py, `_printed_counts` (the tests run:
`tests = {"test.chisq": ..., "test.fisher.exact": ...}`; the message of a
missing sign-off; the docstring's last condition); ADR-032 decision 8,
the bullet "What the page cannot show, a person states".

What: the person's line is asked for "what the page cannot show", and the
message says "the counts the page prints cannot rule out a method of the
registry they cannot run (strata, a model, a row, a population or a visit
the page does not print)". The proof does not run everything the printed
counts can run:

- `test.cmh` is in the registry with `strata` default `[]`
  (standard/methods/registry.json: statistics `general_association` and
  `row_mean_scores`, scores `table` and `rank`). With no strata it runs on
  the printed counts (`methods.cmh_p` with one stratum). A CSR value made
  by it passes every computed condition and waits only on the line (Q3:
  general association 0.0690 and row mean scores with rank scores 0.0276
  against our chi-square 0.0650), and is classified with it. ADR-032 and
  the message name the CMH test only as "a test on strata the page does
  not print". On the pilot's week 8 the unstratified values are 0.5932,
  0.1942 and 0.2638 (Q1): runnable, and none the CSR's 0.2727.
- Tables of the printed counts that the named rows and columns do not
  hold: a printed row or column our analysis leaves out (Q5, Q5b) and
  rows or arms pooled (Q4). Each passes every computed condition.

A person who reads the message takes as ruled out what the proof never
ran; the line then classifies a cell whose reference was made by a method
of the registry (Q3), or by a comparison or categories that are a rule
choice (Q4, Q5, Q5b).

Why not blocking: no cell of the class holds without a person's line,
the line binds the CSR's text, the person reads the reference's footnote
and the SAP, which name the method, and the pilot has no cell of the
class. It is to be fixed before a person is asked for the first line.

Fix: run `test.cmh` with `strata: []` under each of its statistics and
scores on the printed counts, as `TABLE_TESTS` runs the two others (table
scores need the values of the categories: the analysis's own, or state
that they are not tried), and hold it in
`test_the_proof_runs_every_value_of_every_option_the_registry_lists`; and
say in the message, the docstring and decision 8 what the computation
does not try (a printed row or column the named counts leave out, rows
or arms pooled, a method on strata or a model), so that the line is
asked for exactly that. Q3 to Q5b as unit tests.

#### F15 (note): a grafts file, or GIT_GRAFT_FILE, still hides an edit

Where: src/specfirst/machine/references.py, `git_environment`.

What: git 2.43 still reads `.git/info/grafts` (with a deprecation hint)
and a file named by `GIT_GRAFT_FILE`, which `git_environment` passes on
from the caller's environment; `GIT_NO_REPLACE_OBJECTS` turns off
neither. H1: an earlier line edited and committed fails the check; with a
grafts file whose one line is HEAD's ID (HEAD made a root), `rev-list`
lists one commit and the check passes; with no grafts file in .git and
`GIT_GRAFT_FILE` exported naming one, it passes too. With
`GIT_GRAFT_FILE=/dev/null` added to the variables of `git_environment`,
`rev-list` lists both commits again.

Does it matter: only in the repository that holds the file, or in a shell
that exports the variable, as replace refs before F13's fix. A grafts
file is not part of a clone, and `git clone --no-local` of that
repository failed (exit 128), so the gates' clean clones do not inherit
it. Fix: `"GIT_GRAFT_FILE": os.devnull` in `git_environment` beside
`GIT_NO_REPLACE_OBJECTS`, with H1 as a unit test; or name grafts in the
report's "It cannot hold".

#### F16 (note): the search over tables refuses by coincidence, and lists every table before it holds the bound

Where: src/specfirst/machine/csr.py, `_printed_counts` (the loop over
`_sub_tables` and its message "the method is in the registry, and the
difference is not one of method") and `_sub_tables`.

What: (1) Up to 256 tables, each with two tests: on a 6 x 3 table of 40
(Q9), 56% of the p-values a CSR can print at two decimals, and 15% at
three, are some table's test at those decimals. Q3 shows one: the CSR's
CMH row-mean-score value with table scores, 0.0344, is refused as
"test.fisher.exact on rows r2, r4 and columns c1, c3 ... gives
0.034425592579449195 ... the method is in the registry". The proof fails
closed, but the message states as a fact what may be a coincidence of
rounding, and a cell that is of the class, printed at two decimals on such
a table, is refused more often than not. (2) `_sub_tables` builds the list
before `MAX_SUB_TABLES` is held: 4,194,220 tables for 20 named rows of
three columns (0.5 s, Q8; 18 of them zero, so both tests run on the whole
table) and 67,108,764 for 24, where the count is
(2^r - 1 - r)(2^c - 1 - c) and needs no list. (3) Cost: the full search on
the 6 x 3 table of 40 took 12.1 s (456 tests); on the pilot's 7 x 3 table
the exact test ran 7.8 s before it refused (Q1).

Fix: count before listing; word a hit as "a test of the registry on
these counts gives the CSR's text", which is what is shown. Neither lets
a wrong cell pass.

#### F17 (note; docs)

- docs/reports/issue-39.md, "The class method_not_in_registry": "its C3
  (the cell's analysis made by the CMH test) is too, but not as pass 2
  read C3". Pass 1 wrote C3 as our chi-square, by our own error, where
  the reference has the CMH test (pass-1 F1, third case: "Had our grid
  shown Pearson's chi-square by mistake"), which is what pass 2 read; a
  cell whose analysis is made by CMH is the authors' unit-test case
  (pass 2's P1').
- The same report, "It cannot hold": "the gates and CI run on full
  clones". CI's test job checks out at depth 1 (.github/workflows/ci.yml,
  `actions/checkout` with no `fetch-depth`); only the pushcheck job has
  `fetch-depth: 0`. No CI job runs the history check on the repository
  (the unit tests make their own), so the sentence holds for the gates
  (`git clone --no-local` in scripts/clean_clone_gate.sh); the wording
  was there before this commit.
- ADR-032 decision 7: "that a line names a reference record and a role"
  and "The report counts the sign-offs by role, and those by a person's
  role ... apart": a cell line names a cell, and `signoff_problems` skips
  cell lines before it counts roles, so `checks` prints "by a person's
  role: 0" with an owner's cell line in the file
  (`test_a_cell_of_another_method_is_signed_off_by_a_person_s_role` holds
  the count to `{"reviewer": 1}` with a clinical SME's and an owner's cell
  line beside one reviewer's grid line; P3-R1). The report's "No person
  has signed a grid; the check's line says so" stays true.
- Decision 8, the README and the message name the CSR's text "by its
  hash"; `csr.text_sha256` hashes the text without its blanks, and the
  message gives neither the hash nor that rule. A line hashed over the
  text as printed ("< .001") signs nothing (it fails closed).

### Answers to the brief of pass 3

- F1, the approved text: true of the code, item by item (F1 above): the
  line kind and its five keys (`CELL_SIGNOFF_KEYS`, read by `read_jsonl`
  as the second shape of the file), the roles (`PERSON_ROLES`, a reviewer's
  line refused with "the reviewer states no method"), the CSR's text by its
  hash (`text_sha256`: without blanks), a sign-off of another text that
  signs nothing, and "a person's statement never stands against a test
  that gives the reference's value" (the sign-off is asked last). It
  closes C3: the pilot's own case fails on the exact test's refusal (Q1),
  and on a table the proof can run our error passes only on a person's
  line (Q2). What the line is asked for is F14.
- F8: closed; what is left out and where it is (not) stated: F8 above
  and F14.
- F9: closed. F10, F11, F12: closed. F13: closed for replace refs; the
  grafts file matters in the repository that holds it, not in a clone
  (F15).
- The docs at `bcc2e6e`: ADR-032 (decisions 7 and 8, point 6, the
  approval, "Amendments after the second review pass") is true of the
  code but for F14 (the CMH test without strata and the tables the named
  counts leave out are not named) and F17 (decision 7's count of
  sign-offs; the hash without blanks). docs/reports/issue-39.md: true but
  for F17 (the account of pass 1's C3; "CI runs on full clones").
  docs/state/real.md, kits/cdiscpilot01/README.md, the CLAUDE.md gotcha
  and lesson 115: true of the code (the README's "by its hash": F17).
- Unchanged: kit.yaml, gold/references.log.jsonl and gold/signoffs.jsonl
  have the same blobs at `ce19e7d` and `bcc2e6e` (P3-R0), so the five
  records, the re-lock and pass 1's five sign-offs of the grids stand as
  pass 2 checked them.

### What was not checked (pass 3)

- H4 (the file deleted in one commit and added again, edited, in the
  next) and H5 (a cell line end to end: the file, `cell_signoffs`,
  `judge`; an edited committed cell line) of hist.py: the second batch
  stopped at H4 on my script's error after 4 h 11 min in the lock's queue
  and 2 s with the lock; not queued a third time. H4 checks a case that,
  if `_versions` read it wrongly, fails closed ("cannot give its
  history"), and reading the code it does not (an empty `ls-tree` is a
  deletion, as at `ce19e7d`, where pass 1's B4 caught it). H5's parts are
  held by the unit tests of P3-R1 and by Q2; an edited committed cell
  line is held by the same `append_only_problems` over every line of the
  file.
- The full unit suite, ruff, the planted defects of tests/defects and the
  gates: the authors' run of `bcc2e6e` (round5.out, read) and the runs on
  the merge commit. In the copies of P3-R4 the test of the registry's
  options fails for want of tests/methods/ (explained there); on the full
  export it passes.
- `specfirst check cdiscpilot01`: `bcc2e6e` changes no kit file and no
  grid, and the pilot has no entry of the class (`cell_signoffs` gives it
  an empty set).
- Whether the person's duty is wanted (approved, ADR-032 point 6), and
  issue #43 (reviewer A).

### Signature (pass 3)

SIGNED. The three blocking findings of pass 2 are closed: F1, as pass 1
wrote C3, by the approved sign-off of a cell by the owner or a clinical
SME, which the code asks for last and only by those roles, bound to the
CSR's text; F8 by the tests on every table of the named rows and columns
(at most 256); F9 by a refusal that fails the proof. Each fix fails its
unit tests when taken back (P3-R4), and the notes F10 to F13 are closed,
F13 for replace refs. New: F14 (not blocking) asks that the computed
proof also run `test.cmh` with the registry's default strata, or that the
message and decision 8 name it with the tables the named counts leave
out, before a person is asked for the first line; F15 to F17 are notes
(grafts; the search's coincidences and its list before the bound; four
points of wording). The kit's records and sign-offs are unchanged since
pass 2.

2026-12-08, reviewer: a fresh context (role `reviewer`).

Verdict: SIGNED

## Pass 4 (8d2e4df)

- Commits reviewed: `c549c6b` (the fixes of pass 3) and `8d2e4df` (ADR-032:
  Point 8 and lines reflowed), against `bcc2e6e` (pass 3). The brief named
  `c549c6b`; the head of `track/real` moved to `8d2e4df` during the pass,
  and the coordinator asked for the review at `8d2e4df`. `git diff --stat
  bcc2e6e 8d2e4df`: 23 files, 3073 insertions, 276 deletions; of them
  issue #43's (accepted.py, `csr.judge_texts`, standard/accepted@1/,
  standard/versions.yaml, versions.py, standard/BACKLOG.yaml, their
  tests, D15, issue-43.md and its review, lessons 116 and 117) are
  reviewer A's and not reviewed here.
- Reviewer: a fresh context (reviewer B of the brief of pass 4). Passes 1
  to 3 above are another reviewer's; I read them as such.
- Date: 2026-12-09
- The worktree: HEAD `8d2e4df`, `git status --short` empty when the pass
  began and before S10. Every run but S10 is on an export of the commit
  (`git archive 8d2e4df`, Windows git, extracted into
  /root/scratch/review-refcheck-b-4/export; the SHA-256 below are the
  export's and the commit's). S10 runs the export's code on the worktree's
  kit and its git history, read only.

### What was read (pass 4)

- The brief of pass 4 and the coordinator's message (the new head, Point
  8); the sections "How to run things", "Additions to 'How to run
  things'" and "Output" of the briefs of passes 1 to 3; pass 3 of this
  file (F14 to F17 in full) and pass 1's F1 (the case C3); the authors'
  run (refcheck.authors-run-pass4.txt: round8, ruff one E501 in
  accepted.py, nine targeted test files 420 passed and 2 failed, both in
  test_accepted.py, D9, D11, D15, D16, D17 5 passed; round8b after the
  two expectations were fixed, three files 227 passed; ruff and the ASCII
  check clean after the rewrap).
- `git diff bcc2e6e c549c6b` of src/specfirst/machine/references.py,
  tests/unit/test_references.py, tests/unit/test_csr_method.py,
  docs/reports/issue-39.md, kits/cdiscpilot01/README.md and docs/lessons.md
  in full; of csr.py, ADR-032.md and docs/state/real.md the parts of
  printed_counts, the sign-offs and the history (and read past them, to
  see that nothing else of issue #39 changed); `git diff --word-diff
  c549c6b 8d2e4df`.
- Line by line at `8d2e4df`: csr.py `TABLE_TESTS`, `judge`,
  `_printed_counts` (its docstring, the bound, the loop over the tables,
  the hit, the message of a missing sign-off), `MAX_SUB_TABLES`,
  `_sub_table_count`, `_sub_tables`, `_printed_value`, `_prints`,
  `text_sha256`; references.py `GIT_PLACE`, `git_environment`, `history`,
  `_versions`, `moved_problems`, `signoff_problems`,
  `_cell_signoff_problems`, `cell_signoffs`, `log_problems`, `checks`;
  paths.py `git_env`; methods.py `cmh_p` (its signature); the entries
  `test.*` of standard/methods/registry.json (`test.anova.oneway`,
  `test.chisq`, `test.cmh` with `strata` default `[]`, statistics and
  scores, `test.fisher.exact`); ADR-032 decisions 7 and 8, "The owner's
  answers" (points 6 to 8), "Amendments after the third review pass" (its
  first paragraph); docs/reports/issue-39.md ("The check on the pilot",
  "The sign-offs", "What git history can and cannot hold", "The class
  method_not_in_registry"); docs/state/real.md (the sign-offs and the
  class); kits/cdiscpilot01/README.md (the sign-offs); lessons 115 to 118;
  .github/workflows/ci.yml (both jobs); scripts/clean_clone_gate.sh (the
  clone); pyproject.toml (`testpaths`, the marker `evidence`);
  tests/defects/test_defects.py (`pytestmark`).

SHA-256 at `8d2e4df` (`git show 8d2e4df:<file> | sha256sum`; the first
five also in the export):

| File | SHA-256 |
| --- | --- |
| src/specfirst/machine/csr.py | `b06c126090803b4446ec87b99b07fafbfe5ed1a41e004d106b7547c494b245dd` |
| src/specfirst/machine/references.py | `ea58f04919b2b8c49be50edd69b1c4896c4bd13070aabbd7558866081eafaceb` |
| tests/unit/test_csr_method.py | `ceccbddafb02aad6f0487aa654b123a7801c87b52b79f3c3b7fed4e8e393ebc0` |
| tests/unit/test_references.py | `e09c17dbf00d866fb0d67ca543c114830399032f8f9f1b81efff86234603ee7f` |
| src/specfirst/machine/build.py | `3c4d5231671f476e558de162ed5537cefd19ed6f8be55d77bf6449c8a3aea0d6` |
| kits/cdiscpilot01/kit.yaml | `c5a30a3799017244c67e2ba78cd4dc364becb740ab78a2a04cc58888ba69479c` |
| kits/cdiscpilot01/gold/references.log.jsonl | `6aa0da06364edb0474aa35f5533b1dffb2d75af67313df41a60219a29fe5094a` |
| kits/cdiscpilot01/gold/signoffs.jsonl | `f3a0f4193703b1bb9690cb830d9296e67aea2aa515d496e851c7398e4fc3b386` |
| docs/decisions/ADR-032.md | `e927ca92ca88aa8659ee0f2ebc034caf15ee33072212dfc69ee2b56d284864c5` |
| docs/reports/issue-39.md | `ff2c010bbc9014c8f06344c9aa4e2ef13b8d0b71fc9cf29682a6b6a74ef9740b` |
| docs/state/real.md | `a97b8cf8bd4745edd301c15492e479e2756cb8dac5d6e1c77bf8785a6f7a3d9d` |
| kits/cdiscpilot01/README.md | `3a808aa7d2cc86af023b81fec20b75723e105573cc6a8cd9d9b609ce5c629756` |
| docs/lessons.md | `57936d6fb4ef4f77aeb0d584f46caa8c54c35e7ab98fb7a02da6a8e13f477ecf` |

build.py, kit.yaml, the log and the sign-offs have the SHA-256 that pass 3
recorded at `bcc2e6e`.

### What was run (rule R8, pass 4)

The scripts are in my scratchpad (prep.sh, plant.py, inner.sh, outer.sh,
scen.py, scen.sh); outputs and repositories under
/root/scratch/review-refcheck-b-4. Each is run from Git Bash as
`MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash -l <script>`; each starts
`cd /mnt/d/trial_work/specfirst-real && . scripts/env.sh && unset GIT_DIR
GIT_WORK_TREE GIT_INDEX_FILE` and prints the count of GIT_ variables (0
every time). No script ran `eval "$(python -m specfirst.paths)"`. Python
3.12.3, git 2.43.0, `PYTHONDONTWRITEBYTECODE=1`. The tests and the plants
are one job (inner.sh), started as a background job with its own output
file. It was first queued on lock slot 3 (outer.sh: `flock
/run/lock/specfirst-heavy.3.lock taskset -c 12-15 env
SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.3.lock bash inner.sh`,
output locked.out) at 08:28:25 UTC, behind two other sessions' jobs. At
09:35 the coordinator allowed reviewers on slots 0 and 1 through main's
`hold`; I ended my own waiter (pid 1013457, after checking its cwd, its
parent outer.sh and its `->` line in /proc/locks; it had run nothing) and
ran the same inner.sh with new output files through main's module
(outer2.sh: `env -u SPECFIRST_HEAVY_LOCK -u SPECFIRST_HEAVY_SLOTS python3
<scratchpad>/resmain/resources.py hold gate -- bash inner.sh`, output
locked2.out). The cases of P4-R3 call functions of csr and references on
invented values and on scratch repositories, and S10 reads one kit: no
lock (brief of pass 4).

P4-R0. Scope (Windows git, no lock):

```text
$ git rev-parse {bcc2e6e,c549c6b,8d2e4df}:<f>   for the three files of the kit and the parser
kits/cdiscpilot01/kit.yaml                   c53503f6c71f  (the same at all three)
kits/cdiscpilot01/gold/references.log.jsonl  9ba1bfd69af3  (the same at all three)
kits/cdiscpilot01/gold/signoffs.jsonl        037d7893cf85  (the same at all three)
src/specfirst/machine/csrparse.py            7e45a8c8c8fc  (the same at all three)
$ git diff --stat bcc2e6e 8d2e4df -- standard/methods/ standard/schemas/ PLAN.md kits/cdiscpilot01/kit.yaml \
    kits/cdiscpilot01/gold/ src/specfirst/machine/build.py src/specfirst/machine/csrparse.py \
    src/specfirst/machine/methods.py src/specfirst/gates.py src/specfirst/kit.py src/specfirst/cli.py \
    src/specfirst/paths.py
(nothing)
$ git diff --stat c549c6b 8d2e4df
 docs/decisions/ADR-032.md | 156 ++++++++++++++++++++++++----------------------
 1 file changed, 80 insertions(+), 76 deletions(-)
$ git diff --word-diff=porcelain c549c6b 8d2e4df | grep -E '^[+-]' | grep -vE '^(\+\+\+|---) '
+Point 8, the changes after the third review pass of issues #43 and #39
+(decisions 1, 2, 3, 7 and 8, the block "Amendments after the third
+review pass", and `accepted@1` pinned again at tree
+`998a847917a65489d6579ad75c95312d586095ff`), was sent to the base
+session and approved 2026-12-09 as written, per recommendation, on the
+owner's behalf under the same standing answer, through the base session.
$ git rev-parse 8d2e4df:standard/accepted@1
998a847917a65489d6579ad75c95312d586095ff
$ git diff --check bcc2e6e 8d2e4df -- <the eight files of my scope>; echo $?
0
$ git diff bcc2e6e 8d2e4df -- docs/reports/issue-39.review.md | grep -c '^-[^-]'
0
$ git grep -l -e "signoff_problems\|references.checks\|append_only_problems\|csr_comparison" 8d2e4df -- tests/ src/
src/specfirst/gates.py
src/specfirst/machine/build.py
src/specfirst/machine/references.py
tests/defects/README.md
tests/defects/test_defects.py
tests/unit/test_references.py
```

(The word diff adds Point 8 and removes no word: the reflow of decisions
2, 3, 7 and 8 and of the amendments changes only where lines break.)

P4-R1. The export, ruff and the bytes (prep.sh, no lock):

```text
$ ruff check src/specfirst/machine/csr.py src/specfirst/machine/references.py tests/unit/test_csr_method.py tests/unit/test_references.py
All checks passed!
$ (bytes above 127, CR, final LF of csr.py, references.py, the two unit test files, ADR-032.md,
   issue-39.md, real.md, the kit's README.md, lessons.md)
9 files: non-ascii 0, CR 0, final LF True
```

P4-R2. Under the heavy lock (inner.sh through outer2.sh; queued and taken
09:36:02 UTC, released 09:37:02):

```text
heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
== lock taken 09:36:02 UTC; GIT_ variables: 0
== R1 base, the export of 8d2e4df: four unit test files
specfirst from /root/scratch/review-refcheck-b-4/export/src/specfirst/__init__.py
$ python -m pytest -q -p no:cacheprovider --tb=line tests/unit/test_csr_method.py tests/unit/test_references.py tests/unit/test_build.py tests/unit/test_kit.py
E   RuntimeError: git ls-files failed in /root/scratch/review-refcheck-b-4/export: fatal: not a git repository (or any of the parent directories): .git
FAILED tests/unit/test_kit.py::test_the_repository_tracks_no_study_data - Run...
1 failed, 140 passed in 26.03s
== R2 plants, each in the copy: test_csr_method.py and test_references.py
specfirst from /root/scratch/review-refcheck-b-4/plant/src/specfirst/__init__.py
planted base: 0 replacement(s)
85 passed in 3.34s
planted F15-no-graft-file: 1 replacement(s)
FAILED tests/unit/test_references.py::test_a_grafts_file_does_not_hide_an_edit[info]
FAILED tests/unit/test_references.py::test_a_grafts_file_does_not_hide_an_edit[variable]
2 failed, 83 passed in 2.81s
planted F16-list-first: 1 replacement(s)
FAILED tests/unit/test_csr_method.py::test_the_tables_a_proof_tries_are_bounded
1 failed, 84 passed in 2.61s
planted F16-count-wrong: 1 replacement(s)
FAILED tests/unit/test_csr_method.py::test_the_tables_a_proof_tries_are_bounded
1 failed, 84 passed in 3.29s
planted F16-old-hit: 1 replacement(s)
FAILED tests/unit/test_csr_method.py::test_a_proof_that_does_not_hold[arguments0-which the CSR prints as '0.0126': a test of the registry on these counts gives the CSR's text]
1 failed, 84 passed in 3.44s
planted F14-no-cmh: 1 replacement(s)
FAILED tests/unit/test_csr_method.py::test_the_missing_sign_off_says_what_the_proof_did_not_try
1 failed, 84 passed in 3.20s
planted F14-hash-with-blanks: 1 replacement(s)
85 passed in 2.48s
planted F17-old-line: 1 replacement(s)
FAILED tests/unit/test_references.py::test_the_check_of_a_kit_counts_the_sign_offs_by_role
1 failed, 84 passed in 2.67s
planted F17-cells-zero: 1 replacement(s)
85 passed in 3.22s
== released 09:37:02 UTC
```

(R1's one failure is the export's, not the commit's: the test asks `git
ls-files` of the repository, and an export has no .git. test_kit.py and
kit.py are unchanged since `bcc2e6e`.)

(R1 runs four unit test files on the export. The plants: plant.py
restores csr.py and references.py of a full copy of the export from the
export, then replaces one text, found exactly once, and the two unit test
files run in the copy; `specfirst` is imported from the copy (printed).
The plants: F15 `"GIT_GRAFT_FILE": os.devnull` taken out of
`git_environment`; F16 the tables listed before the bound
(`len(_sub_tables(...))` in place of `_sub_table_count`), a wrong count
(`2 ** rows - rows`), the hit worded as at `bcc2e6e`; F14 the message
without "test.cmh (with strata or without)", and the message giving the
SHA-256 of the CSR's text as printed, blanks kept; F17 the check's line
as at `bcc2e6e` ("(sign-offs by role"), and `cells = 0` in `checks`.)

P4-R3. The fixes on cases of my own (scen.py on the export, no lock;
`csr.judge` called through the helpers of tests/unit/test_csr_method.py:
one p-value cell made by `test.chisq` (B2), pattern `X.XXXX`, a decision
record binding its analysis, a person's sign-off given unless the line
says otherwise; scratch repositories made with the helpers of
tests/unit/test_references.py, every git call with
`references.git_environment`; problems cut at 240 characters):

```text
specfirst from /root/scratch/review-refcheck-b-4/export/src/specfirst/__init__.py
GIT_ variables: []
== S1 F14: the message of a missing sign-off (the 2 x 3 table of test_csr_method)
S1 problem: cell:Out1/r2/c4: ours '0.0126', CSR '0.0200': the proof does not hold: no sign-off of the cell by the owner or a clinical SME: the proof ran test.chisq and test.fisher.exact on the named counts and on every table of two or more of their rows by two or more of their columns, and did not try test.cmh (with strata or without), a model, a printed row or column the named cells leave out, rows or arms pooled, or another population or visit; a line in the sign-offs with the cell, the class, the CSR's text by its hash (csr_sha256: the SHA-256 of the text without its blanks, ec0294d3c9cdcfc1bdff946e622c8bf400f125910ce8dbdee992c943a4b68eb4), the role and what was read
S1 the hash in it is text_sha256 of the CSR's text: True
== S1b a CSR text with a blank: '< .001'
S1b no sign-off: classified {}; problems ["...: no sign-off of the cell by the owner or a clinical SME: the proof ran test.chisq and test.fisher.exact ..."]
S1b the message gives sha256('<.001'): True | sha256('< .001'): False
S1b a sign-off with the hash the message gives: classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
S1b a sign-off with the hash of the text as printed: classified {}; problems ["...: no sign-off of the cell by the owner or a clinical SME: ..."]
== S2 F14: the CSR's value is test.cmh of the registry without strata
   test.chisq 0.06496009630685964, shown '0.0650'
S2 test.cmh general_association/table = 0.06898130028183767 (0.0690), no sign-off: classified {}; problems ["...: no sign-off of the cell by the owner or a clinical SME: the proof ran test.chisq and test.fisher.exact ..."]
S2 test.cmh general_association/table = 0.06898130028183767 (0.0690), a sign-off: classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
S2 test.cmh row_mean_scores/rank = 0.02762133861735135 (0.0276), no sign-off: classified {}; problems ["...: no sign-off of the cell by the owner or a clinical SME: ..."]
S2 test.cmh row_mean_scores/rank = 0.02762133861735135 (0.0276), a sign-off: classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
S2 test.cmh row_mean_scores/table = 0.03441750743379059 (0.0344), no sign-off: classified {}; problems ["...: test.fisher.exact on rows r2, r4 and columns c1, c3 of the CSR's own printed counts gives 0.034425592579449195, which the CSR prints as '0.0344': a test of the registry "]
S2 test.cmh row_mean_scores/table = 0.03441750743379059 (0.0344), a sign-off: classified {}; problems [(the same)]
== S3 F16: the count of the tables against the list
   _sub_table_count == len(_sub_tables) for rows 2..9 x columns 2..5: True
S3 20 named rows (all but 2 zero) x 3 columns: classified {}; problems ["...: the named counts make 4194220 tables of two or more rows and columns; the proof tries at most 256"] (0.00 s)
S3 24 named rows (all but 2 zero) x 3 columns: classified {}; problems ["...: the named counts make 67108764 tables ...; the proof tries at most 256"] (0.00 s)
S3 40 named rows (all but 2 zero) x 3 columns: classified {}; problems ["...: the named counts make 4398046510940 tables ...; the proof tries at most 256"] (0.00 s)
== S4 F16: the wording of a hit
S4 the CSR prints our own value: classified {}; problems ["...: test.chisq on the CSR's own printed counts gives '0.0126', the grid '0.9999': the cell is not that method on those counts; test.chisq on the CSR's own printed counts giv"]
S4 the CSR's CMH row mean scores 0.0344, a sign-off given: classified {}; problems [(as in S2)]
== S5 F15: a grafts file in the common git folder of a linked worktree
   worktree add: 0
   rev-list of the file in the worktree: grafts read 1, with the check's environment 2
S5 without the fix (grafts read): problems 0 (append-only 0, cannot give 0), by role {'reviewer': 1}
S5 with the fix: problems 1 (append-only 1, cannot give 0), by role {'reviewer': 1}
== S6 F15: a grafts file that gives HEAD another parent, one with the edited line
   rev-list of the file: grafts read 1, with the check's environment 2
S6 without the fix (grafts read): problems 0 (append-only 0, cannot give 0), by role {'reviewer': 1}
S6 with the fix: problems 1 (append-only 1, cannot give 0), by role {'reviewer': 1}
S6 with the fix, GIT_GRAFT_FILE exported too: problems 1 (append-only 1, cannot give 0), by role {'reviewer': 1}
== S7 shallow by hand: GIT_SHALLOW_FILE exported, .git/shallow written
S7 a full repository: problems 1 (append-only 1, cannot give 0), by role {'reviewer': 1}
   rev-parse --is-shallow-repository: true | rev-list of the file: 1
S7 GIT_SHALLOW_FILE exported: problems 2 (append-only 0, cannot give 2), by role {'reviewer': 1}
   rev-parse --is-shallow-repository: true
S7 .git/shallow written by hand: problems 2 (append-only 0, cannot give 2), by role {'reviewer': 1}
== S8 pass 3's H4: the file deleted in one commit, added again edited in the next
   git rm: 0 commit: 0
   versions of the file: [('341342f', 1), ('131926b', 0), ('4c7972a', 1)]
S8 deleted, then added again edited: problems 1 (append-only 1, cannot give 0), by role {'reviewer': 1}
== S9 F17: a cell line by the owner, end to end
S9 cell_signoffs: [('cell:Out1/r2/c4', 'ec0294d3c9cd')]
S9 judge with them: classified {'cell:Out1/r2/c4': 'method_not_in_registry'}; problems []
S9 checks: True | references: 1 records for 1 outputs with a reference; 1 of them signed off at their present grid (grid sign-offs by role: reviewer 1; by a person's role: 0); 1 cells signed off by a person's role; pass
S9 a clinical SME's line for the same cell and text: True | references: 1 records for 1 outputs with a reference; 1 of them signed off at their present grid (grid sign-offs by role: reviewer 1; by a person's role: 0); 1 cells signed off by a person's role; pass
S9 the owner's committed cell line edited: False | ['references: kits/demo/gold/signoffs.jsonl: a line of commit bfb1ed24cd is changed or removed ({"cell": "cell:Out1/r2/c4"', 'references: 1 records for 1 outputs with a reference; 1 of them signed off at their present grid (grid sign-offs by role']
== S10 the sign-off check of cdiscpilot01 on /mnt/d/trial_work/specfirst-real
S10 references: 5 records for 5 outputs with a reference; 5 of them signed off at their present grid (grid sign-offs by role: reviewer 5; by a person's role: 0); 0 cells signed off by a person's role; pass
S10 result True (33.8 s)
```

(A "..." at the start of a problem stands for the cell, our text and the
CSR's, as on the first S1 line, and at its end for the rest of the
message as S1 prints it; "(the same)" repeats the line above. The hit of S4's first case in
full, printed apart (hit.sh): "test.chisq on the CSR's own printed counts
gives 0.012588142242433998, which the CSR prints as '0.0126': a test of
the registry on these counts gives the CSR's text, so the proof cannot
rule it out". The tables: S1, S3, S4 (first case) the invented 2 x 3
table of test_csr_method.py, [[3, 9, 12], [17, 11, 8]], with zero rows
added in S3; S2 and S4 (second case) pass 3's invented 3 x 3 table of
three ordered categories in three arms of 20, [[3, 9, 12], [10, 6, 5],
[7, 5, 3]], `methods.cmh_p` with one stratum, the arms as its groups and
the categories, valued 1 to 3, as its values. S3 replaces
`csr._sub_tables` by a function that raises while the proof runs: it was
not called. S5 to S8: two commits, the second edits the first one's line
(role owner to reviewer); S5 adds a linked worktree (`git worktree add`)
and writes the grafts file into the common git folder (HEAD made a root);
S6 makes a parentless commit with HEAD's tree (the edited line) and a
grafts file that gives HEAD that commit as its parent; "without the fix"
runs the check with `references.git_environment` wrapped to drop
`GIT_GRAFT_FILE`. S7 names HEAD in a file given by `GIT_SHALLOW_FILE`,
then in .git/shallow. S9: a reviewer's grid line and an owner's cell line
for the CSR's text '0.0200', the log of the record, committed; then a
clinical SME's line for the same cell and text; then the owner's line
edited and committed. S10 runs `references.checks` of the export on the
worktree at `8d2e4df` (its kit files and history, git read only;
`git status --short` empty before and after).)

### The findings of pass 3

- F14 (not blocking): closed. The authors took the second fix pass 3
  offered: the CMH test is named, not run. The message of a missing
  sign-off now says what ran (`TABLE_TESTS`, on the named counts and every
  table of two or more of their rows by two or more of their columns) and
  what did not: `test.cmh` with strata or without, a model, a printed row
  or column the named cells leave out, rows or arms pooled, another
  population or visit (S1). Each case of pass 3 that passed every computed
  condition is now in that list: Q3 (`test.cmh` without strata: S2, the
  general association 0.0690 and the rank row mean scores 0.0276 ask for
  the line, and hold with it), Q4 (pooled), Q5 and Q5b (a printed row or
  column left out). The same list stands in the docstring's last
  condition, in ADR-032 decision 8 ("What the computation does not try, a
  person states", which also says that without strata the CMH test could
  run on the printed counts), in docs/state/real.md and in
  docs/reports/issue-39.md. The registry's other test,
  `test.anova.oneway`, reads values, not a table of counts, and is "a
  model" here. Taking the CMH test out of the message fails
  `test_the_missing_sign_off_says_what_the_proof_did_not_try` (P4-R2).
  What is left is wording: F18, first point.
- F15 (note): closed. `git_environment` sets `GIT_GRAFT_FILE` to the null
  device after the caller's variables, so neither .git/info/grafts nor a
  `GIT_GRAFT_FILE` of the caller is read. Two forms besides the unit
  test's: a grafts file in the common git folder seen from a linked
  worktree (S5) and a graft that gives HEAD a stand-in parent holding the
  edited line (S6); each hides the edit when grafts are read and is
  caught with the fix. A shallow boundary written by hand or named by
  `GIT_SHALLOW_FILE` (S7), the nearest relative, fails closed ("cannot
  give its history"). Taking the variable out fails both cases of
  `test_a_grafts_file_does_not_hide_an_edit` (P4-R2).
- F16 (note): closed. `_sub_table_count` gives (2^r - 1 - r)(2^c - 1 - c),
  equal to the length of the list for every size I tried (rows 2 to 9 by
  columns 2 to 5), and the bound is held before any list is made: 20, 24
  and 40 named rows fail at once, `_sub_tables` not called (S3; pass 3's
  Q8 listed 4,194,220 tables for 20 rows in 0.5 s). A hit now says what
  it shows, "a test of the registry on these counts gives the CSR's text,
  so the proof cannot rule it out" (S4, and S2's CMH value 0.0344, which
  an exact test on two of the categories by two of the arms gives at four
  decimals); ADR-032 decision 8 says it may be a coincidence of rounding
  and fails closed. The coincidences themselves stay, as pass 3 accepted:
  the proof fails closed on them. Each of the three changes taken back
  fails a unit test (P4-R2).
- F17 (note; docs): closed, point by point.
  (1) docs/reports/issue-39.md now attributes C3 as pass 1 wrote it (our
  chi-square by our own error where the reference has the CMH test on
  strata the page does not print: pass 1's F1, third case, names the
  pooled site group), and the case of a cell whose analysis is made by
  the CMH test as the authors' unit test.
  (2) "the clean-clone gates run on full clones (scripts/clean_clone_gate.sh,
  `git clone --no-local`)": the script's clone (line 242) has no depth or
  filter. "CI's test job checks out at depth 1 and runs no history check of
  this repository": the job `checks` has `actions/checkout` without
  `fetch-depth` and runs `pytest -m "not evidence"`; the history check is
  called only from gates.py, build.py, references.py, tests/defects
  (`pytestmark = pytest.mark.evidence`) and test_references.py, whose
  repositories are its own (P4-R0).
  (3) ADR-032 decision 7 counts "the sign-offs of grids by role, and
  those by a person's role ... apart, and the cells signed off by a
  person's role"; the check's line says "grid sign-offs by role" and "N
  cells signed off by a person's role", 1 with an owner's cell line (S9)
  and 0 on the pilot (S10). It counts distinct pairs of a cell and the
  CSR's text: a second person's line for the same cell and text leaves it
  at 1 (S9), which is what "cells signed off" says. A test holds the line
  at 0 only: F18, second point.
  (4) Decision 8, the README, the docstring and the message say that the
  hash is the SHA-256 of the text without its blanks, and the message
  gives it: on a text with a blank ('< .001') the hash it gives signs the
  cell and the hash of the text as printed does not (S1b). The unit test
  of the message uses a text without a blank: F18, third point.

### New findings (pass 4)

#### F18 (note): two numbers the fixes print are held by no test that would fail, and one docstring clause still claims more than the proof tries

Where: src/specfirst/machine/csr.py, `_printed_counts` (its docstring
and the message of a missing sign-off) and references.py, `checks`;
tests/unit/test_csr_method.py
(`test_the_missing_sign_off_says_what_the_proof_did_not_try`) and
test_references.py (`test_the_check_of_a_kit_counts_the_sign_offs_by_role`).

What:

- The docstring's fifth condition still says that no test of
  `TABLE_TESTS` gives the CSR's text, "neither the same method printed
  with fewer decimals, nor another method the registry has, nor a test of
  two arms or without a category". The registry has `test.cmh`, which the
  proof does not run, as the last condition of the same docstring says
  (F14's fix). Meant is the other test of `TABLE_TESTS`; ADR-032 decision
  8 says it so ("no test of the proof (`test.chisq`,
  `test.fisher.exact`)").
- The count of cells on the check's line: with `cells = 0` in `checks`
  both unit test files pass (P4-R2, F17-cells-zero); the one test of the
  line holds it at 0. S9 shows the line right with an owner's cell line
  (1).
- The hash the message gives: with the SHA-256 of the CSR's text as
  printed, blanks kept, both files pass (P4-R2, F14-hash-with-blanks),
  because the test's text, '0.0200', has no blank. S1b shows the code
  right on '< .001'.

Why a note: neither number decides anything (the count is reported, the
hash in the message only tells a person what to write; a line with
another hash signs nothing and the proof fails closed), and the
docstring is no claim a person reads at the check. The code is right on
every case I made (S1b, S9).

Fix: "nor the other test of TABLE_TESTS" in the docstring; a cell line by
a person's role in the test of the check's line, held to "1 cells signed
off"; a CSR text with a blank in the test of the message.

### Answers to the brief of pass 4

- F14 to F17: closed (above), each with its unit tests (P4-R2: the two
  files pass on the export, 85 passed, and each fix taken back fails its
  test, but for the two numbers of F18) and cases of my own (P4-R3).
- Nothing else of issue #39 changed: kit.yaml, gold/references.log.jsonl
  and gold/signoffs.jsonl have the same blobs at `bcc2e6e`, `c549c6b` and
  `8d2e4df`, as do csrparse.py, build.py, gates.py, kit.py, cli.py,
  paths.py, methods.py, standard/methods/, standard/schemas/ and PLAN.md
  (P4-R0). The sign-off check of the pilot passes at `8d2e4df` with the
  new git environment: five records, five signed off at their present
  grid by the role `reviewer`, no person's sign-off, no cell (S10). So the
  five records, the re-lock and pass 1's five sign-offs stand as passes 2
  and 3 checked them.
- What pass 3 signed is not broken: the unit tests of the proof and of the
  history pass on the export (P4-R2, R1); the order in `_printed_counts`
  is unchanged (the bound now before the list, the sign-off asked last
  and only when no computed condition failed: S2's 0.0344 fails with a
  sign-off given).
- `8d2e4df` adds Point 8 to ADR-032 and changes no other word (P4-R0).
  Point 8 records an approval of the base session; whether it was given
  is not a thing I can check.
- Pass 3's untried H4 now ran (S8): a file deleted in one commit and added
  again, edited, in the next is caught.

### What was not checked (pass 4)

- The full unit suite, the planted defects of tests/defects (D17
  included) and the gates: the authors' run (round8 and round8b, read; it
  was made on the tree of `c549c6b` but for a docstring rewrap and the
  two expectations of test_accepted.py) and the clean-clone gate of the
  merge (F11). S10 runs the pilot's sign-off check, not D17.
- Issue #43's changes (accepted.py, `csr.judge_texts`, standard/accepted@1/,
  their tests, D15, Point 8's tree): reviewer A.
- Other files of .git that git trusts for the history, of the kind of
  F15: a commit-graph file written by hand with other parents was not
  tried.
- The check run from Windows Python, where `os.devnull` is `nul`: the
  check runs under WSL (Windows Python has no PyYAML).
- `test_the_repository_tracks_no_study_data` of test_kit.py, which needs
  the repository's .git and failed on the export (P4-R2, R1); the file
  and kit.py are unchanged since `bcc2e6e`.

### Signature (pass 4)

SIGNED. The four notes of pass 3 are closed at `8d2e4df`: F14 by a
message, a docstring and a decision 8 that name what the computation does
not try, the CMH test with strata or without first among them; F15 by no
grafts file read, in the unit test's two forms and two of mine; F16 by a
count before any list and a hit worded as what it shows; F17 by the four
points of wording, the check's line counting grid sign-offs and cells
apart. Each fix but two printed numbers fails a unit test when taken
back. New: F18 (note) asks for tests of those two numbers and one
docstring clause. Nothing that pass 3 signed changed: the kit's records,
log and sign-offs have the same blobs, and the pilot's sign-off check
passes at `8d2e4df`. `8d2e4df` adds Point 8 to ADR-032 and changes no
other word.

2026-12-09, reviewer: a fresh context (role `reviewer`).

Verdict: SIGNED

## Pass 5 (f876276)

- Commits reviewed: `c8aeead` (the fixes of pass 4 of issues #43 and
  #39) and `f876276` (ADR-032 Point 9 and a section of
  docs/reports/issue-43.md), against `8d2e4df` (pass 4). The brief named
  `c8aeead`; the head of `track/real` moved to `f876276` during the
  pass, and the coordinator asked for the section under that name. `git
  diff --stat c8aeead f876276`: ADR-032.md 8 lines and issue-43.md 74
  lines added, nothing removed, nothing under src/, tests/, kits/ or
  standard/. `git diff --stat 8d2e4df f876276`: 19 files, 1828
  insertions, 139 deletions; of them issue #43's (accepted.py,
  standard/accepted@1/, standard/versions.yaml, versions.py,
  standard/BACKLOG.yaml, test_accepted.py, test_versions.py, D15's new
  plant, issue-43.md and its review, lesson 117) are reviewer A's and not
  reviewed here.
- Reviewer: a fresh context (reviewer B of the brief of pass 5). Passes 1
  to 4 above are another reviewer's; I read them as such.
- Date: 2026-12-09
- The worktree: HEAD `c8aeead` when the pass began and `f876276` when the
  run started and after it; `git status --short` empty before the run;
  after it only docs/reports/issue-43.review.md is modified (reviewer A's
  pass, at work in the same worktree; my run writes no tracked file).
  The unit tests, the plants and my cases run on an export of `c8aeead`
  (`git archive`, Windows git, extracted into
  /root/scratch/review-refcheck-b-5/export); the planted defects D15 and
  D17 and the pilot's sign-off check run in the worktree at `f876276`,
  whose code is that of `c8aeead` (D17 and the check need the git
  history).

### What was read (pass 5)

- The brief of pass 5 and the coordinator's message (the new head); the
  sections "How to run things", "Additions to 'How to run things'" and
  "Output" of the briefs of passes 1 to 4 (the lock lines replaced by
  pass 5's); pass 4 of this file in full (F18); the authors' run
  (refcheck.authors-run-pass5.txt: strict9 and which9, issue #43's;
  round9b, ruff and the ASCII check clean, nine unit test files 446
  passed, D9, D11, D15, D16, D17 5 passed, slot 0 through main's hold).
- `git diff 8d2e4df c8aeead` of src/specfirst/machine/csr.py,
  references.py, tests/unit/test_references.py,
  tests/unit/test_csr_method.py, docs/reports/issue-39.md and kits/ in
  full; of docs/decisions/ADR-032.md, docs/state/real.md, docs/lessons.md
  and tests/defects/test_defects.py in full, to see what of issue #39
  they touch; `git diff c8aeead f876276` of ADR-032.md (Point 9).
- Line by line at `c8aeead`: csr.py `TABLE_TESTS`, `_printed_counts` (its
  docstring and the message of a missing sign-off), `_printed_value`,
  `text_sha256`, the message of `cells_reproduced` in `judge_texts`;
  references.py `signoff_problems`, `_cell_signoff_problems`,
  `cell_signoffs`, `checks`; test_csr_method.py (the helpers `judged`
  and `printing`, the two tests of the message);
  test_references.py (the helpers `signed`, `signoff`, `cell_signoff`,
  `test_the_check_of_a_kit_counts_the_sign_offs_by_role`);
  test_accepted.py `test_a_verdict_names_every_fact_that_differs`; D15's
  plant "the entry made again for our footnote with a week"; ADR-032
  decision 8 (the clause "no test of the proof") and "Amendments after
  the fourth review pass" (its first paragraph).

SHA-256 at `c8aeead` (`git show c8aeead:<file> | sha256sum`; the first
five also in the export; the files of the kit, references.py and build.py
as pass 4 recorded them at `8d2e4df`):

| File | SHA-256 |
| --- | --- |
| src/specfirst/machine/csr.py | `efbe3ddcb2b9849e43fedc10fc1db61fbc4bc6102521d2129ee2ab39e320163e` |
| src/specfirst/machine/references.py | `ea58f04919b2b8c49be50edd69b1c4896c4bd13070aabbd7558866081eafaceb` |
| tests/unit/test_csr_method.py | `71f4215d35412e3c9026b71165458f7d2e441ee28dcf65361ad76bd69b8498f2` |
| tests/unit/test_references.py | `1492c9b9cae12685ed8d21a302d88eb76a2ddc9d790fc972b3f237767b6655d5` |
| tests/defects/test_defects.py | `9c5c7e3856fe3c3c6faab7d985ed92eb8789a5b2a37ddf6a074cbf3b8c080894` |
| src/specfirst/machine/build.py | `3c4d5231671f476e558de162ed5537cefd19ed6f8be55d77bf6449c8a3aea0d6` |
| kits/cdiscpilot01/kit.yaml | `c5a30a3799017244c67e2ba78cd4dc364becb740ab78a2a04cc58888ba69479c` |
| kits/cdiscpilot01/gold/references.log.jsonl | `6aa0da06364edb0474aa35f5533b1dffb2d75af67313df41a60219a29fe5094a` |
| kits/cdiscpilot01/gold/signoffs.jsonl | `f3a0f4193703b1bb9690cb830d9296e67aea2aa515d496e851c7398e4fc3b386` |
| docs/decisions/ADR-032.md | `8ad4d40b7f4743733416d8c330c07a2884c1f1ba9d4c7f3ced67f702496a30e3` |
| docs/reports/issue-39.md | `20cd1108d6f85992948f385036f809b82f4fac7ba45b0d794014564514d06da8` |
| docs/state/real.md | `1e2bfa84d58c842fb0e041b04250a03ac13f43bb8ad74bd79677276feeb1d71b` |

### What was run (rule R8, pass 5)

The scripts are in the session's scratchpad, folder b5 (prep.sh,
dryplant.sh, plant.py, scen.py, inner.sh, outer.sh); outputs and copies
under /root/scratch/review-refcheck-b-5. Each is run from Git Bash as
`MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash -l <script>`; each starts
`cd /mnt/d/trial_work/specfirst-real && . scripts/env.sh && unset GIT_DIR
GIT_WORK_TREE GIT_INDEX_FILE` (GIT_ variables 0 every time). No script ran
`eval "$(python -m specfirst.paths)"`. Python 3.12.3, git 2.43.0,
`PYTHONDONTWRITEBYTECODE=1`. Everything that runs a test, a plant, a case
or a check is one job, inner.sh, started as a background job through
main's slot hold (outer.sh: `env -u SPECFIRST_HEAVY_LOCK -u
SPECFIRST_HEAVY_SLOTS python3 <scratchpad>/resmain/resources.py hold
review -- bash inner.sh`, output locked.out); prep.sh and dryplant.sh
only extract, copy, lint and replace text (no lock).

P5-R0. Scope (Windows git, no lock):

```text
$ git rev-parse --short=12 {8d2e4df,c8aeead}:<f>
kits/cdiscpilot01/kit.yaml                   c53503f6c71f  c53503f6c71f
kits/cdiscpilot01/gold/references.log.jsonl  9ba1bfd69af3  9ba1bfd69af3
kits/cdiscpilot01/gold/signoffs.jsonl        037d7893cf85  037d7893cf85
kits/cdiscpilot01/README.md                  bab7dd3640b9  bab7dd3640b9
src/specfirst/machine/csrparse.py            7e45a8c8c8fc  7e45a8c8c8fc
src/specfirst/machine/references.py          841a2fdbf2ac  841a2fdbf2ac
src/specfirst/machine/build.py               4416cccecb2b  4416cccecb2b
src/specfirst/machine/methods.py             ca974aaaef92  ca974aaaef92
src/specfirst/gates.py                       bc4b62e8d397  bc4b62e8d397
src/specfirst/kit.py                         72f3a64756ca  72f3a64756ca
src/specfirst/cli.py                         acea7fb75b86  acea7fb75b86
src/specfirst/paths.py                       56eae4a7a609  56eae4a7a609
standard/methods                             795292bddcce  795292bddcce
standard/schemas                             5103b93b8350  5103b93b8350
PLAN.md                                      33eae5772ffd  33eae5772ffd
$ git diff 8d2e4df c8aeead -- src/specfirst/machine/csr.py | grep -c '^[+-][^+-]'
4
$ git diff 8d2e4df c8aeead -- src/specfirst/machine/csr.py
@@ -364,8 +364,8 @@ def _printed_counts(...)
-      decimals, nor another method the registry has, nor a test of two arms or without
-      a category gives the CSR's text;
+      decimals, nor the other test of TABLE_TESTS, nor a test of two arms or without a
+      category gives the CSR's text;
$ git diff --stat c8aeead f876276 -- src tests kits standard PLAN.md docs/reports/issue-39.md docs/state
(nothing)
$ git diff --stat c8aeead f876276
 docs/decisions/ADR-032.md |  8 +++++
 docs/reports/issue-43.md  | 74 +++++++++++++++++++++++++++++++++++++++++++++++
 2 files changed, 82 insertions(+)
$ git rev-parse c8aeead:standard/accepted@1 f876276:standard/accepted@1
40fa9f03a2aa38072edbc3218de07391de9d2c6f
40fa9f03a2aa38072edbc3218de07391de9d2c6f
$ git diff 8d2e4df c8aeead -- docs/reports/issue-39.review.md | grep -c '^-[^-]'
0
$ git diff --check 8d2e4df f876276 -- <csr.py, the two unit test files, issue-39.md, ADR-032.md, real.md>; echo $?
0
$ git grep -n -i "another method the registry has\|other method the registry\|every method of the registry\|any method of the registry\|other test of TABLE_TESTS" f876276 -- src/specfirst/machine/csr.py docs/decisions/ADR-032.md docs/reports/issue-39.md docs/state/real.md kits/cdiscpilot01/README.md tests/unit/test_csr_method.py
f876276:docs/decisions/ADR-032.md:667:`TABLE_TESTS`, not every method of the registry.
f876276:src/specfirst/machine/csr.py:367:      decimals, nor the other test of TABLE_TESTS, nor a test of two arms or without a
```

(The hit in ADR-032 is the amendment that records the fix; the one in
csr.py is the fix. The diff of
references.py, kits/ and csrparse.py is empty; csr.py changes by the two
docstring lines only, so `_printed_counts`, `text_sha256` and the message
of `cells_reproduced` are the code pass 4 signed.)

P5-R1. The export, ruff and the bytes (prep.sh, no lock):

```text
$ ruff check src/specfirst/machine/csr.py src/specfirst/machine/references.py tests/unit/test_csr_method.py tests/unit/test_references.py tests/defects/test_defects.py
All checks passed!
$ (bytes above 127, CR, final LF of csr.py, the two unit test files, test_defects.py, ADR-032.md,
   issue-39.md, real.md, lessons.md)
8 files, faults 0
$ dryplant.sh   (each plant's text found exactly once; the copy parses; restored)
planted F18-cells-zero: 1 replacement(s) ... planted F18-hash-of-ours: 1 replacement(s); restored
```

P5-R2. Under the heavy lock (inner.sh through outer.sh; queued 13:33:23
UTC behind two other sessions' jobs, slot taken 14:03:43, released
14:06:16):

```text
heavy lock /run/lock/specfirst-heavy.lock: taken after 29 min (slot 0, processors 0-3)
== slot taken 14:03:43 UTC; GIT_ variables: 0
== R1 the export of c8aeead
specfirst from /root/scratch/review-refcheck-b-5/export/src/specfirst/__init__.py
$ python -m pytest -q -p no:cacheprovider --tb=short tests/unit/test_csr_method.py tests/unit/test_references.py \
    tests/unit/test_build.py "tests/unit/test_accepted.py::test_a_verdict_names_every_fact_that_differs"
108 passed in 23.47s
== R2 plants, each in the copy: test_csr_method.py and test_references.py
specfirst from /root/scratch/review-refcheck-b-5/plant/src/specfirst/__init__.py
planted base: 0 replacement(s)
86 passed in 2.75s
planted F18-cells-zero: 1 replacement(s)
FAILED tests/unit/test_references.py::test_the_check_of_a_kit_counts_the_sign_offs_by_role
1 failed, 85 passed in 2.53s
planted F18-cells-any-line: 1 replacement(s)
FAILED tests/unit/test_references.py::test_the_check_of_a_kit_counts_the_sign_offs_by_role
1 failed, 85 passed in 3.03s
planted F18-hash-as-printed: 1 replacement(s)
FAILED tests/unit/test_csr_method.py::test_the_hash_a_missing_sign_off_asks_for_is_of_the_text_without_its_blanks
1 failed, 85 passed in 2.65s
planted F18-hash-stripped: 1 replacement(s)
FAILED tests/unit/test_csr_method.py::test_the_hash_a_missing_sign_off_asks_for_is_of_the_text_without_its_blanks
1 failed, 85 passed in 2.96s
planted F18-text-sha256-as-printed: 1 replacement(s)
FAILED tests/unit/test_csr_method.py::test_the_hash_a_missing_sign_off_asks_for_is_of_the_text_without_its_blanks
1 failed, 85 passed in 2.26s
planted F18-hash-of-ours: 1 replacement(s)
FAILED tests/unit/test_csr_method.py::test_the_missing_sign_off_says_what_the_proof_did_not_try
FAILED tests/unit/test_csr_method.py::test_the_hash_a_missing_sign_off_asks_for_is_of_the_text_without_its_blanks
2 failed, 84 passed in 2.39s
== R3 my cases (scen.py, on the export)
== T1 the CSR text of the new unit test, and others with blanks
T1 '< 0.0001': printed ('<', '0.0001'); problems 1; asks for a sign-off True; gives text_sha256 True; == squeezed True; gives as printed False
   signed with the hash it gives: classified {'cell:Out1/r2/c4': 'method_not_in_registry'}, problems 0; with the hash as printed: classified {}, problems 1
T1 '<0.0001': printed ('<', '0.0001'); problems 1; asks for a sign-off True; gives text_sha256 True; == squeezed True; gives as printed False
   signed with the hash it gives: classified {'cell:Out1/r2/c4': 'method_not_in_registry'}, problems 0; with the hash as printed: classified {'cell:Out1/r2/c4': 'method_not_in_registry'}, problems 0
T1 ' 0.0200 ': printed ('', '0.0200'); problems 1; asks for a sign-off True; gives text_sha256 True; == squeezed True; gives as printed False
   signed with the hash it gives: classified {'cell:Out1/r2/c4': 'method_not_in_registry'}, problems 0; with the hash as printed: classified {}, problems 1
T1 '0.02 00': printed ('', '0.0200'); problems 1; asks for a sign-off True; gives text_sha256 True; == squeezed True; gives as printed False
   signed with the hash it gives: classified {'cell:Out1/r2/c4': 'method_not_in_registry'}, problems 0; with the hash as printed: classified {}, problems 1
T1 '<\t.001': printed ('<', '.001'); problems 1; asks for a sign-off True; gives text_sha256 True; == squeezed True; gives as printed False
   signed with the hash it gives: classified {'cell:Out1/r2/c4': 'method_not_in_registry'}, problems 0; with the hash as printed: classified {}, problems 1
== T2 the check's line, cell lines of several kinds (helpers of test_references)
T2 a reviewer's grid line only: True | ...by a person's role: 0); 0 cells signed off by a person's role; pass
T2 and an owner's cell line: True | ...by a person's role: 0); 1 cells signed off by a person's role; pass
T2 and an owner's and an SME's line, same cell and text: True | ...by a person's role: 0); 1 cells signed off by a person's role; pass
T2 and two cells: True | ...by a person's role: 0); 2 cells signed off by a person's role; pass
T2 and a reviewer's cell line: False | ...by a person's role: 0); 0 cells signed off by a person's role; FAIL
T2 and a cell line of another class: False | ...by a person's role: 0); 0 cells signed off by a person's role; FAIL
== R4 the worktree (f876276): the planted defects D15 and D17, and the pilot's sign-off check
specfirst from /mnt/d/trial_work/specfirst-real/src/specfirst/__init__.py
$ SPECFIRST_STRICT=1 python -m pytest tests/defects -s -q -p no:cacheprovider --tb=short -k "D15 or D17"
defects exit 0
unchanged, Out14-3-01: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-03: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-05: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-11: 7 texts, 5 identical, 2 accepted {'footnote_reworded': 1, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-13: 8 texts, 6 identical, 1 accepted {'same_analysis_set': 1}, 1 differ, 1 classified; 0 problems
(D15: 30 lines "planted, ...: 1 problems", among them:)
planted, a footnote with a bound around another side of its number: 1 problems, for example: footnote 3: differs from the CSR (mark): a difference with no class
planted, the entry made again for our footnote with a week: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: the footnotes differ in more than their method (number, mark), which cells_reproduced d
unchanged, Out14-3-01: grid bb796f877f7e, 0 problems
unchanged, Out14-3-03: grid eab44485ab6d, 0 problems
unchanged, Out14-3-05: grid 3622626110ec, 0 problems
unchanged, Out14-3-11: grid d08558c106ab, 0 problems
unchanged, Out14-3-13: grid 3417b204c4ce, 0 problems
unchanged: 5 records, 5 signed off at their present grid, by role {'reviewer': 5}; 0 problems
(D17: 12 lines "planted, ...: 1 problems": a cell of the parsed grid changed; another parser, poppler,
 source behind the same grid; a record of another page; the record left out; an earlier sign-off
 changed; removed; a sign-off by a person's name; for no reference; a re-pinned grid without a new
 sign-off; the sign-offs moved to another file)
2 passed, 114 deselected in 66.06s (0:01:06)
S10 references: 5 records for 5 outputs with a reference; 5 of them signed off at their present grid (grid sign-offs by role: reviewer 5; by a person's role: 0); 0 cells signed off by a person's role; pass
S10 result True (35.0 s)
== released 14:06:16 UTC
```

(The plants: plant.py restores csr.py and references.py of a full copy
of the export from the export, then replaces one text, found exactly
once, and the two unit test files run in the copy. F18-cells-zero is the
authors' plant, `cells = 0` in `checks`; F18-cells-any-line counts one
cell more than `cell_signoffs` gives; F18-hash-as-printed is the
authors' plant (pass 4's F14-hash-with-blanks), the message giving the
SHA-256 of the CSR's text as printed; F18-hash-stripped gives the SHA-256
of the text with its outer blanks taken off only; F18-text-sha256-as-printed
changes `text_sha256` itself to keep the blanks, so the check and the
message agree with each other and not with decision 8; F18-hash-of-ours
gives the hash of our text. scen.py calls `csr.judge` through the helpers
of test_csr_method.py (the invented 2 x 3 table, `test.chisq`, pattern
`X.XXXX`) with no sign-off, then with a sign-off holding the hash the
message gives and one holding the SHA-256 of the text as printed; and
`references.checks` on scratch repositories made with the helpers of
test_references.py, the log holding the record. S10 runs
`references.checks` of the worktree on its own kit and history, git read
only.)

### The finding of pass 4

- F18 (note): closed, point by point.
  (1) The docstring of `csr._printed_counts` now says "nor the other
  test of TABLE_TESTS" where it said "nor another method the registry
  has" (P5-R0): it no longer claims more than the loop runs (`tests`,
  the two of `TABLE_TESTS`), and its last condition names `test.cmh` as
  not tried. No other text of my scope says the proof runs every method
  of the registry (P5-R0, the grep); ADR-032 decision 8 said it rightly
  already.
  (2) `test_the_check_of_a_kit_counts_the_sign_offs_by_role` writes an
  owner's cell line beside the reviewer's grid line and holds the check's
  line to "1 cells signed off by a person's role". `cells = 0` fails it,
  as the authors say, and so does a count one too high (P5-R2,
  F18-cells-zero, F18-cells-any-line). The line counts distinct cells
  and texts and no line that signs nothing: an owner's and an SME's line
  for one cell and text are 1, two cells 2, a reviewer's cell line or one
  of another class 0 and the check fails (T2).
  (3) `test_the_hash_a_missing_sign_off_asks_for_is_of_the_text_without_its_blanks`
  judges the CSR text "< 0.0001" without a sign-off; the one problem is
  the missing sign-off (the text is read as a bound, no table of the
  invented counts is below it: T1), and the test holds it to
  `text_sha256` of the text and not to the SHA-256 as printed. The
  message giving the hash as printed fails it, as the authors say, and
  so do the outer blanks taken off only, and `text_sha256` itself
  keeping the blanks, which the older test could not see (P5-R2). On
  four texts with a blank (a blank after the bound, a leading and a
  trailing blank, one inside the number, a tab after the bound) the hash
  the message gives signs the cell and the hash as printed does not (T1).
- Nothing else of issue #39 changed: kit.yaml, gold/references.log.jsonl,
  gold/signoffs.jsonl, the kit's README.md, references.py, csrparse.py,
  build.py, gates.py, kit.py, cli.py, paths.py, methods.py,
  standard/methods/, standard/schemas/ and PLAN.md have the blobs of
  `8d2e4df` (P5-R0); csr.py differs by the two docstring lines only, so
  the code of `printed_counts` and the message of `cells_reproduced` are
  the same. The pilot's sign-off check passes at `f876276` (S10: five
  records, five signed off at their present grid by the role
  `reviewer`, no person's grid sign-off, no cell), and D17's twelve
  planted cases fail the check (P5-R2, R4).
- The new expectations of issue #43's F23. `test_a_verdict_names_every_fact_that_differs`
  passes with "mark" after "number" (P5-R2, R1). D15's plant "the entry
  made again for our footnote with a week" now expects "(number, mark)",
  and the run prints exactly that (R4): the message is built from the
  facts of the verdict after the method (`judge_texts`, unchanged), so
  only the facts moved; the old expectation, "(number)", is no substring
  of the new message, and the new one holds both facts. The proof still
  fails
  there for the reason pass 2 of issue #43 asked (the footnotes differ in
  more than their method). D15's unchanged lines give the pilot's 42
  verdicts as the authors' run does (26 identical, 15 accepted, 1
  differs and classified).

### New findings (pass 5)

None.

### Answers to the brief of pass 5

- F18, first point: true (P5-R0).
- F18, second point: true; the authors' plant `cells = 0` fails the test,
  and so does mine (P5-R2).
- F18, third point: true; the authors' plant (the hash as printed in the
  message) fails the test, and so do two of mine the older test passed
  (P5-R2); the code is right on texts with blanks of four kinds (T1).
- Nothing else of issue #39 changed (P5-R0, S10, D17); the two
  expectations of F23 hold the same message code (R1, R4).
- `f876276` adds ADR-032 Point 9 and a section of issue-43.md and nothing
  of issue #39: Point 9 records an approval of the base session of the
  diff `8d2e4df` to `c8aeead` and names the tree of `accepted@1` at both
  commits (P5-R0); whether the approval was given is not a thing I can
  check.

### What was not checked (pass 5)

- The full unit suite, the planted defects D9, D11 and D16, and the
  gates: the authors' run (round9b, read: nine unit test files 446
  passed, five defects passed, on the tree of `c8aeead`), and the
  clean-clone gate of the merge (F11).
- Issue #43's changes (accepted.py, standard/accepted@1/, its pins, their
  tests, D15's new plant, issue-43.md and the section `f876276` adds):
  reviewer A. Of them I read only what the brief names for issue #39
  (the two expectations of F23).
- The five grids against their pages: unchanged since pass 1 signed
  them (the same records and the same grid hashes, D17's unchanged
  lines).

### Signature (pass 5)

SIGNED. F18 is closed at `c8aeead`, and `f876276` changes no code: the
docstring of `_printed_counts` claims no more than the proof runs, and the
two numbers pass 4 found unheld are each held by a unit test that fails
when the number is wrong (the authors' two plants and four of mine). Nothing
that pass 4 signed changed: the kit's records, log and sign-offs, the
history check and the code of `printed_counts` have the same blobs, the
pilot's sign-off check passes, and D15 and D17 pass at `f876276`. No new
findings.

2026-12-09, reviewer: a fresh context (role `reviewer`).

Verdict: SIGNED

## Addendum to pass 5: the fix of CI's two cases (8570bd2)

- Commit reviewed: `8570bd2` ("Test: the manifests of
  test_a_manifest_of_another_shape_is_refused made in the test"), on
  `2b425d3`, the commit CI ran (`git branch -a --contains 2b425d3`:
  track/real and origin/track/refcheck). `git show --stat 8570bd2`:
  docs/lessons.md 1 line added, docs/reports/issue-39.md 22 added,
  docs/state/real.md 2 added and 1 removed, tests/unit/test_references.py
  17 added and 13 removed; nothing under src/, kits/ or standard/.
- Reviewer: a fresh context (role `reviewer`) that had not seen this work
  before. Passes 1 to 5 above are other reviewers'.
- Date: 2026-12-12
- The worktree: HEAD `8570bd2`; `git status --short` empty before my runs
  and after them. I wrote no tracked file except this section. The tests
  ran on copies in the session's scratchpad (under
  /mnt/c/Users/<user>/AppData/Local/Temp, written `<scratchpad>` below)
  and on the worktree's file, which is the same bytes as the copy of
  `8570bd2`.

### What was read (addendum)

- `git show 8570bd2` in full, and the old file
  `8570bd2^:tests/unit/test_references.py`.
- tests/unit/test_references.py at `8570bd2`, lines 1 to 400 and 455 to
  583: the helpers `manifest`, `record_now`, `change`, `signoff`,
  `cell_signoff`, the autouse fixture `poppler` and every parametrize
  list.
- src/specfirst/machine/csrparse.py `poppler_version`;
  src/specfirst/machine/references.py `record`; src/specfirst/kit.py
  `ReferenceRecord.as_dict` and the block of `parse_kit` that reads the
  references (lines 514 to 551). The shape check (kit.py:525-539) refuses
  an entry and goes on to the next one (`continue`), so the checks
  "is no output with a reference" and "has two records" (kit.py:540-543)
  are never reached for a refused entry. All problems are joined by "; "
  into one KitError, which `pytest.raises(match=...)` searches.
- .github/workflows/ci.yml: the job `checks` installs no system package,
  so it has no poppler-utils and no R. The CI log of run 48973427790 (the
  step "Unit tests", 143 lines, saved by the coordinator).
  docs/reports/issue-43.md lines 545 to 553 (`make test` on `ee29dc4`) and
  `git diff --stat ee29dc4 2b425d3` (two docs files only).
- The test files this work changed against `7d59929` (its merge base
  with main): tests/defects/test_defects.py (D15 to D17 are functions in
  it; there are no files test_d15* to test_d17*), and in tests/unit/
  test_accepted.py, test_csr_method.py, test_csr_texts.py,
  test_csrparse.py, test_efficacy.py, test_gates.py, test_kit.py,
  test_references.py and test_versions.py. Read for each: its
  parametrize lists, module-level names and fixtures (`git grep -n` on
  those paths), and what it calls at collection, by a scan of its syntax
  tree (A-R5).

### The commands and their output (addendum)

The scripts are review26.sh, review26b.sh, review26c.sh, review26d.sh,
review26_plant.py and review26_ast.py, plus review26_bin/git, a wrapper
`exec /usr/bin/git "$@"`. The wrapper gives a run of the whole file git
without /usr/bin, and so without pdftotext. Each script ran from Git Bash
as `MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash -l <script>` and
begins with `cd /mnt/d/trial_work/specfirst-real || exit 1` and
`. scripts/env.sh && unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE`. The runs
use `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`. No lock was
taken (single test files only). `<venv>` is `dirname $(command -v python)`
after env.sh. The copies of the old and the new file each run in a folder
of their own, without the repository's pytest configuration and conftest
(specfirst comes from the worktree's src, through the virtual
environment). The worktree's file runs in place, with both. The first
call of review26d.sh stopped in WSL itself (Wsl/Service/0x8007274c)
before the script ran; the second call ran it.

A-R0. The copies and the machine (Windows git, then review26.sh):

```text
$ git show 8570bd2^:tests/unit/test_references.py | sha256sum
86094807fcbc6e2290ee725dcbefbee412093c7be3472bb149af1d5c87cbbf48
$ git show 8570bd2:tests/unit/test_references.py | sha256sum
ccfe2255c2ee35ddb06cf38ae1f37f36f678c5d92d16917ced8a1a391ef8c405
$ cmp <copy of 8570bd2> tests/unit/test_references.py
(equal)
$ git diff --stat 8570bd2^ 8570bd2 -- src kits standard tests
 tests/unit/test_references.py | 30 +++++++++++++++++-------------
GIT_ variables: 0
Python 3.12.3
pytest 9.2.0
specfirst from /mnt/d/trial_work/specfirst-real/src/specfirst/__init__.py
full PATH: pdftotext /usr/bin/pdftotext; pdftotext version 24.02.0; Rscript /usr/bin/Rscript
venv folder alone: pdftotext ''; poppler_version ''
venv and the git wrapper: pdftotext ''; git <scratchpad>/review26_bin/git; Rscript ''
with pdftotext: poppler_version '24.02.0'
```

A-R1. The cause, on the old file (a copy of `8570bd2^`; review26.sh,
review26b.sh):

```text
$ PATH=<venv> python -m pytest test_references.py -q -p no:cacheprovider --tb=no -rf -k manifest_of_another_shape
FAILED test_references.py::test_a_manifest_of_another_shape_is_refused[data4-'Out2' is no output with a reference]
FAILED test_references.py::test_a_manifest_of_another_shape_is_refused[data5-output 'Out1' has two records]
2 failed, 9 passed, 35 deselected in 0.38s
$ python -m pytest test_references.py -q -p no:cacheprovider --tb=no -rf -k manifest_of_another_shape   (full PATH)
11 passed, 35 deselected in 0.41s
$ PATH=<venv>:<git wrapper> python -m pytest test_references.py -q -p no:cacheprovider --tb=no -rf   (the whole file)
FAILED test_references.py::test_a_manifest_of_another_shape_is_refused[data4-'Out2' is no output with a reference]
FAILED test_references.py::test_a_manifest_of_another_shape_is_refused[data5-output 'Out1' has two records]
2 failed, 44 passed in 7.19s
$ PATH=<venv> python -m pytest test_references.py -q -p no:cacheprovider --tb=short -k "manifest_of_another_shape and (data4 or data5)" | grep "Actual message" | sort -u
E     Actual message: 'references[0]: a reference record has exactly output, source (file, sha256, page, table), parser (module, sha256, poppler) and grid; `specfirst kit lock <kit> --references` writes it'
E     Actual message: 'references[0]: a reference record has exactly output, ... writes it; references[1]: a reference record has exactly output, ... writes it'
$ grep -o "E         Actual message: .*" <the CI log> | sort -u
(the same two messages, character for character)
$ (the old module imported without pdftotext; parser.poppler of data4's record, made at import)
data4 parser block: ""
```

A-R2. The fix, on the new file (review26.sh):

```text
(a copy of 8570bd2)
$ PATH=<venv> python -m pytest test_references.py -q -p no:cacheprovider --tb=no -rf -k manifest_of_another_shape
11 passed, 35 deselected in 0.39s
$ python -m pytest test_references.py -q -p no:cacheprovider --tb=no -rf -k manifest_of_another_shape   (full PATH)
11 passed, 35 deselected in 0.39s
(the worktree's file, with the repository's configuration)
$ python -m pytest tests/unit/test_references.py --collect-only -q -k manifest_of_another_shape
test_a_manifest_of_another_shape_is_refused[<lambda>-a reference record has exactly0]
(the same with exactly1, exactly2, exactly3)
test_a_manifest_of_another_shape_is_refused[<lambda>-'Out2' is no output with a reference]
test_a_manifest_of_another_shape_is_refused[<lambda>-output 'Out1' has two records]
(five more, each `<lambda>-` and its message)
11/46 tests collected (35 deselected) in 1.59s
$ PATH=<venv> python -m pytest tests/unit/test_references.py -q -p no:cacheprovider --tb=no -rf -k manifest_of_another_shape
11 passed, 35 deselected in 1.75s
$ python -m pytest tests/unit/test_references.py -q -p no:cacheprovider --tb=no -rf -k manifest_of_another_shape   (full PATH)
11 passed, 35 deselected in 1.80s
$ PATH=<venv>:<git wrapper> python -m pytest tests/unit/test_references.py -q -p no:cacheprovider --tb=no -rf   (the whole file)
46 passed in 7.76s
$ python -m pytest tests/unit/test_references.py -q -p no:cacheprovider --tb=no -rf   (the whole file, full PATH)
46 passed in 5.42s
$ ruff check tests/unit/test_references.py
All checks passed!
$ (bytes above 127, CR and the final LF of the four files of the commit)
tests/unit/test_references.py non-ASCII 0 CR 0 final LF True
docs/lessons.md non-ASCII 0 CR 0 final LF True
docs/reports/issue-39.md non-ASCII 0 CR 0 final LF True
docs/state/real.md non-ASCII 0 CR 0 final LF True
```

A-R3. Same manifests, same messages (review26d.sh). The old module is
imported with pdftotext 24.02.0 on the PATH, so its records are made at
import with the value the fixture gives. Then `csrparse.poppler_version`
is replaced by `lambda: "24.02.0"` and each new lambda is called:

```text
poppler_version at import: 24.02.0
cases: 11 11
data0: same manifest True, same message True
(data1 to data9 the same)
data10: same manifest True, same message True
```

A-R4. Plants (review26_plant.py writes a copy with one text replaced,
found exactly once: `1 replacement(s)` for each of the six). Each runs
with `-k manifest_of_another_shape` (review26.sh, review26c.sh):

```text
p1 (new file) data4 expects "'Out3' is no output with a reference"
   full PATH and venv alone: FAILED [<lambda>-'Out3' is no output with a reference]; 1 failed, 10 passed
p4 (new file) data5 expects "output 'Out2' has two records"
   full PATH and venv alone: FAILED [<lambda>-output 'Out2' has two records]; 1 failed, 10 passed
p5 (new file) data5 holds one record only
   full PATH and venv alone: FAILED [<lambda>-output 'Out1' has two records]; 1 failed, 10 passed
p2 (new file) change() returns the record unchanged
   full PATH and venv alone: FAILED exactly0, exactly1, exactly2, exactly3, 'Out2' is no output ...; 5 failed, 6 passed
p3 (new file) the fixture `poppler` gives ""
   full PATH: FAILED [<lambda>-'Out2' is no output with a reference], [<lambda>-output 'Out1' has two records]; 2 failed, 9 passed
   venv alone: 2 failed, 9 passed
p2old (old file) change() returns the record unchanged
   venv alone: FAILED data4, data5; 2 failed, 9 passed   (data0 to data3 pass with nothing planted)
   full PATH:  FAILED data0, data1, data2, data3, data4; 5 failed, 6 passed
```

A-R5. What the work's test files call at collection (review26_ast.py).
The scan covers module-level statements, class bodies, decorators and
default arguments, not the bodies of functions or lambdas. A call of a
function of the same module is followed into its body. Names that
contain poppler, pdftotext, Rscript, which, subprocess, run, record,
read_table, environ, getenv, engine, load_kit, repo_root or cache_dir are
reported as suspicious:

```text
tests/unit/test_references.py  hexdigest, hashlib.sha256, cell_signoff(6) (through it json.dumps, line.update), pytest.fixture, parametrize(5); suspicious: none
tests/unit/test_accepted.py    Arm(3), Path(...).resolve, FOOTNOTE.replace, Verdict(62), chr(22), fixture, parametrize(17); suspicious: none
tests/unit/test_kit.py         manifest(10), with_file(6) (through them data.update, entry.update), parametrize(1); suspicious: none
tests/unit/test_csrparse.py    line(4), join, parametrize(1); suspicious: none
tests/unit/test_csr_texts.py   csr.parse(1), csr.text_sha256(3), grid.Shown(2), line(5), dict(6), OURS.replace(2), parametrize(3); suspicious: none
tests/unit/test_csr_method.py  methods.chisq_p(3), methods.fisher_exact_p(3), methods.pattern_text(8), csr.text_sha256(2), grid.Shown(1), printing(9), changed(5), seen(3), parametrize(1); suspicious: none
tests/unit/test_efficacy.py    line(9), toy.operation(5), grid.Shown(2), parametrize(5); suspicious: none
tests/unit/test_gates.py       (nothing)
tests/unit/test_versions.py    parametrize(1); suspicious: none
tests/defects/test_defects.py  list(2), fixture, parametrize(1) (the names of the cases only); suspicious: none
```

(`csr.parse` is csrparse.parse, which parses a page given as text; no
pdftotext runs. The only autouse fixture in these files is `poppler`. The
in-test patches of test_csr_method.py, `FISHER_MAX_TABLES` and
`MAX_SUB_TABLES`, do not affect the module-level values. Those values are
our results at the default limits, and the tests change a limit only to
make the exact test refuse. test_defects.py is marked `evidence`, which
CI deselects.)

### Findings (addendum)

The four checks of the brief:

1. The cause: confirmed. With pdftotext off the PATH the old file fails
   exactly CI's two cases, with CI's two messages, and with pdftotext on
   the PATH it passes (A-R1). In the failing run, the record made at
   import has an empty `parser.poppler`. The shape check refuses that
   entry and skips to the next (kit.py:525-539), so the checks that
   data4 and data5 name (kit.py:540-543) are never reached. CI's totals
   also add up to WSL's count from `make test` on `ee29dc4`:
   2 + 3106 + 36 = 3144.
2. The fix: correct. All 11 cases build the same manifest with the same
   expected message as before (A-R3). They are now built under the
   fixture. With the fixture giving "", the two fail again whatever the
   PATH (p3); with the fixture as committed they pass whatever the PATH
   (A-R2). Each case fails when its defect or its expectation is planted
   wrong (p1, p2, p4, p5). The manifest is made before `pytest.raises`
   (test_references.py:125), so an error while it is made (`record_now`
   parses a kit itself) errors the case rather than passing it.
3. The other test files: none of them reads, at collection, a value that
   a fixture stands in for, or calls pdftotext or Rscript (A-R5). The
   whole of test_references.py passes without pdftotext (A-R2).
4. The texts: the report section gives the job, the step, the totals and
   the two cases with their messages exactly as the CI log has them. Its
   counts are those of my runs: `2 failed, 9 passed, 35 deselected`,
   `11 passed, 35 deselected` both ways, `46 passed`, ruff clean. The
   times are the authors' and differ from mine. "`make test` had passed
   on the same code in WSL" is true: `make test` gave 3144 passed on
   `ee29dc4` (docs/reports/issue-43.md:551-552), and `2b425d3` changes two
   docs files only. 24.02.0 in WSL: A-R0. Lesson 198 and the line in
   docs/state/real.md claim no more than this. For "none on CI's
   machine", see what was not checked.

- F-A1 (note; nothing to change for the signature).
  tests/unit/test_references.py:104-123: the IDs of the cases changed
  from `data0` to `data10` to `<lambda>-<message>`. The four cases that
  share one message became `<lambda>-a reference record has exactly0` to
  `...exactly3` (A-R2, collect-only). The names `data4` and `data5` in
  docs/reports/issue-39.md:247-248 are CI's names for the run on
  `2b425d3`, and they are right there. In the new file, `-k data4`
  selects nothing, so a reader who looks for the case by that name finds
  none. An `ids=` list would
  name the cases again; whether to add one is the authors' call.
- F-A2 (note; nothing wrong as written, one sentence the authors may
  add). docs/reports/issue-39.md:243-255 and docs/lessons.md:204 say that
  CI failed two cases. CI also passed four cases that did not test what
  they plant. Without pdftotext, the shape check refuses every record
  that `record_now()` makes at import. data0 to data3 expect the shape
  check's own message, so they pass whatever `change()` does. With
  `change()` planting nothing, the four still pass without pdftotext and
  fail with it (A-R4, p2old). So CI's 3106 passed include four cases
  that tested only that the machine had no pdftotext. The fix covers
  them too: p2 on the new file fails all five `change()` cases either
  way. The code needs nothing more, and lesson 198's rule names the cause.

### What was not checked (addendum)

- That CI's machine has no pdftotext: the log does not show it. I
  inferred it from four things: ci.yml installs no system package;
  `poppler_version` gives "" when pdftotext is not on the PATH, or when
  its `-v` output holds no "pdftotext version"; `parser.poppler` is the
  only field of a `record_now()` record that can be empty (the SHA-256s
  come from hashlib, the page and the table from the kit); and CI's two
  messages equal those of my run without pdftotext. Either way the record
  there named "", and that is all the texts' reasoning needs.
- Run 48973427790 on GitHub: I read only the saved log (its job, step,
  failures and totals). That the log is that run's, on `2b425d3`, is the
  coordinator's statement.
- `make test`, `make lint`, `make ascii`, any gate, and CI on `8570bd2`.
  The commit changes one file under tests/ and nothing under src/.
- The other test files of the work without pdftotext and R: I did not
  run them. CI's run on `2b425d3` ran them without both and they passed
  (among the 3106), and `8570bd2` changes none of them.
- The scan (A-R5) follows only each module's own helpers. Each call into
  specfirst at collection (`csr.parse`, `csr.text_sha256`,
  `methods.chisq_p`, `methods.fisher_exact_p`, `methods.pattern_text`,
  `grid.Shown`, `toy.operation`) was judged by reading what it is, not
  traced.
- Lesson numbers: 198 follows 197 in docs/lessons.md. Main's last row is
  182 (`git show main:docs/lessons.md`), so this branch's rows are
  renumbered at its merge, as before. `python -m specfirst.lessons` was
  not run.

### Signature (addendum to pass 5)

SIGNED. The cause is the one the authors name. With pdftotext off the
PATH, the old file fails exactly CI's two cases with CI's two messages,
and with pdftotext on the PATH it passes. The records made in the
parametrize list at collection carried an empty `parser.poppler`, and the
shape check refused them before it reached the check each case names. The
fix makes every case's manifest when the test runs, under the fixture
`poppler`. The manifests and messages are the same as before, and they no
longer depend on the machine. Each case fails when its expectation or its
defect is planted wrong. No other test file of this work reads, at
collection, a value a fixture stands in for, or calls a tool CI lacks.
The numbers in the report section and in lesson 198 are those of the CI
log and of my runs. The two notes (F-A1, F-A2) ask for no change to the
fix, and nothing the texts claim is wrong.

2026-12-12, reviewer: a fresh context (role `reviewer`).

Verdict: SIGNED
