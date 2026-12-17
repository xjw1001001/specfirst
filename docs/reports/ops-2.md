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
| The live tickets in order; a dead one passed over and removed | `resources.tickets`, `_waits` (alive, not a zombie, the recorded start) |
| Only the first waiter asks; the others look every second; a job that finds no ticket asks at once | `resources._take`; `SLOT_POLL_S` 5 s to 1 s |
| doctor: the queue in order, the waiters of older code apart; the waiting line and the refusal name who is ahead | `resources.queue_report`, `_named`, `_take` |
| Tests | `tests/unit/test_resources.py`, the section "waiters in order" (7 tests, 9 cases), and the two tests that looked for the waiting note `<pid>.json` |
| Acceptance | `gates.OPS_ACCEPTANCE`: the 7 new tests by name, so the gate ops-1 fails when one is renamed or deleted |
| Planted defects | `docs/reports/ops-1.planted.sh`: 4 anchors moved, 10 plants added |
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

## 2. The tests on the new code

```
$ ruff check . && python -m specfirst.asciicheck | tail -1
All checks passed!
ASCII check: 2188 files checked, 0 with non-ASCII bytes
$ python -m pytest -q tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs tests/unit/test_gen_gate.py::test_runs_of_core_are_counted_by_the_processors_of_the_slot
169 passed in 67.88s (0:01:07)
```

## 3. Mixed versions

`bash docs/reports/ops-2.mixed.sh`: two jobs of the code of `7e8b40e` (old)
and two of this checkout (new) wait for two slots of the script's own,
both held by hand, started a second apart in the order N1, O1, N2, O2;
then both slots are let go, and each job holds its slot for 2 seconds.

```
== doctor's lines of the waiters (new code), both slots held by hand:
heavy lock queue 1: pid 14889: N1 in specfirst-ops, since 2026-12-17T02:30:48Z
heavy lock queue 2: pid 14973: N2 in specfirst-ops, since 2026-12-17T02:30:50Z
heavy lock waiting without a place in the queue (code before the third amendment of ADR-034): pid 14932: O1, since 2026-12-17T02:30:48Z; pid 15016: O2, since 2026-12-17T02:30:50Z
== both slots let go
== the order the slots were taken: O1 N1 O2 N2
== exit codes (N1 O1 N2 O2): 0 0 0 0
== tickets left: 0
== PASS: every job ran and ended, N1 before N2
```

O1 took slot 0, where it slept in flock(2) beside N1, before N1; the new
jobs kept their order between themselves. That is what the amendment says
of mixed versions: an old job can still come first, nothing is stuck.

## 4. The planted defects (rule R5)

(to be run on the commit of record)

## 5. The gates on a clean clone

(to be run on the commit of record)

## Not done, and limits

- The limits the amendment lists under "Not covered": a stopped waiter
  keeps its place; the order is strict under the reserve; two jobs that
  arrive within microseconds may both ask once; no zombie or start check
  without /proc.
