# ops-3: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-22. Subject:
`git diff 56a60487 da4b2331` on `track/ops`: 90255ecf (the code, the tests, the
weights, the planted defects) and da4b2331 (ADR-034, CHANGELOG, a backlog
record). File and line numbers are those of da4b2331.

Verdict: **not signed yet.** Two findings must be fixed (V1, V2), six should
be (V3 to V8), five are notes (V9 to V13).

## Scope and method

Read in full: CLAUDE.md; the fifth amendment of ADR-034;
src/specfirst/unitparts.py; src/specfirst/unitreport.py;
tests/unit/test_unitparts.py; docs/reports/ops-3.planted.py;
tests/conftest.py; the diffs of src/specfirst/gates.py, CHANGELOG.md and
standard/BACKLOG.yaml. In part: `run_gate`, `Context` and `ops_problems` in
gates.py; `available_memory`, `_tree`, `cancel` and `FLOORS` in resources.py;
`repo_root` in paths.py; `load` and `record_schema` in compile/versions.py.

Run, under WSL in the environment of the checkout (pytest 9.2.0), with TMPDIR
in a folder of my own:

- small planted checkouts, each with a pyproject.toml, a tests/conftest.py and
  one to three test files, given to `unitparts.run(root, print, parts=2)` and
  then to `python -m pytest -m "not evidence" -q` in one process. "Run" below
  is what the first said, "alone" what the second said;
- tests/unit/test_unitparts.py as it is, with little memory planted, and on a
  copy of the code with eight defects planted;
- the real suite, collected only: whole, then each of the 24 parts by itself.

No gate, no whole suite and no build was run.

## Must fix

### V1. The check passes when no test ran

src/specfirst/unitparts.py:165-171 (a test counts as run when it has an "end"
line, whatever the line says) and :117-118 (the parts get PYTEST_ADDOPTS).

A checkout with one failing test (`assert False`) and two that pass:

```text
PYTEST_ADDOPTS=--setup-only
  3 tests collected; 2 parts, at most 4 at a time
  part 1 of 2: no tests ran in 0.4 s
  part 2 of 2: no tests ran in 0.4 s
  no tests ran in 1.02s
  run returned True

PYTEST_ADDOPTS=-k test_one
  1 tests collected; 1 parts, at most 4 at a time
  part 1 of 1: 1 passed in 0.4 s
  1 passed, 2 deselected in 1.02s
  run returned True
```

In the first case no test body ran, the failing one included, and the check
says PASS under a line that says "no tests ran". In the second the variable
takes tests out of the collection and out of the parts alike. Without the
variable the same hole shows with a conftest whose
`pytest_report_teststatus` gives a test an empty category: "3 tests
collected", "2 passed", True.

One process with the same variable exits 0 too, so this is no step back. But
promise 1 (what ran is what is collected, or the check fails) and the owner's
condition (every gate runs every test) do not hold, and this check is the
place that states them.

