# fix-1: review

Reviewer: a fresh-context reviewer (rule R7), 2026-12-14. Branch
`track/fix` at `b8dd96e`, against `main` at `cbe417c`, the commit the
branch starts from. Read: CLAUDE.md; docs/lessons.md lessons 75, 165, 207
and 224; issues #59, #61, #62 and #63 (read only, with the portable gh);
docs/reports/fix-1.md and docs/state/fix.md as working copies (not yet
committed); the diff `cbe417c..b8dd96e`; src/specfirst/harness/task.py,
runs.py (`kit_reads`, `kit_problems`, `kit_canaries`, `task_held`, `_made`,
`cap_lock`, `protected_roots`), trace.py (`examine`), gate3a.py (`cap`),
gate2b.py (`scrambled`, `traced`), gate.py (the plants on `answer_forms`
and `_kit_changed`), compile/gate.py, compile/compiler.py, compile/checks.py
(`house_reference`), cli.py (`compile`), score/kit.py (`load`),
gen/kits.py (`all_files`, `hash_differences`), machine/rengine.py,
recompute/run.py (`sealed_env`), resources.py (`holds_lock`), doctor.py,
gates.py (`_unit_tests`, `_environment`, `_catalog4`), env/check_r.R,
r/specfirstr/run.R, scripts/env.sh, .github/workflows/ci.yml; the new and
changed tests (tests/r_engine.py, tests/unit/test_r_guard.py, the sections
"issue #59" and "issue #61" of tests/unit/test_harness.py, the last two
tests of tests/unit/test_compile.py, the skip in tests/unit/test_gen_gate.py,
the eleven test files moved to `r_engine`).

## Pass 1

Pass 1 is about the code, the tests and the evidence that exists now. The
gates on clean clones of the commit of record still wait for a slot of the
heavy lock; their logs are for pass 2.

### How the checks were run

Under WSL only (lesson 75), in shells that export no GIT_DIR or
GIT_WORK_TREE (lesson 207): each script starts with `cd
/mnt/d/trial_work/specfirst-fix || exit 1`, `unset GIT_DIR GIT_WORK_TREE`,
`. scripts/env.sh`, `export PYTHONDONTWRITEBYTECODE=1`, and was run as
`setsid -w nohup bash /tmp/rv-fix1-<name>.sh > /tmp/rv-fix1-<name>.log 2>&1
< /dev/null` (lesson 165). Every scratch file and folder is under /tmp with
the prefix `rv-fix1-` (lesson 224); every pytest has its own
`--basetemp=/tmp/rv-fix1-pt-*`. Git under WSL only as `(eval "$(python -m
specfirst.paths)" && git archive <rev>)` in a subshell that runs git and
nothing else. No gate, no `make test`, no CORE; nothing written in the
worktree but this file.

The copies of main's code: `/tmp/rv-fix1-main/repo` is `git archive
b8dd96e` with src/ replaced by `git archive cbe417c src` (main's code, the
new tests); `/tmp/rv-fix1-main/main63` is `git archive cbe417c` with
tests/r_engine.py and tests/unit/test_r_guard.py of `b8dd96e` added (main's
code and tests, the two new files), because the fix of #63 is in the tests.

The new tests on the worktree (`b8dd96e`):

```text
== head: /mnt/d/trial_work/specfirst-fix/src/specfirst/harness/task.py True
$ python -m pytest -q -rs -p no:cacheprovider tests/unit/test_compile.py -k "relative_reference_counts or yamaa_check_finds"
2 passed, 21 deselected in 9.09s
$ python -m pytest -q -rs -p no:cacheprovider tests/unit/test_gen_gate.py -k core_step_holds_the_core_lock
1 passed, 27 deselected in 11.61s
$ python -m pytest -q -rs -p no:cacheprovider tests/unit/test_r_guard.py tests/unit/test_rengine.py
17 passed in 39.85s
$ SPECFIRST_R_LIBS=/tmp/rv-fix1-empty-lib R_LIBS_USER=/tmp/rv-fix1-empty-lib python -m pytest -q -rs -p no:cacheprovider tests/unit/test_recompute.py tests/unit/test_recompute_survival.py
22 passed in 24.33s
$ python -m pytest -q -rs -p no:cacheprovider --tb=short tests/unit/test_harness.py -k "meets_another or in_processes_at_once or file_the_kit_lacks_only or not_its_task_before_the_reader or scan_reads_after_the_reader or loses_a_file_while"
6 passed, 56 deselected in 154.32s (0:02:34)
```

The same tests on main's code (rule R5), in `/tmp/rv-fix1-main/repo` with
`PYTHONPATH=<copy>/src:<copy>/tests`:

```text
== main src: /tmp/rv-fix1-main/repo/src/specfirst/harness/task.py False
$ python -m pytest -q -p no:cacheprovider --tb=line tests/unit/test_compile.py -k "relative_reference_counts or yamaa_check_finds"
        problem: base: ADAE: parent_not_found at adae.yaml:3: parent ../../../../../../rv-fix1-main/repo/standard/houses/open-default@3/adam/adae.yaml does not exist
        problem: base: ADVS: parent_not_found at advs.yaml:3: parent ../../../../../../rv-fix1-main/repo/standard/houses/open-default@3/adam/advs.yaml does not exist
