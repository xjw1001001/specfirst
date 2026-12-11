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
same wrong count and now counts gold's asks too (lesson 161).

The first run of the gate read-3a, in the worktree, failed two checks,
each now planted in a unit test first (rule R5):

| Check | What it found | Fixed; planted in |
|---|---|---|
| repeats | the fix of K10 gave a line with no counted run (the round given again from its cache) every kit as its set: with no condition counted, `all` over no condition holds | a line with no counted run has no set; test_repeats.py `test_a_condition_with_no_counted_run_does_not_empty_the_set` |
| budget | USD 2.10 spent and USD 1.80 held were refused under a cap of USD 3.90: 2.1 + 1.8 is 3.9000000000000004 in floating point | `runs.cap_problem` and `ledger.may_start` compare the sum rounded to 6 places; test_repeats.py `test_what_a_cap_charges`, test_ledger.py `test_a_run_that_fits_the_cap_to_the_cent_starts` (lesson 162) |

## The merge of read-1d: the round record reads an API run as one

main gained read-1d, the round record (ADR-039), and was merged into
track/read as `dd74383` (conflicts in gates.py, CLAUDE.md, the state file
and the lessons; both sides kept, read-3a's lessons became 124 to 127;
after the later merges of main (the last, ops-1 second amendment) they
are 159 to 165).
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
found one more assert that read-3a made stale (`1b25784`, lesson 164):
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

