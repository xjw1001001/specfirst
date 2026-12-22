# ops-3: a gate runs its unit suite in parts, at the same time

Track ops, work package ops-3, asked by the base session on 2026-12-21.
Branch `track/ops`, from `56a60487` (the last commit of track/real4).
Decisions: docs/decisions/ADR-034.md, "Fifth amendment of ops-3".

A gate of real-4 took 83 to 115 minutes on 2026-12-21, of which 78 to 93
were one process running the unit suite, on a slot with four processors.
Asked: every gate still runs every test, every time, and gets its answer
from parts that run at the same time.

No model was called and nothing was spent. PLAN.md, `standard/schemas/`,
the frozen versions, `env/`, `make test` and CI are not changed. The plan
and the amendment were approved by the base session for the owner on
2026-12-22, before the code was written.

## What was built

| Part | Where |
| --- | --- |
| Collect, split, run, compare, total | `specfirst.unitparts.run`, `split`, `_differences` |
| What each test did, written as it happens | `specfirst.unitreport`, a pytest plugin loaded with `-p` |
| The check "unit tests" of every gate | `gates._unit_tests`, one line |
| Seconds by test file | `tests/unit-weights.json`, written by `python -m specfirst.unitparts --write-weights` |
| Tests | `tests/unit/test_unitparts.py` |
| Acceptance | `gates.OPS_TEST_FILES`, `gates.OPS_ACCEPTANCE`: 17 of the new tests by name |
| Planted defects | `docs/reports/ops-3.planted.py`: 42 defects |

## 1. Measurement before the change

Job `ops-3 measure`, on a fresh clone of `56a60487`: slot 1 (processors
4-7), 2026-12-22T00:22Z to 01:04Z, and four files again in slot 3, 01:40Z
to 01:53Z. Each of the 203 test files ran in a pytest process and a cgroup
of its own, four at a time; the other three slots were busy.

| What | Value |
| --- | --- |
| Tests collected, `-m "not evidence"` | 5301 of 5413, in 18 s |
| Processor time, all files | 162 min |
| Peak memory (anonymous + shared), all four together | 0.96 GB |
| Peak memory, largest file | 0.52 GB (test_gen_fisher_redraw.py) |

In the first of the two, 46 tests of four files did not pass: their
temporary folders lay in the folder that holds the clone, where the harness
refuses a tasks folder. With the folder elsewhere all pass, and two of the
files are among the heaviest: test_rounds.py 41 passed in 809 s,
test_harness.py 62 in 572 s, test_m1_notes.py 8 in 61 s,
test_harness_pilot.py 14 in 12 s.

The stand at 9% is test_api.py: 935 s, of which its last 12 tests took
554 s. It builds two kits and runs rounds of the harness over them: work
the tests need, and not a hang. What of it is waste is in the compiler:
`i54.versions-read-once` in standard/BACKLOG.yaml.

### Four at once slow each other

test_gen_vitals_parts.py, seconds, copies at once on a processor each:

| Where | 1 | 2 | 4 |
| --- | --- | --- | --- |
| Free processors (16-19) | 27 | 34 | 36 |
| Slot 3 (12-15) | 32 | 31 | 38 |

In the first measuring run the same file took 59 s: the machine as a whole
was slower in that hour. Two files in one process took 62 s, and 27 and
28 s apart: one process gains nothing from what files share.

### What tests write outside their own folder

Watched with fanotify (files closed after writing) on every mount.

| Path | Who | Clash |
| --- | --- | --- |
| build/gates/demo/ in the checkout | test_gen_natural.py alone | none: a file is never divided |
| `__pycache__` | Python and pytest | none: written aside, then renamed |
| /dev/shm/sem.*, pym-* | test_harness.py and test_rounds.py; processes that had ended | none: random names, or the pid |
| CORE's source folder, .git/index.lock | `git` in test_gen_gate.py, and processes that had ended | none: the gates share it already |

Ports: test_api.py binds 127.0.0.1 port 0. Under /run/lock nothing was
written: tests/conftest.py gives each test session a lock of its own.

