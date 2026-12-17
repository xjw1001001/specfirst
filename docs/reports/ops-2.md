# ops-2: waiters in order (ADR-034, third amendment)

Track base, work package ops-2, asked by the base session on 2026-12-16.
Branch `track/ops`, from `main` `7e8b40e`. Decisions: docs/decisions/ADR-034.md,
"Third amendment of ops-2". Lesson 244.

The slots of the heavy lock were no queue (lesson 108). On 2026-12-15, by
the sessions' reports to the base session, fix-1's gate read-2c waited
almost 6 hours (the limit is 6 hours, then exit 75), catalog4's gate
catalog-4c 4.4 hours, and real-4's run of 22 test files 4 hours, losing
every slot that came free to a later job. Asked: the waiters take the
slots in the order they came, a dead waiter holds up nobody, a free slot
with no waiter is taken at once, doctor lists the waiters in order.

No model was called and nothing was spent. PLAN.md, `standard/schemas/` and
the frozen versions are not changed. Code: `src/specfirst/resources.py`,
and in `src/specfirst/gates.py` the names of the new acceptance tests only
(one tuple, `OPS_ACCEPTANCE`; the base session's answer of 2026-12-16).
The amendment was approved as written by the base session for the owner
on 2026-12-16, before the code was committed.

## What was built

| Part | Where |
| --- | --- |
| A ticket per waiter, `q-<arrival>-<pid>.json` in `specfirst-waiting`, also the note `cancel` reads | `resources._Queue`, `ticket_name` |
| The live tickets in order; a dead, unreadable or startless one passed over and removed | `resources.tickets`, `_waits` (alive, not a zombie, the recorded start) |
| A ticket that cannot be written, or would record no start: said once, the job waits without a place | `resources._Queue.enter`, `_write`, `_write_note`, `_take` |
| Only the first waiter asks; the others look every second; a job that finds no ticket asks at once | `resources._take`; `SLOT_POLL_S` 5 s to 1 s |
| doctor: the queue in order, the waiters of older code apart; the waiting line and the refusal name who is ahead | `resources.queue_report`, `_named`, `_take` |
| Tests | `tests/unit/test_resources.py`, the section "waiters in order" (9 tests, 13 cases), and the two tests that looked for the waiting note `<pid>.json` |
| Acceptance | `gates.OPS_ACCEPTANCE`: the 9 new tests by name, so the gate ops-1 fails when one is renamed or deleted |
| Planted defects | `docs/reports/ops-1.planted.sh`: 5 anchors moved, 14 plants added |
| Mixed versions | `docs/reports/ops-2.mixed.sh` |

## 1. The new tests fail on the code before them (rule R5)

The tests are committed before the code: `e3f784e` holds the new tests
on the code of `7e8b40e`, `001e9db` the code. The whole test file at
`e3f784e`, on a fresh clone, with the checkout's environment:

```
clone at e3f784e (ops-2: tests of the waiters in order (they fail on the code before it))
$ python -m pytest -q tests/unit/test_resources.py
FAILED tests/unit/test_resources.py::test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not
FAILED tests/unit/test_resources.py::test_cancel_stops_a_waiting_job_of_this_checkout_and_says_so
FAILED tests/unit/test_resources.py::test_a_later_job_does_not_take_a_slot_before_an_older_waiter
FAILED tests/unit/test_resources.py::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[ended]
FAILED tests/unit/test_resources.py::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[zombie]
FAILED tests/unit/test_resources.py::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[pid used again]
FAILED tests/unit/test_resources.py::test_waiters_take_the_slots_in_the_order_they_came_and_doctor_lists_them
FAILED tests/unit/test_resources.py::test_a_waiter_refused_at_the_limit_says_who_is_ahead_and_removes_its_ticket
FAILED tests/unit/test_resources.py::test_a_waiter_whose_ticket_is_removed_writes_it_again
FAILED tests/unit/test_resources.py::test_the_helper_of_the_script_waits_in_the_queue_for_the_script
10 failed, 57 passed in 106.70s (0:01:46)
```

10 failed: 8 of the 9 new cases and the 2 tests that now find a waiting
job by its ticket. An earlier run of the same tests, before the code was
written, showed the fault itself in the first new test:

```
E       assert ['later', 'older'] == ['older', 'later']
```

the later job took slot 1 first. The new case that passes,
`test_a_free_slot_with_no_waiter_is_taken_at_once_and_no_ticket_written`,
holds what was already so and must stay so; the planted defect "a job
that finds a slot free and no waiter waits in the queue first" (section
4) shows that it can fail.

