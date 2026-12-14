# exam-testonly No exam counts a test-only family: independent review

Rule R7 of PLAN.md. Reviewer: an agent with a fresh context that did not
write the work. Date: 2026-12-13. Correctness only, no style.

Reviewed: branch `track/gen3`, the range `2327578..659c97c`, two commits:
`55e0803` (the refusals, the guard, the gate, the texts) and `659c97c`
(the gate's driver passes `allow_test_only` as a constant, the guard holds
the driver, each refusal row shows its own refusal, the report committed).
`2327578` is `git merge-base origin/main 659c97c`, which is `origin/main`.
`git diff 2327578 659c97c` is 8 files, 419 lines in, 13 out:
src/specfirst/exam/job.py, sealgate.py, workflow.py,
tests/unit/test_exam_job.py, tests/unit/test_exam_workflow.py,
docs/decisions/ADR-041.md (its last section, "Amendment of 2026-12-13"),
docs/exam.md and docs/reports/exam-testonly.md. Also the uncommitted edits
of that report in the working tree, as they stood at the end of the
review (the section "The constant is on the gate's side alone" and the
section "The lines of write_kits"). The gates of the final commit (`make
test` and the gate exam-2, each on a clean clone, after a merge of `main`)
have not run; what they must show is in the section "What the gates must
show".

Result of pass 3 (`2e5aadb..c911b6f`): SIGNED. `1435bc2` settles T10 to
T13 as they were asked; the merge `c911b6f` of main `27580f6` keeps
write_kits whole (the keyword, its call of `refusals`, `given =
out.exists()`, the check after each kit) and both amendments of ADR-041
whole and in date order. Nothing main brought reads a test-only mark or
meets the new lines differently: the code of `c911b6f` is that of
`aa5c4f0`, where read-3a's clean-clone gate exam-2 passed, plus this
change alone. One new finding, not blocking (T14: ADR-041's header and
decision 14 do not point to the amendment of 2026-12-13; section "Pass 3"
at the end).

Result of pass 2 (`659c97c..2e5aadb`): SIGNED. The fixes of T1, T4 to T9
do what they say, T2 and T3 are settled as backlog records, and the
gate's new condition on the real kits holds on the documents the real
generator writes for the gate's ten kits. Four new findings, none
blocking (T10 to T13; section "Pass 2" at the end). Pass 1's result,
below, is kept as it was written.

Result: SIGNED, for `2327578..659c97c` and the report as read. No finding
blocks; T1 to T9 do not. The job refuses every sealed seed while the
held-out family is the stand-in, before any kit is written; the check
after each kit refuses and removes what the job wrote, and nothing else;
the keyword is keyword-only, and its constant is on the gate's side alone
(the base session's check, confirmed below); every plant fails as it
should (my own runs). The texts say what the code does but for one
cross-reference that names a decision not yet written (T2) and three
places that say less than they should (T4, T5, T8).

## How the review was done

- Windows git for the diff and the history. Nothing was read, listed or
  searched outside the worktree and my scratch folders; `reference/` was
  not touched.
- The working tree changed while I reviewed (the second commit was being
  made), so each commit was exported (`git archive 55e0803`, `git archive
  659c97c`) into a scratch copy under WSL's /tmp (`/tmp/sfr55`,
  `/tmp/sfr65`, no .git), and every test and probe of a commit ran there
  under `scripts/env.sh` with `PYTHONPATH` on the copy's src/ (each probe
  prints the module it imported). Only tests/unit/test_exam_freeze.py ran
  in the checkout (it needs git): it, `exam/freeze.py` and `exam/job.py`
  are the same at both commits and in the working tree. The run began
  while the second commit was being made; at the end of the review the
  checkout's src/ and tests/ are those of `659c97c` (`git diff --stat
  659c97c -- src tests`: empty).
- The R5 plants were made in throwaway copies of the scratch copies,
  never in the checkout. No gate, build, clean clone or full `make test`.
- No file of the repository was changed but this one. Nothing committed.
  My scripts (`r5.sh`, `r5b.sh`, `probe.py`, `probe3.py`, `probe4.py`,
  `full.sh`, `full2.sh`) are in my scratch folder (`<user>`'s temporary
  folder) and are not kept; each is described where its output is quoted.

## What I read

- `CLAUDE.md`; ADR-049 decision 4; ADR-041 decisions 13 and 14, the
  amendment of 2026-12-11 and the amendment of 2026-12-13 at both commits;
  ADR-046 (its decision headings, to check a reference); docs/exam.md, the
  owner's steps 5 to 7 and "What the job refuses"; docs/reports/gen-3b.review.md
  (its form); docs/state/gen.md and docs/state/exam.md, the handover of
  the items; docs/state/read.md, the open item of ADR-046 decision 10;
  exam-2 review P11-F2.
- In full: both diffs; src/specfirst/exam/command.py;
  .github/workflows/exam.yml; job.py lines 1 to 470 and 560 to 671;
  workflow.py lines 1 to 200 and `test_only_problems`; sealgate.py lines 1
  to 120 and 300 to the end; the report, committed and in the working
  tree.
- Where the mark is written and read: `documents.write` and
  `documents.problems` (src/specfirst/gen/documents.py lines 405 to 420,
  762 to 775), kits.py lines 260 and 348 (kit.yaml's `documents`),
  natural_families.py lines 50 to 57 and 350 to 357, decisions.py lines 70
  to 77; `roundcheck.secrets_of` and `why`, `roundfiles.KIT_ID`; the top
  CLI's dispatch of `exam` (src/specfirst/cli.py lines 476 to 480); the
  gate's table (src/specfirst/gates.py lines 1371 to 1375 and 2197).

## What I ran, with the key output

A. Scope and form.

```text
$ git diff --shortstat 2327578 659c97c
 8 files changed, 419 insertions(+), 13 deletions(-)
