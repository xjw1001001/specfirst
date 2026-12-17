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
