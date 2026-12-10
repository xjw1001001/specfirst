# read-3a: fresh runs, their provenance and their spread; the API reader in run.json

Track read, worktree `specfirst-read`, branch `track/read`, session read-3
(issue #40 and the open notes G1 to G6 of read-2c). Choices:
docs/decisions/ADR-038.md. Review: docs/reports/read-3a.review.md (rule R7).

No model was called and no key exists. Every answer in the tests and in
the gate is planted: a planted transport gives the message of a planted
reader that reads gold right, or one changed on purpose. Every spread is of
planted scores. Model use: none. Spend: USD 0.

## What the part holds, by the acceptance points

| Point | How it is held | Where |
| --- | --- | --- |
| ADR-037, decision 15 | only a second record of a key or a key the task does not ask voids an API run (`outputs.key_problems`, failure `invalid_output`, no output file, no score); an anchor `99.9/p9`, an unmapped line of it, `stated` with `house_default`, `stated` with no citation: recorded in `problems`, the run scored; a reply with no decision or an answer not read back stays a failure | test_api.py; gate read-2c "failures" |
| G2: the key step whole | its keys `env`, `name`, `run` only; its `env` word for word; no `env` or `defaults` of the job or the workflow, no `container` or `services` of its job; nothing before it but the checkout, which takes no input but `persist-credentials: false`; `BASH_ENV`, a `shell`, `defaults` of the job and of the workflow, an `env` of the job, `actions/setup-python` before it, a container, a service, a checkout of another repository and ref: found | test_ledger.py; gate read-2c "workflow" |
| G3: a floor of time | no request with less than 60 s of the run's budget left (`no_time`, nothing sent); no wait that leaves less; what the timeout bounds is written | test_api.py |
| G4, G5: early refusals, round names | `run round` with a kept name and `--keep`, a name that is not a plain file name, a condition that is none, no repeat: refused before a kit, a task or a request | test_ledger.py |
| G6: wording | ledger.py and ADR-037, decision 10 | |
| API runs in run.json, record version 2 | units, core, machine, inputs and trace, task_problems, canary scan; the record pairs with itself; `run score` reads it and names its provenance; no `api.json` | test_api.py; gate read-3a "record 2" |
| the asked answer is an ask | logged by `oracle.ask`, its question in `out/questions.jsonl`; the scorer reads one ask, and none with the log removed (planted) | test_api.py; gate "asks" |
| canary, trace, task folder | a canary in the answer: failure `canary`, no output file, no score; gold opened while the task was built: `sealed`, nothing sent; a file of gold in the task folder: `task_folder`, nothing sent | test_api.py; gate "failures" |
| #40, 1: provenance on every record and every report line | `fresh`, `stored` with the request key, `replayed` with the kept run's name (the kept dry run, its run.json unchanged), `none` (arm S), `unknown` (a record without the field); the first and last line of every score and of the pilot report; a score printed without it, and a stored run whose record says fresh: found | test_repeats.py; gate "provenance", "record 2" |
| #40, 2: three fresh runs, mean and range, a difference only beyond the ranges | `specfirst run repeats`; the issue's example (A 20, 21, 19; B 21, 21, 22) shows no difference; the same with A at 18, 19, 19 shows B above; ranges that touch show none; a kit with two fresh runs gives no range | test_repeats.py; gate "repeats" |
| #40, 3: decisions that change, by unit and class | a decision left out in one of three fresh runs: 1 change, by unit and class, no value printed | test_repeats.py; gate "repeats" |
| #40, 4: ADR-016's rule for every repeat | a round of 2 kits x 3 repeats under a cap with room for four runs: four run, the third repeat of both kits is not started; `run arm --cap` counts the fresh runs of arm R only, refuses before anything is written, and gives the run the rest of the cap | test_repeats.py; gate "budget" |
| #40, 5: PLAN.md open question 2 | answered by ADR-038, decision 7 (11.4, step 3) | PLAN.md |
| a single run's score says it is one | `; a single run` after the provenance on the first and last line of `run score` and of the pilot report (PLAN.md 11.1) | test_api.py; gate "provenance" |
| the first live round's cost | the next 5 dev kits of the split plan not yet seen (16, 17, 25, 26, 27) x 2 conditions x 3 repeats = 30 runs, USD 23.40 at USD 0.78 a run; reserve rule USD 24.18; a cap of USD 25 recommended, USD 30 with room; the CLI reader on the subscription needs no key | ADR-038 |
| ADR-037's decided texts | kept; the changed wording of decisions 2, 10, 12, 13, 14 and 15 in its section "Amendment of read-3a (ADR-038)" | ADR-037 |

## The review, pass 1 (commit 8d1abea): not signed; what changed

The fresh-context reviewer found four blocking findings and six that do
not block (docs/reports/read-3a.review.md). Each is fixed and planted
first (rule R5), or answered; the second pass found two plants still
missing (K14, "The review, pass 2" below):

| Finding | What changed | Planted in |
| --- | --- | --- |
| K1 (blocking): `run repeats` counted CLI runs that are no good reading runs | `runs.no_score` (by `runs.score_reasons`) gives a reason for a CLI run: the isolation probe (`purpose: probe`, a new key of every record), no end (no result, an error result, stopped, over its turns, seconds or USD), the deny rules not in force, a tool rewritten; `repeats.why_left_out` rests on it | test_repeats.py `test_why_a_run_is_left_out` (probe, error end, over budget, command, tools) |
| K2 (blocking): a kept run read as fresh | `repeats.collect` reads the provenance from the folder (`runs.provenance`: `replayed` beside a binding file) and hands it to `why_left_out` and `draw` | test_repeats.py, a kept run in a folder of runs |
| K3 (blocking): a CLI run refused before its reader started was `fresh`; failed or leaked CLI runs were scored | `provenance: none` when the build opened what is sealed; `no_score` refuses a sealed build, a canary hit, a task folder problem, a run cut short, for every entry point; `pilot.score` calls it first | test_harness.py (a model reader refused before it starts: `none`, no score); test_repeats.py (`runs.score` and `pilot.score` of a leaked, sealed, cut-short run and of the probe) |
| K4 (blocking): `run arm --cap` lost the cost of a run written again, and never charged an older run | the cap is held in `runs.run` (`cap`; `runs.cap_budget`): a folder that holds a charged run is never written over; `runs.charged` charges a model's run of arm R that is fresh or of unknown provenance, never a kept, stored or stub's run; the command refuses first, `runs.run` again | test_harness.py `test_under_a_cap_a_charged_run_is_never_written_over`; test_repeats.py `test_what_a_cap_charges`; gate read-3a "budget" |
| K5: a refusal did not stop a round; the fallback's bound | the first refusal by the cap stops the round (its runs not started name it); with the fallback `free_text` the bound held is the larger of the two requests'; ADR-038, decision 6, says that `run api --live` and `run arm` without `--cap` hold the run's own budget only | test_api.py (a first kit bound at USD 2.50 refused, a second at USD 0.50 not started) |
| K6: a container, services, a checkout's inputs before the key step | refused in the job of the key; a checkout before the key step takes no input but `persist-credentials: false` | test_ledger.py; gate read-2c "workflow" |
| K7: a line pooled reader versions | the line holds the reader's version: the CLI's, or the API adapter's with its answer mode | test_repeats.py `test_the_line_of_a_record` |
| K8: claims | the single run's words were done in 102b6ea; the other claims follow K2 to K5 | ADR-038, decisions 3 to 6 |
| K9: checks without a plant | `kit_missing`, `kit_differs`, `no_gold`; the line from records; the budget `run arm --cap` hands the run; the gate's "whole repeats" is held by the unit plant of K5 (the gate's two kits have the same reserve) | test_repeats.py; test_harness.py; test_api.py |
| K10: a condition with no counted run emptied the set | the conditions of a line are those of its counted runs; the others are named (`uncounted`) | test_repeats.py `test_a_condition_with_no_counted_run_does_not_empty_the_set` |

