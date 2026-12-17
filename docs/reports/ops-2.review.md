# ops-2: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-16. Subject: `git diff 7e8b40e d68d720`
on `track/ops`. The commits are `86c5f71` (ADR-034, third amendment), `e3f784e`
(the tests), `001e9db` (the code), `83c512b` and `d68d720` (lesson 244,
base.md, CHANGELOG, the report, the planted defects, the mixed run). File and
line numbers are those of `d68d720`.

## Scope and method

Read in full:
- CLAUDE.md; docs/decisions/ADR-034.md (the third amendment closely);
  docs/reports/ops-2.md; src/specfirst/resources.py;
- the diffs of src/specfirst/gates.py, tests/unit/test_resources.py (the
  section "waiters in order", the two tests that now look for a ticket, and
  the helpers they use), docs/reports/ops-1.planted.sh,
  docs/reports/ops-2.mixed.sh, docs/lessons.md (row 244), docs/state/base.md
  (the section ops-2 and the status of the second amendment), CHANGELOG.md;
- for context: lessons 108, 126 and 155; `cancel`, `_notes`, `_forget` and
  `_tree` (no line of the diff, so the same at 7e8b40e); the lock call of
  scripts/clean_clone_gate.sh; tests/conftest.py; the use of
  `OPS_ACCEPTANCE` in gates.py (a parametrized name is cut at "[").

Commands. Windows git in the worktree, reading only:

```text
$ git log --oneline 7e8b40e..d68d720
d68d720, 83c512b, 001e9db, e3f784e, 86c5f71          (5 commits)
$ git status --short; git rev-parse --abbrev-ref HEAD
(clean when the review began); track/ops at d68d720
$ git diff --stat 7e8b40e d68d720
10 files changed, 855 insertions(+), 57 deletions(-)
$ git diff --stat e3f784e d68d720 -- tests/
(nothing: the test file of record is the one of the tests commit)
$ for each of the 10 files at d68d720: CR bytes, bytes above 0x7F, last byte
none with a CR or a high byte; each ends in LF; ops-2.mixed.sh is 100755
$ git diff 7e8b40e d68d720 | grep '^+' | grep (e-mail, drive path, /home/, /root/, /mnt/<d>/)
no match but the decorator `pytest.mark.parametrize`, which is not an address
$ the 68 plants of docs/reports/ops-1.planted.sh, each anchor counted in its file
plants: 68; anchors not exactly once: 0
```

The last: lines 70 to 418 of the script, sourced in `<scratch>` with a
`planted` that counts the old text in the file as `mutate` does
(`text.count(old)`) instead of changing it; no clone, no test.

Under WSL (Ubuntu-24.04, `. scripts/env.sh`):

```text
$ ruff check src/specfirst/resources.py src/specfirst/gates.py tests/unit/test_resources.py
All checks passed!
$ python -m pytest -q -p no:cacheprovider tests/unit/test_resources.py
67 passed in 29.69s            (load average 5.94 on 32 processors)
$ 5 times: PYTHONPATH=src python -m specfirst.resources slot-paths     (the start of a job)
0.19 s, 0.18 s, 0.18 s, 0.16 s, 0.17 s
```

Rule R5, again: the test file of d68d720 on the code of 7e8b40e, in a copy
made with `git archive 7e8b40e src PLAN.md pyproject.toml tests/conftest.py
third_party/sources.yaml` under /tmp (removed by a trap), PYTHONPATH on the
copy, `-k` the 9 new cases and the 2 changed tests:

```text
old code: SLOT_POLL_S = 5.0 lines: 1; class _Queue lines: 0
test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not   :831  until(ticket) False
test_cancel_stops_a_waiting_job_of_this_checkout_and_says_so      :872  until(ticket) False
test_a_later_job_does_not_take_a_slot_before_an_older_waiter      :1044 ['later', 'older'] == ['older', 'later']
test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[ended], [zombie], [pid used again]
                                                                  :1085 the ticket still exists
test_waiters_take_the_slots_in_the_order_they_came_and_doctor_lists_them
                                                                  :1133 until(ticket) False
test_a_waiter_refused_at_the_limit_says_who_is_ahead_and_removes_its_ticket
                                                                  :1194 no "1 job of the code ahead"
test_a_waiter_whose_ticket_is_removed_writes_it_again             :1209 AttributeError (no ticket)
test_the_helper_of_the_script_waits_in_the_queue_for_the_script   :1233 until(tickets) False
```