$ for f in <the files of each commit> and the working tree's report: count CR and non-ASCII bytes
docs/decisions/ADR-041.md cr=0 nonascii=0         (both commits)
docs/exam.md cr=0 nonascii=0                      (both commits)
docs/reports/exam-testonly.md cr=0 nonascii=0     (659c97c and the working tree)
src/specfirst/exam/job.py cr=0 nonascii=0
src/specfirst/exam/sealgate.py cr=0 nonascii=0    (both commits)
src/specfirst/exam/workflow.py cr=0 nonascii=0    (both commits)
tests/unit/test_exam_job.py cr=0 nonascii=0
tests/unit/test_exam_workflow.py cr=0 nonascii=0  (both commits)
```

No user folder, e-mail address or token in the range or the report.
command.py and exam.yml are not in the range (unchanged).

B. The three new tests, on each commit.

```text
$ python -m pytest -q -p no:cacheprovider tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py -k "test_only or allow_test_only"
3 passed, 88 deselected in 1.23s     (55e0803)
3 passed, 88 deselected in 1.09s     (659c97c)
```

C. R5 of the refusals and of the guard's first part: `r5.sh` on `55e0803`,
one plant per copy, the same three tests.

```text
== plant B1: the keyword kept, both refusals out (the report's first stage)
E       AssertionError: ['exam: seed exam-a (sealed), 5 kits, round 5', 'exam: sealed for the freeze catalog-4-freeze', 'exam: the code is that of the freeze catalog-4-freeze', 'exam: 5 kits written (sealed)', 'exam: ok'
E       AssertionError: ['exam: seed exam-a (dev), 5 kits, round 1', 'exam: 5 kits written (dev)', 'exam: ok']
FAILED tests/unit/test_exam_job.py::test_a_sealed_seed_is_refused_while_its_kits_would_be_test_only
FAILED tests/unit/test_exam_job.py::test_a_kit_whose_manifest_says_test_only_is_refused_and_the_kits_removed
2 failed, 1 passed, 88 deselected in 0.69s
== plant B2: the refusal before any kit out, the check after each kit kept
FAILED tests/unit/test_exam_job.py::test_a_sealed_seed_is_refused_while_its_kits_would_be_test_only
1 failed, 2 passed, 88 deselected in 0.75s
== plant B3: the check after each kit removes nothing
E       AssertionError: assert not True
E        +  where True = exists()
FAILED tests/unit/test_exam_job.py::test_a_kit_whose_manifest_says_test_only_is_refused_and_the_kits_removed
1 failed, 2 passed, 88 deselected in 0.72s
== plant B4: the guard reads no spread (**)
E           AssertionError: keywords spread into the call
FAILED tests/unit/test_exam_workflow.py::test_neither_exam_kits_nor_a_script_of_the_job_reaches_allow_test_only
== plant B5: the guard reads no script
E           AssertionError: exec 3>&1 ... --mask-fd 3 --allow-test-only ...
FAILED tests/unit/test_exam_workflow.py::test_neither_exam_kits_nor_a_script_of_the_job_reaches_allow_test_only
== plant B6: the guard knows only the underscore spelling
E           AssertionError: an option of exam kits
FAILED tests/unit/test_exam_workflow.py::test_neither_exam_kits_nor_a_script_of_the_job_reaches_allow_test_only
```

B1 gives, assertion for assertion, the output the report quotes for its
first stage. B2 shows that the second guard does not stand in for the
first in the first test (the fake generator writes no mark), and B3 that
the second test holds the removal, not only the line.

D. R5 of the guard's driver part: `r5b.sh` on `659c97c`.

```text
== plant D1: the driver part reads no spread
E           AssertionError: **extra
1 failed, 59 deselected in 0.52s
== plant D2: the driver part takes any value of the keyword
E           AssertionError: os.environ.get("SPECFIRST_ALLOW_TEST_ONLY") == "1"
1 failed, 59 deselected in 0.43s
== plant D3: the driver reads the keyword from its argument again (the code of 55e0803)
FAILED tests/unit/test_exam_workflow.py::test_neither_exam_kits_nor_a_script_of_the_job_reaches_allow_test_only
1 failed, 59 deselected in 0.45s
```

Each branch of the driver part is needed by the test, and the test
refuses `55e0803`'s driver.

E. Probes (`probe.py`, `probe3.py` on `55e0803`, `probe4.py` on `659c97c`;
pure calls, a state in a temporary folder; `job.refusals` and `job.py` are
the same at both commits).

```text
== P1. job.refusals for sealed-1 at the freeze, with the sealed record the row 'recorded' leaves in the gate's state
   exam: refused: the sealed kits would be written in the test-only family h0-test
   exam: refused: a sealed round of the freeze gate-freeze-1 exists (1 record)
  with allow_test_only=True:
   exam: refused: a sealed round of the freeze gate-freeze-1 exists (1 record)
== P2. workflow.test_only_problems on changed copies of command.py
   an option --gate, forwarded by **vars(args): ['src/specfirst/exam/command.py, line 108: write_kits is given keywords by **']
   an option --gate, passed as allow_test_only=args.gate: ['src/specfirst/exam/command.py: names allow_test_only']
   write_kits under another name, keywords spread: []
   functools.partial(job.write_kits, **extra): []
   a helper of job.py that passes the keyword itself: []
== P3. job.log_lines of both refusals, against the content of an empty folder of kits (the log step after the kits are removed)
   exam: log: 7 lines, 0 problems
   exam: ok
== P4. 'allow' (any case) in RUN_SCRIPTS, exam.yml, command.py
   scripts: []
   exam.yml: False  command.py: False
   write_kits default: {'allow_test_only': False}
   guard on the committed driver: []
== P5. driver variants the guard is asked about
   an input chooses between two constant calls: []
   the keyword from a module-level name: ["the gate's driver, line 17: allow_test_only is read from an input, not a constant"]
   write_kits under another name, the keyword from the argument: []
```

```text
$ git grep -n "DRIVER" 659c97c -- src tests scripts .github
src/specfirst/exam/sealgate.py:468:DRIVER = r"""
src/specfirst/exam/sealgate.py:507:    done = subprocess.run([sys.executable, "-I", "-u", "-c", DRIVER, step,
src/specfirst/exam/workflow.py:309:    it; or, in the driver of the gate's steps (`sealgate.DRIVER`), a call that spreads
tests/unit/test_exam_workflow.py:60:    driver = sealgate.DRIVER
$ git grep -n "sealgate" 659c97c -- src     (but sealgate.py itself)
src/specfirst/exam/workflow.py:309: (the same docstring)
src/specfirst/gates.py:1371, 1373, 1375: the gate exam-2's checks, by function name
$ git grep -n "_step(" 659c97c -- src       (sealgate's own helper)
sealgate.py lines 536, 545, 550, 585 (job_check) and 612, 623, 628, 645, 657 (_sealed_round)
$ git show 659c97c:<f> | grep -ci allow     for exam.yml and command.py
.github/workflows/exam.yml allow-count: 0
src/specfirst/exam/command.py allow-count: 0
```

F. The test files, lint and the workflow's rules (`full.sh`, `full2.sh`).

```text
== the commit 55e0803 (scratch copy): test_exam_job.py, test_exam_workflow.py
91 passed in 2.46s
== ruff on the commit copy
All checks passed!
== exam workflow on the commit copy
.github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
== the commit 659c97c (scratch copy): test_exam_job.py, test_exam_workflow.py
91 passed in 2.52s
== ruff on the 659c97c copy
All checks passed!
== exam workflow on the 659c97c copy
.github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
== the checkout: test_exam_freeze.py
..........                                                               [100%]
10 passed in 440.32s (0:07:20)
```

91 and 10 make the 101 of the report.

## The questions, point by point

1. `exam kits` refuses every sealed seed while `HELD_OUT["phrasing"]` is
   test-only, before any kit is written: yes, at both commits. command.py
   lines 108 and 109 call `job.write_kits` without the keyword, and `exam
   kits` has the options name, `--round`, `--out`, `--freeze`, `--mask-fd`
   only (lines 62 to 68). exam.yml lines 87 to 89 run that command, and
   `exam workflow` holds every script of the job to `workflow.RUN_SCRIPTS`
   character for character and every step's `env` to ENVS, so no option
   or variable is added; the top CLI hands `exam` to command.py (cli.py
   lines 476 to 480). In job.py the refusal is collected in `refusals`
   (line 283, `test_only_family`, lines 261 to 270) for the split
   `sealed` whatever the freeze tag, and `write_kits` raises at line 415
   before the loop of the kits (line 419); `_empty_outside` (line 379)
   creates nothing, so no folder is made: the unit test asserts `not
   (tmp_path / "kits").exists()` and B2 fails it. Both lines are in
   LINE_FORMS (lines 118 and 119), and the log check passes them: the unit
   tests assert `log_problems == []` (test_exam_job.py lines 156 and 187),
   and P3 holds them to the content check as the workflow's log step does,
   against the content of an empty folder of kits ("h0-test" is no kit ID
   form, `roundfiles.KIT_ID`, and no decision ID).
2. The check after each kit: yes. Line 430 reads `documents.test_only`
   from the kit.yaml just written, for any split (no split condition), the
   key the generator writes (kits.py line 348, documents.py lines 417 to
   419). On a mark it calls `_remove_kits(out, given)` and raises the named
   line. `out` is the path `_empty_outside` returned: resolved, outside
   every checkout, and absent or an empty folder at the start (lines 327
   to 338); nothing of the job writes it before the loop, and `given =
   out.exists()` (line 418) is taken just before the loop. When the job
   made the folder, `rmtree(out)`; when it was given, each entry inside
   it, a symbolic link unlinked and not followed (lines 341 to 352). The
   unit test holds both: the folder the job made is gone, a given folder
   stays and is empty, after kits 5 and 6 were written before the marked
   kit 7. I find no path that deletes outside `out`, or `out` itself when
   it was given. What remains is narrow (T6).
3. Only the gate reaches `allow_test_only`, and it is keyword-only: yes
   (`*` before it in `write_kits`, line 358, and in `refusals`, line 274;
   default False, P4). See the section "The constant on the gate's side
   alone". `test_only_problems` finds what it claims: the keyword in
   either spelling anywhere in command.py's source or in a script, a `**`
   in a call named `write_kits` in command.py, and in the driver a `**` or
   a value of the keyword that is not a constant; B4 to B6 and D1 to D3
   show each part is needed. An option of another name whose value goes in
   as `allow_test_only=args.x` is found (it names the keyword), and so is
   `**vars(args)` (P2). What it misses (P2, P5): `write_kits` called under
   another name or through `functools.partial`, a helper outside
   command.py that passes the keyword, and a driver that chooses between
   two calls with constant values on an input (T3). None of these is in
   the code; each would be a deliberate change. Each test plant failed
   before the code: C reproduces the report's first stage exactly, and D
   the report's driver run.
4. The gate exam-2. The check "refusals" plants the new refusal with
   `sealed-1` at the freeze and no keyword (sealgate.py at `659c97c`, lines
   423 to 425, 450 to 452); since `659c97c` every other row passes the
   keyword, so each of them is refused by its own rule alone. The planted
   row itself still runs after the row "recorded", whose sealed record of
   the freeze stays in the state until the loop ends (lines 434 and 458),
   so its job is refused twice (P1): the expected line still decides the
   row (R5 holds), the "no kit written" is not the new refusal's alone
   (T1). The check "the job" writes and runs `sealed-1` through the
   keyword: at `55e0803` its two sealed kits steps gave `"allow_test_only":
   True` and the driver passed `given.get("allow_test_only") is True`; at
   `659c97c` the driver passes the constant `True` (line 488) and no step
   gives anything. The second sealed kits step is refused by the sealed
   record alone at both commits, so the acceptance row stays specific.
   "not run" stops before the refusals and compares exactly as before; the
   wrong key fails before them; "seeds" and "workflow" write no kits. One
   consequence of the constant: the dev kits step of "the job" now passes
   the keyword too (T9).
5. The texts: the amendment's items 1 to 3 and docs/exam.md say what the
   code does at `659c97c` (the driver's constant, the other rows' keyword,
   the row that goes with gen-3c), with these exceptions: the amendment's
   opening cites "ADR-046, decision 10" as the first guard, a decision that
   does not exist yet (T2); the owner's steps 5 and 6 of docs/exam.md still
   lead to tagging a freeze and running a sealed exam now (T4); the
   docstrings of job.py and sealgate.py that list the refusals do not name
   the new ones (T5). The amendment names the unit test of the guard and
   the one of the second line, not the one of the first line
   (`test_a_sealed_seed_is_refused_while_its_kits_would_be_test_only`).
6. Other: one assertion of an old test moved into the new one (T7); the
   report says a little more or less than shown in a few places (T8).
   ASCII and LF: clean (A).

## The constant in the driver (the coordinator's question)

Question: is a constant in `DRIVER` the right reading of the base
session's condition (the gate asks for `allow_test_only` only through its
own code, never through an environment variable, a file or an argument
the workflow could set), given that the driver is a child process the
gate starts with `python -c DRIVER`?

Answer: yes. A child process can get a value from four places only: its
argument vector, its environment, a file, or its own code. The condition
excludes the first three, so the driver's own text is the one place left,
and `DRIVER` is the gate's own code: a string of sealgate.py, held at the
freeze like the rest of src/, handed to the child from the parent's
memory with `-c` (no file the child reads it from) and run with `-I` (no
`PYTHON*` variable, no user site), after the child checks that the
`specfirst` it imports is the checkout's. Only `sealgate._step` starts it
(line 507), and only the gate's check "the job" calls `_step` (E; the
gate's table names `job_check`, gates.py line 2197). The workflow cannot
start it: its scripts are `RUN_SCRIPTS` character for character, none
imports `sealgate`, runs the gate or names the driver (P4), and `exam
workflow` refuses any other script.

`55e0803`'s form met the condition in substance (the JSON argument was
built by the gate's own `_step`, and the workflow cannot run the driver
at all), but it was an argument in form, and the condition names
arguments; the constant removes the channel, and the guard now holds the
form (D2, D3). Two costs, neither blocking: the constant also reaches the
gate's dev kits step, so the check after each kit no longer meets a real
generated kit in the gate (T9); and the guard holds the value of the
keyword, not that the call is unconditional (P5, T3).

## The constant on the gate's side alone (the base session's check)

1. `DRIVER` lives only in src/specfirst/exam/sealgate.py and only the gate
   runs it: confirmed. It is defined at line 468 and run at line 507, in
   `_step`; `_step` is called only from `job_check` and `_sealed_round`
   (E), and `job_check` only from the gate exam-2 (gates.py lines 1371 to
   1375, 2197). Two other files name it as text, neither runs it: the
   docstring of `workflow.test_only_problems` (workflow.py line 309) and
   the unit test that gives its source to the guard
   (tests/unit/test_exam_workflow.py line 60).
2. `RUN_SCRIPTS`, exam.yml and command.py name no `allow_test_only`, not
   even as a constant: confirmed, and more: none holds the word "allow" in
   any case (P4; `grep -ci allow` gives 0 for exam.yml and command.py).
   command.py imports `job`, `seeds` and `workflow` (line 89) and
   `specfirst.gen.command.SeedError` (line 90), never `sealgate`; no
   module of src/ but gates.py imports `sealgate` (E).
3. `test_only_problems` holds the scripts as strictly as the command
   line: confirmed for the keyword. Any mention of `allow_test_only` or
   `allow-test-only` in a script or in command.py's source is a problem,
   whatever value it gives (workflow.py lines 312 and 318; B5, B6). It
   does not look for "allow" alone, nor for a script that would start the
   gate or the driver without naming the keyword; that is held by `exam
   workflow`'s rule that the scripts are `RUN_SCRIPTS` character for
   character, not by this guard.
4. Where the workflow's kits step and `DRIVER` share code: confirmed. The
   shared code is `job.write_kits`, whose keyword-only `allow_test_only`
   defaults to False (job.py line 358; P4), as does `refusals`' (line
   274); the only `True` is the constant in `DRIVER` (sealgate.py line
   488), and the in-process calls of the gate's check "refusals" (line
   452), both on the gate's side.

The working tree's report (section "The constant is on the gate's side
alone") says the same, and is right but for two words and one omission:
"no other module names it" should be "no other module runs it" (point
1), and the command whose output it quotes is cut to `python -c 'from
specfirst.exam import workflow; ...'`, where R8 wants the command (T8).

## Findings

### T1. The gate's planted test-only row is refused twice (does not block)

File: src/specfirst/exam/sealgate.py at `659c97c`, `refusals_check`, lines
419 to 425, 434 and 458; tests/unit/test_exam_job.py line 198.

What is wrong: the row that plants the test-only refusal is the last of
the cases, after "a second sealed exam of the freeze, its record
committed", which writes `docs/rounds/tfl-ae-summary/round-003.json`
(sealed, `gate-freeze-1`) into the state; it is removed only after the
loop. So the planted row's job prints two refusals (P1), and its "no kit
written" would hold without the new refusal. The row's expected line still
fails it when the refusal is gone, so the row is a valid plant of the
line, and the unit test isolates the refusal (B2). `659c97c` settled the
other half: the other rows pass the keyword and show their own refusal
alone. `test_one_seed_under_a_sealed_name_and_another_is_refused` (exam-a,
sealed, no keyword) is still refused twice.

What would settle it: put the planted row before "recorded" (or remove
that record after its row), and give the unit test the keyword.

### T2. The amendment cites ADR-046 decision 10, which is not written (does not block)

File: docs/decisions/ADR-041.md, lines 855 and 856 at both commits ("The
job holds that twice, a second guard beside ADR-046, decision 10").

What is wrong: ADR-046 has decisions 1 to 9 and an amendment of items 1 to
8, on this branch, on `main` and on every branch of the repository (a
loop over `git branch -a`, `git show <ref>:docs/decisions/ADR-046.md`,
looking for a decision 10: none). docs/state/read.md line 1150 says
decision 10 ("`rounds.make` refuses a sealed round with a kit of a
test-only family") is "to be written then, with a plant". No module under
src/specfirst/score or src/specfirst/harness reads `test_only` (a search
of src/specfirst: only exam/ and gen/ do). So the text names a first guard
that does not exist; a reader would think `exam record` and `round
record` refuse such kits today.

What would settle it: "a second guard beside the one planned for the read
track (ADR-046, decision 10, not yet written: `rounds.make`)", or the
reference dropped. The text was approved by the base session, so the
change goes to it.

### T3. The guard misses an alias, a partial, a helper elsewhere and a branch (does not block)

File: src/specfirst/exam/workflow.py at `659c97c`, `test_only_problems`,
lines 297 to 328; tests/unit/test_exam_workflow.py lines 33 to 71.

What is wrong: nothing in the code; the guard does what the amendment and
the base session's edits ask. Its reach is the text of command.py, the
scripts and the driver: P2 shows `[]` for `kits = job.write_kits; kits(...,
**extra)`, for `functools.partial(job.write_kits, **extra)(...)` and for a
helper of job.py that passes `allow_test_only=True` itself and is called
from command.py without naming it (the likeliest by accident, in a
refactor of the job; job.py's source names the keyword anyway, so the word
search cannot reach it); P5 shows `[]` for a driver that calls
`write_kits(..., allow_test_only=True)` or `(..., allow_test_only=False)`
as an environment variable says, and for the driver's call under another
name. The test's `driver.count("allow_test_only=True)") == 1` counts the
text, not the calls.

What would settle it (a suggestion, for a later change): hold that
`DRIVER` has exactly one call of `write_kits`, and every call of
`write_kits` and `refusals` in src/specfirst outside the driver passes no
`allow_test_only` and no `**`, by AST over the package.

### T4. The owner's steps still lead to a sealed exam now (does not block)

File: docs/exam.md, step 5 (lines 152 to 170: "So tag main, commit the
sealed seed and run the exam before a held path changes on main again")
and step 6.

What is wrong: the refusal is written in "What the job refuses" (lines
255 to 261) only. An owner who follows step 5 now tags and pushes a
freeze, encrypts and commits a sealed seed for it, and runs the exam,
which is refused; gen-3c then changes src/, a held path, so that freeze
can no longer run a sealed exam, and its tag and seed name are spent.
Nothing is lost that cannot be redone, but a pushed tag is public and the
owner's.

What would settle it: one sentence in step 5, for example "Until gen-3c
the job refuses every sealed seed (What the job refuses): make no freeze
for a sealed exam before then."

### T5. Two docstrings list the refusals without the new ones (does not block)

File: src/specfirst/exam/job.py lines 16 to 38 ("Refused before any kit is
written:"); src/specfirst/exam/sealgate.py lines 11 to 17 (the check
"refusals") and 18 to 31 (the check "the job").

What is wrong: neither names the refusal of a sealed seed in a test-only
family nor the check after each kit, and the gate's docstring does not
say that its driver passes the keyword. The docstrings of `write_kits`
and `refusals` do say it.

What would settle it: a line in each, with the next change of code.

### T6. The removal: a race and a silent failure (does not block)

File: src/specfirst/exam/job.py, `_remove_kits`, lines 341 to 352, and
lines 418 and 430 to 434.

What is wrong: (a) `_empty_outside` holds the folder empty at the start;
a process other than the job that writes into it during the run loses its
files at a refusal (given folder: every entry is removed; made folder:
`rmtree`). The workflow runs no such process. (b) When the job made the
folder, `rmtree(..., ignore_errors=True)` hides a failed removal, and the
job still prints the named refusal as if the kits were gone; when the
folder was given, a failure raises and the job says "exam: FAILED
(OSError)" with kits left. (c) Folders above `out` that the generator made
stay, empty. (d) A mark that is not a list (`test_only: true`) still
removes the kits and fails the job, as "exam: FAILED (TypeError)" from
`marked[0]`, not with the named line. In the workflow none of this lets a
round read a kit: the kits step fails, `pipefail` holds, and the round
step has no `if`.

What would settle it: optional; check `not out.exists()` (or an empty
given folder) after the removal and fail with another line if not.

### T7. An assertion moved out of the old workflow test (does not block)

File: tests/unit/test_exam_workflow.py lines 29 to 31 and 71 (at
`659c97c`).

What is wrong: the new test was inserted between the two lines of
`test_the_committed_workflow_keeps_its_rules`, so `assert
workflow.problems(_text(_flow())) == []` now ends the new test instead of
the old one. It still runs; a failure would be reported under the wrong
name.

What would settle it: move the line back.

### T8. The report says a little more or less than shown (does not block)

File: docs/reports/exam-testonly.md (committed in `659c97c`, and its
uncommitted edits).

What is wrong: (a) Limits, second item: "the guard's test holds both, and
the gate's driver": it holds the text of command.py, the scripts and the
form of the driver's keyword, not every way to call the job (T3). (b) The
table's row of `specfirst.exam.sealgate`: the planted row is refused by a
second rule too (T1). (c) Working tree, "The constant is on the gate's
side alone": "no other module names it" (two files name it as text;
"runs it" is what holds), and the quoted command is cut with "..." (R8).
(d) Working tree, "The lines of write_kits": "This change makes four"
lists the signature, the docstring, the call of `refusals` and the block
after each kit; there is a fifth, `given = out.exists()` before the loop
(job.py line 418), which gen-rest's lines must also leave alone. The
agreement itself is not visible in the repository (no branch's job.py has
`scope=entry.get`); I take it as stated, and the place where the two meet
matches job.py (the call of `genkits.generate` lines 423 to 425, `secrets
+= [...]` lines 426 and 427, the new block lines 428 to 434). (e) The
Verdict is a placeholder; it waits for the gates (below).

What would settle it: the words adjusted when the report is finished.

### T9. The constant also reaches the gate's dev kits step (does not block)

File: src/specfirst/exam/sealgate.py at `659c97c`, line 488 (the driver)
and line 536 (the dev kits step of `job_check`).

What is wrong: at `55e0803` the dev kits step gave no keyword, so the
check after each kit read the kit.yaml of five real generated dev kits
and had to let them through: the one place where that check met real
manifests (the unit tests' generator is a fake that writes the mark by
hand). With the constant, every kits step of the driver passes the
keyword, so the check after each kit meets no real kit anywhere, neither
a dev kit it must pass nor a sealed kit it must refuse.

What would settle it: in `job_check` and `_sealed_round`, after the kits
steps, hold the predicate itself on the real kits: no dev kit's kit.yaml
says `documents.test_only`, and every sealed kit's says `["h0-test"]`
(which also shows the gate needs the keyword). No input reaches the
driver for that.

## What the gates must show

On a clean clone of the final commit, after the merge of `main`:

- `make test`: every test passes, among them the three new tests and
  tests/unit/test_exam_job.py, test_exam_workflow.py and
  test_exam_freeze.py in full.
- The gate exam-2: the check "refusals" with every row "refused", the
  planted row with "exam: refused: the sealed kits would be written in
  the test-only family h0-test" and no kit written; the check "the job"
  with "exam kits: 5 dev kits written", "exam kits: 5 sealed kits
  written, the code that of the freeze gate-freeze-1", the sealed records
  kept, none against the scorer's tag, "a second sealed exam of the
  freeze, on the records the job wrote" refused with "a sealed round of
  the freeze gate-freeze-1 exists (N records)", and both logs passing
  #47's content check; "not run", "seeds" and "workflow" as before; the
  gate passes.
- The report's Verdict filled in from those logs, with their commands.
- If the merge brings gen-rest's change of `write_kits` or exam's
  amendment P3-N2: the merged `write_kits` still passes `allow_test_only`
  to `refusals`, keeps `given = out.exists()` before the loop and the
  check after each kit (a look at the merged lines, and the two unit
  tests).

Verdict: SIGNED. No blocking defect in `2327578..659c97c`: the refusal
before any kit and the check after each kit do what ADR-049 decision 4
and the amendment ask, the removal stays inside the folder of the kits,
the keyword is reached by the gate alone through a constant on its side
of `job.write_kits`, and each plant fails without its code. T1 to T9 are
small corrections of tests and texts; T2 needs the base session. The
gates and the report's Verdict remain; a later commit of code needs a
pass 2 of its delta.

Reviewer: a fresh-context subagent of the session gen-docs, 2026-12-13

## Pass 2 (659c97c..2e5aadb)

Reviewed: two commits on `track/gen3`. `6536a8b` fixes T1, T4 to T9 (and
commits this file as pass 1 left it); `2e5aadb` puts T2 in the base
session's words and adds two records to standard/BACKLOG.yaml for T2 and
T3 (docs and backlog only). `git diff --stat 659c97c 2e5aadb`, without
this file: docs/decisions/ADR-041.md, docs/exam.md,
docs/reports/exam-testonly.md, src/specfirst/exam/job.py, sealgate.py,
standard/BACKLOG.yaml, tests/unit/test_exam_job.py,
tests/unit/test_exam_workflow.py. The working tree is clean at
`2e5aadb`.

### How pass 2 was done

- As in pass 1: each commit exported with `git archive` into a scratch
  copy under WSL's /tmp (`/tmp/fcr2-6536`, `/tmp/fcr2-2e5a`), the tests,
  plants and probes run there with `PYTHONPATH` on the copy's src/; each
  probe prints the module it imported. My scripts this time carry names
  of their own (`fcr2-run.sh`, `fcr2-head.sh`, `fcr2-docs-probe.py`,
  `fcr2-probe2.py`; pass 1's `r5b.sh` took the name of a script of the
  session's, which it overwrote). No gate, build, clean clone or full
  `make test`; test_exam_freeze.py was not run again (it, freeze.py and
  the parts of job.py it reads are unchanged; the session's run of the
  three files gives 102).
- Read: the whole delta; documents.py lines 405 to 420 and kits.py lines
  191 to 205, 264 to 352 and 420 to 445 again (where a kit's mark comes
  from); rounds.py lines 40 to 50, 683 to 745 and 1095 to 1106 (what
  `round record` and `rounds.make` do with sealed kits, for the record
  `i57.round-test-only`).

### What I ran, with the key output

```text
== Q. the commit 6536a8b: the -k set
4 passed, 88 deselected in 1.05s
== R. test_exam_job.py and test_exam_workflow.py in full; ruff; exam workflow
92 passed in 1.86s
All checks passed!
.github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
== plant M1: test_only_marks returns none
E       AssertionError: ['exam: seed exam-a (dev), 5 kits, round 1', 'exam: 5 kits written (dev)', 'exam: ok']
E           AssertionError: {'test_only': ['h0-test']}
E           assert [] == ['h0-test']
FAILED tests/unit/test_exam_job.py::test_a_kit_whose_manifest_says_test_only_is_refused_and_the_kits_removed
FAILED tests/unit/test_exam_job.py::test_the_marks_of_a_kit_and_those_a_sealed_kit_has_now
2 failed, 30 deselected in 0.44s
== plant M2: _sealed_marks returns none
E       AssertionError: assert [] == ['h0-test']
FAILED tests/unit/test_exam_job.py::test_the_marks_of_a_kit_and_those_a_sealed_kit_has_now
1 failed, 31 deselected in 0.56s
```

S. The documents section of the kit.yaml the real generator writes for
the gate exam-2's ten kits (`fcr2-docs-probe.py`, on `6536a8b`). For each
kit it builds what `kits._generate` gives `documents.write` (the kit's
seed `<seed>\n/kit-<n>`, its scenario, design, values, tier and stream),
calls `documents.write` into a temporary folder, writes the result as a
kit.yaml's `documents` and reads it back with `job.test_only_marks`, as
the gate's conditions do. The SDTM data are not made: no input of
`documents.write` depends on them.

```text
_sealed_marks(): ['h0-test']
  sealed-1 kit 1: split sealed, tier full, stated 30, families {'m1': 0, 'm2': 0, 'h0-test': 30}, test_only ['h0-test'], marks ['h0-test']: the gate's condition holds
  sealed-1 kit 2: split sealed, tier standard, stated 11, families {'m1': 0, 'm2': 0, 'h0-test': 11}, test_only ['h0-test'], marks ['h0-test']: the gate's condition holds
  sealed-1 kit 3: split sealed, tier full, stated 30, families {'m1': 0, 'm2': 0, 'h0-test': 30}, test_only ['h0-test'], marks ['h0-test']: the gate's condition holds
  sealed-1 kit 4: split sealed, tier ask, stated 11, families {'m1': 0, 'm2': 0, 'h0-test': 11}, test_only ['h0-test'], marks ['h0-test']: the gate's condition holds
  sealed-1 kit 5: split sealed, tier standard, stated 11, families {'m1': 0, 'm2': 0, 'h0-test': 11}, test_only ['h0-test'], marks ['h0-test']: the gate's condition holds
  dev-1 kit 5: split dev, tier standard, stated 16, families {'m1': 8, 'm2': 8, 'h0-test': 0}, test_only None, marks []: the gate's condition holds
  dev-1 kit 7: split dev, tier ask, stated 11, families {'m1': 3, 'm2': 8, 'h0-test': 0}, test_only None, marks []: the gate's condition holds
  dev-1 kit 15: split dev, tier standard, stated 12, families {'m1': 4, 'm2': 8, 'h0-test': 0}, test_only None, marks []: the gate's condition holds
  dev-1 kit 16: split dev, tier full, stated 30, families {'m1': 11, 'm2': 19, 'h0-test': 0}, test_only None, marks []: the gate's condition holds
  dev-1 kit 17: split dev, tier ask, stated 11, families {'m1': 5, 'm2': 6, 'h0-test': 0}, test_only None, marks []: the gate's condition holds
```

T to V, on `2e5aadb` (`fcr2-head.sh`, `fcr2-probe2.py`):

```text
== T. 2e5aadb: backlog.problems, the backlog tests
problems: []
['i57.round-test-only', 'i57.test-only-guard-ast']
3 passed in 1.44s
== U. the planted row's state: no sealed record yet (only round 2, dev)
   exam: refused: the sealed kits would be written in the test-only family h0-test
== V. a mark that is no list: what the job's printer prints
   ['exam: a line withheld by the content check'] | allowed: True
```

Every file of the delta is ASCII and LF (a byte count of CR and non-ASCII
bytes at `6536a8b` and `2e5aadb`: 0 each), and none names a user folder.

### Could the gate's new condition fail the real gate?

Not on what the generator writes now. The dev condition is that no dev
kit's marks are non-empty: kits.py line 348 always writes `documents`,
`test_only_marks` gives `[]` when `documents` or `test_only` is absent (the
unit test's cases `{}` and no `documents`), and `documents.write` sets
`test_only` only for a family of `TEST_ONLY` it drew from (documents.py
lines 417 to 419), which a dev kit never does (`families_of`, and
`kits.check`); S shows `None` on all five dev kits. The sealed condition
is equality with `_sealed_marks()`, `["h0-test"]`: `documents.write`
writes the list `[family for family in TEST_ONLY if counted.get(family)]`,
so a sealed kit with at least one natural paragraph has exactly
`["h0-test"]`, in that form, through the YAML round trip. The one way to
fail would be a sealed kit with no stated decision in the natural form
(tiers standard and ask state only what differs from the house); S shows
11 to 30 stated decisions, every one in h0-test, on each of the five
sealed kits, tiers full, standard and ask among them. The kits are a
function of the fixed seeds, so this holds on every run. What S does not
make is the rest of each kit; the gate's run on the clean clone is the
full confirmation. After gen-3c, with a real family outside `TEST_ONLY`,
`_sealed_marks()` and every sealed kit's marks are both `[]`.

### The answers, finding by finding

T1: settled. The planted row is now at sealgate.py lines 429 to 431,
before "recorded" (lines 432 to 434), and the sealed record is written
only in that row (line 443); before it the state holds round 2 of a dev
unit only (line 395), the index is restored after each row, the freeze
repository is the good one and no kit is seen. So the planted row's job
meets the test-only refusal alone (U). Every other row passes the
keyword (line 461), and the unit test of one seed under two names does
too (test_exam_job.py line 227).

T2: settled in the amendment. ADR-041 line 855 to 858 at `2e5aadb` no
longer cites a decision that is not written: "A third guard,
`rounds.make` refusing a sealed round that holds a kit of a test-only
family, is not written yet: it is the record `i57.round-test-only` of
standard/BACKLOG.yaml (docs/state/read.md)", which is true (no code under
score/ or harness/ reads `test_only`; read.md line 1150). The record's
reason says one thing more than is true (T10).

T3: settled as an open record, `i57.test-only-guard-ast`, and the
report's Limits. Its reason names what the guard holds and misses as P2
and P5 of pass 1 show; its proposed rule needs one more exception (T11).

T4: settled. docs/exam.md lines 164 to 167, step 5: "Until gen-3c writes
the held-out phrasing family, the job refuses every sealed seed ...: make
no freeze for a sealed exam before then, or its tag and seed name are
spent."

T5: settled. job.py's module docstring lists both refusals (lines 36 to
43), sealgate.py's lists the planted row, the keyword on the other rows
and the driver's constant with the new conditions. One phrase says less
than the code (T13).

T6: (b) settled: `_remove_kits` calls `shutil.rmtree(out)` without
`ignore_errors` (job.py line 363), so a failed removal raises and the job
fails through its generic handler. (a), (c) and (d) are in the report's
Limits, which is what I asked; one sentence there about (d) is not what
the code does (T13).

T7: settled (test_exam_workflow.py line 31).

T8: settled. (a) Limits name the reach of the guard and the record; (b)
the table says the planted row comes before the record row; (c) "no
other module runs it, and only workflow.py's docstring and the unit test
name it", line 516 (right at `6536a8b`), and the command quoted in full;
(d) five lines of `write_kits`, `given = out.exists()` among them, and
the agreement with gen-rest marked "not yet on any branch"; (e) the
Verdict waits for the gates, as it should.

T9: settled. `job.test_only_marks` (job.py lines 348 to 355) is the one
predicate: the job's check after each kit uses it (line 447), and the
gate's kits steps hold it on the real kits (sealgate.py lines 557 to 561:
no dev kit marked; lines 636 to 641: every sealed kit's marks equal
`_sealed_marks()`, lines 538 to 542). The new unit test holds both
functions, and M1 and M2 show it fails without each (M1 also fails the
test of the check after each kit, as the report quotes). S shows the
condition holds on the gate's ten real kits (above).

### New findings

#### T10. The record i57.round-test-only says a round from such kits "would count" (does not block)

File: standard/BACKLOG.yaml, the record `i57.round-test-only`, its
reason ("a round recorded from such kits outside the job would count").

What is wrong: outside the job no command writes a round from such kits.
Only a sealed kit carries the mark (documents.py lines 417 to 419;
`kits.check` fails a train, dev or test kit with a paragraph of
`h0-test`), and a sealed round is the exam job's alone: `round record`
refuses `--freeze` (rounds.py lines 1102 to 1104, `EXAM_JOB`), and
`rounds.make` refuses runs on sealed kits unless `kit_sets` is "seeds"
(lines 739 and 740), which only the exam job's `exam record` passes. What
the third guard would add is a guard inside that path: a sealed round
from marked kits that reach `exam record` or a call of `rounds.make` with
"seeds" (as the gate exam-2's throwaway round does on purpose), should
the kits step's two refusals be bypassed. The record is still worth
keeping; its reason overstates the gap.

What would settle it: "nothing in `rounds.make` reads documents.test_only:
a sealed round from such kits that reached `exam record` (the gate
exam-2 makes one on purpose) would be recorded; outside the job `round
record` writes no sealed round (rounds.EXAM_JOB)". The base session gave
leave for the record, so the wording goes to it too.

#### T11. The rule proposed by i57.test-only-guard-ast would flag write_kits itself (does not block)

File: standard/BACKLOG.yaml, the record `i57.test-only-guard-ast`, its
reason.

What is wrong: "every other call of write_kits and refusals in the
package passes no allow_test_only and no ** (the gate's in-process
refusals check excepted)" also catches `write_kits`' own call of
`refusals`, which forwards the keyword (job.py line 425 at `2e5aadb`,
`allow_test_only=allow_test_only`). And the list of what the guard misses
names `write_kits` under another name "in command.py" only; the same
alias in the driver passes too (P5 of pass 1, third case), though "the
driver has one call of write_kits" would catch it.

What would settle it: add "`write_kits`' forwarding to `refusals`" to the
exceptions, and drop "in command.py" after the alias. Wording only.

#### T12. The gate's two new conditions fail without saying why (does not block)

File: src/specfirst/exam/sealgate.py lines 557 to 561 (dev kits) and 636
to 641 (sealed kits).

What is wrong: when a kit's marks are wrong, the check prints the last
three lines of the step's output instead of a cause, and those lines
would read "exam: 5 kits written (sealed)", "exam: ok": nothing names the
mark. The same silent condition as gen-3b's G13 (the generator in
read-2b's check).

What would settle it: a problem line such as "kit-003: marks [], not
['h0-test']" when the marks fail. For the next change of the gate.

#### T13. Three phrases say a little more or less than the code (does not block)

- job.py lines 38 to 40: the keyword "which only the gate exam-2's driver
  passes, as a constant": the gate's check "refusals" passes it too, in
  process and not as a constant (sealgate.py line 461). "Which only the
  gate exam-2 passes (its driver as a constant)" would be exact.
- job.py line 359 (`_remove_kits`' docstring) and the report's table: a
  failed removal makes the job print "exam: FAILED (OSError)"; it prints
  the class of the error (`type(error).__name__`), for example
  `PermissionError`.
- The report's Limits, third item: a mark that is not a list "is refused
  with the line, `True` in place of the family, which the log check then
  refuses as no line of the exam's own". The job's printer withholds that
  line when it prints it (it is no form of LINE_FORMS), so the log holds
  "exam: a line withheld by the content check", which the log check
  passes, then "exam: FAILED" (V). The job is refused either way.

### What the gates must show, pass 2

As in pass 1, and in the check "the job": "exam kits: 5 dev kits
written, a process of its own" and "exam kits: 5 sealed kits written,
the code that of the freeze gate-freeze-1" passing with the marks
conditions (S predicts both hold); in the check "refusals", the planted
row refused with the test-only line alone.

Verdict, pass 2: SIGNED. The delta `659c97c..2e5aadb` fixes what it says,
adds no blocking defect, and the gate's new conditions hold on the
documents the real generator writes for the gate's kits. T10 to T13 are
wording and a diagnostic, none blocking; T10 and T11 are records the base
session gave leave for, so their words go to it. The gates and the
report's Verdict remain.

Reviewer: a fresh-context subagent of the session gen-docs, 2026-12-13

## Pass 3 (2e5aadb..c911b6f)

### How pass 3 was done

The range is two commits. `1435bc2` fixes T10 to T13: two docstrings of
job.py, the problem lines of the two kits steps of sealgate.py, the
reasons of the two backlog records, and the report's section "Review
pass 2 and its fixes". `c911b6f` merges main `27580f6`, which brings
exam's P3-N2 and P12-N4 (through `65f7022`), read-3a's canary scan
(`27580f6`), and refcheck's issues #43 and #39 (`f4086c6`). It also
brings ADR-041's amendment of 2026-12-12, CHANGELOG and lesson 224. I read
the diffs with Windows git. I ran the checks in WSL on a `git archive`
copy of `c911b6f` in /tmp/fcr3-c911 (scratch files fcr3-*), with no git
under WSL and no gate, clean clone or full `make test`. I changed no file
but this one.

The fact the rest leans on: `git diff --stat aa5c4f0 27580f6 -- src
tests` is empty, and `git diff 27580f6 c911b6f -- src tests` is exactly
this change's five files (job.py, sealgate.py, workflow.py and the two
test files). `aa5c4f0` is the commit on which read-3a's slot 8 ran the
gate exam-2 on a clean clone: "GATE exam-2: PASS", with 3775 unit tests
(docs/reports/read-3a.slot8.exam-2.gate.log). So the code of `c911b6f` is
code that gate passed, plus this change alone. Against `1435bc2`, this
change's code at `c911b6f` differs only in write_kits' docstring (main's
P12-N4). env/ and pyproject.toml are unchanged by the merge.

### What I ran, pass 3

- W. On the copy of `c911b6f`: the `-k "test_only or allow_test_only or
  marks"` set of test_exam_job.py and test_exam_workflow.py gives "4
  passed, 88 deselected"; the two files whole give "92 passed"; ruff on
  src/specfirst/exam and the two files gives "All checks passed!";
  `python -m specfirst exam workflow` prints its OK line.
- X. The log check (`job.log_lines`) of a log of the job's forms holding
  both refusal lines, with `c911b6f`'s roundcheck: "exam: log: 7 lines, 0
  problems", "exam: ok".
- Y. `backlog.problems` on `c911b6f`: [].
- Z1. T12. I took the problem expressions of the two kits steps from
  sealgate.py by AST, at `2e5aadb` and at `c911b6f`, and evaluated them
  on planted kit states (the expression itself, not a copy of it). Each
  of the seven cases has the same verdict as before:

  ```
  dev kits written / good: old passes, new passes
  dev kits written / kit 5 marked: old FAILS, new FAILS: kit-005 is marked test-only ['h0-test']
  dev kits written / code 1: old FAILS, new FAILS: <the step's last three lines>
  sealed kits written / good: old passes, new passes
  sealed kits written / kit 3 unmarked: old FAILS, new FAILS: kit-003 is marked [], not ['h0-test']
  sealed kits written / kit 1 marked True: old FAILS, new FAILS: kit-001 is marked [True], not ['h0-test']
  sealed kits written / no freeze line: old FAILS, new FAILS: <the step's last three lines>
  ```

- Z2. `specfirst.lessons` on the text of `c911b6f`: `problems` gives [];
  `against` main `27580f6` gives []. For each of track/catalog4,
  track/gen and track/read, `against` that branch's text, as if it had
  reached main first, gives "lesson 224 is on <branch> already ...;
  renumber to 225" (228 for track/gen).
- ADR-041.md, CHANGELOG.md, docs/lessons.md, the report, job.py,
  sealgate.py and BACKLOG.yaml at `c911b6f`: no CR, no non-ASCII byte. No
  conflict marker in ADR-041, src/specfirst/exam, CHANGELOG or lessons.

### 1. ADR-041: the order and the two amendments

At `c911b6f` the amendments stand in date order: 2026-12-11 (line 708),
2026-12-12 (line 852) and 2026-12-13 (line 890 to the end, line 940).
`git diff 1435bc2 c911b6f -- docs/decisions/ADR-041.md` is main's two
edits and nothing else: the header's sentence on the amendment of
2026-12-12 and P9-N4, and that amendment's block, inserted before this
change's. The amendment of 2026-12-12 reads whole: its two items and its
three Consequences, as on main. The amendment of 2026-12-13 is unchanged
from `1435bc2` and reads whole: the approval line, the paragraph on
ADR-049 and the third guard, items 1 to 3, and the closing line on item 3
of track exam's list. The two amendments touch different things (the
content check and round.schema.json; decision 14), and neither needs the
other.

CHANGELOG's exam paragraph reads whole after the merge: main's "never
more (ADR-041, the amendment of 2026-12-12)" and then this change's
sentence on the two refusals "(ADR-041, the amendment of 2026-12-13)".
One gap, T14 below: the header names the amendments of 2026-12-11 and
2026-12-12 but not that of 2026-12-13.

### 2. The merged write_kits

At `c911b6f`:

- job.py:372-375: the signature ends `repo: Path | None = None, *,
  allow_test_only: bool = False`.
- 425-426: `refusals(state, name, entry["split"], seed, numbers, freeze,
  entry.get("freeze"), allow_test_only=allow_test_only)`.
- 436: `given = out.exists()`, before the loop over the kits.
- 448-452: after each kit, `marked = test_only_marks(folder)`; when it is
  marked and the keyword is not set, `_remove_kits(out, given)`, then the
  refusal "exam: refused: kit N of the set is of the test-only family
  ...".

The merge changed only the docstring. It holds main's sentence on `repo`
("the repository that holds the tag of a sealed seed's freeze ...;
review P12-N4") and this change's sentence on `allow_test_only`, both
whole. One line of it is left short ("review P12-N4). Under Actions the
mask commands"). That is cosmetic only, and ruff passes.

### 3. What main brought, against this change

- `roundcheck.seen_problems` joins `_place_problems`, so it runs in
  `rounds.content_problems` and in the writer's check. It reads a line's
  `seen` and `kits` and nothing of a kit's manifest. The round this change
  lets through (the gate's sealed round, from kits of h0-test) is the
  round read-3a's slot-8 gate exam-2 already wrote on `aa5c4f0`, with
  `seen_problems` in the code. gen-3b is in `aa5c4f0` too, so its sealed
  kits were h0-test as well. Its log shows "exam kits: 5 sealed kits
  written, the code that of the freeze gate-freeze-1: passes" and "exam
  record: 4 sealed round records, kept: passes". This change returns the
  gate to that path through the driver's constant. No interaction.
- read-3a's canary scan (harness/canary.py, gate3a.py, runs.py, api.py)
  works on a run's outputs. The exam job reaches the harness only in
  `run_round` (`api`, `ledger`), which this change does not touch. The
  job's log check uses `roundcheck.why` and `roundcheck.secrets_of`, and
  the merge does not change them (roundcheck's diff is `seen_problems`
  and its docstring). X: both refusal lines pass.
- gates.py: the merge's 239 lines name neither exam nor sealgate. The
  entry of the gate exam-2 is as at `1435bc2`. score/rounds.py: one
  docstring sentence.
- At `c911b6f`, nothing under src/specfirst/score or src/specfirst/harness
  reads `documents.test_only`. `git grep test_only` there finds only a
  probe's name in a kept transcript. So the premise of
  `i57.round-test-only` still holds after the merge.

### 4. T10 to T13 as fixed in 1435bc2

- T10: settled. The reason now says that the guard rests on the job alone
  today, why that holds, and that a second guard keeps it so if either
  fact changes. I checked both facts at `c911b6f`:
  - `natural_families.families_of("sealed")` is `(HELD_OUT,)`, and every
    other split draws from `OPEN = ("m1", "m2")`, so only a sealed kit
    can carry h0-test.
  - `round record` refuses `--freeze` (rounds.py:1104). `rounds.make`
    refuses sealed kits unless `kit_sets == "seeds"` (rounds.py:740-741),
    and only job.py:564 passes "seeds".

  "From any other caller" is exact today. What rounds.make holds is the
  argument, not the caller, and the reason's "if either changes" covers
  that.
- T11: settled. The proposed rule now excepts write_kits' own call of
  `refusals`, which hands the keyword on, as well as the gate's
  in-process check. The alias case reads "(in command.py or elsewhere)".
- T12: settled. Z1: the verdict is the same in each planted case, and a
  wrong mark now names the kit and its mark (`_passes` prints the first
  three). The condition is that of pass 2, which S showed holds on the
  kits the generator writes, so the clean clone should show both steps
  passing.
- T13: settled, all three.
  - job.py:39-40 now reads "which only the gate exam-2 passes: its driver
    as a constant, its check "refusals" in its own process"
    (`refusals`' own docstring, job.py:283-284, already said "the gate
    exam-2").
  - job.py:359 and the report say "exam: FAILED (<the OSError's
    class>)", which is what job.py:460 and 500 print
    (`type(error).__name__`).
  - The report's Limits names `job.WITHHELD`, whose text is job.py:87.

  The report's section "Review pass 2 and its fixes" says what was done.
  I did not rerun its 102-test line, which includes test_exam_freeze.py,
  but W ran the 92 of the other two files.

### 5. Lesson 224

The row says what happened. My pass-1 script was r5b.sh in the shared
scratchpad, and the plants D1 to D3 were mine and fail by design. The
coordinator's message of pass 2 says its next run of that name printed
them. The row has four cells, which lessons.py allows, and `problems` is
[] (Z2). The check is a procedure, like lesson 223's: a prefix in every
brief, one for the coordinator's own scripts, and a look at the script
before its output is read as a result.

Two notes, neither a defect:

- The number: 224 is free on main (`27580f6` ends at 223). But
  track/catalog4 (catalog-4c), track/gen (gen-2c) and track/read (read-3a)
  each hold a lesson 224 of their own. Whichever branch reaches main
  second renumbers. `python -m specfirst.lessons --against origin/main`
  says so, as Z2 shows, so the merge into main must run it.
- A wording choice, by recommendation: the check puts the duty on the
  brief and the coordinator. The subagent can carry a third, cheap guard
  of its own: write no scratch file over one it did not write (test for
  it first, or `set -o noclobber`). It could end the row's check cell.

### New finding, pass 3

#### T14. ADR-041's header and decision 14 do not point to the amendment of 2026-12-13 (does not block)

File: docs/decisions/ADR-041.md, lines 11 to 27 (the header) and decision
14 (lines 444 to 477).

What is wrong:

- The merge took main's header, which now lists the amendments: those of
  2026-12-11 (decisions 14 and 16) and of 2026-12-12 (the description of
  `seen` and its bound). The amendment of 2026-12-13 is not named, so a
  reader of the status paragraph learns of two amendments out of three.
- The header still says decision 14 was amended "on 2026-12-11", but the
  amendment of 2026-12-13 amends decision 14 too ("Decision 14 gains a
  refusal").
- Decision 14's own list cites the amendment of 2026-12-11 inline (line
  471), but has no pointer to the refusal of 2026-12-13.

The header was already short of it before the merge, and I missed that in
passes 1 and 2. Main's list makes the gap visible. docs/exam.md, the
CHANGELOG and the job's docstring all name the refusal, so nothing is
wrong in the code.

What would settle it: one sentence in the header, for example "The
amendment of 2026-12-13 at the end (track exam's items 1 and 2, after
gen-3b), approved by the base session, adds to decision 14 the refusals
of a kit of a test-only family". Also a closing bullet or line in
decision 14's list that points to it. It is an ADR text, so it is the
base session's to approve, since the base session approved the amendment.

### What the gates must show, pass 3

- The gate exam-2 on a clean clone of `c911b6f` must show what passes 1
  and 2 list, and what read-3a's slot-8 log shows on `aa5c4f0`:
  - "exam kits: 5 dev kits written, a process of its own: passes";
  - "exam kits: 5 sealed kits written, the code that of the freeze
    gate-freeze-1: passes";
  - "exam record: 4 sealed round records, kept: passes";
  - "each record of the dev round scores a line";
  - in the check "refusals", the planted row "refused (exam: refused: the
    sealed kits would be written in the test-only family h0-test)", alone.
- Its unit suite should count 3779 tests, if the clean clone collects as
  read-3a's slot 8 did on `aa5c4f0` (3775; the tests of `aa5c4f0` are
  those of `27580f6`). The extra four are the test functions this change
  adds, none parametrized.
- Before this branch merges into main: `python -m specfirst.lessons
  --against origin/main`, because of lesson 224 (section 5).

Verdict, pass 3: SIGNED. `1435bc2` fixes T10 to T13 as asked, and Z1
shows the gate's new problem lines keep its verdict in every planted case.
The merge `c911b6f` keeps write_kits and both amendments whole and in
order, and brings nothing that reads a test-only mark or meets the new
lines differently: its code is the gate-passed `aa5c4f0` plus this change
alone. T14 is a pointer in the ADR's text and does not block. The gate
exam-2 and the unit suite on the clean clone of `c911b6f` remain.

Reviewer: a fresh-context subagent of the session gen-docs, 2026-12-13
