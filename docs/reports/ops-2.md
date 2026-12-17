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
| The live tickets in order; a dead or unreadable one passed over and removed | `resources.tickets`, `_waits` (alive, not a zombie, the recorded start) |
| A ticket that cannot be written: said once, the job waits without a place | `resources._Queue.enter`, `_write_note`, `_take` |
| Only the first waiter asks; the others look every second; a job that finds no ticket asks at once | `resources._take`; `SLOT_POLL_S` 5 s to 1 s |
| doctor: the queue in order, the waiters of older code apart; the waiting line and the refusal name who is ahead | `resources.queue_report`, `_named`, `_take` |
| Tests | `tests/unit/test_resources.py`, the section "waiters in order" (8 tests, 11 cases), and the two tests that looked for the waiting note `<pid>.json` |
| Acceptance | `gates.OPS_ACCEPTANCE`: the 8 new tests by name, so the gate ops-1 fails when one is renamed or deleted |
| Planted defects | `docs/reports/ops-1.planted.sh`: 5 anchors moved, 12 plants added |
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

## 2. The tests on the new code

```
$ ruff check . && python -m specfirst.asciicheck | tail -1
All checks passed!
ASCII check: 2190 files checked, 0 with non-ASCII bytes
$ python -m pytest -q tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs tests/unit/test_gen_gate.py::test_runs_of_core_are_counted_by_the_processors_of_the_slot
171 passed in 63.87s (0:01:03)
```

(on `f64fd11` with the documents of this pass; 169 on `d68d720`.)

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
0, no folder `ops-mixed.*` left.) O1 took slot 0, where it slept in flock(2) beside N1, before N1; the new
jobs kept their order between themselves. That is what the amendment says
of mixed versions: an old job can still come first, nothing is stuck.

## 4. The planted defects (rule R5)

`python -m specfirst.resources hold "ops-2 planted defects" -- bash docs/reports/ops-1.planted.sh`
on d68d720 (the code of 001e9db): each defect planted in a throwaway clone,
then the tests that must fail are run. Four anchors of earlier plants moved
with the code (the wait on slot 0, the refusal, the ticket written, the
ticket removed); ten plants are new. All 68 are caught:

```
heavy lock /run/lock/specfirst-heavy.2.lock: taken (slot 2, processors 8-11)
clone at d68d720; python: Python 3.12.3
== nothing planted: tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py
  tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs
  tests/unit/test_gen_gate.py::test_runs_of_core_are_counted_by_the_processors_of_the_slot
169 passed in 42.93s
...
== planted: a waiter asks the slots while an older ticket lives (third amendment, item 2)
1 failed in 1.75s
caught
== planted: a job that finds a slot free and no waiter waits in the queue first (item 3)
1 failed in 2.89s
caught
== planted: the ticket of a zombie holds up the queue (item 4)
1 failed in 30.62s
caught
== planted: a ticket whose pid is another process's now holds up the queue (item 4)
1 failed in 30.67s
caught
== planted: a ticket that is not live is passed over but kept (item 4)
1 failed in 0.86s
caught
== planted: a ticket removed while its job waits is not written again (item 4)
1 failed in 10.75s
caught
== planted: the ticket of the script's helper names the helper for cancel (item 1)
1 failed in 1.81s
caught
== planted: doctor lists no waiter (item 5)
1 failed in 1.97s
caught
== planted: the waiting line names no one ahead (item 5)
2 failed in 3.41s
caught
== planted: the refusal at the limit names no one ahead (item 5)
1 failed in 2.39s
caught
planted defects not caught: 0
```

(`grep -c '^== planted'` gives 68, `grep -c '^caught'` 68.)

## 5. The gates on a clean clone

(to be run on the commit of record)

## Not done, and limits

- The limits the amendment lists under "Not covered": a stopped waiter
  keeps its place; the order is strict under the reserve; two jobs that
  arrive close together may both ask once; a first waiter that asks
  fewer slots leaves the others free; a job that cannot write its ticket
  waits without a place; no zombie or start check without /proc.
- CLAUDE.md says `specfirst doctor` names "who waits by hand"; from this
  amendment it also lists the queue. CLAUDE.md is the base session's, to
  change at the merge if it wants.