Fix: (a) an "end" line without a category is a problem ("ended without an
outcome"); (b) take PYTEST_ADDOPTS out of the environment of the parts, or
refuse to start while it is set, as `run_gate` does for SPECFIRST_REWRITES.
(a) alone does not see `-k`. A test for each.

### V2. With 1 to 2.5 GB of memory available a gate fails, on ops-3's own test

tests/unit/test_unitparts.py:386-413,
`test_a_gate_that_is_stopped_leaves_no_part_behind`. It waits for two parts at
the same time, but plants neither the memory (as :327 does) nor the processors
(`every_processor`). tests/conftest.py removes SPECFIRST_MEMINFO, so the memory
is the machine's. A second part needs 2.5 GB available (0.75 x 2 + 1), and the
floor of a gate is 1 GB.

The test file with the memory available planted for every test that plants none:

```text
1.2 GB: FAILED test_a_gate_that_is_stopped_leaves_no_part_behind
        assert len(pids) == 2  ->  assert 1 == 2
        1 failed, 24 passed in 103.49s
2.4 GB: the same test alone: 1 failed in 35.18s
```

So where decision 4 promises that a short machine "runs fewer parts at once,
down to one", the gate goes on for its whole length and then fails. With one
processor the condition is the same (read, not run).

When the assertion fails, the runner the test started is left running, since
nothing ends it: such runners, 69 s and 30 s old, were still there after the
runs.

Fix: plant 15 GB as :327 does, take `every_processor`, and end the runner in
a `finally`.

## Should fix

### V3. A file that skips itself is in no part and nowhere in the log

src/specfirst/unitreport.py:52-54 and unitparts.py:273. A module-level
`pytest.importorskip` or `pytest.skip(allow_module_level=True)` collects no
test. The file is then given to no part, and the skip is seen only in the
collection, whose output is dropped when it passes.

```text
test_a.py: two tests; test_b.py: pytest.importorskip("no_such_module"), a test
  run:    2 passed in 1.01s                                (True)
  alone:  SKIPPED [1] tests/test_b.py:2: could not import 'no_such_module'
          2 passed, 1 skipped
```

Seven files of the suite begin so: test_ard, test_build, test_canonical,
test_compare, test_graph, test_rengine, test_survival_engines. The verdict is
the same (a skip passes in both), but the log used to name the file and the
reason, and now a whole file can leave the suite without a word. Promise 1
says the total reads like pytest's.

Fix: report the skipped collection reports (`pytest_collectreport`), print them
and count them in the total. A test for it.

### V4. A test that did not run: the log does not say why, the folder is gone

src/specfirst/unitparts.py:296-314. Only what is wrong with a part itself makes
its output appear and its folder stay. When the part ends with exit code 0 and
a test is missing, neither happens. `pytest.exit("bye", returncode=0)` in the
first of two tests:

```text
part 1 of 2: no tests ran in 0.6 s
tests/test_a.py::test_x: did not run
tests/test_a.py::test_y: did not run
2 passed in 1.21s                                          (False)
```

"bye", the part's name beside the tests and the test it stopped in are all
known to the runner (`last` in `Read`) and are not printed. The verdict is
right. ADR-034:591-593 promises "the part's output in gate.log" for "a test
that is missing or ran twice"; the code does not do it.

Fix: compare each part with the tests of its own files when it ends (missing,
twice, started and not ended), and treat a difference as a bad part.

### V5. A stopped gate leaves its temporary folder for good

src/specfirst/unitparts.py:256 and :319-323. SIGTERM ends Python without the
`finally`. This is what `resources cancel` sends.

```text
SIGTERM while tests run: gate ended -15; parts alive after 0.5 s: none
  folders left: specfirst-parts-9zjzdxlu
SIGINT while tests run: folders left: none
```

The folder holds the temporary files of up to four parts. Nothing in src/ or
scripts/ removes such a folder later (`grep -rn specfirst-parts src scripts`
finds only the line that makes it). The folders kept for failed parts also stay
without a limit; pytest's own basetemp, used until now, keeps the last three.
"Not covered" in the ADR names the parts, not the folder. I did not measure
the size with the real suite.

Fix: put the pid and its start in the folder's name and let the next run remove
those whose process has ended, all but the last few that failed; or turn
SIGTERM into an exception for the length of `run`.

### V6. The test file leaves 11 folders behind on each run by hand

tests/unit/test_unitparts.py:43-46. Every test that plants a failure makes
`run` keep its folder in the machine's temporary folder:

```text
$ python -m pytest tests/unit/test_unitparts.py -q      (TMPDIR my own)
25 passed in 62.83s
$ ls -d $TMPDIR/specfirst-parts-* | wc -l
11
```

In a gate they lie in the part's folder and go with it. By hand and with
`make test` they stay in /tmp, 11 more each time.

Fix: in the fixture `suite`, set TMPDIR and `tempfile.tempdir` to a folder
under `tmp_path` (the test at :295 needs one not beside its checkout).

### V7. Parts of the check have never been seen to fail (rule R5)

I planted eight defects at once in a copy of the code. All 25 tests passed
(24 in one run; the 25th, which reads the weights, in a second run, because my
copy was first not seen as a checkout):

- `_differences` no longer names a test that ran and was not collected
  (unitparts.py:237);
- nor one that was collected twice (:238-239);
- `main` returns 0 when the suite failed (:344);
- the `finally` stops no part (:320-321);
- `load_weights` takes any value (:69-71);
- PARTS = 2, SILENT_S = 30, SPARE_GB = 0 (:37, :49, :46).

The first two are verdicts of decision 5, and the third is the exit code of
the command the ADR gives as "the check by hand". docs/reports/ops-3.planted.py
has none of the eight.

Fix: a test for each of the first five, and one that holds the numbers the ADR
decides (24, 4, 0.75, 1, 60 minutes) to the constants.

### V8. The log of a gate names a command that is not the one it ran

src/specfirst/gates.py, 44 checks from :306 to :2817. `Check.shows` is "what a
person would type to run the same check" (:100) and still reads
`pytest -m "not evidence" -q`. The ADR says the check by hand is
`python -m specfirst.unitparts`. The two can differ (order-dependent tests, the
ADR's first point under "Not covered"), so a person who repeats a FAIL with the
printed command may see it pass.

Fix: print the command that ran. CLAUDE.md does not name it either.

## Notes

### V9. Processes under a part can outlive it

unitparts.py:134-139 and resources.py:1220. ADR-034:597 says the part is
stopped "with every process under it".

- A silent part whose test had started `sh -c "sleep 78 & echo $!"`: after the
  part was stopped the `sleep` was alive. Its parent had ended, so `_tree`
  does not reach it. The log still says "every process under it".
- A part that ends by a signal is not looked at: its child was alive after the
  run. After an out-of-memory kill such a child keeps its memory while the next
  parts start. One process had the same.

A way: every process of a part has the part's own TMPDIR in
/proc/PID/environ; stop those, at each end of a part.

### V10. A part can miss that its gate has ended

unitreport.py:39 and :60. The parent is read when pytest configures, 0.6 to
0.7 s after the part started (three measurements on this checkout). A gate
killed in that time leaves a part that takes its new parent for the gate:

```text
SIGKILL when the parts have just started: after 8 s both parts alive,
25 tests ended in each
```

It then runs all its files. And a part whose test hangs is stopped by nobody
once the gate is gone (alive 8 s after the kill; the limit is the gate's). So
"each part ends at its next test" (ADR-034:638) has two exceptions. Fix: hand
the gate's pid to the plugin as an option; state the second one.

### V11. The number of warnings is not pytest's

A warning raised when a shared module is imported counts once in one process
and once in each part that imports it: two files, one helper, "2 warnings"
against "1 warning" alone. Only the count differs; the ADR could say so.

### V12. False FAILs that no file of today's suite meets

- A file name with "[": pytest refuses it as an argument ("path cannot contain
  [] parametrization"); alone 4 passed.
- A file that imports a helper of another test folder: it works in one process
  because pytest has put that folder on the path. All 24 parts of today's suite
  collect, so there is none now.
- A test that forks and lets the child run on: alone it ends with exit 0; with
  `-o faulthandler_timeout=...`, which the runner adds, the child waits for
  ever (I ended it after 190 s), so the part would hang until the 60 minutes
  are over. No test calls `os.fork`.

### V13. Text

- docs/reports/ops-3.md is cited by ADR-034:562, unitparts.py:44 and the
  backlog record, and is not in the subject. The measured numbers of the
  amendment could therefore not be checked. It must be there at the merge.
- A weights file that is no JSON gives `JSONDecodeError: Expecting property
  name ...` in gate.log, after the whole collection, without the file's name.
  Read the weights before the collection and name the file.

## Checked and found sound

- **The real suite.** The collection gives 5326 tests with 5326 different node
  IDs, 112 deselected (5301 and the 25 new ones). `split` puts its 204 files
  in 24 parts. Each part, collected by itself, exits 0, and the 24 collections
  together hold each of the 5326 IDs exactly once. The weights name no file
  that is gone; only test_unitparts.py has no weight.
- **FAIL, as it should be**, each run on a planted checkout: a conftest that
  sets the exit status to 0 over a failing test (one process says exit 0
  there); `pytest.exit` with return code 0 in a test and in
  `pytest_sessionfinish`; a failed subtest; a strict xfail that passes; a
  session fixture that fails when it ends; a part killed in the middle of a
  report line; a thread that keeps a part from ending; a test that closes the
  file descriptors; a forked child that runs on; a file that cannot be imported
  in the part alone; a collection error under
  `--continue-on-collection-errors`; a full disk under the part's folder (a
  300 kB tmpfs of my own); weights that are no JSON, or NaN.
- **PASS, as it should be**: node IDs with a line break, "::", brackets, a
  blank, "#", an accented letter, 300 characters or an empty parameter, and a
  file name with blanks.
- **The code under test.** `-p specfirst.unitreport` imports specfirst early,
  but pytest 9.2.0 applies `pythonpath` before it: a checkout with a
  src/specfirst of its own is read from there, not from the environment.
- **An exception in the check** is caught by `run_gate` and is a FAIL.
- **Memory and split**, read: the first part never waits, so the loop always
  goes on; the formula counts the new part; the split uses names and weights
  only, and a tie goes by name.
- **SPECFIRST_STRICT** reaches the parts; the test for it fails when it does
  not (planted by the authors).
- **By hand**: pyproject.toml, the Makefile and CI are unchanged.
- The backlog check passes (211 records, 0 problems), and `versions.load` and
  `record_schema` do what the record says. `ruff check` passes on the five
  Python files. The nine files of the diff are ASCII with LF ends.

## Not checked

- No gate and no whole run of the suite in parts: the times, the peak of
  memory, the verdict on the real suite and the behavior with other slots busy
  rest on the report still to come.
- What the real tests write outside their temporary folders: I searched
  tests/ for writes into the checkout and fixed paths and found none, but
  watched no run.
- docs/reports/ops-3.planted.py was read, not run.
- The profile numbers in the backlog record; macOS; `--write-weights`.

## Pass 2

Reviewer: the agent of pass 1, 2026-12-22. Subject:
`git diff da4b2331 35eba43a`. Line numbers in this section are those of
35eba43a.

Verdict: **signed for commit 35eba43a.** Nothing must be fixed. One finding
should be (V14), three are notes (V15 to V17). The signature is on the code and
its tests. It does not cover the measured numbers of the amendment, which wait
for docs/reports/ops-3.md and the proof runs, nor the approval of the changed
ADR text (V17).

### The findings of pass 1

I ran the planted cases of pass 1 again on the fixed code.

- **V1 closed.** PYTEST_ADDOPTS `--setup-only` and `-k test_one` both give
  "1 failed, 2 passed", False. An empty category is "ended without a result".
- **V2 closed.** With 1.2 GB planted for every test that plants none, and
  started on one processor: 41 passed in 92.05s, no process left.
- **V3 closed.** The count and the lines are pytest's own, also for two files
  skipped by one helper and a folder skipped by its conftest: "2 passed,
  4 skipped" in the parts and in one process.
- **V4 closed.** The part is marked FAILED, its output ("Exit: bye") is in the
  log, its folder is kept.
- **V5 closed** for a gate that is stopped: see below. Folders of failed parts
  stay by decision, and the ADR says so.
- **V6 closed.** The test file leaves 0 folders.
- **V7 closed.** My eight defects, planted at once again: 8 failed, 33 passed,
  each defect by the test meant for it.
- **V8 closed.** The first line of the check names the command by hand.
- **V9 closed** as far as it can be told: the child of a part killed by a
  signal and one whose parent has ended are both stopped. A process started
  with an empty environment that has lost its parent still survives.
- **V10 closed**; the case left (a hanging test after SIGKILL) is in the ADR.
- **V11, V12**: not fixed, and stated in the ADR. Agreed.
- **V13 closed** for the weights file, which is named. The report is to come.

### Should fix (need not hold the merge)

**V14. SIGTERM does not end a pytest that is inside one of these tests.**
src/specfirst/unitparts.py:284-300, reached from tests/unit/test_unitparts.py.
The tests call `run` in pytest's own process, so its handler is pytest's for
that time. pytest takes the SystemExit for a failed test and goes on:

```text
python -m pytest tests/unit/test_unitparts.py -k "..." ; SIGTERM after 5 s
  3 s later it runs on
  FAILED ...::test_a_suite_without_a_test_fails - SystemExit: 143
  1 failed, 2 passed in 19.17s
```

In a part it does no harm: the gate kills it. But `cancel` on a pytest under
`hold`, or on a gate in its step "ops tests", can be without effect on that
pytest: it says SIGTERM was sent, and the run goes on without the slot. The
time at risk is the one to two minutes this file takes.

Fix: in the autouse fixture, set a SIGTERM handler that ends the process
(`os._exit(143)`); `run` then leaves it alone, as it does for any handler.

### Notes

**V15. A gate stopped after a part has failed leaves a folder that no line
names.** unitparts.py:381-388: `kept` is set, so the `finally` leaves the whole
folder, and the line that names it is written only at the end of a full run.
Run: exit 143, one folder left, the log ends with "part 1 of 2: FAILED, 1
failed in 0.6 s". The ADR says "the log names each" and that SIGTERM ends the
check "with its parts and their folder". Fix: name the folder when the part
fails.

**V16. Not seen to fail.** Five defects planted at once, 41 passed: a second
SIGTERM cuts the clean-up short; SIGTERM is not given back after `run`; a skip
while collecting is counted again in a part; `run` ends with
`return not problems`; `stop` kills the process and not its tree. None changes
a verdict today (the last two are covered twice in the code).

**V17. The text of the ADR.** It agrees with the code but for V15. It says the
base session approved it on 2026-12-22, and decisions 2, 5 and 6, the measured
line and "Not covered" have changed since: the new text needs that approval.
The comment at unitparts.py:41 still calls 40 s "the mean"; the mean of the
weights is now 47.0 s, and the ADR says "near the mean".

### What is new, looked at closely

- **SIGTERM.** Sent at 30 random moments of 0.45 to 2.65 s into a run of 16
  parts, collection and starts of parts included: exit 143 each time, no
  process and no folder left.
- **With `run_gate` and the heavy lock** (a lock file of my own, one check):
  `cancel` and SIGTERM to the gate alone both end it with 143 in 0.10 s, with
  parts in a hanging test. The holder's note is removed and nothing is left.
  gate.log and progress.jsonl end inside the check, as before this change.
  SystemExit passes the `except Exception` of `run_gate`, so no PASS or FAIL
  line is written for a stopped gate.
- **With scripts/clean_clone_gate.sh**: read, and a small script of the same
  form run three times (trap, subshell, work folder deleted at the end, every
  process signalled as `cancel` does): exit 143, the work folder deleted, no
  part and no folder left. The script itself was not run.
- **`_started_in`** matches the whole variable, or the folder followed by "/",
  and the folder's name is random. Two strangers, one with TMPDIR set to the
  folder above and one with the text in another variable, ran on. The parts of
  a test that runs `run` itself lie deeper, so they match the outer part and
  never the other way. A copy of the code that looks in the folder above, and
  so kills the other parts, fails three tests.
- **Skips of whole files** come from the collection alone, and a part adds only
  what its tests said, so none is counted twice. A file that skips itself in
  its part and not in the collection is "did not run", a FAIL.
- **The comparison per part** uses the tests of the files the part was given.
  A test that runs in two parts (a broken split) is named and fails, without
  the parts' output (read, with the test for it).
- **The real suite**, collected with the new plugin: 5342 tests, 5342 IDs, 112
  deselected, no file skipped whole. All 17 acceptance names of gates.py for
  ops-3 are in the test file. ruff and the ASCII check pass.

Not checked in this pass: a gate, the whole suite, docs/reports/ops-3.planted.py
(the authors run it), the new weights against a measurement.

## Pass 3

Reviewer: the agent of passes 1 and 2, 2026-12-22. Subject:
`git diff 35eba43a 9d300b97`. Line numbers in this section are those of
9d300b97.

Verdict: **signed for commit 9d300b97.** Nothing found that could give a wrong
verdict or harm another job. One note for later (V18). As in pass 2 the
signature is on the code and its tests: docs/reports/ops-3.md, the planted
defects and the gate on this commit are still to come.

- **V14 closed.** SIGTERM to a pytest that is inside one of these tests ends
  it: exit 143, gone within 0.5 s.
- **V15 closed.** Each failed part's folder is named when the part fails
  (unitparts.py:374-375), and a test stops the check just after that line.
- **V16 closed** for the three that have a test now. The two left (a skip
  counted again in a part, `return not problems`) change no verdict: agreed.
- **V17 closed.** The ADR is unchanged since 35eba43a; that the base session
  approved that text is what I was told, not something the repository shows.
  The comment on the mean is corrected.
- **The code** changed in one comment and in the line that names the folder.
  What decides the verdict is the same as in 35eba43a.
- **The weights**: 204 files, sorted, all above 0, each a file git tracks, the
  mean 36.5 s. They decide the parts and no verdict. The run they come from was
  not checked.

```text
the test file, 1.2 GB planted where a test plants none, on one processor
  44 passed in 101.12s
the test of many SIGTERMs, ten times
  10 x 1 passed
folders left 0, processes left none; ruff and the ASCII check pass
```

Read, not run: a SIGTERM that comes while the handler already runs raises
SystemExit once and is then ignored, and one that comes after the clean-up ends
Python with -15, which the test allows. By then the folder is gone.

**V18, note for later.** Once a part has failed, the folder above it stays
whole (unitparts.py:387-388): the collection's folder too, and those of the
parts still running when the check is stopped. The log names only the failed
part's. This costs disk and nothing else. Fix when the file is next changed:
delete every folder but the failed parts'.

Not checked in this pass: the planted defects, a gate, the whole suite.

## Passes 4 to 6: the tests that failed on a slow machine

Reviewer: a second fresh-context agent, 2026-12-23. Subject: the commit that
mends the time limits of the tests, over `5c8fcafd`. It was amended after
passes 4 and 5: `3182f163`, `c3153e8e`, `e81fe959`. The findings are W1 to
W16; line numbers are those of the commit of their pass. The text is the
reviewer's, shortened.

Verdict: **signed for commit e81fe959**, provided the load runs on it come
back clean. They did: docs/reports/ops-3.md, section 10.

### Pass 4, `3182f163`: not signed

Read: the three files test by test, the diff, the code under test, a text
search of tests/unit. Run: single tests in a clone of the reviewer's own.

- **W1, must fix.** Three tests no longer check how long a limit is
  (test_resources.py:450, 565, 831). An alarm planted 100 times too late: the
  old test fails, the new one passes in 32 s. SPECFIRST_HEAVY_WAIT read as
  minutes: both refusal tests fail in the old file and pass in the new one.
  The author's script reports the alarm as caught only because it sets the
  limit of the tests to 20 s. The thread test has the same hole (read).
- **W2, must fix.** The test of a part that hangs passes on a silent limit far
  too short (test_unitparts.py:368-372): its clock stands at 0 and jumps to
  13. Planted `silent_s / 12`: old fails, new passes.
- **W3, must fix.** Two tests of the queue still need a waiter to be quick
  (test_resources.py:1072-1075, 1184-1187): they wait for its ticket, and it
  counts who is ahead after that. With 3 s of sleep there both fail.
- **W4, should fix.** `SPECFIRST_TEE_WAIT="1"` is a limit of 1 s on `tee`
  (test_clean_clone.py:224). With `tee` stopped for up to 3 s the test failed.
  A script that waits 60 s when asked for 1 passes too.
- **W5, should fix (read).** `assert gone(pid)` straight after the check: a
  process has about 0.25 s to go after SIGKILL.
- **W6, should fix.** The clock of that test has no limit of its own: an event
  that never comes stops it until the test's sleep of 900 s ends.
- **W7, should fix.** Failed tests of test_unitparts.py leave processes for up
  to 900 s.
- **W8, note.** Agreed with the limits the author leaves. Not named by the
  author: the budget of 60 s in test_canary_forms.py.
- **W9, note.** Two texts: a comment hard to parse, and a local name that
  hides a function.

### Pass 5, `c3153e8e`: signed if the runs come back clean

By reading only. W1 to W7 and W9 closed, W8 accepted. The drive that
tests/conftest.py names changes no floor that a test reads.

- **W10, should fix.** The new test of the limit loops for ever if the code
  stops honouring its limit.
- **W11, should fix.** The pause of a waiter behind another one
  (resources.py:1012) is not checked: the steps of the queue tests may now
  take 300 s, and took 20 s at most before.
- **W12, should fix.** No test runs the branch of `host_drive` that asks
  `reg.exe` any more.
- **W13, note.** The docstring of `end_left` claims too much.
- **W14, note.** With the limit of the tests at 20 s, the defects of the part
  that hangs can be caught for a wrong reason. No slow case for W4.
- **W15, note.** Section 1 of the report gives limits that no longer hold.

### Pass 6, `e81fe959`: signed

By reading only. W10 to W13 closed, W14 closed but for the log writer.

- **W16, should fix, in the planted script only.** The slow case of the log
  writer stops `tee` when its last line is almost surely written, so it would
  pass with a wait of 1 s too. Stop it at the start of `finish`, and check
  that the case fails with `TEE_S = "1"`.

Not checked by the reviewer: the author's results (118 and 137 tests, the
stand-in `reg.exe` of 24 s), the load runs, the text of the report,
tests/pilot, and the three files run whole.

Author, after pass 6: W15 and W16 are mended in the commit that adds this
text. `tee` is stopped at the start of `finish` now. With `TEE_S = "1"` the
case fails, with 9 it passes. The second test of the case passed with 1 as
well, so it was taken out.