### After review pass 1

The review (docs/reports/ops-2.review.md, pass 1) found nothing that
blocks, and six points. Fixed: Q1, the first test hung on how fast the
later job started (now the reserve keeps the older job from slot 1, so
the later job finds its ticket while a slot is free, whatever the
timing); Q3, a ticket that cannot be read counted as live by its pid;
Q4, a job that could not write its ticket said nothing; Q6, the mixed
script had no cleanup when stopped. Q2 and Q5 are text: the ADR's "No
lost slot" and "Not covered" (a first waiter that asks fewer slots, a
job without a ticket, two jobs that arrive close together; approved by
the base session for the owner on 2026-12-16, which added to item 4 that
a ticket is written whole, so one that cannot be read is broken, not
half written), a stale docstring, a stale line in base.md.

Again the tests first: `5330dc2` holds them on the code of `d68d720`,
`f64fd11` the code.

```
working tree at 5330dc2, src/specfirst/resources.py of d68d720
$ python -m pytest -q tests/unit/test_resources.py
FAILED tests/unit/test_resources.py::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[unreadable]
FAILED tests/unit/test_resources.py::test_a_waiter_that_cannot_write_its_ticket_says_so_and_waits_without_a_place
2 failed, 67 passed in 41.67s
```

The new first test passes on `d68d720`, which already kept the order;
on the code before the amendment (`7e8b40e`) it fails, and no longer by
timing:

```
code of 7e8b40e, tests of 5330dc2
$ python -m pytest -q tests/unit/test_resources.py -k "later_job_does_not or ticket_of_a_waiter or cannot_write_its_ticket"
E       AssertionError: the later job took slot 1 while the older one waited
FAILED tests/unit/test_resources.py::test_a_later_job_does_not_take_a_slot_before_an_older_waiter
FAILED tests/unit/test_resources.py::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[ended]
FAILED tests/unit/test_resources.py::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[zombie]
FAILED tests/unit/test_resources.py::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[pid used again]
FAILED tests/unit/test_resources.py::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[unreadable]
FAILED tests/unit/test_resources.py::test_a_waiter_that_cannot_write_its_ticket_says_so_and_waits_without_a_place
6 failed, 63 deselected in 8.63s
```

### After review pass 2