main was merged into track/read twice for the gates: ops-1's amendment
of ADR-034 (`5b02b63`: two slots of the heavy lock, a lock of CORE) as
`9dd223c`, and the methods of issue #32 with real-6 and site-2
(`4c86b7c`) as `9ab3ac6`. Each time only docs/lessons.md conflicted
(read-3a's lessons are now 159 to 165); nothing in src/, tests/, r/,
standard/ or env/. A third merge, of base's docs (`2ef068f`), is
`13937ce`: main's new commits touch docs/state/ and docs/reports/ only,
so it takes the checks of a docs-only merge (the end of this section).
Before the gates, the tests of the files the merges touched ran in the
worktree on `9dd223c` (lesson 164):

```
python -m specfirst.resources hold gate -- python -m pytest -q -p no:cacheprovider \
  tests/unit/test_rounds.py tests/unit/test_progress.py tests/unit/test_schemas.py \
  tests/unit/test_ops_gate.py
243 passed in 1552.78s (0:25:52)
```

Five gates ran on clean clones, one at a time, each taking a slot of the
heavy lock itself: read-3a; read-1d, whose round record now reads an API
run in run.json (`a5de975`, `1b25784`); read-2c, whose API reader now
writes run.json; read-2b, whose record version 2 and unit hashes it
fills; read-2a, whose harness (`runs`, `pilot`) and kept dry run it
touches. The first four ran on `9dd223c`. read-2a ran on `9ab3ac6`: the
merge of main changed the method registry (two survival entries), and its
full unit suite and ruff on `9ab3ac6` are the `make test` and `make lint`
that keep the four gates of `9dd223c` (no conflict in src/ or tests/).

```
bash scripts/clean_clone_gate.sh read-3a "" 9dd223cce8a9360e8a887f1018fbb944d01e7f76
bash scripts/clean_clone_gate.sh read-1d "" 9dd223cce8a9360e8a887f1018fbb944d01e7f76
bash scripts/clean_clone_gate.sh read-2c "" 9dd223cce8a9360e8a887f1018fbb944d01e7f76
bash scripts/clean_clone_gate.sh read-2b "" 9dd223cce8a9360e8a887f1018fbb944d01e7f76
bash scripts/clean_clone_gate.sh read-2a "" 9ab3ac68fe06caa4a59ef5c7a5859fba0c8ee18c
```

| Gate | Commit | Time (UTC, slot taken to end) | Checks | Unit suite | Result | Log |
| --- | --- | --- | --- | --- | --- | --- |
| read-3a | `9dd223c` | 12-09 13:25 to 14:00 (slot 0) | 14 | 2415 passed, 77 deselected | GATE read-3a: PASS | docs/reports/read-3a.gate.log |
| read-1d | `9dd223c` | 12-09 17:47 to 18:37 (slot 0) | 10 | 2415 passed, 77 deselected | GATE read-1d: PASS | docs/reports/read-3a.read-1d.gate.log |
| read-2c | `9dd223c` | 12-10 02:21 to 02:55 (slot 1) | 18 | 2415 passed, 77 deselected | GATE read-2c: PASS | docs/reports/read-3a.read-2c.gate.log |
| read-2b | `9dd223c` | 12-10 04:12 to 04:37 (slot 0) | 15 | 2415 passed, 77 deselected | GATE read-2b: PASS (the kept dry run `R-task-65d0aae26078`: every unit, core and machine current) | docs/reports/read-3a.read-2b.gate.log |
| read-2a | `9ab3ac6` | 12-11 05:45 to 06:13 (slot 0) | 19 | 2504 passed, 96 deselected | GATE read-2a: PASS (the kept dry run `R-task-65d0aae26078`: provenance `replayed`) | docs/reports/read-3a.read-2a.gate.log |

The first run of read-2c on `9dd223c` (12-09 18:42) stopped in its `git
clone`: the wsl.exe that had started the job ended, and the clone got a
hangup (lesson 165). It was run again in a session of its own. The gates
read-3a, read-2c, read-2b and read-2a had also passed on clean clones of
`ca609e8`, the merge before read-1d, on 2026-12-09.

The gate read-3a:

```
PASS  environment          0.5 s
PASS  pins                 0.8 s
PASS  lint                 0.1 s
PASS  unit tests        1656.1 s
PASS  record 2            45.3 s
PASS  asks                 3.8 s
PASS  failures             6.0 s
PASS  provenance           5.8 s
PASS  repeats             54.5 s
PASS  budget               8.6 s
PASS  workflow             0.0 s
PASS  scratch removed      0.0 s
PASS  cache untouched      0.3 s
PASS  ASCII                0.2 s
GATE read-3a: PASS
```

From its checks (lines cut at the end are marked `...`; the log holds
them whole). A round marked `live` in a gate runs through the planted
transport: no model is called, and its dollars are the planted replies'
usage priced by the adapter.

```
fresh: record 2, reader api, 4 unit hashes, inputs docs, trace problems 0,
  31385 canaries, 0 hits, passed True
  run score: case sfrrl2uh, arm R, stage C, provenance fresh; a single run
  planted, the record without its unit hashes: found (the first record
  holds no hash of the unit mod-treatment (record version 2))
  planted, a score printed without its provenance: found (the first line
  names no provenance: case sfrrl2uh, arm R, stage C)
asked: failure None, asks logged [('trt.planned.source', 'mod-treatment'),
  ('pop.efficacy.rule', 'mod-populations'), ('ae.related.values',
  'mod-ae-emergence')], out/questions.jsonl 3 line; the scorer read the ...
  planted, the ask's log removed: found (the scorer read 0 asks, the reply
  asked 3)
a canary in an unmapped note: failure canary, 2 hits, scored False
a build that opened what it may not: failure sealed, 0 requests sent
a task folder with a file of gold: failure task_folder, 0 requests sent
  (each planted: found)
fresh: fresh
stored: stored 5e82e87752ba
replayed: replayed R-task-65d0aae26078
none: none
unknown: unknown (a record made before read-3a)
  planted, a stored run whose record says fresh: found (fresh-again:
  provenance: the ledger says {"source": "stored", ...}, the run record
  gives {"source": "fresh", "id": null})
round repeats (live): fresh 12, stored 0, failed 0, scored 12 of 12 runs,
  USD 9.36 of a cap of USD 50.00
line: arm R, stage C, reader api claude-opus-5-5 (api-1 schema), inputs
  "docs", core 57a75acf07a8, machine c3902f438359: 12 runs, 12 fresh runs
  counted; provenance fresh 12
  the set: 2 kits with 3 fresh runs or more under each of catalog, notes;
  provenance fresh 12
its replay: {'fresh': 0, 'stored': 12}; line: ...: 12 runs, 0 fresh runs
  counted; provenance stored 12
  planted, the round given again from the cache, counted as fresh: found
  (12 runs not fresh)
the example of issue #40: A against B: value: means 80.0 and 85.3: no
  difference shown (the ranges overlap); provenance fresh 24
the same, A at 18, 19, 19: A against B: value: means 74.7 and 85.3: B
  above (the ranges do not overlap); provenance fresh 24
  planted, ranges apart, a difference shown: found (B above A)
a round of 2 kits x 3 repeats under a cap of USD 3.90: 4 runs, USD 3.12;
  not started: [('sfrrl2uh', 2), ('sflnykvq', 2)]
run arm --cap: 3 charged runs of arm R, USD 2.10 spent, dearest 0.90; a
  cap of USD 3.90: starts
  planted, a cap of USD 3.80: found (USD 2.10 spent, and USD 1.80 held for
  the next run (the larger of twice the dearest run and USD 1), would
  pass the cap of USD 3.80)
  planted, the key step without REPEATS: found (job live, step 3: ...)
  planted, the round without its repeats: found (job live, step 3: ...)
```

The line "the set" and the cap of USD 3.90 are the two checks that failed
in the first run of the gate in the worktree (section "The review, pass
1"); here they pass on the clean clone.

The gate read-1d on the merge that holds the fix of its round record
(`a5de975`, `1b25784`):

```
the record of tfl-ae-summary on 5 kits: 0 problems
the same record as a sealed round with its freeze tag: 0 problems
round 001 of tfl-ae-summary (table_family): 5 train kits, 5 lines
  docs                               C C notes   none        runs   5  values 35/35  twin cells 105/105
  docs                               R C notes   stub        runs   5  values 35/35  twin cells 105/105
  docs                               S C notes   none        runs   5  values 16/35  twin cells 14/88
  extra/outputs,shells,start         R C notes   stub        runs   5  values 14/14  twin cells 105/105
  person/outputs,start               R C notes   stub        runs   5  values 30/30  twin cells 105/105
  left out: none; cost USD 0.0066
written again: exit 1 (round record: tfl-ae-summary/round-001.json exists: a round record is written once)
made again from the same runs: the same bytes
GATE read-1d: PASS
```

The gate read-2b, its kept dry run:

```
kept run R-task-65d0aae26078: record version 2, binding format 2, selection docs
  the hashes of its units, of core and of machine in binding.json are those of its record: yes
  run R-task-65d0aae26078: mod-ae-emergence: current
  run R-task-65d0aae26078: mod-populations: current
  run R-task-65d0aae26078: mod-treatment: current
  run R-task-65d0aae26078: tfl-ae-summary: current
  run R-task-65d0aae26078: core: current
  run R-task-65d0aae26078: machine: current
-- PASS kept dry run (0.2 s)
```

The gate read-2a on `9ab3ac6`, the merge that changed the method
registry; the kept dry run is checked against its task built again, and
its score names its provenance (lines cut at the end are marked `...`):

```
PASS  environment          0.5 s
PASS  pins                 1.2 s
PASS  lint                 0.1 s
PASS  unit tests        1311.4 s
PASS  kit                 18.8 s
PASS  skills               1.7 s
PASS  task                 0.2 s
PASS  oracle               0.1 s
PASS  adapter              0.0 s
PASS  budget               0.0 s
PASS  output files         1.0 s
PASS  canary scan          5.8 s
PASS  arm S               42.6 s
PASS  arm C                2.8 s
PASS  arm R, stub reader     37.9 s
PASS  arm R, kept dry run      3.9 s
PASS  scratch removed      0.1 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE read-2a: PASS

kept run R-task-65d0aae26078: arm R, reader claude-code, model claude-opus-5-5, ...
  task task-65d0aae26078, built again now: task-e05f1ba1bba0, the same on every bound part (ADR-017)
  a task that agrees with the task it read on every bound part, within budget, valid ...
  score (report only):
    case sfrrl2uh, arm R, stage C, provenance replayed R-task-65d0aae26078; a single run
    ...
    case sfrrl2uh, arm R: not every score is 100%, provenance replayed R-task-65d0aae26078; a single run
-- PASS arm R, kept dry run (3.9 s)
```

read-2a was queued on `9ab3ac6` on 12-10 behind the jobs that waited for
a slot then; a restart of the machine by Windows Update (12-10, 06:31 UTC)
ended the queue before it started, and it ran on 12-11.

After the gates, main moved three times more. Its docs (`2ef068f`, then
`93c7b87`) were merged as `13937ce` and `76f5a1c`: docs/state/ and
docs/reports/ only, no conflict outside docs/lessons.md. The checks of a
docs-only merge on `76f5a1c` found one problem: `python -m
specfirst.release check` failed, because git added ADR-038 and
CHANGELOG.md did not list it. `9372601` lists ADR-038 and the gate
read-3a in CHANGELOG.md. Then ops-1's second amendment of ADR-034
(`40d4b1d`: four slots of the heavy lock, `resources cancel`) changed
src/specfirst/resources.py, gates.py, gen/gate.py and their tests; it was
merged as `1a092ea` (parents `9372601`, track/read, and `40d4b1d`, main).
Only docs/lessons.md conflicted (read-3a's rows follow main's, 159 to
165); gates.py, CHANGELOG.md and CLAUDE.md merged by themselves. Code
changed, so the merge took the full unit suite: the gate read-3a on a
clean clone of `1a092ea`, whose first checks are ruff and the whole unit
suite, after the lesson numbers and the release check in the worktree:

```
python -m specfirst.lessons --against origin/main
lessons: 165 rows, numbered 1 to 165, and none of the new ones is on origin/main
exit 0
python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
bash scripts/clean_clone_gate.sh read-3a "" 1a092eac31f55670ad722d5cbb447805436d54e4
gate read-3a at commit 1a092eac31f55670ad722d5cbb447805436d54e4 (clean)
heavy lock /run/lock/specfirst-heavy.1.lock: taken after 105 min (slot 1, processors 4-7)
All checks passed!
2511 passed, 96 deselected in 1446.81s (0:24:06)
PASS  environment          0.6 s
PASS  pins                 2.2 s
PASS  lint                 0.1 s
PASS  unit tests        1448.3 s
PASS  record 2            37.2 s
PASS  asks                 3.6 s
PASS  failures             5.4 s
PASS  provenance           5.2 s
PASS  repeats             50.5 s
PASS  budget               8.7 s
PASS  workflow             0.0 s
PASS  scratch removed      0.0 s
PASS  cache untouched      0.2 s
PASS  ASCII                0.1 s
GATE read-3a: PASS
```

It ran on 12-11 from 06:32 to 08:47 UTC, the last 30 minutes in slot 1;
its log is docs/reports/read-3a.merge.gate.log. Its other checks print
what they printed on `9dd223c`, the round of repeats included (fresh 12,
USD 9.36 of a cap of USD 50.00, planted), with three differences: the
hash of the machine (`b688b4d9805d` for `c3902f438359`: the method
registry of `4c86b7c`), three more pinned sources in "cache untouched",
and 1462 files in the ASCII check for 1418. With no conflict in src/ or
tests/, the five gates above stand for `1a092ea`.