The fixes changed ADR-038, decisions 2 to 6, and ADR-037, decision 14
(K6); the changed texts were approved by the base session for the owner
on 2026-12-08, per recommendation under the owner's standing answer.

When the touched test files ran in full after the fixes, four asserts
failed; none was a finding of the review. Three were in the tests of 8d1abea
itself: the ledger's first line says `runs`, not `kits`; a planted reply
asks the decisions the kit's gold marks `asked` (two on the unit kit), and
an API run logs each of them, so the counts of asks and questions are
gold's plus the planted one. The fourth was an assert that 102b6ea had
left without `; a single run`. The gate read-3a's check `asks` had the
same wrong count and now counts gold's asks too (lesson 157).

The first run of the gate read-3a, in the worktree, failed two checks,
each now planted in a unit test first (rule R5):

| Check | What it found | Fixed; planted in |
|---|---|---|
| repeats | the fix of K10 gave a line with no counted run (the round given again from its cache) every kit as its set: with no condition counted, `all` over no condition holds | a line with no counted run has no set; test_repeats.py `test_a_condition_with_no_counted_run_does_not_empty_the_set` |
| budget | USD 2.10 spent and USD 1.80 held were refused under a cap of USD 3.90: 2.1 + 1.8 is 3.9000000000000004 in floating point | `runs.cap_problem` and `ledger.may_start` compare the sum rounded to 6 places; test_repeats.py `test_what_a_cap_charges`, test_ledger.py `test_a_run_that_fits_the_cap_to_the_cent_starts` (lesson 158) |