Tests that measure time, seconds against their limit: test_gen_exact 0.06
of 2; test_resources at most 2.7 of 5 and 10; test_clean_clone at most 2.2
of 20. None needs a place of its own.

## 2. The tests fail on code that is wrong (rule R5)

On a splitter that starts the parts and believes their exit codes, 19 of
the first 25 tests fail. For review pass 1, 10 of 41 failed before the
fixes; for pass 2, 2 of 44. The code itself, broken one thing at a time:

`python docs/reports/ops-3.planted.py`, on `9d300b97`:

```
HEAD 9d300b97ac06; 42 defects
== planted: a test that did not run is not missed
test_a_collected_test_that_did_not_run_is_named: 1 failed in 2.32s: caught
test_a_file_that_the_split_leaves_out_is_named: 1 failed in 2.37s: caught
== planted: a test that ran twice is not seen
test_a_test_that_ran_twice_is_named: 1 failed in 2.35s: caught
== planted: a bad exit code is believed
test_a_part_with_a_bad_exit_code_fails_although_its_tests_passed: 1 failed in 1.94s: caught
== planted: a failed test is not named
test_a_test_that_fails_fails_the_check_with_its_output: 3 failed in 5.24s: caught
== planted: the output of a part that failed is left out
test_a_part_that_hangs_is_stopped_with_every_process_under_it: 1 failed in 14.27s: caught
== planted: a part without a report passes
test_a_part_that_ends_without_a_report_fails_and_names_the_test_it_was_in: 1 failed in 2.18s: caught
== planted: a part ended by a signal is not told apart
test_a_part_ended_by_a_signal_fails_and_is_named: 1 failed in 2.31s: caught
== planted: the limit of a silent part is nine times as long
test_a_part_that_hangs_is_stopped_with_every_process_under_it: 1 failed in 110.29s (0:01:50): caught
== planted: a process that lost its parent outlives the part (review V9)
test_a_part_that_hangs_is_stopped_with_every_process_under_it: 1 failed in 14.20s: caught
== planted: a test that ends without a result passes (review V1)
test_a_test_that_ends_without_a_result_fails: 1 failed in 1.77s: caught
== planted: PYTEST_ADDOPTS of the shell reaches the parts (review V1)
test_options_of_the_shell_do_not_change_which_tests_run[k]: 1 failed in 1.79s: caught
test_options_of_the_shell_do_not_change_which_tests_run[setup-only]: 1 failed in 1.93s: caught
== planted: PYTEST_PLUGINS of the shell reaches the parts (review V1)
test_options_of_the_shell_do_not_change_which_tests_run[plugin]: 1 failed in 1.84s: caught
== planted: a file skipped whole is not counted (review V3)
test_a_file_skipped_as_a_whole_is_counted_with_its_reason: 1 failed in 1.75s: caught
== planted: a part that ran too few tests is not marked (review V4)
test_a_collected_test_that_did_not_run_is_named: 1 failed in 1.86s: caught
== planted: the folder of a part that failed is not named (review V15)
test_a_check_stopped_after_a_part_failed_has_named_its_folder: 1 failed in 1.82s: caught
== planted: SIGTERM leaves the parts and their folder (review V5)
test_a_gate_that_is_stopped_leaves_no_part_behind[SIGTERM]: 1 failed in 21.87s: caught
== planted: a second SIGTERM cuts the clean-up short (review V16)
test_a_gate_that_is_stopped_leaves_no_part_behind[SIGTERM again and again]: 1 failed in 22.34s: caught
== planted: SIGTERM is not given back after the check (review V16)
test_after_the_check_sigterm_does_again_what_it_did: 1 failed in 2.01s: caught
== planted: only the part is stopped, not what runs under it (review V16)
test_a_part_that_hangs_is_stopped_with_every_process_under_it: 1 failed in 13.76s: caught
== planted: a test that ran and was not collected is not seen (review V7)
test_a_test_that_ran_and_was_not_collected_is_named: 1 failed in 1.84s: caught
== planted: a test collected twice is not seen (review V7)
test_a_test_collected_twice_is_named: 1 failed in 2.25s: caught
== planted: by hand the exit code is always 0 (review V7)
test_by_hand_the_exit_code_is_the_verdict_and_weights_come_from_a_run_that_passed: 1 failed in 2.09s: caught
== planted: weights are written from a run that failed (review V7)
test_by_hand_the_exit_code_is_the_verdict_and_weights_come_from_a_run_that_passed: 1 failed in 2.34s: caught
== planted: when the check breaks its parts go on (review V7)
test_when_the_check_itself_breaks_its_parts_are_stopped_and_their_folder_deleted: 1 failed in 1.90s: caught
== planted: weights are not checked (review V7)
test_a_weights_file_that_cannot_be_read_is_named[zero]: 1 failed in 1.90s: caught
test_a_weights_file_that_cannot_be_read_is_named[text]: 1 failed in 1.51s: caught
== planted: the silent limit is ten minutes (review V7)
test_the_numbers_are_those_of_the_amendment: 1 failed in 0.81s: caught
== planted: no memory is kept beside the parts (review V7)
test_the_numbers_are_those_of_the_amendment: 1 failed in 0.93s: caught
== planted: a part does not know who started it (review V10)
test_a_part_whose_gate_ended_before_it_began_runs_no_test: 1 failed in 1.20s: caught
== planted: an error while collecting is passed over
test_an_error_while_collecting_fails_and_no_part_starts: 1 failed in 2.02s: caught
test_a_suite_without_a_test_fails: 1 failed in 1.21s: caught
== planted: the parts do not see SPECFIRST_STRICT
test_strict_turns_a_skip_into_a_failure_in_every_part: 1 failed in 3.05s: caught
== planted: the split takes the files in the order they come
test_the_split_depends_on_the_names_and_the_weights_alone: 1 failed in 0.74s: caught
== planted: one part at a time, always
test_parts_run_at_the_same_time: 1 failed in 32.52s: caught
== planted: memory is not asked
test_with_memory_short_the_parts_run_one_after_the_other_and_all_of_them: 1 failed in 2.80s: caught
== planted: more parts than processors
test_no_more_parts_at_a_time_than_processors: 1 failed in 3.38s: caught
== planted: the parts leave the processors of the slot
test_the_parts_stay_on_the_processors_of_the_slot: 1 failed in 1.78s: caught
== planted: the parts share one temporary folder
test_each_part_has_a_temporary_folder_of_its_own_not_beside_the_checkout: 1 failed in 1.76s: caught
== planted: the folders of the parts lie beside the checkout
test_each_part_has_a_temporary_folder_of_its_own_not_beside_the_checkout: 1 failed in 1.97s: caught
== planted: the folder of a part that failed is deleted
test_the_folder_of_a_part_that_failed_is_kept_and_named: 1 failed in 2.26s: caught
== planted: a part goes on when its gate has ended
test_a_gate_that_is_stopped_leaves_no_part_behind[SIGKILL]: 1 failed in 21.80s: caught
== planted: the total leaves out what the collection deselected
test_every_collected_test_runs_once_and_the_total_reads_as_pytest_writes_it: 1 failed in 1.99s: caught
== planted: the reasons of skips and the warnings are left out of the log
test_every_collected_test_runs_once_and_the_total_reads_as_pytest_writes_it: 1 failed in 2.86s: caught
== planted: the gate runs the suite in one process again
test_the_check_of_a_gate_runs_the_parts: 1 failed in 1.24s: caught
== nothing planted: 44 passed in 62.33s (0:01:02)
tests that did not catch their defect: 0
```

