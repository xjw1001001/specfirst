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
| G2: the key step whole | its keys `env`, `name`, `run` only; its `env` word for word; no `env` or `defaults` of the job or the workflow; nothing before it but the checkout; `BASH_ENV`, a `shell`, `defaults` of the job and of the workflow, an `env` of the job, `actions/setup-python` before it: found | test_ledger.py; gate read-2c "workflow" |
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

## Commands and output

(filled in below from the logs of the gates)
