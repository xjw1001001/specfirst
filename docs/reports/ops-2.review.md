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

## Pass 3

Reviewer: a fresh-context agent, 2026-12-16. Subject: `git diff 63db7b6
bef595bd` on `track/ops`: `6cd99d6` (the tests of R4 and of R1's case),
`587b604` (R1; the docstring of R2), `ffc19e9` and `d9f315f` (the base
session's check: no ticket without the start of its process), `bef595b`
(ADR-034's third amendment after pass 2, the planted defects, the mixed
script, docs/reports/ops-2.md, pass 2). Also, asked by the coordinating
session during this pass, the uncommitted change of
docs/reports/ops-1.planted.sh in the worktree (the anchor of the Q3
plant). File and line numbers are those of `bef595bd` unless said.

### Scope and method

Read in full: passes 1 and 2; the diff; src/specfirst/resources.py 555-1017
(`process_start` to `_take`); the third amendment (ADR-034:388-548); the
tests the diff touches and their helpers (`environment`, `hold`, `until`,
`slots`, `tickets_left`); docs/reports/ops-1.planted.sh (its frame, 1-70,
and the plants of the third amendment); docs/reports/ops-2.mixed.sh; the
diff of docs/reports/ops-2.md.

Commands. Windows git in the worktree, reading only:

```text
$ git rev-parse --abbrev-ref HEAD; git rev-parse HEAD; git status --short
track/ops; bef595bd; (clean when the pass began; later " M docs/reports/ops-1.planted.sh", see S1)
$ git diff --stat 63db7b6 bef595bd
8 files changed, 474 insertions(+), 55 deletions(-)
$ for each of the 8 files at bef595bd and the worktree's ops-1.planted.sh: CR bytes, bytes above 0x7F, last byte
none with a CR or a high byte; each ends in LF; ops-2.mixed.sh is 100755
$ git diff 63db7b6 bef595bd; git diff (worktree) | grep '^+' | grep -E (e-mail, drive path, /home/,
  /root/, /mnt/<d>/, Users\, forms of tokens and keys)
4 lines, no hit: "if False:\n" (the drive-path pattern), pass 2's lines that name the
patterns, the decorator pytest.mark.parametrize
```

Under WSL (Ubuntu-24.04, `. scripts/env.sh`), load 3.9 to 6.1 on 32
processors:

```text
$ ruff check src/specfirst/resources.py src/specfirst/gates.py tests/unit/test_resources.py
All checks passed!
$ python -m pytest -q -p no:cacheprovider tests/unit/test_resources.py
71 passed in 29.76s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_ops_gate.py::test_every_acceptance_test_is_a_test_of_the_files_the_gate_runs
1 passed in 2.30s
$ bash -n docs/reports/ops-1.planted.sh (the worktree's); bash -n docs/reports/ops-2.mixed.sh
both pass
```

The anchors (question 5), as in pass 2: the plant lines of
docs/reports/ops-1.planted.sh (71 to the line before the last `echo`)
sourced in a script of `<scratch>` whose `planted` counts the old text in
its file as `mutate` does (`text.count(old)`) and looks for `def <name>(`
of each test it names; nothing changed, no test run:

```text
at bef595bd:   plants: 72; anchors not exactly once: 1; old text equal to new: 0; named tests missing: 0
               anchor there 0 times: a ticket that cannot be read is live by its pid alone (review Q3)
the worktree:  plants: 72; anchors not exactly once: 0; old text equal to new: 0; named tests missing: 0
```

Rule R5 and the plants of the reviews of this amendment: the tree of
bef595bd (`git archive` with Windows git of src, PLAN.md, pyproject.toml,
tests/conftest.py, tests/unit/test_resources.py, third_party/sources.yaml)
unpacked under /tmp (removed by a trap), with src/specfirst/resources.py of
an older commit, or with one plant of the worktree's planted script applied
as `mutate` applies it; PYTHONPATH on the copy; the tests named:

```text
resources.py of 63db7b6:  [no start]: exit 75, "this job is number 2; ahead of it: pid ...: killed in elsewhere, ..."
                          test_no_ticket_is_written_...: assert None == 'the start of this process cannot be read in /proc'
                          2 failed in 10.76s
resources.py of 587b604:  test_no_ticket_is_written_...: the same assertion; 1 failed, 1 passed in 0.64s
the tip, test A alone:    1 passed in 2.88s
plant Q3 (the worktree):  1 failed in 10.68s, caught      ([unreadable])
plant Q4:                 1 failed in 1.75s, caught
plant R1:                 1 failed in 10.67s, caught      ([no start])
plant of the base check:  1 failed in 0.52s, caught
processes left with the copies' path: 0
```

(The filter of my helper on "review" also ran the older plants of that
name on resources.py, all caught; one, which names tests of
tests/unit/test_clean_clone.py, gave "no tests ran" because my copy holds
no such file: my copy's gap, not the script's.)

Three experiments, each in a folder of /tmp removed by a trap, with
`SPECFIRST_HEAVY_LOCK` on files of that folder, never the machine's slots:

1. For question 2: `hold startless -- echo ran` in a python3 whose
   `resources.process_start` is patched to give None; both slots held by a
   process of mine (fcntl.flock on the folder's files); a loop looks for a
   ticket every 0.1 s while the job runs.

   ```text
   both slots held for 8 s, SPECFIRST_HEAVY_WAIT=3:
   heavy lock queue: cannot write the ticket of this job in <tmp>/locks/specfirst-waiting (the start of this process cannot be read in /proc); it waits without a place in the queue
   heavy lock <tmp>/locks/heavy.lock: held by pid ... (python3), wrapped by hand; heavy lock <tmp>/locks/heavy.1.lock: held by ...; waiting up to 3 s
   refused: startless: no slot of the heavy lock (...) was free after 3 s; ...
   exit 75; no ticket seen; the folder never made
   both slots held for 2.5 s, SPECFIRST_HEAVY_WAIT=20:
   (the same first two lines)
   heavy lock <tmp>/locks/heavy.lock: taken after 2 s (slot 0)
   ran
   exit 0; no ticket seen
   ```

2. For question 4: docs/reports/ops-2.mixed.sh with TMPDIR in a folder of
   mine, run plainly, then stopped by a signal at a given second, to the
   script alone or to its process group (started with `setsid env
   --default-signal=INT,QUIT`: a background job of a non-interactive shell
   ignores SIGINT); after each, its exit status, the folders `ops-mixed.*`
   left and every process whose command line names my folder, with their
   children, at once and 3 s later:

   ```text
   plain:                exit 0, "== PASS: every job ran and ended, N1 before N2"; nothing left
   TERM at 3 s:          exit 143; nothing left
   INT at 3 s:           exit 130; nothing left
   INT (group) at 3 s:   exit 130; nothing left
   INT (group) at 6.5 s: exit 130; nothing left
   TERM (group) at 6.5 s: exit 143; nothing left
   HUP at 3.6 s:         exit 129; nothing left
   TERM at 6.5 s:        exit 143; at once: sh -c "echo O1 >> '<W>/took'; sleep 2" with its sleep 2,
                         the same for N1 and for O2, parent the subreaper; 3 s later none
   HUP at 3 s, run 1:    exit 129; at once: "python3 -m specfirst.resources hold N2 -- ..." (parent
                         the subreaper); 3 s later none
   HUP at 3 s, run 2:    exit 129; at once: sh -c "echo O1 ...; sleep 2" with its sleep; 3 s later none
   every run:            no folder ops-mixed.* left, at once
   ```

   A first SIGINT to the script alone, started in the background without
   `env --default-signal`, was ignored and the run went on to PASS, exit 0:
   my setting, not the script's.

3. For question 4: a toy script with the same three traps (EXIT cleanup
   that keeps `$?` and exits with it; `exit 143` on TERM; `exit 130` on
   INT) whose cleanup sleeps 1 s and then writes a file. One SIGINT: exit
   130, the cleanup finished. A second SIGINT 0.3 s after the first: exit
   130, the cleanup did not finish.

Not run (the brief): no gate, no clean clone, no `hold` on the machine's
slots, no run of the planted script itself, nothing under /run/lock.

Slips of this pass, none in the checkout:
- My first helper (the anchor count) went with the file tool straight into
  the scratch folder this session shares with the coordinating session,
  as anchors.sh; the tool answered "updated", so a file of that name was
  there and was overwritten. Then `git archive -o tip.tar` and two files
  resources.<rev>.py went to the top of that folder before I saw that it
  held other sessions' files; any files of those names there were
  overwritten. From then on my files went into a folder of their own,
  removed at the end.
- A failed in-place edit of one of my helper scripts emptied it; it was
  written again.

While this pass ran, the coordinating session said that the planted run on
bef595bd caught 71 of 72 (the Q3 plant: its anchor found 0 times) and that
the worktree's docs/reports/ops-1.planted.sh now takes out both checks for
that plant; I reviewed that version (S1).

### How the findings of pass 2 were answered

- R1, answered (587b604, 6cd99d6). `tickets` (resources.py:748, 760-763):
  where /proc exists, a ticket whose note has no integer `waiter_start` is
  not live, and a look with `remove=True` removes it; `_waits` is
  unchanged, so `_waiting_by_old_code` still judges an old note with no
  start by its pid. The case [no start] (test_resources.py:1065-1106: the
  note without `start` and `waiter_start`, the pid a live `sleep 60`)
  fails on 63db7b6 for the right reason (refused at 10 s behind the
  ticket) and passes on the tip; a plant; "unless it is stopped (Not
  covered)" in It is safe (ADR-034:493-494). Item 4's "has the start
  recorded in the ticket" is now what the code does. The fix moved the
  anchor of the Q3 plant: S1.
- R2, answered (587b604, bef595b): item 1 (ADR-034:425-430), the docstring
  of `enter` (resources.py:802-804) and Not covered (540-546) tell both
  sides, with a line that all jobs run as one user. They match the code:
  `ahead()` (821-828) gives the live tickets older than the job's place
  whether its ticket was written or not, and `tickets` gives none when it
  cannot list the folder (744-747).
- R3, answered in part (bef595b): `pkill -P` before `kill` ends the
  python3 job of each subshell, and the traps make a stopped run exit 143
  (TERM) or 130 (INT); SIGHUP, untrapped, gives 129. A job stopped while
  it waits ends with the script; a job that runs its command, or takes a
  slot during the cleanup, leaves its command running: S3.
- R4, answered (6cd99d6): `assert until(...)` (test_resources.py:1041).

### Questions of the brief

Question 2 (the guard in `_Queue._write`, resources.py:813-815). A waiter
on Linux hits it only when it cannot read its own /proc/<pid>/stat: out of
descriptors (EMFILE, ENFILE) or memory, or in a PID namespace whose /proc
is not its own (where `process_start` may also give another process's
start, which no check of the module can tell). Neither happens on this
machine; experiment 1 shows what the job then does: the message, the
waiting line, never a ticket, the refusal with no count ahead, or slot 0
when it comes free. `ahead()` still writes a ticket again when its own is
gone (827, through `_write`, whose guard needs `waiter_start` None):
`test_a_waiter_whose_ticket_is_removed_writes_it_again` passes. No path
writes a ticket without a start where /proc exists: `_write` is the only
writer of a ticket (`_write_note` elsewhere writes the holders' notes).
The message is printed once: `enter` runs only while `queue.path` is None
(988-992) and sets `path` before `_write` (806), and `ahead()` drops
`_write`'s answer (827); experiment 1 shows one line over three looks. Not
a finding: the start is read once, in `enter` (808), so a waiter whose
read failed for a moment (EMFILE) stays without a place for its whole
wait, where one whose folder could not be written tries again every
second; `process_start(self.pid)` in `_write` when the note has none would
close that. The new test (test_resources.py:1267-1279) tests what its
docstring says, in its own process, leaving nothing; it fails on 587b604
(above).

Question 3 (the ADR and the code). Item 4 matches `tickets` and `_waits`
(alive, not Z or X, field 22 equal to the recorded start; a ticket that
cannot be read or records no start is not live where /proc is), and Not
covered's sentence on no /proc matches `started_known` (748). It is safe:
with R1 a live ticket names a process that lives with the start it had
when it wrote the ticket, so a ticket of the code belongs to a waiter in
`_take`, which asks when first; "unless it is stopped" names the case
left. No lost slot holds: a job with no ticket still asks when it sees no
older ticket. Tests first names the [no start] case; on 7e8b40e, which
reads no ticket, it fails as the other cases did in pass 1 (the ticket
stays; not run here). Item 1 and Tests first say nothing of the guard:
S2. Not covered is right as far as item 1 goes.

Question 4 (the cleanup of the mixed script): S3. In every stop the folder
was removed and the exit status was 143, 130 or 129, never 0.

Question 5 (anchors): at bef595bd 71 of the 72 anchors are there once, the
Q3 plant's is gone (S1); in the worktree all 72, and every test named
exists; the four plants of the reviews of this amendment are caught on a
copy (above).

Question 6 (rules): above; nothing found.

### Findings

#### S1 (blocking as committed; answered in the worktree): the Q3 plant lost its anchor with R1's code

docs/reports/ops-1.planted.sh:420-424 at bef595bd. The plant's old text,
`if note is not None and _waits(pid, start if isinstance(start, int) else
None, proc):` with the `live.append` line after it, was the code of
63db7b6; 587b604 rewrote those lines (resources.py:760-763), so at bef595bd
the text is there 0 times, `mutate` exits and `planted` counts the plant
as not caught. The planted run on bef595bd ends "planted defects not
caught: 1" (the coordinating session's run: 71 of 72), so the condition of
passes 1 and 2 cannot hold for bef595bd as committed.

The worktree's version (docs/reports/ops-1.planted.sh:420-426,
uncommitted) takes the three lines 760-763 as its old text, there once at
bef595bd, and puts in `if _waits(pid, start if recorded else None, proc):`
with `note or {"pid": pid}`. Its comment is right: since R1 an unreadable
ticket records no start, so where /proc exists the start check refuses it
too and taking out the note check alone cannot be caught on Linux; only
without /proc does the note check stand alone. On a copy, [unreadable]
fails (refused at 10 s behind the ticket): caught. The plant also takes
out R1's check, so it holds the R1 plant within it; that is honest as
commented. A narrower form, if wanted, plants only what its description
says and keeps R1's refusal of a readable ticket with no start: new first
line `if (note is None or recorded or not started_known) \`, the same
second line, `note or {"pid": pid}`; on a copy [unreadable] fails with it
and [no start] still passes. Either will do.

Fix: commit the worktree's version (or the narrower one) and run the
planted defects again; the verdict's conditions name it.

#### S2 (not blocking, text): the guard of d9f315f is not in the ADR

ADR-034:425-430 (item 1) and 508-519 (Tests first). Item 1 gives one cause
for a job that cannot write its ticket, "(the folder cannot be written)".
Since d9f315f there is a second where /proc exists: the job cannot read
its own start, and then writes no ticket at all, on purpose
(resources.py:813-815). Tests first does not name
`test_no_ticket_is_written_without_the_start_of_its_process`, which
`gates.OPS_ACCEPTANCE` now holds. docs/reports/ops-2.md tells it; the
ADR, the record, does not. Also line 514 is 99 characters among lines of
at most 74 (the reflow of "one that records no start").

Fix: item 1, "(the folder cannot be written, or, where /proc is, the start
of its own process cannot be read: a ticket without it is not live, item
4)"; Tests first, "...; a job whose own start cannot be read writes no
ticket, also when it looks again, and says why"; reflow 512-517. The base
session approves the ADR's text for the owner.

#### S3 (not blocking, a nit): the cleanup of ops-2.mixed.sh frees the slots before it ends the jobs

docs/reports/ops-2.mixed.sh:21-26 with 40-41 and 52. `cleanup` first
writes `$W/go`, so the two holders end within 0.05 s and both slots come
free, and only then runs `pkill -P` and `kill` job by job (an external
pkill each). A job still waiting can take a freed slot in between and
start its command; killing its python3 then leaves the command running, as
for a job that already runs one (python3 dies of SIGTERM, the child of
`subprocess.call` lives on). Experiment 2: SIGTERM at 6.5 s left three
commands (O1 and N1 in the two slots, then O2 in a slot freed during the
cleanup), and SIGHUP at 3 s, before the script had written go itself, left
O1's command; they ended within 2 s, after the script had exited. Once
(SIGHUP at 3 s, about when the script started N2) N2's python3 itself was
left: its subshell had not started it yet when `pkill -P` looked. And a
second signal while `cleanup` runs (Ctrl-C twice) runs `exit 130` or `exit
143` inside it and skips the rest (experiment 3), so jobs and the folder
may stay; after SIGKILL the holders loop for ever. Nothing of the machine
is held: the slots are the script's files, a command ends within 2 s, a
job at the wait limit of 120 s. The report's stops (section 3) were all
made while the jobs waited, where the cleanup does end everything.

Fix: in `cleanup`, `trap '' INT TERM HUP` first; end the jobs before
writing go; and give each background job (line 52, not the `new report`
of line 57) a process group of its own and end the group, so that its
command ends with it: for example `job() { PYTHONPATH="$1" exec setsid
python3 -m specfirst.resources "${@:2}"; }` (a background subshell is no
group leader, so setsid does not fork and `$!` is the job and its group),
then `kill -- -"$pid" 2>/dev/null || kill "$pid" 2>/dev/null`.
Optionally the holders loop `while [ ! -e "$W/go" ] && kill -0 $$` so
that they end with the script.

### Verdict

Verdict: SIGNED (pass 3) of bef595bd, on the condition that the
worktree's docs/reports/ops-1.planted.sh as reviewed here (or the narrower
Q3 plant of S1) is committed on bef595bd with no other change of code or
tests, that the planted-defect run on that commit ends "planted defects
not caught: 0" with 72 plants, that the clean-clone gates ops-1 and base-0
on bef595bd (or on that commit) each hold `GATE <wp>: PASS` and `clean
clone gate <wp>: PASS`, and that sections 4 and 5 of docs/reports/ops-2.md
give those runs before the merge. Without the first two conditions this is
not signed: as committed, bef595bd's planted run ends "planted defects not
caught: 1" (S1). S2 is text and S3 a nit, for that commit or a follow-up;
neither needs a pass 4.