## 3. The whole suite in parts

In slot 3 on `da4b2331`, with weights that rated test_rounds.py at 60 s
in place of 652, so that its part ended last and alone:

```
5326 tests collected; 24 parts, at most 4 at a time
...
5326 passed, 112 deselected in 2411.68s (0:40:11)
```

Peak memory of the group (anonymous and shared, its cgroup, once a second)
1.17 GB, median 0.63 GB; at least 10.06 GB of the machine stayed available;
no process was left. The parts took 7476 s in all. The weights of
`9d300b97` are the seconds of this run; with them the same work simulates
to 32 minutes at four at a time, 43 at three, 63 at two, 125 at one. The
gates of section 5 took 36 to 43 minutes, not 32: with other slots at work
the parts of gate ops-1 took 9589 s together, 29% more.

## 4. The same tests as CI's one process

Both on `9d300b97`; 5345 tests collected in each.

| Run | Passed | Skipped | Deselected | Failed | Time |
| --- | --- | --- | --- | --- | --- |
| Gate ops-1 on a clean clone, 24 parts | 5345 | 0 | 112 | 0 | 2497 s |
| CI run 50955643423, one process | 5247 | 98 | 112 | 0 | 3161 s |

5247 + 98 = 5345. Each of the 98 is a skip for something that CI's machine
lacks, by the reason in its log: pdftotext 55, R 35, the fetch cache 4,
enough processors 4. CI's log holds no node IDs, so the two are compared by
totals; within a gate the parts are compared with the collection by node ID.

