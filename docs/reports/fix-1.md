# fix-1: issues #59, #61, #62 and #63

Track fix, branch `track/fix`, from main `cbe417c`, 2026-12-14. Four small
bugs, no ADR: `PLAN.md`, `standard/` and `standard/schemas/` are unchanged,
no gate check changes, nothing was spent (no live run, no API key, no CLI
reader: arm S, arm C and stub readers only).

| Issue | What changed |
| --- | --- |
| #59 builds into one tasks folder | A build copies the task into a folder of its own (`tempfile.mkdtemp` in the tasks folder) and puts it in place under a lock on the tasks folder; a folder of the same ID that is the same task, file for file, stays. A run holds its task folder to its manifest, its tools and its out/ right before the reader starts. A failed copy says "the kit lists X and does not hold it" only when the kit lacks X. |
| #61 a kit the scan after the reader cannot read | Before anything is written or spent a run holds the kit to the hashes of its kit.yaml and reads what the canary scan after the reader reads of it; either failing refuses the run. |
| #62 a temporary folder behind a link | compile/gate.py resolves its work folder, and `compiler.relative_reference` resolves both sides. |
| #63 tests on other systems | The core-lock test skips where there is no /proc; the tests of the R engine skip with the reason where the pinned R library does not load, and fail where SPECFIRST_STRICT=1 is set (a gate sets it for the folders it runs strictly; `specfirst doctor`, every gate's first check, fails such a machine first). Production `rengine.available()` is unchanged. |

## What changed

- `src/specfirst/harness/task.py` (#59).
  - `build`: the task is copied into `<tasks>/.building-XXXXXXXX/task`
    (`mkdtemp`, `STAGING`), its manifest and ID computed as before, then
    `_place` puts it in place under `build_lock` (flock(2) on
    `<tasks>/.build-lock`; unlike `runs.cap_lock`, a build waits for it):
    a folder of that ID whose files and folders are the same, byte for
    byte, bin/ and out/ included, stays (a run of another process may be
    about to use it); any other is moved into the build's own folder and
    the new one renamed in. The build's own folder is removed in every
    case. Before, every build used the one folder `<tasks>/.building`,
    which a second build removed under the first.
  - What a task holds and how its ID is made do not change: the same files
    are copied from the same places, TASK.md is the same text, the
    manifest is the same function. Only where the copies are made changed.
  - `_copy_listed`: a copy that fails names the file and the error; "the
    kit K lists X and does not hold it" only when the kit lacks X.
  - `manifest_problems(folder, manifest)`: a file of the manifest the
    folder lacks or holds with other bytes, a file it holds that the
    manifest does not name (bin/ and out/ aside).
- `src/specfirst/harness/runs.py` (#59, #61).
  - `task_held(task, tools)`: right before the reader starts, the task
    folder against `manifest_problems`, the tools the run wrote into bin/,
    and an out/ that holds only the empty questions.jsonl the run set. A
    folder that fails starts no reader: the run is recorded with the end
    message "refused before the reader started: the task folder is not the
    task as it was built with this run's tools and out/ (another build or
    run in the tasks folder?): <first problem>", writes no started.json,
    spends nothing (provenance `none`), and its problems stand in
    `task_problems`, so it has no score (`task_folder`).
  - `kit_reads(root, kit, arm)`: what the canary scan after the reader
    (`kit_canaries`) reads of a kit, but the files it scans: kit.yaml, the
    oracle's answers, the gold decisions and their reader views, the
    answer forms of the catalog the kit names, and for arm C the two
    standard-form documents. `kit_canaries` now takes these from
    `kit_reads`, in the same order as before.
  - `kit_problems(root, kit, arm, manifest)`: the kit's files
    (`genkits.all_files`) against the hashes of its kit.yaml, each file
    that differs named as "listed, not in the kit", "in the kit, not
    listed" or "not the bytes kit.yaml lists" (the comparison the scorer's
    `score.kit.load` makes with `genkits.hash_differences`, done here to
    name each file), then `kit_reads`; any error is a refusal. `_made` calls it after the seed check (for arm R under
    `--cap`, under the cap lock), before the trace and before anything is
    written: `RunError("refused: the kit K is not the kit its kit.yaml
    lists (files that differ: N), for example ...")` or `RunError("refused: the canary scan after the reader
    cannot read the kit K: <error>")`. It runs outside the trace on
    purpose: the trace holds what the task's builder opens (read-2b), and
    the check reads gold, as the scan after the reader always did.