FAILED tests/unit/test_compile.py::test_a_relative_reference_counts_its_steps_between_the_folders_as_resolved
FAILED tests/unit/test_compile.py::test_the_yamaa_check_finds_the_house_from_a_temporary_folder_behind_a_link
2 failed, 21 deselected in 1.55s
$ python -m pytest -q -p no:cacheprovider --tb=line tests/unit/test_harness.py -k "<the six above>"
E   AssertionError: lost
    assert [(Reader(argv...-plan.json'})] == []
/tmp/rv-fix1-main/repo/src/specfirst/machine/canonical.py:56: FileNotFoundError: [Errno 2] No such file or directory: '/tmp/rv-fix1-pt-m4/harness-scratch0/kits-61/listed-True/gold/decisions.jsonl'
FAILED tests/unit/test_harness.py::test_a_build_that_meets_another_in_its_tasks_folder_gives_the_task_whole
FAILED tests/unit/test_harness.py::test_builds_in_processes_at_once_into_one_tasks_folder_give_one_whole_task
FAILED tests/unit/test_harness.py::test_a_copy_that_fails_is_a_file_the_kit_lacks_only_when_the_kit_lacks_it
FAILED tests/unit/test_harness.py::test_a_task_folder_that_is_not_its_task_before_the_reader_starts_no_reader
FAILED tests/unit/test_harness.py::test_a_kit_without_what_the_scan_reads_after_the_reader_is_refused_before_the_run
5 failed, 1 passed, 56 deselected in 42.52s
$ python -m pytest -q -p no:cacheprovider --tb=short -W ignore::DeprecationWarning tests/unit/test_harness.py -k "meets_another or in_processes_at_once or file_the_kit_lacks_only"
E   AssertionError: assert 'task-6124cba5551e' == 'task-b60c394a07a4'
E     At index 0 diff: ('', 'TaskError: the kit /tmp/rv-fix1-pt-m5/harness-kits0/kit-004 lists inputs/docs/sap.md and does not hold it') != ('task-b60c394a07a4', '')
E   AssertionError: assert 'does not hold it' not in 'the kit /tm... not hold it'
E       sap.md and does not hold it
3 failed, 59 deselected in 28.41s
```

and #63 on main's tests, in `/tmp/rv-fix1-main/main63`:

```text
$ python -m pytest -q -p no:cacheprovider --tb=line tests/unit/test_r_guard.py
/tmp/rv-fix1-main/main63/tests/unit/test_r_guard.py:87: AssertionError: assert ['tests/defec....py:292', ...] == []
      Left contains 16 more items, first extra item: 'tests/defects/test_defects.py:197'
FAILED tests/unit/test_r_guard.py::test_without_the_pinned_library_the_r_tests_skip_with_the_reason
FAILED tests/unit/test_r_guard.py::test_under_a_gate_a_missing_library_fails_and_is_not_skipped
FAILED tests/unit/test_r_guard.py::test_no_test_guards_the_r_engine_on_rscript_alone
3 failed in 12.38s
```

These are the report's red runs, for the same reasons. Of four processes
building at once, my run on main shows the other symptom the issue names
(a race reported as "lists inputs/docs/sap.md and does not hold it")
where the report's run shows the FileExistsError on `.building`; both are
the shared staging folder. The core-lock test under an empty /proc I did not
run again (it needs a private mount namespace); I checked its skip by
reading: `resources.holds_lock` reads /proc/<pid>/fd and
/proc/<pid>/fdinfo, and the skip asks for /proc/self/fdinfo.

Three checks of my own. `_place` and `build_lock` on made-up folders
(`/tmp/rv-fix1-place.py`):

```text
1 placed: ['TASK.md', 'out']
2 identical kept: True staging left in own: True
3 used folder replaced: True bin gone: True old aside: True
4 extra file replaced: True
5 lock serialises: True ['in', 'out', 'in', 'out', 'in', 'out']
lock file: True
```

(2: a folder of the same files stays, same inode; the staging folder is
left to the build's `finally`. 3: a folder with a bin/ is moved into the
build's own folder and replaced. 5: three processes spawned on
`build_lock`, each holding it for a second, never overlap.)

`runs.kit_canaries` on one kit (the kit of test_harness, seed
`unit-harness`, number 4, written to /tmp/rv-fix1-kits/kit-004), with the
code of `b8dd96e` and of `cbe417c`, as a SHA-256 of every canary's text and
source in order (`/tmp/rv-fix1-canaries.py`):

```text
== b8dd96e (worktree)
arm R: 34856 canaries, sources 183, digest 229ae6f03cc07242
arm C: 34841 canaries, sources 181, digest c65278181a2a80ad
arm S: 34856 canaries, sources 183, digest 229ae6f03cc07242
== cbe417c (copy)
arm R: 34856 canaries, sources 183, digest 229ae6f03cc07242
arm C: 34841 canaries, sources 181, digest c65278181a2a80ad
arm S: 34856 canaries, sources 183, digest 229ae6f03cc07242
```

A build alone of that kit, four tasks, with both codes
(`/tmp/rv-fix1-taskid.py`: stage, condition, input set, ID, files, digest
of the manifest):

```text
== b8dd96e (worktree)
C notes docs task-b60c394a07a4 96 7d51378e1d81b7ed
C catalog docs task-ac0004f060e7 92 2c20d6e25abae533
C notes person task-52366f54a362 98 ed45e9b8d0170aa4
T notes docs task-c3e2d6ac7ad0 72 5d78899665255a53
left in the tasks folder: ['.build-lock', 'task-52366f54a362', 'task-ac0004f060e7', 'task-b60c394a07a4', 'task-c3e2d6ac7ad0']
== cbe417c (copy)
C notes docs task-b60c394a07a4 96 7d51378e1d81b7ed
C catalog docs task-ac0004f060e7 92 2c20d6e25abae533
C notes person task-52366f54a362 98 ed45e9b8d0170aa4
T notes docs task-c3e2d6ac7ad0 72 5d78899665255a53
left in the tasks folder: ['task-52366f54a362', 'task-ac0004f060e7', 'task-b60c394a07a4', 'task-c3e2d6ac7ad0']
```

R10, from Git Bash with Windows git:

```text
$ for f in <the 21 files of the diff> docs/reports/fix-1.md; do LC_ALL=C grep -q '[^ -~<TAB>]' "$f" && echo NONASCII $f; grep -q $'\r' "$f" && echo CR $f; done
(nothing)
$ git ls-files --eol -- <the 21 files of the diff> | awk '{print $1, $2}' | sort | uniq -c
     21 i/lf w/lf
```

### Question 1: #59, builds into one tasks folder

Holds. Each build copies into `mkdtemp(prefix=".building-", dir=tasks)`
/task (task.py:564), computes the manifest and ID as before, and
`_place` (task.py:510) under `build_lock` (flock(2) on
`<tasks>/.build-lock`, waited for) keeps a folder of that ID only when
`_files_of` (every file by SHA-256 and every folder, bin/ and out/
included) equals the staging folder's, and otherwise moves it into the
build's own folder and renames the new one in. The `finally` removes the
build's own folder, with the staging copy or the replaced folder in it,
on every path that runs Python's `finally` (F3 for the others). The lock
covers the compare, the move and the rename only; the copies run at once.
Lock order is cap lock, then build lock, never the reverse, so no
deadlock; the cap lock's docstring records that flock holds between WSL
processes on a Windows drive, where the tasks of arm R lie.

A build alone gives the same task, byte for byte, as main: same IDs and
manifests on four stage, condition and input-set cases above, and the
staging path never enters a task (`manifest` is relative). The trace is
unchanged where it matters: the new opens (`.build-lock`, the `mkdtemp`
folder, `_files_of` on an old folder) are all in the tasks folder, which
`trace.examine` passes as `apart`, and the opens of the kit are those of
before. The gates read-2a "arm R", read-2b's trace, read-2c's replay and
exam-2 are the proof on record; pass 2 reads them.

`_copy_listed` says "lists X and does not hold it" only when
`source.is_file()` is false, and otherwise names the copy and its error:
right.

### Question 2: `runs.task_held` in `runs._made`

Holds. It is computed after the trace block, `trace.examine` and the unit
hashes, right before `started = time.monotonic()` and the branch that
starts the reader (runs.py:636). A folder that fails goes to `_no_reader`
(no reader, a result event with cost 0), so no started.json (written only
in the arm R branch), provenance `none` (runs.py:695-697), and its
problems lead `task_problems`, so `no_score` gives `task_folder` and
`passed` is false. The test plants both cases (a file lost and one
changed; a folder replaced without bin/ and questions.jsonl) between
`write_tools` and the check, and asserts every one of these, the reader
not called and nothing spent. The window between the check and the
reader's start is a few statements. What stays open after the reader has
started is F2.

### Question 3: #61, what the run reads after the reader

Holds. `kit_problems` runs after the seed check and before
`catalogs.load`, `cap_budget`, the trace and the build (runs.py:588): a
refusal is a `RunError` before any run folder; under a cap the only file
written is the runs folder's `.cap-lock`, as for every refusal under a cap.
It is outside the trace, as the scan after the reader always was, so
read-2b's proof still sees the builder only. The hash check is
`score.kit.load`'s own (`hash_differences(manifest["files"],
all_files(kit))`). `kit_reads` reads what `kit_canaries` read, and
`kit_canaries` now takes it from there: the allow list is built in the
same order, and the canaries are the same, canary for canary, for arms R,
C and S (digests above). The only difference is that kit.yaml is read once
instead of three times. The gate plants that patch `canary.answer_forms`
(gate.py:577, gate3a.py:1054) still reach it, since `kit_reads` looks the
name up on the module.

The plant of read-3a's check `cap` is unchanged and still proves what it
did. It patches `runs.kit_canaries`, which `kit_problems` does not call
(it calls `kit_reads`), so the planted stop still comes after the reader,
with started.json written and no run.json, and the check still asserts
the charge at the budget (1.5) and the refusal to write over that folder.
Such a stop can still happen for real, through the same code path: the kit
changes while the reader runs, which the new test
`test_a_kit_that_loses_a_file_while_the_reader_runs_is_charged_at_its_budget`
shows with a FileNotFoundError from `kit_reads` inside `kit_canaries`
(passes on main and on the fix). Ctrl-C (a KeyboardInterrupt through
`_made`) and a closed WSL leave the same state on disk, started.json and
no record, though not through that path. The report's reasoning is right.
The API path is F4.

### Question 4: #62, a temporary folder behind a link

Holds. `relative_reference` resolves both sides (compiler.py:698) and
compile/gate.py resolves its work folder (gate.py:113). The callers are
`checks.house_reference` (once for each `compile_all`) and `specfirst
compile` (once), so lesson 10 (no resolve per element on /mnt) is not
touched. A start folder that does not exist yet (`v000/adam`) resolves as
far as it exists, which is what is wanted. Both tests fail on main for the
reason of the issue (`parent_not_found`, the `../` count taken from the
link's text) and pass on the fix; the first covers a link on either side.
The production path (`specfirst catalog --yamaa`, `--run`) is in the
gate catalog-4c, which is on the list of gates.

### Question 5: #63, the tests on other systems

Holds, with F1. The core-lock test skips where /proc/self/fdinfo is not a
folder, which is what `holds_lock` reads. tests/r_engine.py runs
`Rscript --vanilla env/check_r.R <env/r-packages.txt>` once a session, the
load check of `specfirst doctor`; env/check_r.R and r/specfirstr/run.R both
take the library from SPECFIRST_R_LIBS alone (`include.site = FALSE`), so
the guard asks what the engine needs. `rengine.available()` is unchanged
(no change under src/specfirst/machine/). Every one of the 16 guards on
`rengine.available()` of main, in 11 files, now goes through `r_engine`
(`need()`, or `missing()` inside the `Missing` of tests/defects,
tests/recompute and tests/survival, which already fail under
SPECFIRST_STRICT=1); test_reproduce's old extra condition on
SPECFIRST_R_LIBS is folded in. The two files left on `which Rscript`
run base R only and pass with an empty library (22 passed above). The
guard test's pattern catches `rengine.available()` as written; a test that
imports `available` bare would pass it, which no test does now.

### Question 6: tests first, R8, R10

Every new test fails on main's code for the reason it names, but the
guard of #61, which is a guard and passes on both (runs above). R8: the
report shows its commands and outputs, but F5. R10: ASCII and LF (above).

### Findings

F1. Not blocking; fix the words before the merge. tests/r_engine.py and
tests/unit/test_r_guard.py say that SPECFIRST_STRICT=1 is set by "every
gate", and the report says the R tests "fail under a gate
(SPECFIRST_STRICT=1)". The gates' check "unit tests"
(`gates._unit_tests`, `pytest -m "not evidence" -q`) and `make test` run
without it; only the checks of tests/methods, tests/defects, tests/pilot
and tests/evidence set it. So where the library does not load, the R
tests of tests/unit now skip in a gate's unit-test check, where on main
they failed. No gate passes that way: its first check, `specfirst doctor`
(`gates._environment`), fails a library that does not list or load
(`doctor.r_drift`). Wanted: the two docstrings and the report say where
STRICT is set and that the gate's protection here is the doctor check (or
the base session decides to set STRICT in `_unit_tests`, which is a gate
change and not fix-1's).

F2. Not blocking (as before the fix; out of scope; recorded as open in
docs/state/fix.md), but the report's account of it is incomplete. The
report names the case where a second build replaces the folder of a run
that has written its tools. There is also the case where the second build
keeps the folder: run A's build places the task, run B's build finds the
same files (A has not yet written its tools) and keeps it, A writes its
tools, A's `task_held` passes, then B writes its tools over A's and B's
`task_held` passes too. Two readers then work in one folder: A's bin/ask
writes into B's run folder, and B's record holds out/ files that A's reader
may have written, with no check that sees it on B's side (A has no score:
`tools_changed`). Wanted: the report and the open item in
docs/state/fix.md name this case too, so the follow-up (a tasks folder or
a task copy per run, or the build lock held up to the reader's start) is
weighed with it.

F3. Not blocking. A build that is killed (SIGKILL, a closed WSL, lesson
165) leaves its `.building-XXXXXXXX` folder, which nothing removes any
more (on main the next build cleared the one `.building`). Every later run
in that tasks folder lists it in `protected_roots` (it is a folder there),
so the run records' deny lists name it. It only denies more, but such
folders pile up. Wanted: one sentence in the report or the open items;
cleaning them needs a way to tell a live build's folder from a dead one's,
so it is a follow-up, not a change here.

F4. Not blocking: a note for the issues. `api.run` (read-2c, exam-2) still
reads the kit for the canary scan only after the model answered (report,
Choices; docs/state/fix.md, Open). I agree that the CLI path is the
issue's scope; #61 then stays open until the API path has
`kit_problems` too, or a follow-up issue holds it. The owner and the base
session decide that.

F5. Not blocking; for pass 2. R8: the report says the first ruff run found
three unused imports and that they were removed, but shows no ruff run
after that; and it has no section "Gates" yet, which docs/state/fix.md
points to. The gate catalog-4c runs `ruff check .` and the whole unit
suite, so its log answers the first; the section "Gates" comes with the
logs.

F6. Not blocking: small points, none of them a fault in behaviour.
- src/specfirst/harness/task.py:73 `OUTPUTS =(` has lost the space after
  `=` on a line the fix did not mean to change (ruff's E225 is a preview
  rule, so lint passes it).
- The refusal for a kit off its kit.yaml reads "1 files differ, for
  example gold/decisions.jsonl: only in one build": `hash_differences`
  words a comparison of two builds. Words such as "listed in kit.yaml and
  not in the folder" would say what is wrong.
- The report says `kit_problems` runs "under the cap lock": only for a run
  of arm R under `--cap`, the only runs that take it. It says the build
  lock is "waited for, as runs.cap_lock takes its lock": `cap_lock` does
  not wait (LOCK_NB, a refusal); only the kind of lock is the same.

### For pass 2

The logs of the gates on clean clones of the commit of record (the list
of docs/state/fix.md: read-2a, read-2b, read-3a, read-2c, exam-2, read-1d,
read-1e, catalog-4c, and A5 of tests/pilot), in particular read-2a's check
"arm R" (task bytes and IDs as the kept dry run binds them), read-2b's
trace and scrambled-gold proofs, read-3a's check `cap`, read-2c's replay,
exam-2, and catalog-4c's lint, unit tests and yamaa checks; the report's
section "Gates"; F1 and F2 answered in the words of the report and of the
two docstrings; F3 to F6 answered or noted.

Pass 1 covers the code of `b8dd96e` and the evidence that exists now. No
finding is blocking. The four fixes do what their issues ask, and their
tests fail on main for the reasons they name.

Not signed yet: pass 2 reads the gate logs.

## Pass 2

The same reviewer, 2026-12-15. Branch `track/fix` at `2eefc4b` (local;
origin/track/fix is `42fe6ff`). The commits after pass 1:

- `c1e09c4`: the answers to pass 1 (runs.py, task.py, tests/r_engine.py,
  tests/unit/test_r_guard.py, the report, the state file, pass 1 of this
  review);
- `3645016`: the logs of read-2a, read-2b, read-3a and exam-2 on
  `c1e09c4`;
- `ee403cc`: main `3096574` merged (the freeze of catalog@4, gen-f8,
  gen-1b, gen-2c);
- `2c97bda`: the report and the state file;
- `d2098b9`: main `5c7bef6` merged (gen-f8b);
- `42fe6ff`, `30d558f`, `2eefc4b`: the logs of catalog-4c, read-1d and
  read-2c on `ee403cc`, the report and the state file.

Read: the diff `b8dd96e..c1e09c4` of src/ and tests/; the seven gate logs
docs/reports/fix-1.<wp>.gate.log; docs/reports/fix-1.md (sections "Choices",
"After the fixes", "Gates", "Review, pass 1, answered") and
docs/state/fix.md at `2eefc4b`; for comparison main's
docs/reports/gen-2c.read-2a.8d21650.gate.log and
gen-2c.read-2b.8d21650.gate.log; src/specfirst/harness/units.py (what the
`machine` hash covers), gate3a.py (`_round`), apigate.py (`round_`),
api.py (`Planted`), gates.py (the checks of read-2c and `_unit_tests`).
Git in Git Bash with Windows git; the light checks under WSL, in a shell
that exports no GIT_DIR or GIT_WORK_TREE. No gate, no test suite.

### The answers to pass 1 (`c1e09c4`)

```text
$ git diff --stat b8dd96e c1e09c4 -- src tests
 src/specfirst/harness/runs.py | 10 +++++++---
 src/specfirst/harness/task.py |  4 ++--
 tests/r_engine.py             |  9 ++++++---
 tests/unit/test_r_guard.py    |  3 ++-
```

- F1: both docstrings now say that STRICT is set for the folders a gate
  runs strictly, that a gate's unit tests and `make test` run without it,
  and that every gate checks the library first (`specfirst doctor`). The
  report says so under "What changed". Answered.
- F2, F3: the shared folder that a build kept, and the `.building-*`
  folder a killed build leaves, are named in "Choices" and under "Open"
  in docs/state/fix.md. Answered.
- F4: under "Open"; the issues stay open for the base session and the
  owner. Answered.
- F5: `make lint` ("All checks passed!"), `make ascii`, the lesson numbers
  and the release check are in "After the fixes", and the gates' lint
  checks pass (below). Answered.
- F6: `OUTPUTS = (` has its space again; `build_lock`'s docstring says a
  build waits, unlike `runs.cap_lock`; `kit_problems` names each file as
  "listed, not in the kit", "in the kit, not listed" or "not the bytes
  kit.yaml lists", with "(files that differ: N)". The test still matches
  ("not the kit its kit.yaml lists" stands in the new words), and the four
  gates of `c1e09c4` ran the whole unit suite on this code. Answered, but
  F7.

### The gate logs

```text
$ for f in docs/reports/fix-1.*.gate.log; do head -1 $f; tail -1 $f; grep -c FAIL $f; done
gate catalog-4c at commit ee403cc43f258b48739f232bf94a9db707f19153 (clean)
GATE catalog-4c: PASS
0
gate exam-2 at commit c1e09c4194de957b9c9495d6ee48b02ed2da6379 (clean)
GATE exam-2: PASS
0
gate read-1d at commit ee403cc43f258b48739f232bf94a9db707f19153 (clean)
GATE read-1d: PASS
0
gate read-2a at commit c1e09c4194de957b9c9495d6ee48b02ed2da6379 (clean)
GATE read-2a: PASS
0
gate read-2b at commit c1e09c4194de957b9c9495d6ee48b02ed2da6379 (clean)
GATE read-2b: PASS
0
gate read-2c at commit ee403cc43f258b48739f232bf94a9db707f19153 (clean)
GATE read-2c: PASS
0
gate read-3a at commit c1e09c4194de957b9c9495d6ee48b02ed2da6379 (clean)
GATE read-3a: PASS
0
$ for f in docs/reports/fix-1.*.gate.log; do echo "$f checks=$(grep -cE '^== \[[0-9]+/[0-9]+\]' $f) PASS-lines=$(grep -cE '^PASS  ' $f)"; done
docs/reports/fix-1.catalog-4c.gate.log checks=20 PASS-lines=20
docs/reports/fix-1.exam-2.gate.log checks=12 PASS-lines=12
docs/reports/fix-1.read-1d.gate.log checks=10 PASS-lines=10
docs/reports/fix-1.read-2a.gate.log checks=19 PASS-lines=19
docs/reports/fix-1.read-2b.gate.log checks=15 PASS-lines=15
docs/reports/fix-1.read-2c.gate.log checks=18 PASS-lines=18
docs/reports/fix-1.read-3a.gate.log checks=18 PASS-lines=18
$ grep -hE '[0-9]+ passed|[0-9]+ failed|[0-9]+ skipped' docs/reports/fix-1.*.gate.log | sed -E 's/ in [0-9.]+s.*$//' | sort | uniq -c
      2   | exam: round: 5 runs, 5 scored, 0 failed, 0 not started; USD 0.00 of a cap of USD 10.00
      4 4277 passed, 109 deselected
      3 4319 passed, 109 deselected
      1 kept round: 6.json: 5 of 5 outputs byte-identical, 1 failed runs kept as failures, nothing sent
```

(The four logs of `c1e09c4` have `4277 passed, 109 deselected` and the
three of `ee403cc` `4319 passed, 109 deselected`, main's new tests
included; no unit run has a failed or skipped test, so the R tests of
tests/unit ran with the library.) Each log names
its commit and `(clean)`, ends with `GATE <wp>: PASS`, has no FAIL line,
and has as many PASS lines as checks; the counts are those of the report's
table. The logs hold no Windows user path, no e-mail address, no byte
outside ASCII and no CR.

What they show of fix-1:

- read-2a, check "task": `task task-806d044b5d5a: 96 files, 23 decisions
  of mod-treatment, mod-populations, mod-ae-emergence, tfl-ae-summary;
  built twice in two folders: the same files`, the line of main's
  gen-2c.read-2a.8d21650.gate.log (`8d21650` is an ancestor of `cbe417c`,
  and main changed nothing in src/specfirst/harness, gen, compile or
  machine between them). Check "arm R, kept dry run": `task
  task-6cf99148646a, built again now: task-806d044b5d5a, the same on every
  bound part (ADR-017)`. After the unit tests the two logs differ only in
  the `machine` hash and the ASCII count:

```text
$ a=docs/reports/gen-2c.read-2a.8d21650.gate.log; b=docs/reports/fix-1.read-2a.gate.log
$ blank='s/[0-9]+\.[0-9]+ s\b/N s/g; s/[0-9.]+s \([0-9:]+\)//; s#/tmp/[^ ]*##g'
$ diff <(sed -n '116,$p' $a | sed -E "$blank") <(sed -n '117,$p' $b | sed -E "$blank")   # from the line after "4194/4277 passed"
109c109
<   units: mod-treatment 66ba06a232a6, mod-populations f2d0afb04259, mod-ae-emergence 230d80ceb478, tfl-ae-summary 4a79d4512ced, core 57a75acf07a8, machine d3ff01b7d7a0
---
>   units: mod-treatment 66ba06a232a6, mod-populations f2d0afb04259, mod-ae-emergence 230d80ceb478, tfl-ae-summary 4a79d4512ced, core 57a75acf07a8, machine 8ba7b1edf6c9
(the same at 221c221 and 279c279)
435c435
< ASCII check: 2058 files checked, 0 with non-ASCII bytes
---
> ASCII check: 2089 files checked, 0 with non-ASCII bytes
```

  The `machine` hash covers src/specfirst/compile and src/specfirst/machine
  (`units.SHARED`), and fix-1 changed compile/compiler.py and
  compile/gate.py (#62), so it must change.
- read-2b against main's gen-2c.read-2b.8d21650.gate.log, the same way: the
  `machine` hash, and the trace of the builder with two events more in
  each of the four cases and the same files of the kit and of gold:

```text
$ a=docs/reports/gen-2c.read-2b.8d21650.gate.log; b=docs/reports/fix-1.read-2b.gate.log
$ diff <(sed -n "$(grep -n 'PASS unit tests' $a | cut -d: -f1),\$p" $a | sed -E 's/[0-9]+\.[0-9]+ s\b/N s/g; s#/tmp/[^ ]*##g') <(the same of $b)
14c14, 29c29, 111c111, 115c115, 119c119: the machine hash d3ff01b7d7a0... against 8ba7b1edf6c9...
93,96c93,96
< the builder, stage C, input set docs: 336 events; 43 files of the kit opened (kit.yaml and the 42 taken), of gold []; nothing else of gold, nothing of the twin, nothing beside the kit
< the builder, stage C, input set person: 344 events; 45 files of the kit opened (kit.yaml and the 44 taken), of gold []; nothing else of gold, nothing of the twin, nothing beside the kit
< the builder, stage C, input set extra:shells: 351 events; 46 files of the kit opened (kit.yaml and the 45 taken), of gold ['gold/grid/Out_AESUM.shell.json']; nothing else of gold, nothing of the twin, nothing beside the kit
< the builder, stage T, input set docs: 253 events; 22 files of the kit opened (kit.yaml and the 21 taken), of gold ['gold/data/adam/adae.parquet', 'gold/data/adam/adsl.parquet']; nothing else of gold, nothing of the twin, nothing beside the kit
---
> (the same four lines with 338, 346, 353 and 255 events)
172c172: the ASCII count, 2058 against 2089
```

  The two events are the build's own folder and lock in the tasks folder,
  which the trace takes as the run's own (`apart`). The kept run's
  `machine: not current (older code)` stands in every read-2b log of main
  since gen-3b too; fix-1 does not change it.
- read-3a, check "cap": `a run of a model stopped before its record:
  transcript True, run.json False, started.json {'adapter': 'claude-code',
  'arm': 'R', 'budget_usd': 1.5, 'run': 'R-task-806d044b5d5a-r1'}; charged
  1.5, spent (1.5, 1.5, 1)`, then the refusal to write over that folder,
  `the next run under the cap: R-task-806d044b5d5a-r2 ... started.json
  removed True` and the refusal of a second run while the first holds the
  folder. The plant still stops the run after its reader (pass 1,
  question 3).
- The "live" rounds spend nothing. read-3a's `round repeats (live): fresh
  12, ... USD 9.36 of a cap of USD 50.00` comes from `gate3a._round`,
  which passes `transport=api.Planted(replies)`; read-2c's `round 6
  (live): fresh 5, ... failed 1 (rate_limited 1) ... USD 3.90 of a cap of
  USD 10.00` comes from `apigate.round_`, `transport=planted`
  (`api.Planted`, "a transport that gives the replies planted in it");
  gates.py names it "(planted answers)" and says that no check of read-2c
  calls the API. The amounts are the planted prices. exam-2's rounds print
  `USD 0.00 of a cap of USD 10.00`.
- catalog-4c on `ee403cc`: `yamaa check: 0 problems`, `yamaa run: 0
  problems` on catalog@4 and open-default@4, with the work folder
  resolved (#62 on the production path); lint and the unit suite pass.

### The merges of main

```text
$ git rev-parse ee403cc^{tree}; git merge-tree --write-tree 3645016 3096574
70022e518320600cf6903e4a48603c3df2ef0008
70022e518320600cf6903e4a48603c3df2ef0008
$ git rev-parse d2098b9^{tree}; git merge-tree --write-tree 2c97bda 5c7bef6
e100e30bafad959a9d7dd9a34a1de04617aaf91c
e100e30bafad959a9d7dd9a34a1de04617aaf91c
$ F=$(git diff --name-only cbe417c c1e09c4)            # the 24 files of fix-1
$ comm -12 <(echo "$F" | sort) <(git diff --name-only cbe417c 3096574 | sort)
src/specfirst/compile/gate.py
$ comm -12 <(echo "$F" | sort) <(git diff --name-only 3096574 5c7bef6 | sort)
(nothing)
$ git diff --stat 3645016 ee403cc -- $F
 src/specfirst/compile/gate.py | 2 +-
$ git diff --stat 2c97bda d2098b9 -- $F
(nothing)
```

Both merges are git's own merge without a conflict, tree for tree. The one
file both sides changed, src/specfirst/compile/gate.py, holds both
changes: main's comment at line 196 ("version 4, frozen on the owner's
answer of 2026-12-14") and fix-1's resolved work folder at line 113 with
its comment (`git diff 3096574 ee403cc -- src/specfirst/compile/gate.py`
is fix-1's hunk and nothing else). Main changed nothing in
src/specfirst/harness/ in either merge. gen-f8b moves `KitError` from
gen/kits.py to gen/errors.py and imports it back into gen/kits.py, and
leaves `all_files`, `read_manifest` and `read_decisions` alone, which are
what fix-1 uses there. `GENERATOR` changes in neither merge. The commits
after `d2098b9` change docs/ only (`git diff --stat d2098b9 2eefc4b`: the
three logs, the report, the state file), and so do those after
`c1e09c4` up to the merge. Under the base session's rule of 2026-12-15,
the four gates of `c1e09c4` stand after `ee403cc` (only compile/gate.py is
common, and catalog-4c, which runs it, ran on `ee403cc`), and no gate
runs again for `d2098b9`.

### CI and the light checks

```text
$ gh run list --repo xjw1001001/specfirst --branch track/fix --limit 6
completed success fix-1: catalog-4c passes on ee403cc; main 5c7bef6 merged, no gate again  reader  track/fix push 49609041151 35s
completed success fix-1: catalog-4c passes on ee403cc; main 5c7bef6 merged, no gate again  ci      track/fix push 49609041641 1h6m51s
completed success Merge main (3096574) into track/fix after fix-1's gates on c1e09c4       ci      track/fix push 49515004264 44m12s
completed success Merge main (3096574) into track/fix after fix-1's gates on c1e09c4       reader  track/fix push 49515004024 37s
completed success fix-1: answer review pass 1; report, state note, review pass 1           ci      track/fix push 49439936002 1h5m14s
completed success fix-1: answer review pass 1; report, state note, review pass 1           reader  track/fix push 49439936067 36s
$ gh run view <id> --json headSha,conclusion,jobs     (for the three ci runs)
ci 42fe6ff success jobs: pushcheck=success, checks=success
ci ee403cc success jobs: checks=success, pushcheck=success
ci c1e09c4 success jobs: checks=success, pushcheck=success
```

CI passes on `42fe6ff`, which holds the merge `d2098b9` (its code; only
docs after it). Its job `checks` runs the ASCII check, ruff, the unit tests
and the lesson numbers. Under WSL, on the worktree at `2eefc4b`:

```text
$ python -m ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 2111 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 234 rows, numbered 1 to 234, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
```

A5 of tests/pilot on fresh clones of `c1e09c4` and `ee403cc` stands in the
report as run by the track; I did not run it again (a fresh clone is a
heavy job). docs/state/fix.md names the commits, the gates and where they
ran, and the open items, as above.

### Findings of pass 2

F7. Not blocking; words of the report only. Two sentences of
docs/reports/fix-1.md were not brought along with the answers to pass 1:
the summary table's row for #63 still says the R tests "fail under a gate
(SPECFIRST_STRICT=1)" (the body now says where STRICT is set), and "What
changed" still says that `kit_problems` holds the kit "(`genkits.hash_differences`,
as the scorer's `score.kit.load` holds them)", where since `c1e09c4` it
compares the same two maps itself, to word each file. Wanted: "fail
where a gate runs them strictly", and "the same comparison as the
scorer's `score.kit.load`". This needs no gate: no code changes.

Pass 2 covers `c1e09c4` (the fix and the answers to pass 1), the merges
`ee403cc` and `d2098b9`, the seven logs above and CI on `42fe6ff`. Nothing
is blocking; F1 to F6 are answered, F7 is a matter of words.

read-1e (`bbf195c`, docs/reports/fix-1.read-1e.gate.log): its first line
is `gate read-1e at commit ee403cc43f258b48739f232bf94a9db707f19153
(clean)`, its last `GATE read-1e: PASS`; 12 checks and 12 PASS lines, no
FAIL line; line 115 `4319 passed, 109 deselected in 4228.54s (1:10:28)`,
nothing failed or skipped; ASCII, LF (`i/lf w/lf`), no user path or
e-mail address. F7 is answered in `2c66b06` (the row for #63 and the
words on `kit_problems` in docs/reports/fix-1.md); `2c66b06` and
`bbf195c` change docs only.

Signed: the fresh-context reviewer (rule R7), 2026-12-15, for the code of
`c1e09c4` as merged with main in `ee403cc` and `d2098b9`, on the eight gate
logs docs/reports/fix-1.<wp>.gate.log (read-2a, read-2b, read-3a, exam-2 on
`c1e09c4`; catalog-4c, read-1d, read-2c, read-1e on `ee403cc`) and CI on
`42fe6ff`. A later commit that changes only documents or logs needs no
other pass; one that changes code or a test does.

## Merge of 67fdb33

`d94c8e1` merges main `67fdb33` (fix-2) into `bbf195c`; `5b09595` adds
only this review (`git diff --stat d94c8e1 5b09595`: 1 file). Merge base
`5c7bef6`. `git merge-tree --write-tree bbf195c 67fdb33` prints
`70f6a53c5514bb1b5b0325af0072c6693753ec28`, exit 0, which is
`git rev-parse d94c8e1^{tree}`: no conflict, and nothing in the merge
beyond what git makes of the two sides.

Both sides changed two files out of 32 (fix) and 31 (main): CHANGELOG.md
and src/specfirst/compile/compiler.py. Every other file of either side is
at `d94c8e1` as on its own tip (`git diff --quiet <tip> d94c8e1 -- <file>`
for each). In the two shared files each side's changed lines are in the
merge unchanged: the `+`/`-` lines of `git diff 5c7bef6 bbf195c` equal
those of `git diff 67fdb33 d94c8e1`, and those of `git diff 5c7bef6
67fdb33` equal those of `git diff bbf195c d94c8e1` (`diff`: no output, for
both files). For compiler.py that is fix-1's one hunk, `relative_reference`,
and fix-2's five: the module docstring, the new `sdtm_columns`, the hint
`**options: object` of `bind_tables`, and `_without_what_is_gone` (its
docstring and its body). Neither calls the other. `relative_reference` is
called by `specfirst compile` and by `checks.house_reference`
(`compile_all`, compile/gate.py); those two compile with neither `pending`
nor `sdtm`, the only options under which `_without_what_is_gone` has
anything to take out. One call runs both changes: `specfirst compile
--sdtm-columns`. That option is new in fix-2, and no gate calls it
(`grep -rn "sdtm-columns\|sdtm_columns" src/specfirst` finds it only in
cli.py, compiler.py and machine/graph.py's older parameter of that name).

Tests. No test file changed on both sides. fix-2 adds or changes
tests/unit/test_ae_column_gaps.py, test_exam1_seen_plant.py,
test_m1_notes.py and test_sdtm_gaps.py; fix-1 changed none of these, and
no two test modules share a basename at `d94c8e1`. fix-1's scan test still
holds: `git grep -n "rengine\.available()" d94c8e1 -- tests/` finds
nothing, and fix-2's tests name neither Rscript nor the R engine.
test_m1_notes.py runs fix-1's code. It builds a task with `tasks.build` and
runs arm S with `runs.run` (`kit_problems`, `task_held`), on a kit whose
kit.yaml it rewrites. It changes only `units` there, and `files` stays as
it was, so `kit_problems` finds no drift. On the worktree at `5b09595`,
under WSL, I ran fix-2's test_m1_notes.py and test_ae_column_gaps.py with
fix-1's scan test and its two #62 tests:
`python -m pytest -q -p no:cacheprovider -rs tests/unit/test_m1_notes.py
tests/unit/test_ae_column_gaps.py
tests/unit/test_r_guard.py::test_no_test_guards_the_r_engine_on_rscript_alone
tests/unit/test_compile.py::test_a_relative_reference_counts_its_steps_between_the_folders_as_resolved
tests/unit/test_compile.py::test_the_yamaa_check_finds_the_house_from_a_temporary_folder_behind_a_link`
gives `23 passed in 529.65s (0:08:49)`, exit 0. test_ae_column_gaps.py
includes the call `specfirst compile --sdtm-columns` above.

Gates. To the letter, compiler.py is a file both sides changed, and most
of the eight gates import it. The two changes in it, though, are disjoint
hunks, and no gate reaches both in one call (above). fix-2 ran read-2a and
read-2b with its change on `9255205` (docs/reports/fix-2.read-2a.9255205
and .read-2b.9255205 gate logs: PASS), and fix-1 ran them with its change
on `c1e09c4`. CHANGELOG.md is read by the release check, not by any of the
eight gates; the release check passes at `5b09595` (the coordinator's run).
I agree that the eight gates stand under the base session's rule, on CI on
the merged tip and the unit suite. CI on `5b09595`: `reader` success,
`ci` still running when this was written. The unit suite on `d94c8e1`
under SPECFIRST_STRICT=1: see the next paragraph.

Added by the coordinator, from its logs: the unit suite on the merged tree
(`5b09595`, the tree of `d94c8e1` and the review) under SPECFIRST_STRICT=1,
`pytest -m "not evidence" -q` through a slot, gives `4349 passed, 109
deselected in 12178.24s (3:22:58)`, exit 0, nothing failed or skipped; CI
on `5b09595`: `ci` success (44m38s), `reader` success.

The signature above stands for `d94c8e1` and `5b09595` once the unit suite
and `ci` on `5b09595` pass.