A file that skips itself as a whole through `importorskip` passes in parts
and in one process alike, with SPECFIRST_STRICT or without. On a clean clone
the check "environment" is what fails when a package is missing
(`i54.module-skip-strict` in standard/BACKLOG.yaml).

## 5. Gates

The check "unit tests" of 15 gates in parts, all on clean clones on
2026-12-22, from the lines of their gate.log. No test failed and none was
skipped. Gate ops-1 of this track ran on `9d300b97`: PASS as a whole. The
other gates belong to real-4, real-5, read-3d and import-1, whose reports
give their verdicts; the number of tests differs with their commits.

| Gate | Began (UTC) | Tests passed | Time |
| --- | --- | --- | --- |
| ops-1 | 03:40 | 5345 | 41 min 37 s |
| std-2a | 03:44 | 5345 | 42 min 46 s |
| gen-1b | 03:51 | 5345 | 42 min 35 s |
| gen-1a | 04:28 | 5345 | 35 min 45 s |
| real-5 | 06:49 | 5663 | 43 min 27 s |
| read-1d | 07:32 | 5345 | 40 min 35 s |
| exam-2 (real-4) | 07:33 | 5345 | 40 min 53 s |
| import-1 | 07:48 | 5971 | 42 min 6 s |
| read-2a | 08:09 | 5392 | 36 min 35 s |
| read-2c | 08:37 | 5345 | 36 min 16 s |
| catalog-4c | 08:45 | 5345 | 37 min 45 s |
| real-5, again | 09:05 | 5663 | 42 min 44 s |
| std-2c1 | 09:12 | 5345 | 39 min 13 s |
| exam-2 (read-3d) | 09:25 | 5392 | 39 min 34 s |
| gen-3b | 09:27 | 5345 | 38 min 4 s |

The mean is 40 minutes. In one process on `56a60487` the same check took 107
to 115 minutes: std-2d 5301 tests in 114 min 43 s, gen-2a, gen-2b and gen-2c
107 to 108, with four jobs at once.

The day went on after this table. By 17:06Z 40 suites in parts had ended on
clean clones, these 15 among them, with 5345 to 6164 tests: no test failed
and none was skipped. They took 30 min 0 s to 53 min 56 s, 37.6 minutes in
the mean and 36.7 in the median. The two longest (gen-2c 46 min 32 s, gen-3b
53 min 56 s) began at about 15:50Z. From then on Windows ran its processors
at 108% of their base clock in place of 124% from 10:30Z to 14:30Z and read
more from disk, with about as much work in the slots. What else Windows did
was not measured.