Ten failures, each where the amendment acts, and no traceback for
`test_a_free_slot_with_no_waiter_is_taken_at_once_and_no_ticket_written` (my
filter cut the summary line). The report's "10 failed, 57 passed" agrees.

Not run (the brief): no gate, no clean clone, no `hold`, no planted run,
nothing under /run/lock. docs/reports/ops-2.mixed.sh was read, not run.

### Two slips of this review

- The helper script of the anchor count wrote one file beside the checkout
  (the checkout's own path with `.counts.tmp` appended), by an error of
  mine. It was removed at once; nothing read it. No folder above the
  checkout was listed or searched.
- A first call of the R5 copy, broken by its quoting, left an empty folder
  /tmp/ops2rev.XXXXXX. The next call removed it (rmdir of an empty folder of
  that name); checked after: none left.

While the review ran, the worktree gained an uncommitted change of
docs/reports/ops-2.md (section 4: the planted run on d68d720, 68 of 68
caught, "planted defects not caught: 0"), made by another session. I did not
touch it, and it is not part of the subject.

## Findings

### Q1 (not blocking): the first new test can lose a race on a loaded machine

tests/unit/test_resources.py:1034-1047. The older waiter prints its waiting
line and at once sleeps up to 1 s in flock(2) on slot 0
(src/specfirst/resources.py:977-996); it asks slot 1 when that second ends.
The test reads the line (1034), lets slot 1 go (1035) and only then starts
`later` (1036). `later` must make its first look at the queue
(`queue.ahead()`, resources.py:969) before the older one's second ends: about
0.95 s for the release, a fork, an interpreter, the imports from the
checkout and `holding_ancestor` over the slots. Here the start alone took
0.16 to 0.19 s at a load of 5.9, a margin of about 0.7 s. A start 4 or 5
times slower at that moment (four gates in their slots, a cold cache, the
imports over /mnt/d) loses it: the older job takes slot 1 and removes its
ticket first, `later` finds no ticket and waits as first in the queue, and
prints no line "this job is number 2". The assertion at 1046 fails (the
order at 1044 still holds). The test is in `OPS_ACCEPTANCE`, so a lost race
fails the gate ops-1.

Fix: take the timing out. Plant the older waiter as a ticket older than any,
`q-<1>-<pid>.json` with its `waiter_start`, of a live `sleep 60` (as
`test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody` plants a dead
one), with slot 1 free; start `later`; assert until its ticket exists, then
after 2 s that it still runs (a later job that took slot 1 would have run
its command and ended); kill the sleeper; assert `later` takes slot 1 within
a few seconds, says "this job is number 2; ahead of it: pid <sleep>" and
removes its ticket. On 7e8b40e the later job takes slot 1 at once, so R5
holds, and the plant "a waiter asks the slots while an older ticket lives"
is still caught. The present form, with a real older job, can stay as a
second test without the "number 2" assertion.

### Q2 (not blocking): a first waiter that asks fewer slots keeps the others free

resources.py:953-965 and 968-972, with 1057-1061; ADR-034:479-484. Every job
of the code shares the one folder `specfirst-waiting` beside slot 0
(`waiting_folder`, 683-685), whatever its number of slots, but `ask()` asks
only the job's own descriptors: a job with `SPECFIRST_HEAVY_SLOTS=1` (or 2),
or a `resources lock` with fewer `--fd`, asks slot 0 (or slots 0 and 1)
only. When such a job is first in the queue, the jobs behind it ask nothing
(994-995), so the slots it does not ask stay free while they wait.
Scenario: the four slots are held; a session runs
`SPECFIRST_HEAVY_SLOTS=1 python -m specfirst.resources hold x -- ...` (the
first amendment gives the variable "for one run"); three gates queue after
it; slots 1 to 3 come free; all four wait until slot 0 does, maybe hours.
The ADR's "it stays free while jobs wait only when the reserve refuses the
first new waiter" (482-484) is then not true, and "Not covered" does not
name the case.

Fix, either:
- (a) the ticket records the slots its job asks (`"slots": len(fds)`), and a
  waiter asks slot k when no live ticket ahead of it asks slot k (behind a
  one-slot first waiter, the next asks slots 1 to 3); a test: a one-slot
  waiter first, slot 1 let go, the two-slot waiter behind it takes it; or
- (b) at least a line in "Not covered" beside the reserve's: the order is
  strict also over jobs that ask fewer slots, so `SPECFIRST_HEAVY_SLOTS` is
  set for the whole machine or not at all.

(a) keeps the ADR's claim true.

### Q3 (not blocking): a ticket that cannot be read is live by its pid alone

resources.py:749-756. When `_read_note` gives None and the file exists (JSON
that does not parse, or not an object with an integer pid; a folder of a
ticket's name; an error of reading), `start` is None and `_waits` (717-729)
asks only that the pid exists and is not a zombie. The code never leaves
such a ticket: it writes a scratch file and renames it (670-676). Such a
file was made by something else or damaged. If its pid belongs to a process
that lives long (pid 1, or a pid used again), every new job waits behind it
until the wait limit, 6 hours, and is refused (exit 75); doctor shows
`pid N: ?, since ?`. Removing it is safe: a live waiter whose ticket is gone
writes it again with its first arrival within a second (item 4; 812-813).

Fix: a ticket whose note cannot be read, or that has no integer
`waiter_start` where /proc exists, is not live (and is removed with
`remove=True`); a case "unreadable" in
`test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody` with the pid of a
live `sleep 60`; a sentence in item 4.

### Q4 (not blocking): a waiter whose ticket cannot be written waits without a place, silently

resources.py:801-805 with 670-676 and 807-814. When the folder cannot be made
or written to (a folder of another user, whose mode `mkdir(mode=0o777)` gets
cut by the umask to 0o755; a full /run/lock), `_write_note` swallows the
error and `ahead()` tries again every second. The job stays safe: it asks
whenever it sees no older ticket, so there is no deadlock. But other jobs do
not see it and may take slots before it, doctor does not list it, and
`cancel` cannot find it ("no job named ..."). Nothing says so. The waiting
note of before had the same gap; with the queue the job now also loses its
order. Every session here runs as root, so it does not happen on this
machine today.

Fix: say it once in the job's output ("heavy lock queue: cannot write the
ticket in <folder> (<error>); this job waits without a place"), and add a
line to "Not covered".

### Q5 (not blocking): text the change made stale, and two precisions of the ADR

- tests/unit/test_resources.py:817-820, the docstring of a test this diff
  edits: "a job of the code asks a slot after the first every 5 seconds".
  The first waiter now asks every second, the others not at all.
- docs/state/base.md:169-171 (the status of the second amendment): "a job
  killed from outside leaves it until the next `cancel` of its name". For a
  job of this code the next waiter's look removes it (item 4); it holds now
  only for the notes of older code. Add "(code before ops-2)".
- ADR-034:475-484: "the first live ticket always belongs to a process that
  asks" and "it stays free while jobs wait only when the reserve refuses the
  first new waiter" leave out a stopped waiter (named at 505-507), Q2 and
  Q3. Name them, or refer to the list.
- ADR-034:511-513, "within microseconds": the window runs from the first
  job's clock read in `_Queue.enter` (795) to its ticket being renamed into
  place (805), microseconds unless the process is kept off a processor in
  between; and the "one look" of the other includes up to 1 s asleep in
  flock(2) on slot 0. Not wrong; "between one job's clock and its ticket"
  would be exact.
- CLAUDE.md, the line of the heavy lock: doctor "names the holder of each
  and who waits by hand"; it now also lists the waiters of the code in the
  order of the queue. CLAUDE.md is the base session's; a few words at the
  merge.

### Q6 (not blocking, a nit): docs/reports/ops-2.mixed.sh has no trap

ops-2.mixed.sh:31-45. Stopped (Ctrl-C, or a `cancel` of a `hold` around it)
after the two `flock` holders start (31-32) and before `$W/go` is written
(45), the holders loop on `sleep 0.05` for ever and `$W` stays. Add
`trap ': > "$W/go"' EXIT` after line 32. The run also loads the old module
from `$W/old`, which holds no PLAN.md, so the old jobs record no checkout
(`O1, since ...` in section 3 of the report): it does not exercise "`cancel`
of either version reads the notes of the other". That claim rests on the
code, read below.

## What holds

Item by item (ADR-034:411-450):

1. The ticket: `_Queue.enter` (794-799) writes `q-<arrival:020d>-<pid>.json`
   in `specfirst-waiting` beside slot 0, after a first `ask()` found no slot
   or a live ticket was seen, and before the waiting line (974-978).
   `time.monotonic_ns` is CLOCK_MONOTONIC on Linux. The note is
   `_note(holder, ...)` (pid, job, since, checkout, root and start of the
   job) with `arrival`, `waiter` and `waiter_start`. The order is
   `(arrival, pid)` read from the name (`Ticket.place`, `tickets`, 760).
2. Only the first asks: `ask()` runs only when `ahead` is empty (969-973);
   the first then waits on slot 0 at most `min(SLOT_POLL_S, left)`, 1 s
   (996); a waiter behind sleeps 1 s and takes no flock (994-995). The
   ticket goes in `finally` (998-999): a slot taken, the refusal, any
   exception, KeyboardInterrupt included. The reserve and the floors are
   unchanged (`_slot_memory`, 388-398; the loop of `ask()` is the old one).
3. No ticket and a slot free: taken at once, no ticket, no folder made (the
   first look, 969-973; the test at 1089). A job that arrives behind a live
   ticket waits, also with a slot free.
4. Liveness: `_waits` (717-729) reads /proc/<pid>/stat after the last ")"
   (the name may hold spaces and brackets); state `Z` or `X` is not live;
   index 19 of the rest is field 22, the start, compared with
   `waiter_start`; the same parse as `process_start` (562-572). Any waiter
   or newcomer that looks leaves out a ticket that is not live and removes
   it in the same look (`tickets(remove=True)` in `ahead`), so it costs
   those behind at most one look; doctor removes nothing. No code in src/
   handles SIGTERM, so SIGTERM and SIGKILL leave the ticket, which then
   fails the test. A ticket removed while its job waits is written again
   at the same path, so with its first arrival (812-813).
5. doctor: `report` ends with `queue_report` (1330-1342): the live tickets
   in order through `_named` (the job's pid, the job, the checkout's folder
   name, since; no path), then the live old notes `<pid>.json`
   (`_waiting_by_old_code`, 763-777). The waiting line names the waiters
   ahead (979-981); the refusal counts them (985-993).

Not changed, checked: `SLOTS`, `SLOT_CPUS`, the reserve, the floors,
`wait_limit`; `cancel`, `_notes`, `_forget`, `_tree`, `core_lock` and
`_exclusive` (no line of the diff); the ancestor check before any queue
(1052-1056), so a gate's own build never queues. `cancel` finds a ticket
through `*.json` (1196) and stops the job by the note's pid, root and start,
which are the job's (the script, for the clean-clone helper); `_forget`
removes the ticket.

Races (question 2):
- A ticket is renamed into place whole (670-676). A scratch file
  `q-...json.<pid>` matches neither `_TICKET` (a full match) nor `*.json`,
  so a listing sees a whole ticket or none; a ticket that goes between the
  listing and the read is skipped (751-752).
- Two jobs together: each asks without waiting and flock(2) gives a slot to
  one; both write tickets, and once both are in place the total order
  `(arrival, pid)` makes exactly one of them first (the window before: Q5).
- The first takes a slot and removes its ticket: the next sees it gone
  within a second, and a newcomer in between sees the next one's ticket and
  waits. A waiter killed between its ticket and its flock, or holding its
  flock before the unlink: its descriptors close with it, so the lock goes,
  and its ticket fails `_waits`. The clean-clone helper killed after its
  flock on the script's descriptor: `|| exit $?` (clean_clone_gate.sh:227)
  ends the script, whose trap lets the slot go; the helper's ticket fails
  `_waits`.
- `cancel` signals first and removes the ticket after (1281-1285): a waiter
  that writes its ticket again in between dies of the SIGTERM, and that
  ticket fails `_waits`.
- No deadlock among new jobs: a new job waits only for a slot or for an
  older live ticket, and the oldest live ticket's process asks (unless it is
  stopped, as "Not covered" says; Q2 leaves a slot free, it is no
  deadlock). No job waits for a slot only it could free: a job whose
  process or an ancestor holds any slot takes none (1052-1056), and a
  waiter holds no slot.

Mixed versions (question 4): the code of 7e8b40e writes `<pid>.json`,
removes only that name and reads no ticket; the new code does not take
`<pid>.json` for a ticket (`_TICKET` needs `q-`). The old `cancel`
(7e8b40e:1029-1126, the same as now) reads `*.json`, so it finds a new
ticket, whose `pid`, `root` and `start` are the job's: it stops the job and
removes the ticket. The new `cancel` finds old notes as before. An old job
waits for nothing new; on slot 0 both kinds sleep in flock(2); slots 1 to 3
the first new waiter asks every second, the old ones every 5. The ADR's "no
deadlock, no lost slot" holds, but for Q2, which does not depend on the
versions. The mixed run of the report shows the order O1 N1 O2 N2, as the
ADR says it may.

Question 5: the helper (`lock --fd ... --pid PID`) builds `_Queue(PID, ...)`
and waits itself, so its ticket is live while it waits and names the
script for `cancel` and doctor (the test at 1220 holds both). In single-slot
mode the queue is the same; the job asks slot 0 only, one second at a time
where it waited the whole limit in one flock before (the same result; Q2
when it shares the machine's queue). `heavy()` in threads: each `_Queue`
takes `os.getpid()`, two threads of one process hold two tickets with two
arrivals; a thread other than the main one waits by polling
(`_flock_within`, 842-849), the main thread by SIGALRM, whose handler is put
back. `core_lock` is unchanged.

Question 6: each new test tests what its docstring says. On the old code ten
of the eleven selected cases fail where the amendment acts; the eleventh is
the "as before" case, which its planted defect makes fail. They leave no
process (`ended()`, `released()` and kills in `finally`), every file is under
`tmp_path`, and each ends with `tickets_left() == []`. All are deterministic
but the one of Q1: the order test waits for each ticket before the next job
starts and lets one slot go at a time, after the job before has started its
command and so removed its ticket; the refusal, the rewrite, the helper and
the dead tickets depend on no timing. The 68 anchors are each there once at
d68d720; the 10 new plants each break one item and name a test the change
makes fail.

Question 7: ASCII and LF; no credential, token, e-mail address or user path
in the ten files; the docs say what the code does, but for Q5.

## Verdict

Verdict: SIGNED (pass 1) of d68d720, on the condition that the planted-defect
run on d68d720 ends "planted defects not caught: 0", that the clean-clone
gates ops-1 and base-0 on d68d720 each hold `GATE <wp>: PASS` and
`clean clone gate <wp>: PASS`, and that sections 4 and 5 of
docs/reports/ops-2.md give those runs before the merge. No finding blocks.
Q1 to Q3 are small changes with a test each (or, for Q2 and Q3, a line in
"Not covered"); made before the merge, they need a pass 2, otherwise a
follow-up. Q4 to Q6 are text.

## Pass 2

Reviewer: a fresh-context agent, 2026-12-16. Subject: `git diff d68d720
63db7b6` on `track/ops`: `5330dc2` (the tests), `f64fd11` (the code),
`63db7b6` (ADR-034's third amendment after pass 1, docs/state/base.md, the
planted defects, the mixed script, docs/reports/ops-2.md, pass 1 of this
review). File and line numbers are those of `63db7b6`.

### Scope and method

Read in full: pass 1 above; the diff (code, tests, documents); the third
amendment of docs/decisions/ADR-034.md (388-537); src/specfirst/resources.py
562-1010 (`process_start` to `_take`), `_read_note`, `_notes`, `cancel`,
`queue_report`; the tests of the section "waiters in order" and the helpers
they use (`environment`, `until`, `a_holder`, `held_by_hand`, `released`,
`ticket_of`, `tickets_left`, `ended`); the test of the acceptance names in
tests/unit/test_ops_gate.py; the lock call of scripts/clean_clone_gate.sh
(212-228).

Commands. Windows git in the worktree, reading only:

```text
$ git rev-parse --abbrev-ref HEAD; git rev-parse HEAD; git status --short
track/ops; 63db7b6; (clean)
$ git diff --stat d68d720 63db7b6
9 files changed, 625 insertions(+), 83 deletions(-)
$ for each of the 9 files at 63db7b6: CR bytes, bytes above 0x7F, last byte
none with a CR or a high byte; each ends in LF; ops-2.mixed.sh is 100755
$ git diff d68d720 63db7b6 | grep '^+' | grep -E (e-mail, drive path, /home/,
  /root/, /mnt/<d>/, Users\, forms of tokens and keys)
3 lines, no hit: "if False:\n" (the drive-path pattern), pass 1's line that
names the patterns, the decorator pytest.mark.parametrize
```

Under WSL (Ubuntu-24.04, `. scripts/env.sh`), load 2.9 to 3.9 on 32
processors:

```text
$ ruff check src/specfirst/resources.py src/specfirst/gates.py tests/unit/test_resources.py
All checks passed!
$ python -m pytest -q -p no:cacheprovider tests/unit/test_resources.py
69 passed in 29.51s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_ops_gate.py::test_every_acceptance_test_is_a_test_of_the_files_the_gate_runs
1 passed in 2.08s
$ bash docs/reports/ops-2.mixed.sh
heavy lock queue 1: pid 124353: N1 in specfirst-ops, since ...
heavy lock queue 2: pid 124535: N2 in specfirst-ops, since ...
heavy lock waiting without a place in the queue (...): ... O1 ...; ... O2 ...
== the order the slots were taken: O1 N1 O2 N2
== exit codes (N1 O1 N2 O2): 0 0 0 0
== tickets left: 0
== PASS: every job ran and ended, N1 before N2
exit 0; no folder ops-mixed.* left in /tmp
```

The anchors (question 5): lines 71 to 428 of docs/reports/ops-1.planted.sh
sourced in a script of `<scratch>` whose `planted` counts the old text in
its file as `mutate` does (`text.count(old)`) and looks for `def <name>(`
of each test it names; nothing changed, no test run:

```text
plants: 70; anchors not exactly once: 0; old text equal to new: 0; named tests missing: 0
```

Rule R5 again: the test file of the tip on the code of 7e8b40e (before the
amendment) and of d68d720 (before the fixes), each in a copy made with
`git archive <rev> src PLAN.md pyproject.toml tests/conftest.py
third_party/sources.yaml` under /tmp (removed by a trap), PYTHONPATH on the
copy, the four tests 5330dc2 touches:

```text
code of 7e8b40e (SLOT_POLL_S 5.0, no class _Queue):
:1055 AssertionError: the later job took slot 1 while the older one waited   (test A)
:1102 the ticket is still there: [ended], [zombie], [pid used again], [unreadable]
:1256 the first line is the waiting line, not "cannot write the ticket ..."
:832  the test of the waiters by hand (as in pass 1)
7 failed
code of d68d720:
:1099 [unreadable]: exit 75, refused after 10 s behind the unreadable ticket
:1256 no line "cannot write the ticket ..."
2 failed, 5 passed
the tip, test A alone, five times: 1 passed in 4.75 s, 4.66 s, 4.49 s, 4.78 s, 4.77 s
processes left with the copies' path: 0
```

After the runs: no process of theirs (`sleep 60`, `hold`, the copies,
ops-mixed) and no folder of mine left in /tmp.

Two small experiments, each in a folder of /tmp removed by a trap, with
`SPECFIRST_HEAVY_LOCK` on a file of that folder (never the machine's slots):

1. For R1: two slots, `SPECFIRST_HEAVY_WAIT=3`, both free; a ticket
   `q-00000000000000000001-<pid>.json` of a live `sleep 60` (pid S) that
   holds `{"pid": S}`, then `{"pid": S, "waiter_start": null}`; doctor's
   lines, then `hold demo -- echo ran`. The same for both:

   ```text
   heavy lock queue 1: pid S: ?, since ?
   heavy lock <tmp>/locks/heavy.lock: free; heavy lock <tmp>/locks/heavy.1.lock: free; waiting up to 3 s
   heavy lock queue: this job is number 2; ahead of it: pid S: ?, since ?
   refused: demo: no slot of the heavy lock (...) was free after 3 s; ...: free; ...: free; 1 job of the code ahead of it in the queue
   exit 75
   ```

2. For R3: `f() { X=1 sleep 7.317; }; f & p=$!; kill $p`, as the mixed
   script starts its jobs (a function in the background) and stops them:

   ```text
   background pid 135039 runs: bash
   its child: 135040
   left after kill: 135040 (parent 135031)
   ```

   (the sleep was then killed by the experiment).

Not run (the brief): no gate, no clean clone, no `hold` on the machine's
slots, no planted run, nothing under /run/lock.

One slip: a first call of experiment 2, broken by its quoting, printed
usage errors of ps, tr and pgrep; at most it started one `sleep 7.317`,
which ends by itself; the second call found none left.

While this pass ran, the worktree gained an uncommitted change of
docs/reports/ops-2.md (section 4: the planted run on f64fd11, "All 70 are
caught", the two new plants caught, "planted defects not caught: 0"), made
by another session. I did not touch it, and it is not part of the subject;
the condition below holds once a commit carries it, with section 5.

### How the findings of pass 1 were answered

- Q1, answered (5330dc2). Test A no longer races. The older job runs with
  `SPECFIRST_SLOT_RESERVE=99999`: slot 1 is free and refused to it, so it
  prints "free, but ..." from `ask()` (resources.py:969), writes its
  ticket (981) and only then its waiting line (987). Once the test has
  read the two lines (test_resources.py:1038) the ticket is in place,
  whatever the load. The later job (reserve 0) could keep slot 1, but on
  the new code it asks nothing while the older ticket lives, and that
  ticket goes only in `finally` (1007-1008), once the older job holds slot
  0. So `jumped` is False by construction, and slot 0 to the older job,
  then slot 1 to the later one, hangs on no timing. The one bound left is
  `until` (20 s) for the later job's first look; a start slower than that
  fails the test further on, never passes it (R4). On 7e8b40e it fails at
  :1055 with its own message, the right reason. It leaves nothing: the
  release files are written in `finally`, `ended()` kills what is left,
  and it ends with `tickets_left() == []`.
- Q2, answered as text (pass 1's option b): a line in Not covered
  (ADR-034:528-533) and the No lost slot sentence (489-494). Checked:
  `gate`, `build` and `hold` open every slot (`acquire` with no `fds`,
  resources.py:1069), and clean_clone_gate.sh:216-228 gives one `--fd` per
  slot file.
- Q3, answered by half (f64fd11): a ticket whose note cannot be read is
  not live and is removed (resources.py:753-762), with the case
  [unreadable] and a plant. A ticket that reads as an object with an
  integer pid and no integer `waiter_start` is still live by its pid
  alone: R1.
- Q4, answered (f64fd11): `_write_note` returns the error (670-678),
  `_Queue.enter` gives its strerror (797-811), and `_take` says it once
  (980-984: `enter` runs only while `queue.path` is None, and `path` is set
  whether the write worked or not), before the waiting line; a test, a
  plant, a line in Not covered. How item 1 and Not covered tell it: R2.
- Q5: the docstring (test_resources.py:817-821) and base.md (170-171,
  186-188) are fixed; "within microseconds" is replaced by the window as
  it is (ADR-034:523-527); No lost slot names the reserve, a stopped
  waiter and fewer slots asked; CLAUDE.md is left to the base session at
  the merge (the report's last section says so). Left: "so the first live
  ticket always belongs to a process that asks" (ADR-034:487-489) still
  says always, but a stopped waiter (Not covered) does not ask, nor R1's
  ticket. A few words in R1's fix.
- Q6, answered in part: the trap (ops-2.mixed.sh:18-27) lets the slots go
  and removes the folder however the script ends; it does not end the
  jobs: R3.

### Questions of the brief

Question 2 (test A): under Q1 above.

Question 3 (races). A ticket of the code is written as a scratch file
`q-...json.<pid>`, which `_TICKET.fullmatch` (699) does not match, then
renamed over its name (673-675); on one file system (/run/lock is a tmpfs)
the rename is atomic, so a reader that opens the name gets the old file or
the new one, whole; the rewrite in `ahead()` (819) is the same. So a reader
never takes a ticket being written for a broken one, and a look as root
never removes a live ticket of the code. A ticket's name is unique to its
process and arrival, so a reader that removes the ticket of an ended
process cannot hit a live one written since. A live ticket reads as None
only on an error of reading a whole file (another user's ticket under a
umask 077, EMFILE, EIO): R2. A waiter whose own ticket cannot be read: its
look removes it (761-762) and, finding its path gone, writes it again in
the same look with its first arrival (818-819), so it keeps its place;
another reader may miss it in between, the window of two jobs that arrive
close together. A folder of a ticket's name: the read fails, the unlink
fails (EISDIR), so it is passed over and stays, holding up nobody. The
message of Q4 is printed once (above, and the test at :1259).

Question 4 (the ADR and the code). Item 1's new sentence and Not covered:
R2. Item 4 matches `tickets` (742-763) for every ticket the code writes;
"has the start recorded in the ticket" is not what the code does with a
ticket that records none: R1. Items 2, 3 and 5 are unchanged and hold as
in pass 1. No lost slot is true as written for every ticket the code
writes; a slot also stays free while jobs wait behind a ticket with no
start (R1), not in its list. Tests first: each test it names exists and
fails on 7e8b40e (above). docs/reports/ops-2.md, sections 4 and 5, at
63db7b6 still give the planted run on d68d720 (68 plants) and no gate; the
runs on f64fd11 and 63db7b6 go there (the condition below; section 4 is
under way in the worktree, see above).

Question 5 (anchors): 70 of 70 exactly once. The two new plants put back
d68d720's own text (Q3: its liveness line for line) or silence the line
(Q4: `if False:`); the R5 run on d68d720 above shows that the tests they
name fail on that behaviour.

Question 6 (rules): above; nothing found.

### Findings

#### R1 (not blocking): a ticket with no start recorded is live by its pid alone

resources.py:756-758 with 731. `tickets` takes `waiter_start` from the
note, and when it is not an integer passes None to `_waits`, which then
asks only that the pid lives and is not a zombie (731). A file
`q-00000000000000000001-<pid>.json` that holds `{"pid": <pid>}` (or
`"waiter_start": null`), with the pid of a process that lives long (pid 1,
a daemon, a pid used again), is first in the queue for ever: every new job
waits behind it with the slots free and is refused at the wait limit, 6
hours (exit 75); doctor shows `pid N: ?, since ?`. Experiment 1 above
shows it with both slots free. The code writes `waiter_start` from
`process_start(os.getpid())`, an integer under Linux, so such a ticket is
hand-made or written by something else, the class of Q3; pass 1's fix for
Q3 named this half ("or that has no integer `waiter_start` where /proc
exists"). ADR-034:441-443 says a ticket is live while its process "has the
start recorded in the ticket", and 487-489 that "the first live ticket
always belongs to a process that asks"; neither holds for it, and No lost
slot (489-494) does not list it.

Fix: in `tickets`, where /proc exists, a note without an integer
`waiter_start` is not live (for example `known = isinstance(start, int) or
not proc.is_dir()`, and `note is not None and known and _waits(...)`),
`_waits` left as it is for `_waiting_by_old_code`; a case "no start" in
`test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody` (`{"pid": <the
live sleep>}`), which fails on 63db7b6; a plant; and in the sentence on no
deadlock "(but a stopped one, under Not covered)".

#### R2 (not blocking, text): a folder the job cannot write, told from one side

ADR-034:422-425 (item 1), 443-446 (item 4), 534-535 (Not covered);
resources.py:798-799 (the docstring of `enter`). The case of Q4 was a
folder of another user, mode 0o755 after the umask: the job cannot write
there but can list and read. Then `ahead()` (813-820) still gives the live
tickets older than its place (its arrival and pid exist without the file),
so it waits behind them; it does not ask "as the code before this
amendment did". What it loses is its place against later jobs: they do not
see it, and once the older tickets are gone both ask. Not covered says the
other way round ("it may take a slot before the jobs in the queue"), which
holds only where it cannot read the folder either (0o700 after a umask
077, or the test's file in place of the folder). Neither doctor nor
`cancel` finds it (pass 1). In the same setting item 4's "a ticket that
cannot be read is a broken one" does not hold: another user's ticket
written under a umask 077 is whole and unreadable, so the looks of others
pass it over (and remove it where the folder lets them) and its waiter
writes it again each second; the same for a reader at EMFILE. All of it
needs several users or a process out of descriptors; every session here
runs as root.

Fix: item 1, "... waits without a place: later jobs, doctor and `cancel`
do not see it; it still waits behind the older tickets it can read"; Not
covered, "... so jobs that come after it may take a slot before it, and
where it cannot read the folder either it may take one before the jobs in
the queue"; and "a ticket that another user's process cannot read (a
umask 077) is not live for that process".

#### R3 (not blocking, a nit): the trap of ops-2.mixed.sh does not end the jobs

ops-2.mixed.sh:22 with 35-36 and 47. Each job is `"$code" hold ... &`, a
shell function run in a background subshell, so `$!` is that subshell and
python3 its child. `kill "$pid"` in `cleanup` ends the subshell only
(experiment 2), and `wait` does not wait for a grandchild. Stopped while
the jobs wait (Ctrl-C, or a SIGTERM to the script alone), the script
writes `$W/go`, the holders end, and the four jobs, still alive, take the
freed slots and run their command for 2 seconds after the script has
exited, while `rm -rf` removes `$W` under them (a holder's note written
between the listing and the rmdir can leave the folder). They end by
themselves within seconds, and the slots are the script's own files, so
nothing of the machine is held. The comment "the jobs ended" is not quite
so.

Fix: `exec` in the two functions (`new() { PYTHONPATH="$here/src" exec
python3 -m specfirst.resources "$@"; }`, and the same for `old`); each is
called only in a background job or in a pipeline, never in the main
shell. Or `pkill -P "$pid"` before `kill "$pid"`.

#### R4 (not blocking, a nit): test A does not assert that the later job has looked

test_resources.py:1041. The result of `until(...)` is not asserted. If the
later job has not written its ticket within 20 s, the test goes on and
fails at :1059 or :1061 with a message that does not say why; it never
passes wrongly. Fix: `assert until(...), "the later job did not look at
the queue"`.

### Verdict

Verdict: SIGNED (pass 2) of 63db7b6, on the condition that the
planted-defect run on f64fd11 (the code of 63db7b6, 70 plants) ends
"planted defects not caught: 0", that the clean-clone gates ops-1 and
base-0 on 63db7b6 each hold `GATE <wp>: PASS` and `clean clone gate <wp>:
PASS`, and that sections 4 and 5 of docs/reports/ops-2.md give those runs
before the merge. No finding blocks. R1 is a small change with a test;
made before the merge, it needs a pass 3, otherwise a follow-up. R2 to R4
are text and nits.