## The merge of read-1d: the round record reads an API run as one

main gained read-1d, the round record (ADR-039), and was merged into
track/read as `dd74383` (conflicts in gates.py, CLAUDE.md, the state file
and the lessons; both sides kept, read-3a's lessons became 124 to 127;
after the merges of main `9dd223c` and of the methods of issue #32 they
are 155 to 161).
read-1d's `score/rounds.py` told an API run by the file name `api.json`,
which read-3a removed: an API run writes run.json. Such a run was read as
a CLI run. With the base session's approval the fix is part of read-3a
(`a5de975`), and nothing else of rounds.py changes:

- `_record_of` takes `Run.api` from the record's `reader.adapter == "api"`;
- `asks_of` (used by `Scorer.score`) reads the log of asks for both
  readers, as an API run logs its asks from read-3a;
- the paragraph "What a round takes" of the module docstring and the
  message of `find_runs` no longer name `api.json` (the line of
  `set_unknown` still names it, as what was before ADR-037, decision
  13; K16).

Planted first in test_rounds.py `test_an_api_run_in_run_json_is_read_as_one`
(an API run record with the failure `rate_limited`, calls live 1 and
retries 5, and one ask in its log). What the code read:

```
on dd74383 (the merge):
api: False | failure: over_budget | calls: {'live': 0, 'stored': 0, 'retries': 0} | asks: [('pop.efficacy.rule', 'mod-populations')]
E   AssertionError: assert ('over_budget...opulations')}) == ('rate_limite...opulations')})
FAILED tests/unit/test_rounds.py::test_an_api_run_in_run_json_is_read_as_one
with `_record_of` fixed and the asks of an API run not read:
E     At index 2 diff: set() != {('pop.efficacy.rule', 'mod-populations')}
1 failed
on a5de975:
api: True | failure: rate_limited | calls: {'live': 1, 'stored': 0, 'retries': 5} | asks: [('pop.efficacy.rule', 'mod-populations')]
3 passed
```

A run of test_rounds.py on `a5de975`, before the clean-clone gates,
found one more assert that read-3a made stale (`1b25784`, lesson 160):
read-1d's `test_the_record_of_the_four_runs` held the four runs of its
fixture (arms S and C, the stub's two runs of arm R) to provenance
`unknown`, true only before read-3a; they are `none` (ADR-038, decision
4), as round@0's schema already lists them:

```
    assert record["cost"]["runs"] == 4 and record["cost"]["provenance"]["unknown"] == 4
E   assert (4 == 4 and 0 == 4)
FAILED tests/unit/test_rounds.py::test_the_record_of_the_four_runs - assert (...
1 failed, 22 passed in 1543.01s (0:25:43)
```

No round of API runs exists yet, so no record was wrong. The rounds
track was told the names that changed. Not changed here: `cli_failure`
of rounds.py does not refuse every run `runs.no_score` refuses (the
isolation probe, a sealed build, a run with no end, a command problem);
the rounds track has it.

## The review, pass 2: signed

The reviewer's second pass (docs/reports/read-3a.review.md, "Pass 2")
read `1660347` against `c059435`, the resolution of gates.py in
`dd74383`, `a5de975` and `1b25784`, from git and on trees of the
commits. K1 to K4 are closed, each by a change whose plant fails when
the change alone is undone; K5 to K10 are closed or answered, but for
two plants (K14). What passed before reads as before: the kept dry run,
the stub runs, a scored API run, the ledger's `scored`. Verdict:
signed.

Its new findings K11 to K16 do not block and are left open, with the
time the reviewer gives (docs/state/read.md, section read-3): K11 (a
CLI run whose decisions file is lost is counted) and K13 ("no price for
<model>" read as `no_end`) before the first live round; K12 (what `run
arm --cap` still does not see) before a capped series runs unattended;
K14 (two plants of K9 and the scoring of an API run's asks in a round);
K15 and K16 (the round record's failures and provenance; the rounds
track) before a round of API runs is recorded and before a run is kept
from read-3a on.

## Commands and output

(filled in below from the logs of the gates)