Four gates in parts at once: the last four rows, from 09:28Z to 09:46Z (106
samples, one every 10 s). They took 38 to 43 minutes, no longer than the
gates that ran beside suites in one process. Windows gave the use of its
processors as 95% in that time, and as 74% from 03:39Z to 08:02Z. The jobs
of the four slots held 3.38 GB together in the median and 3.97 at most, one
slot at most 1.29. WSL had at least 11.5 GB available and Windows at least
2.7 GB free, with the guard of WSL's file cache that the base session runs
since 08:03Z. Three gates in parts at once (03:51Z to 04:20Z) held at most
4.02 GB with the job in the fourth slot. By 16:35Z there were 329 samples of
four gates in parts at once: 3.42 GB in the median, 4.12 at most.

Memory is the PSS of a job's processes, every 10 s, in GB of 1000^3 bytes.
Earlier versions of this report gave it 2.4% too low (1.29 GB for gate ops-1
in place of 1.32): the sampler took the kernel's kB for 1000 bytes.

The floors stay. Decision 7 of the amendment asks for new ones if the parts
of a gate hold over 2.63 GB; the most in 40 gates was 1.33. But two numbers
that ADR-034 took for the floors are out of date, and not through the parts:

- The largest job is no longer 2.63 GB. Gate std-2d (`56a60487`, one process)
  held 2.99 GB in its check "planted defects", for ten minutes. Three such
  jobs and the rest of the machine at 1.35 GB leave 6.3 GB, and a clean clone
  in a fourth slot needs 6.0, so it still starts.
- The rest of the machine is more than 1.35 GB. What was in use outside the
  slots was 1.5 GB in the median of 7.5 hours and over 3 GB in 11% of the
  samples, 5.0 GB at most (06:06Z). Four jobs of 2.99 GB beside that would
  not fit in 16.6 GB. It has not come near: WSL had at least 6.5 GB
  available, and the largest sum of the four slots was 6.1 GB.

## 6. Two more slots on processors 16 to 31: no

Asked by the base session on 2026-12-22. The numbers do not hold, so nothing
was drafted.

- Memory of WSL. The largest gates measured hold 2.63 GB (gen-1a with CORE)
  and 2.33 GB (std-2a in its by-result tests), the rest of the machine 1.35 GB
  (docs/reports/ops-1.md). In the worst order, with one CORE step at a time,
  six gates need 2.63 + 5 x 2.33 + 1.35 = 15.6 of 16.6 GB, which leaves 1 GB.
  A slot after the first is taken only with the floor and 4 GB available.
  Section 5 has two later numbers, and both make it worse.
- Memory of Windows, the harder limit. With four slots at work it had 1.7 GB
  free on average (115 samples in 56 minutes), under 0.8 GB in 14 of them and
  65 MB in the worst (03:51Z). WSL held up to 10.8 GB of the 31.7 GB. The
  base session found the cause of the worst: WSL's file cache, over 9 GB
  while two gates installed their clones. Its guard now looks every minute and,
  since 08:03Z, frees the kernel's objects too and compacts the memory. At
  16:23Z that was not enough: the install of one clone (std-2d) put 2.6 GB
  into the cache within 51 s and Windows had 42 MB free. No check failed. The
  guard looks every 10 s since 16:26Z; from then to 17:06Z Windows had at
  least 1.0 GB free (83 samples).
- Speed. test_gen_vitals_parts.py on an idle processor of 0 to 15 took 59 and
  45 s, and 71 and 61 s with eight more copies on 16 to 23, which took 74 and
  60 s themselves. So a slot gets 1.2 to 1.4 times slower when two more work,
  and six slots do about 1.1 to 1.2 times the work of four, not 1.5 times.
  Short loops of plain Python give 1.2 as well.
- Time limits are not the obstacle. The narrowest in the tests is 2.7 s of a
  limit of 5 or 10 s; one program of the recomputation may take 900 s, and the
  whole bundle takes 32 to 65 s.

## 7. Six processors a slot: an estimate, no change

Asked by the base session on 2026-12-22: each slot gets two processors of 16
to 31 more and runs six of the same 24 parts at once. Nothing was changed or
run for it.

- Those processors are not idle. Windows places WSL's processors on the real
  ones as it likes: number 16 of WSL is not the first E core. At 08:05Z WSL
  had 14.0 processors busy, 12.9 of them its numbers 0 to 15, and Windows
  showed its real processors 0 to 15 at 70% and 16 to 31 at 72%. At 08:08Z the
  hypervisor counted 26.8 of 32 busy: 14.1 by WSL, 11.6 by Windows. Over
  4.4 hours about 20 of the 32 were busy on average.