- `src/specfirst/compile/gate.py` (#62): `work = Path(tempfile.mkdtemp(
  prefix="specfirst-std1-")).resolve()`.
- `src/specfirst/compile/compiler.py` (#62): `relative_reference` resolves
  `target` and `start` before `os.path.relpath`: the number of steps up is
  that between the folders as they are, whatever link either path goes
  through. Its callers are `checks.house_reference` and `specfirst
  compile` (which resolved `--out` already).
- `tests/r_engine.py` (#63, new, test-only): `missing()` runs
  `Rscript --vanilla env/check_r.R <env/r-packages.txt>` once (the check
  `specfirst doctor` makes) and gives why the pinned library does not
  load, or None; `need()` skips with "the pinned R library does not load
  (...): source scripts/env.sh, and run make install where the library is
  missing", and fails with the same words under SPECFIRST_STRICT=1,
  which a gate sets for the test folders it runs strictly (tests/methods,
  tests/pilot, ...). A gate's check "unit tests" and `make test` run
  without it: there a missing library now skips the R tests where main
  failed them, and every gate fails such a machine first (`specfirst
  doctor`, the check of env/check_r.R).
  Production is unchanged: `rengine.available()` still asks only for
  Rscript, and only `rengine.run` and `rengine.run_vectors` ask it. The
  tests that guarded on `rengine.available()` alone now call
  `r_engine.need()`: tests/unit/test_rengine.py, test_ard.py,
  test_build.py, test_count_records.py, test_soc_pt_pairs.py,
  test_survival_engines.py, test_reproduce.py, tests/methods/,
  tests/defects/, tests/recompute/, tests/survival/. Left on `which
  Rscript`: tests/unit/test_recompute.py and test_recompute_survival.py,
  whose scripts need base R only (they pass with an empty library, below).
- `tests/unit/test_gen_gate.py` (#63): the core-lock test skips where
  `/proc/self/fdinfo` is not a folder (the holder of a lock is read from
  /proc, `resources.holding_ancestor`), as tests/unit/test_resources.py
  skips its module where flock and /proc are not Linux's.
- Tests: tests/unit/test_harness.py (six, sections "issue #59" and "issue
  #61"), tests/unit/test_compile.py (two), tests/unit/test_r_guard.py
  (three, new).
- CHANGELOG.md: one line under Added.

## Choices

- #59, what stays: only a folder that is the new task file for file and
  folder for folder, bin/ and out/ included. A folder a run used (its
  tools in bin/, its outputs in out/) is replaced, as every build replaced
  it before.
- #59, what is not fixed here: two runs of the same task at once in one
  tasks folder still share one task folder (the review, F2).
  - A build of the second run after the first has written its tools
    replaces the first's folder. The first run sees that before its reader
    starts (`task_held`; the test plants it as "replaced"); once its
    reader has started, nothing here stops the replacement.
  - A build of the second run in the short time between the first run's
    build and its tools keeps the folder (it is still the same task), and
    both runs write their tools into it. Each run's `task_held` sees the
    other's tools only if they were written before its own check; both
    readers can then start in one folder, and the second run's out/ can
    hold what the first run's reader wrote. The first run's tools then
    name the second run's folder, so the first fails `tools_changed`; the
    second may not fail any check.
  A tasks folder per run, or a copy of the task per run, would end both;
  that changes where a run's task lies, which records and gates name, so
  it is a follow-up for the base session, not part of this fix. Until
  then: one run of a task at a time in one tasks folder.
- #59, a build that is killed leaves its `.building-*` folder in the tasks
  folder (the review, F3): nothing removes it, and later runs list it in
  the reader's deny list, which only denies more. Before, the next build
  removed the one `.building`. A follow-up may clear them under the build
  lock.
- #61, the plant of read-3a's check `cap` stays as it is (the base
  session, 2026-12-14). The plant makes `runs.kit_canaries` raise after
  the reader; the check before the run reads the kit through
  `kit_reads`, not through `kit_canaries`, so the planted stop still
  comes after the reader, and the check still proves that a run stopped
  after its reader keeps started.json and is charged at its budget under
  `--cap`. Such a stop can still happen for real: a kit changed while the
  reader runs, a closed WSL, Ctrl-C. The test
  `test_a_kit_that_loses_a_file_while_the_reader_runs_is_charged_at_its_budget`
  shows the first: the kit loses gold/decisions.jsonl after the reader,
  the scan stops the run, started.json stays with budget 1.5, charged
  1.5, spent (1.5, 1.5, 1). It passes before and after the fix.
- #61, the API path: `api.run` (read-2c, exam-2) builds its task with
  `tasks.build` and calls `kit_canaries` after the model answered, so it
  has the gap of #61 too. The issue and the brief name the CLI run under
  `--cap` (ADR-016, ADR-038), and `kit_problems` is ready for it: a
  follow-up for the base session.
- #63, the R guard is test-only (tests/r_engine.py), and production's
  `rengine.available()` is unchanged (the base session, 2026-12-14): the
  library check runs R once per test session and belongs to the tests;
  `specfirst doctor` already fails a machine whose library does not load.
- #63, the skip of the core-lock test asks for `/proc/self/fdinfo`, what
  the test needs, not for a system's name.

## Tests first (rule R5)

Every new test was run on main's code (`cbe417c`, src/ unchanged, the
tests added) and failed for the reason it names, except the guard of #61,
which holds before and after. Scripts in the session's scratch folder, run
in WSL with `. scripts/env.sh`.

#62:

```text
$ pytest -q -p no:cacheprovider tests/unit/test_compile.py -k "relative_reference_counts or yamaa_check_finds"
E         yamaa check: 3 problems
E           problem: base: ADSL: parent_not_found at adsl.yaml:3: parent ../../../../../../../../mnt/d/trial_work/specfirst-fix/standard/houses/open-default@3/adam/adsl.yaml does not exist
E           problem: base: ADAE: parent_not_found at adae.yaml:3: parent ../../../../../../../../mnt/d/trial_work/specfirst-fix/standard/houses/open-default@3/adam/adae.yaml does not exist
E           problem: base: ADVS: parent_not_found at advs.yaml:3: parent ../../../../../../../../mnt/d/trial_work/specfirst-fix/standard/houses/open-default@3/adam/advs.yaml does not exist
FAILED tests/unit/test_compile.py::test_a_relative_reference_counts_its_steps_between_the_folders_as_resolved
FAILED tests/unit/test_compile.py::test_the_yamaa_check_finds_the_house_from_a_temporary_folder_behind_a_link
2 failed, 21 deselected in 6.76s
```

#63, the R guard (the library of this checkout's environment emptied by
SPECFIRST_R_LIBS=<an empty folder> in the inner run):

```text
$ pytest -q -p no:cacheprovider tests/unit/test_r_guard.py
E         E           specfirst.machine.rengine.REngineError: the R engine exited 1: Error in loadNamespace(x) : there is no package called 'jsonlite'
E         11 failed, 3 passed in 9.71s
E       assert 'the pinned R library does not load' in '..FFFFFFFFFF.F   [...]'
E       AssertionError: assert ['tests/defec....py:292', ...] == []
E         Left contains 16 more items, first extra item: 'tests/defects/test_defects.py:197'
FAILED tests/unit/test_r_guard.py::test_without_the_pinned_library_the_r_tests_skip_with_the_reason
FAILED tests/unit/test_r_guard.py::test_under_a_gate_a_missing_library_fails_and_is_not_skipped
FAILED tests/unit/test_r_guard.py::test_no_test_guards_the_r_engine_on_rscript_alone
3 failed in 24.28s
```

#63, the core-lock test without /proc (a private mount namespace with an
empty tmpfs on /proc stands in for macOS; `-p no:skipping` runs it as main
has it):

```text
$ unshare --mount --propagation private -- bash -c 'mount -t tmpfs none /proc && pytest -q -p no:cacheprovider -rs --tb=short -p no:skipping tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs'
E   assert [False, False, False] == [True, True, True]
1 failed, 1 warning in 9.44s
$ unshare --mount --propagation private -- bash -c 'mount -t tmpfs none /proc && pytest -q -p no:cacheprovider -rs --tb=short tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs'
SKIPPED [1] tests/unit/test_gen_gate.py:347: the holder of a lock is read from /proc, which this system lacks
1 skipped in 4.55s
$ pytest -q -p no:cacheprovider tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs   (with /proc)
1 passed in 8.63s
```

#59 and #61:

```text
$ pytest -q -p no:cacheprovider tests/unit/test_harness.py -k "meets_another or in_processes_at_once or file_the_kit_lacks_only or not_its_task_before_the_reader or scan_reads_after_the_reader or loses_a_file_while"
E           AssertionError: lost
E           assert [(Reader(argv...-plan.json'})] == []
src/specfirst/harness/runs.py:292: in kit_canaries
E       FileNotFoundError: [Errno 2] No such file or directory: '/tmp/pytest-of-root/pytest-537/harness-scratch0/kits-61/listed-True/gold/decisions.jsonl'
FAILED tests/unit/test_harness.py::test_a_build_that_meets_another_in_its_tasks_folder_gives_the_task_whole
FAILED tests/unit/test_harness.py::test_builds_in_processes_at_once_into_one_tasks_folder_give_one_whole_task
FAILED tests/unit/test_harness.py::test_a_copy_that_fails_is_a_file_the_kit_lacks_only_when_the_kit_lacks_it
FAILED tests/unit/test_harness.py::test_a_task_folder_that_is_not_its_task_before_the_reader_starts_no_reader
FAILED tests/unit/test_harness.py::test_a_kit_without_what_the_scan_reads_after_the_reader_is_refused_before_the_run
5 failed, 1 passed, 56 deselected in 156.62s
$ pytest -q -p no:cacheprovider --tb=short -W ignore::DeprecationWarning tests/unit/test_harness.py -k "meets_another or in_processes_at_once or file_the_kit_lacks_only"
E   AssertionError: assert 'task-6124cba5551e' == 'task-b60c394a07a4'
E   At index 0 diff: ('', "FileExistsError: [Errno 17] File exists: '/tmp/pytest-of-root/pytest-558/harness-scratch0/tasks-processes-59/.building'") != ('task-b60c394a07a4', '')
E     'does not hold it' is contained here:
E       sap.md and does not hold it
3 failed, 59 deselected in 100.57s
```

The second run shows the reasons the first cut short: a build that met
another put the task under another ID; of four processes building at once
one crashed on the shared `.building`; a copy that lost its own staging
folder was reported as a file the kit lacks.

## After the fixes

```text
$ python -m specfirst.asciicheck
ASCII check: 2086 files checked, 0 with non-ASCII bytes
$ pytest -q -p no:cacheprovider tests/unit/test_compile.py -k "relative_reference_counts or yamaa_check_finds"
2 passed, 21 deselected in 8.53s
$ pytest -q -rs -p no:cacheprovider tests/unit/test_r_guard.py tests/unit/test_rengine.py
17 passed in 38.86s
$ pytest -q -p no:cacheprovider tests/unit/test_gen_gate.py -k core_step_holds_the_core_lock
1 passed, 27 deselected in 10.10s
$ SPECFIRST_R_LIBS=<an empty folder> pytest -q -rs -p no:cacheprovider tests/unit/test_recompute.py tests/unit/test_recompute_survival.py
22 passed in 26.18s
$ pytest -q -p no:cacheprovider --tb=short tests/unit/test_harness.py -k "meets_another or in_processes_at_once or file_the_kit_lacks_only or not_its_task_before_the_reader or scan_reads_after_the_reader or loses_a_file_while"
6 passed, 56 deselected in 151.78s (0:02:31)
```

The first ruff run found three imports the R guard left unused
(tests/unit/test_count_records.py `pytest`, tests/methods/test_methods.py
and tests/unit/test_reproduce.py `os`); they are removed:

```text
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
ASCII check: 2087 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 231 rows, numbered 1 to 231, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
```

The unit tests as a whole (`make test`) run as the check "unit tests" of
every gate below, on a clean clone of the commit of record.

The test files that run the harness, whole (on b8dd96e's code):

```text
$ pytest -q -p no:cacheprovider --tb=short tests/unit/test_harness.py tests/unit/test_harness_pilot.py tests/unit/test_rounds.py
FAILED tests/unit/test_rounds.py::test_every_reason_and_failure_a_run_can_record_is_a_kind_a_round_counts
1 failed, 116 passed in 4839.94s (1:20:39)
$ pytest -q -p no:cacheprovider tests/unit/test_rounds.py -k every_reason_and_failure   (on c1e09c4)
1 passed, 40 deselected in 6.23s
```

That test reads `runs.score_reasons` from the file with `inspect.getsource`;
runs.py was edited (the answers to the review's pass 1) while the run of
80 minutes went on, so the line numbers of the loaded code no longer named
that function in the file. Alone, on the committed code, it passes; the
gates' unit tests run it on a clean clone.

The other test files that reach the changed code, whole:

```text
$ pytest -q -p no:cacheprovider --tb=short tests/unit/test_api.py tests/unit/test_compile.py tests/unit/test_alternatives_on_tiny.py tests/unit/test_catalog3_on_tiny.py tests/unit/test_catalog4_on_tiny.py tests/unit/test_house2_on_tiny.py
193 passed in 1216.62s (0:20:16)
```

A5 of tests/pilot (lesson 231) on a fresh clone of b8dd96e, with the
worktree's environment and cache:

```text
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q   (in the clone)
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 372 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 7.83s
```

The test of builds in processes uses the start method `spawn`, not
`fork`: pytest's process may hold threads, and Python 3.12 warns that a
forked child can then hang.

## Gates

Each gate ran on a clean clone with a fresh install and fetch
(`scripts/clean_clone_gate.sh <wp> <repository> <commit>`), each through a
slot of the heavy lock, two at a time at most; every log's first line names
its commit and `(clean)`. The logs are docs/reports/fix-1.<wp>.gate.log.

The first four ran on c1e09c4, the code of the fix and the answers to the
review's pass 1. While the other four still waited for a slot, main moved
to 3096574 with the freeze of catalog@4 (a4bf421), gen-f8, gen-1b and
gen-2c. The base session asked for catalog-4c on the merged tree in that
case, so those four were stopped before they started (`python -m
specfirst.resources cancel "clean-clone <wp>"`, both waiting for a slot),
main was merged (ee403cc, no conflict; the only file both sides changed is
src/specfirst/compile/gate.py, in different lines), and the four ran on
ee403cc instead. After the merge the harness and runs code is the same as
at c1e09c4: main changed nothing in src/specfirst/harness/.

Main then moved to 5c7bef6 (gen-f8b: src/specfirst/gen/errors.py,
kits.py, plant_demog.py, plant_socpt.py, their tests, lesson 234) and was
merged as d2098b9, again with no conflict and no file in common with
fix-1. By the base session's rule of 2026-12-15 (a merge of main with no
conflict in code keeps the gates that passed before it; main's side was
gated before it landed; only a gate that reads a file both sides changed
runs again, then CI on the merged tip), no gate runs again for it. The
light set on d2098b9:

```text
$ make lint
All checks passed!
$ make ascii
ASCII check: 2109 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 234 rows, numbered 1 to 234, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
```

Main then moved to 67fdb33 (fix-2: issues #64 and #68, exam-1's
seen-list plant) and was merged as d94c8e1, with no conflict. Two files
changed on both sides: CHANGELOG.md (a section each) and
src/specfirst/compile/compiler.py. In compiler.py fix-2 changed the
module's words on `sdtm`, added `sdtm_columns`, widened the type of
`bind_tables`'s options and rewrote `_without_what_is_gone` (a table loses
the rows that read a variable the SDTM lacks, not the whole table);
fix-1 changed only `relative_reference`. Neither calls the other's
change: `relative_reference` is called by `specfirst compile` (cli.py)
and compile/checks.py, and fix-2 changed neither call. So no gate of the
list runs again for it. The whole unit suite, the place where both
changes meet, ran on the merged tree instead, together with the light set
and A5:

```text
$ SPECFIRST_STRICT=1 python -m specfirst.resources hold "fx-unit d94c8e1" -- python -m pytest -m "not evidence" -q   (worktree at 5b09595, the tree of d94c8e1 and the review)
4349 passed, 109 deselected in 12178.24s (3:22:58)
$ make lint
All checks passed!
$ make ascii
ASCII check: 2129 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 236 rows, numbered 1 to 236, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q   (fresh clone of d94c8e1)
compared 378 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 7.42s
```

CI on 5b09595 (the merge and the signed review): `ci` success, `reader`
success. The reviewer checked the merge (docs/reports/fix-1.review.md,
"Merge of 67fdb33": the merge's tree, both sides of compiler.py byte for
byte, fix-2's tests that run fix-1's code). The base session accepted the
unit suite, the reviewer's check and CI on the tip in place of gate runs
for d94c8e1 (2026-12-15).

Main then moved to 5da260d (read-3b: round records of four units, its
report, logs and lessons, kits/seen.yaml, src/specfirst/progressgate.py
and its test) and was merged as 7b893ca, with no conflict and no file in
common with fix-1; by the same rule no gate runs again. The light set on
7b893ca:

```text
$ make lint
All checks passed!
$ make ascii
ASCII check: 2142 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 239 rows, numbered 1 to 239, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
```

The restart of the Claude app at about 11:27Z stopped every heavy job of
the machine, catalog-4c and read-2c of this work among them (no log; the
clones deleted); both were queued again on ee403cc.

| Gate | Commit | Result | Log |
| --- | --- | --- | --- |
| read-2a | c1e09c4 | PASS, 19 checks | fix-1.read-2a.gate.log |
| read-2b | c1e09c4 | PASS, 15 checks | fix-1.read-2b.gate.log |
| read-3a | c1e09c4 | PASS, 18 checks | fix-1.read-3a.gate.log |
| exam-2 | c1e09c4 | PASS, 12 checks | fix-1.exam-2.gate.log |
| catalog-4c | ee403cc | PASS, 20 checks | fix-1.catalog-4c.gate.log |
| read-2c | ee403cc | PASS, 18 checks | fix-1.read-2c.gate.log |
| read-1d | ee403cc | PASS, 10 checks | fix-1.read-1d.gate.log |
| read-1e | ee403cc | PASS, 12 checks | fix-1.read-1e.gate.log |

A task's bytes and ID did not change with #59. read-2a's check "task"
builds the slice's task as `task task-806d044b5d5a: 96 files ... built
twice in two folders: the same files`, the ID and count of
docs/reports/gen-2c.read-2a.8d21650.gate.log (main before this work), and
its check "arm R, kept dry run" finds the kept run's task "the same on
every bound part (ADR-017)". read-3a's check "cap" keeps its meaning (see
"Choices"):

```text
== [13/18] cap: run arm --cap: a run stopped before its record charged at its budget; ...
a run of a model stopped before its record: transcript True, run.json False, started.json {'adapter': 'claude-code', 'arm': 'R', 'budget_usd': 1.5, 'run': 'R-task-806d044b5d5a-r1'}; charged 1.5, spent (1.5, 1.5, 1)
```

read-3a's check "repeats" prints `round repeats (live) ... USD 9.36 of a
cap of USD 50.00`: the round runs on a planted transport
(`api.Planted`, src/specfirst/harness/gate3a.py), so "live" is the mode it
is given and the amount is the planted price; nothing was spent. The same
holds for read-2c's `round 6 (live) ... USD 3.90 of a cap of USD 10.00`:
its check "round" runs on planted answers (src/specfirst/gates.py), and
its check "no key" passes.

A5 of tests/pilot on a fresh clone of c1e09c4:

```text
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q   (in the clone)
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 372 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 9.92s
```

After the merge, on ee403cc: A5 on a fresh clone, the light set and
fix-1's own tests on the worktree:

```text
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q   (in a fresh clone of ee403cc)
compared 373 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 11.28s
$ make lint
All checks passed!
$ make ascii
ASCII check: 2101 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 233 rows, numbered 1 to 233, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ pytest -q -p no:cacheprovider --tb=short tests/unit/test_harness.py -k "meets_another or in_processes_at_once or file_the_kit_lacks_only or not_its_task_before_the_reader or scan_reads_after_the_reader or loses_a_file_while"
6 passed, 56 deselected in 158.78s (0:02:38)
$ pytest -q -rs -p no:cacheprovider tests/unit/test_compile.py tests/unit/test_r_guard.py tests/unit/test_gen_gate.py -k "relative_reference_counts or yamaa_check_finds or r_guard or core_step_holds_the_core_lock"
6 passed, 48 deselected in 34.85s
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 4 commits, 34 files, 3077 lines scanned; 0 findings
```

## Review, pass 1, answered

The review's pass 1 (docs/reports/fix-1.review.md) found nothing
blocking. Its findings, and what was done:

- F1: tests/r_engine.py, tests/unit/test_r_guard.py and this report said
  every gate sets SPECFIRST_STRICT=1. A gate sets it for the folders it
  runs strictly; its check "unit tests" and `make test` do not, so a
  missing library skips there, and `specfirst doctor` fails such a
  machine first. The words are fixed.
- F2: the case of two runs that share a folder a build kept is named in
  "Choices" and in docs/state/fix.md.
- F3: a killed build's `.building-*` folder: named in "Choices" and in
  docs/state/fix.md as a follow-up.
- F4: the API path: already a follow-up in docs/state/fix.md; whether #61
  stays open is for the base session and the owner.
- F5: the lint after the three imports were removed, and the light set,
  are in "After the fixes"; the gates follow.
- F6: task.py's `OUTPUTS = (` has its space again; the refusal now names
  each file as "listed, not in the kit", "in the kit, not listed" or "not
  the bytes kit.yaml lists" with the number of files that differ; "under
  the cap lock" holds for arm R under `--cap` only; the build lock is
  said to be waited for, unlike `runs.cap_lock`.

These change code (the spacing, the refusal's words, docstrings), so the
gates run on the commit after them, not on b8dd96e:

```text
$ python -m ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 2089 files checked, 0 with non-ASCII bytes
$ pytest -q -p no:cacheprovider --tb=short tests/unit/test_harness.py -k "scan_reads_after_the_reader or meets_another or file_the_kit_lacks_only" tests/unit/test_r_guard.py
6 passed, 59 deselected in 104.81s (0:01:44)
```

## Review, pass 2, answered

Pass 2 (docs/reports/fix-1.review.md) read the seven gate logs, the two
merges of main and CI, found nothing blocking and signed pending read-1e's
log. Its one finding, F7, was words: the summary table's row for #63 now
says where SPECFIRST_STRICT=1 is set, and "What changed" says that
`kit_problems` makes the scorer's comparison itself, to name each file.
No code changed, so no gate runs again for it.