Pass 2 signed `63db7b6` with nothing blocking and four points. R1: a
ticket that parses but records no start still counted as live by its
pid, against item 4 ("has the start recorded in the ticket"); fixed so
the code says what the approved text says. R2: the text on a job that
cannot write its ticket told one side only (it still waits behind the
tickets it can read; later jobs pass it); with the rest of Q5 ("unless
it is stopped") and a line on one user, text approved by the base
session. R3: the cleanup of the mixed script did not end the python3
jobs (it now ends the children of each subshell). R4: an assert missing
in test A. The two clean-clone gates running on `63db7b6` were stopped
(my own jobs, exit 143) and run again on the tip.

The tests first again: `6cd99d6` on the code of `63db7b6`, `587b604` the
code.

```
working tree at 6cd99d6, src/specfirst/resources.py of 63db7b6
$ python -m pytest -q tests/unit/test_resources.py
FAILED tests/unit/test_resources.py::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[no start]
1 failed, 69 passed in 40.84s
```

The base session's check after pass 2: with R1 a ticket without a start
is not live, so a waiter whose own start could not be read would lose
its ticket every second. A waiter reads its start from
/proc/<its pid>/stat; where /proc is that read succeeds whenever the
process can be found live at all, but the code did not refuse a ticket
without it. Now `_Queue._write` writes none where /proc is: the job says
it cannot write its ticket and waits without a place. Tests first:
`ffc19e96` on the code of `587b604`, `d9f315f2` the code.

```
working tree at ffc19e96, src/specfirst/resources.py of 587b604
$ python -m pytest -q tests/unit/test_resources.py
E       AssertionError: assert None == 'the start of this process cannot be read in /proc'
FAILED tests/unit/test_resources.py::test_no_ticket_is_written_without_the_start_of_its_process
1 failed, 70 passed in 29.37s
```

## 2. The tests on the new code

```
$ ruff check . && python -m specfirst.asciicheck | tail -1
All checks passed!
ASCII check: 2190 files checked, 0 with non-ASCII bytes
$ python -m pytest -q tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs tests/unit/test_gen_gate.py::test_runs_of_core_are_counted_by_the_processors_of_the_slot
173 passed in 63.32s (0:01:03)
```

(on `d9f315f2`; 172 on `587b604`, 171 on `f64fd11`, 169 on `d68d720`.)

## 3. Mixed versions

`bash docs/reports/ops-2.mixed.sh`: two jobs of the code of `7e8b40e` (old)
and two of this checkout (new) wait for two slots of the script's own,
both held by hand, started a second apart in the order N1, O1, N2, O2;
then both slots are let go, and each job holds its slot for 2 seconds.

```
== doctor's lines of the waiters (new code), both slots held by hand:
heavy lock queue 1: pid 100188: N1 in specfirst-ops, since 2026-12-17T03:13:43Z
heavy lock queue 2: pid 100274: N2 in specfirst-ops, since 2026-12-17T03:13:45Z
heavy lock waiting without a place in the queue (code before the third amendment of ADR-034): pid 100231: O1, since 2026-12-17T03:13:44Z; pid 100315: O2, since 2026-12-17T03:13:46Z
== both slots let go
== the order the slots were taken: O1 N1 O2 N2
== exit codes (N1 O1 N2 O2): 0 0 0 0
== tickets left: 0
== PASS: every job ran and ended, N1 before N2
```

(run again after review pass 1, with the script's cleanup on exit; exit
0, no folder `ops-mixed.*` left.) Stopped after 5 seconds, after review
pass 2: by SIGTERM to the script alone, exit 143; by SIGTERM to its
process group, exit 143; by SIGINT to its group (as Ctrl-C), exit 130;
each time no folder `ops-mixed.*` and no job left, at once and 3 seconds
later. O1 took slot 0, where it slept in flock(2) beside N1, before N1; the new
jobs kept their order between themselves. That is what the amendment says
of mixed versions: an old job can still come first, nothing is stuck.

## 4. The planted defects (rule R5)

`python -m specfirst.resources hold "ops-2 planted defects" -- bash docs/reports/ops-1.planted.sh`
on 97df4d49 (the code of bef595bd, which the gates ran; after it only
documents changed): each defect planted in a throwaway clone, then the
tests that must fail are run. Five anchors of earlier plants moved with
the code (the wait on slot 0, the refusal, the ticket written, the
ticket removed; the note written, after review pass 1); fourteen plants
are new, four of them after the reviews. All 72 are caught:

```
heavy lock /run/lock/specfirst-heavy.2.lock: taken after 2 min (slot 2, processors 8-11)
clone at 97df4d49; python: Python 3.12.3

== nothing planted: tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py
  tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs
  tests/unit/test_gen_gate.py::test_runs_of_core_are_counted_by_the_processors_of_the_slot
173 passed in 44.08s
...
== planted: a waiter asks the slots while an older ticket lives (third amendment, item 2)
1 failed in 2.77s
caught
== planted: a job that finds a slot free and no waiter waits in the queue first (item 3)
1 failed in 2.89s
caught
== planted: the ticket of a zombie holds up the queue (item 4)
1 failed in 10.78s
caught
== planted: a ticket whose pid is another process's now holds up the queue (item 4)
1 failed in 10.67s
caught
== planted: a ticket that is not live is passed over but kept (item 4)
1 failed in 0.68s
caught
== planted: a ticket removed while its job waits is not written again (item 4)
1 failed in 10.79s
caught
== planted: the ticket of the script's helper names the helper for cancel (item 1)
1 failed in 1.88s
caught
== planted: doctor lists no waiter (item 5)
1 failed in 2.03s
caught
== planted: the waiting line names no one ahead (item 5)
2 failed in 4.43s
caught
== planted: the refusal at the limit names no one ahead (item 5)
1 failed in 2.40s
caught
== planted: a ticket that cannot be read is live by its pid alone (review Q3)
1 failed in 10.75s
caught
== planted: a job that cannot write its ticket says nothing (review Q4)
1 failed in 1.68s
caught
== planted: a ticket that records no start is live by its pid alone (review R1)
1 failed in 10.66s
caught
== planted: a ticket is written without the start of its process (base's check after pass 2)
1 failed in 0.59s
caught
planted defects not caught: 0
```

(`grep -c '^== planted'` gives 72, `grep -c '^caught'` 72; exit 0.) The
run on bef595bd itself caught 71 of 72: R1's code had moved the text of
the Q3 plant, found 0 times (review S1 of pass 3); the plant now lets an
unreadable ticket past the start check too, and 12fb9255 changed nothing
else. Earlier runs: 68 of 68 on d68d720, 70 of 70 on f64fd11.

While it waited for a slot (2 minutes), a job of code before the
amendment, `c4-natkits`, took slot 2 before it, as the amendment says of
mixed versions.

## 5. The gates on a clean clone

`scripts/clean_clone_gate.sh ops-1` and `scripts/clean_clone_gate.sh base-0`
on `bef595bd`, the last commit that changed code or tests; each took its
slot itself (the script's helper, in the queue of this amendment).

| Gate | Commit | Ran (UTC, 2026-12-17) | Checks | Result | Log |
| --- | --- | --- | --- | --- | --- |
| ops-1 | `bef595bd` | 03:43 to 04:50, slot 2 | environment, lint, unit tests (4442 passed, 109 deselected; 3517 s), resources, planted defects (166 passed), hook, pushed tree, ASCII | GATE ops-1: PASS; clean clone gate ops-1: PASS | docs/reports/ops-2.ops-1.gate.log |
| base-0 | `bef595bd` | 03:56 to 05:08, slot 0 | environment, pins, lint, unit tests (4442 passed, 109 deselected; 3492 s), evidence tests (8 passed), R packages, ASCII | GATE base-0: PASS; clean clone gate base-0: PASS | docs/reports/ops-2.base-0.gate.log |

The two gates first started on `d68d720` and on `63db7b6` were stopped
by this session (its own jobs, `cancel --holder`, exit 143) when review
findings changed the code; they are not reported.

After `bef595bd` only documents changed: docs/reports/ops-1.planted.sh,
docs/reports/ops-2.mixed.sh, docs/reports/ops-2.review.md (pass 3),
docs/decisions/ADR-034.md (the additions after pass 3), this report and
the two logs. No test or gate runs ops-2.mixed.sh or ops-1.planted.sh
(`grep` over src, tests, scripts, the Makefile and .github finds
neither). The checks of the gates that read the whole tree were run
again on the last commit (section 6).

## 6. The whole tree, on the last commit but this one

On `f70ab58d` (this report's section 5 and the two logs; this section is
the only change after it):

```
$ ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 2192 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 244 rows, numbered 1 to 244, and none of the new ones is on origin/main
$ specfirst pushcheck tree HEAD
pushcheck: the tree of HEAD: 1 commit, 2192 files, 652727 lines scanned; 0 findings
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 16 commits, 37 files, 2955 lines scanned; 0 findings
$ python -m pytest -q tests/unit/test_release.py tests/unit/test_lessons.py tests/unit/test_layout.py tests/unit/test_progress.py tests/unit/test_pushcheck.py tests/unit/test_community.py tests/unit/test_resources.py tests/unit/test_ops_gate.py
327 passed in 159.83s (0:02:39)
```

The review: docs/reports/ops-2.review.md, three passes by fresh-context
agents. Pass 3 signed `bef595bd` on conditions: the Q3 plant committed
with no other code or test change (12fb9255), the planted run 72 of 72
(section 4), both gates PASS (section 5), and sections 4 and 5 written.
All four hold.

## Not done, and limits

- The limits the amendment lists under "Not covered": a stopped waiter
  keeps its place; the order is strict under the reserve; two jobs that
  arrive close together may both ask once; a first waiter that asks
  fewer slots leaves the others free; a job that cannot write its ticket
  waits without a place; all jobs are taken to run as one user; no
  zombie or start check without /proc.
- CLAUDE.md says `specfirst doctor` names "who waits by hand"; from this
  amendment it also lists the queue. CLAUDE.md is the base session's, to
  change at the merge if it wants.