- Memory. A slot in its unit suite holds 0.82 GB with four parts (median of
  1639 samples of the gates' clean clones; most: 1.33). A part adds about
  0.18 GB, the largest file held 0.52. So two parts more add about 0.4 GB a
  slot and at most 1.0; four slots 1.5 GB, at most 4. WSL has room for it: a
  gate holds the most in CORE and in the by-result tests, which stay as they
  are. Windows does not: it had 1.15 GB free on average (04:37Z to 08:02Z) and
  57 MB in the worst sample. With the new guard it had 2.8 GB on average and
  0.7 at least (08:04Z to 10:06Z).
- Time. With eight processors of 16 to 23 busy beside the slots, one test file
  took 1.20 and 1.36 times as long (04:29Z to 04:33Z, section 6). Four slots
  with two processors more are that case. From the part times of the gates,
  with the slots in their unit suites 45% of the time (assumed). The other
  checks are those in the log a minute before the clone was deleted, so the
  last one or two may be missing:

| Gate | Unit suite now | with six | Other checks now | with six | Together |
| --- | --- | --- | --- | --- | --- |
| real-5 | 42 min | 31 to 34 | 15 min | 16 to 17 | 57, then 48 to 51 |
| std-2a | 42 min | 33 to 35 | 72 min | 77 to 80 | 114, then 109 to 116 |
| gen-1b | 41 min | 32 to 34 | 88 min | 94 to 99 | 129, then 126 to 133 |

A short gate gains 6 to 9 minutes. A long one gains nothing, because its other
checks run in one process and get slower by what the neighbours do more. The
price is Windows' memory, which is what ran short. Recommendation: no. With
four gates in parts the processors were in use to 95% already (section 5), so
the real gain would be less than the table says.

## 8. By hand, and CI

`python -m pytest` and `make test` run as before, in one process. CI too:
it is the control that the parts and one process agree. pytest-xdist: not
used, the reasons are in the amendment.

## 9. Lessons, for docs/lessons.md

| Found in | What went wrong, or would have | The check that catches it |
| --- | --- | --- |
| ops-3, review pass 1 (V1) | The check of the unit suite passed when no test ran. With PYTEST_ADDOPTS=--setup-only in the shell every test had an end line and none had a result, and with `-k` there the collection and the parts left out the same tests, so the comparison of the two agreed. | A test that ends without a result is a problem, and the parts and the collection do not get the shell's options (`test_a_test_that_ends_without_a_result_fails`, `test_options_of_the_shell_do_not_change_which_tests_run`). Two lists that come from one source can agree and both be wrong. |
| ops-3, review pass 1 (V2) | A test of the parts waited for two parts at once and planted no memory, so it took the machine's. Where a gate may start, with 1 to 2.5 GB available, only one part runs at a time: the gate would have run to its end and failed on this test. | The fixture `machine` plants the memory for every test of tests/unit/test_unitparts.py. The reviewer ran the file with 1.2 GB planted: 44 passed. |
| ops-3, the measuring run | The weights came from a run in which four files had failed early: test_rounds.py stood at 60 s in place of 652. The first full run in parts gave it to the last part, which ran alone for its last minutes. The cause of the failures: the temporary folders lay beside the clone, where the harness refuses a tasks folder. | `python -m specfirst.unitparts --write-weights` writes only from a run that passed (`test_by_hand_the_exit_code_is_the_verdict_and_weights_come_from_a_run_that_passed`), and `test_each_part_has_a_temporary_folder_of_its_own_not_beside_the_checkout` holds the folders. |
| ops-3, the expected time | 32 minutes were expected for the suite of a gate, from the seconds of a run while the other slots did less. The first three gates took 42 to 43: the parts slow each other over all slots. | None: a time is no check. The report gives the times measured in gates, with what ran beside them. |
