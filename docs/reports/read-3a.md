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

## The amendment of K11 to K14 (`96e0b89`, `9df8431`, `b5010e9`)

The base session asked for K11 to K14 to be closed on track/read before
the owner's first live round. ADR-038's section "Amendment of read-3a
(2026-12-11)" says what changes; the base session approved it as
written for the owner (`96e0b89`). Its checks are four more checks of
the gate read-3a (18 for 14), not a new part. The plants came first
(`9df8431`, tests only), then the fix (`b5010e9`):

| Finding | What changed | Planted in |
| --- | --- | --- |
| K11: a CLI run whose decisions file is lost was counted | a CLI run's record counts the records of out/decisions.jsonl that read back (`records` beside `lines`, `outputs.records_read`); `runs.score_reasons` gives `not_read_back` when the file is missing, is not UTF-8 or holds a line that is not a JSON object; a record without the count, made before, is read as before | test_repeats.py `test_why_a_run_is_left_out` (four cases), `test_a_decisions_file_not_read_back_and_an_unpriced_model_are_named`; test_harness.py `test_a_cli_run_whose_decisions_do_not_read_back_has_no_score`; gate read-3a "read back" |
| K12: what `run arm --cap` did not see | a run of a model writes started.json before its reader starts and removes it after run.json; `runs.charged` charges such a folder at the run's budget, and reads run.json first; a run under a cap holds a lock on its folder of runs (`runs.cap_lock`, .cap-lock), so a second one there is refused; `run probe` refuses to write over a probe a model answered | test_repeats.py `test_a_run_whose_record_was_never_written_is_charged_at_its_budget`; test_harness.py `test_a_run_the_harness_did_not_finish_is_charged_at_its_budget`, `test_two_runs_under_a_cap_never_share_a_folder_of_runs`, `test_the_probe_never_writes_over_a_probe_a_model_answered`; gate "cap" |
| K13: "no price for <model>" read as `no_end` | that line gives the reason `unpriced` (`record.unpriced_line`); `runs.cap_budget` refuses the next run of a capped series while a charged run's cost is not known | test_repeats.py `test_why_a_run_is_left_out` (one case), `test_under_a_cap_a_run_whose_cost_is_not_known_stops_the_series`; test_harness.py `test_a_model_the_price_list_lacks_is_named_and_not_no_end`; gate "unpriced" |
| K14: plants missing | plants of code that was there: the fallback's bound in `api.preview`, the version check of `ledger._kept_problems`, `asks_of` in `Scorer.score` for an API run | test_api.py `test_with_the_fallback_the_bound_is_the_larger_of_the_two_requests`, `test_a_round_record_counts_the_asks_of_an_api_run`; test_ledger.py `test_a_kept_ledger_of_another_version_is_not_whole`; gate "plants" |

The plants on the code of `8facc96` (main, read-3a as merged), under
the code's slot:

```
python -m specfirst.resources hold t3b -- python -m pytest -q -p no:cacheprovider \
  --tb=line tests/unit/test_repeats.py tests/unit/test_ledger.py \
  tests/unit/test_harness.py::test_a_cli_run_whose_decisions_do_not_read_back_has_no_score \
  tests/unit/test_harness.py::test_a_run_the_harness_did_not_finish_is_charged_at_its_budget \
  tests/unit/test_harness.py::test_two_runs_under_a_cap_never_share_a_folder_of_runs \
  tests/unit/test_harness.py::test_the_probe_never_writes_over_a_probe_a_model_answered \
  tests/unit/test_harness.py::test_a_model_the_price_list_lacks_is_named_and_not_no_end \
  tests/unit/test_api.py::test_with_the_fallback_the_bound_is_the_larger_of_the_two_requests \
  tests/unit/test_api.py::test_a_round_record_counts_the_asks_of_an_api_run
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change16-not_read_back]
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change17-not_read_back]
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change18-not_read_back]
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change19-not_read_back]
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change21-unpriced]
FAILED tests/unit/test_repeats.py::test_a_decisions_file_not_read_back_and_an_unpriced_model_are_named
FAILED tests/unit/test_repeats.py::test_a_run_whose_record_was_never_written_is_charged_at_its_budget
FAILED tests/unit/test_repeats.py::test_under_a_cap_a_run_whose_cost_is_not_known_stops_the_series
FAILED tests/unit/test_harness.py::test_a_cli_run_whose_decisions_do_not_read_back_has_no_score
FAILED tests/unit/test_harness.py::test_a_run_the_harness_did_not_finish_is_charged_at_its_budget
FAILED tests/unit/test_harness.py::test_two_runs_under_a_cap_never_share_a_folder_of_runs
FAILED tests/unit/test_harness.py::test_the_probe_never_writes_over_a_probe_a_model_answered
FAILED tests/unit/test_harness.py::test_a_model_the_price_list_lacks_is_named_and_not_no_end
13 failed, 112 passed in 416.82s (0:06:56)
```

The three K14 plants pass there: they hold code that was already
there. Each fails when that code alone is changed, the file put back
byte for byte after (a script of the session, under the code's slot):

```
mutated: the fallback's bound in api.preview (K5) (src/specfirst/harness/api.py)
  tests/unit/test_api.py::test_with_the_fallback_the_bound_is_the_larger_of_the_two_requests: exit 1; 1 failed in 155.72s (0:02:35)
mutated: the version check of a kept ledger (K9) (src/specfirst/harness/ledger.py)
  tests/unit/test_ledger.py::test_a_kept_ledger_of_another_version_is_not_whole: exit 1; 1 failed in 3.75s
mutated: the asks of an API run in Scorer.score (a5de975) (src/specfirst/score/rounds.py)
  tests/unit/test_api.py::test_a_round_record_counts_the_asks_of_an_api_run: exit 1; 1 failed in 192.32s (0:03:12)
3 of 3 plants fail on their mutation; files restored
```

With the fix, the test files of the harness and of the round record:

```
python -m specfirst.resources hold t3b -- python -m pytest -q -p no:cacheprovider \
  --tb=line tests/unit/test_repeats.py tests/unit/test_ledger.py \
  tests/unit/test_harness.py tests/unit/test_api.py tests/unit/test_rounds.py \
  tests/unit/test_harness_pilot.py tests/unit/test_gates.py
306 passed in 2946.41s (0:49:06)
```

A run killed after run.json is written and before started.json is
removed is counted once, at what it cost: `runs.charged` reads run.json
first and `runs.spent` asks it once a folder (the folder R-d of
`test_a_run_whose_record_was_never_written_is_charged_at_its_budget`).
The plant fails on either way of counting it otherwise:

```
mutated: charged reads the mark before run.json (base's check 1) (src/specfirst/harness/runs.py)
  tests/unit/test_repeats.py::test_a_run_whose_record_was_never_written_is_charged_at_its_budget: exit 1; 1 failed in 6.29s
mutated: spent counts a run with both files twice (base's check 1) (src/specfirst/harness/runs.py)
  tests/unit/test_repeats.py::test_a_run_whose_record_was_never_written_is_charged_at_its_budget: exit 1; 1 failed in 4.07s
2 of 2 plants fail on their mutation; files restored
```

Each of the four new checks of the gate passes on the code as it is
and fails when a part of the fix it holds is undone: the function's
source with one change, compiled in its module and patched in for one
run of the check, no file changed (abridged; the lines of a planted
defect the check no longer finds):

```
check 'read_back' on the code as it is: pass
    cut: out/decisions.jsonl lines 23, records 22; not read back: no score (1 of 23 lines of out/decisions.jsonl are not JSON objects)
    missing: out/decisions.jsonl lines None, records None; not read back: no score (out/decisions.jsonl is missing)
  mutated score_reasons: no reason not_read_back (K11): the check fails (returned False)
        planted, the last record of out/decisions.jsonl cut short: NOT FOUND
        planted, no out/decisions.jsonl: NOT FOUND
check 'cap' on the code as it is: pass
    a run of a model stopped before its record: transcript True, run.json False, started.json {'adapter': 'claude-code', 'arm': 'R', 'budget_usd': 1.5, 'run': 'R-task-e05f1ba1bba0-r1'}; charged 1.5, spent (1.5, 1.5, 1)
  mutated _made: no mark before the reader of a model (K12): the check fails (returned False)
        planted, the stopped run's folder under a cap: NOT FOUND
  mutated charged: the mark not charged (K12): the check fails (returned False)
        planted, the stopped run's folder under a cap: NOT FOUND
  mutated _made: the mark kept after the record (K12): the check fails (returned False)
      the next run under the cap: R-task-e05f1ba1bba0-r2, adapter claude-code, provenance fresh, charged 0.00044, started.json removed False
  mutated run: no lock under a cap (K12): the check fails (returned False)
        planted, a second run under a cap while the first holds the folder: NOT FOUND
  mutated probe: a probe written over a probe a model answered (K12): the check fails (returned False)
        planted, a probe over a probe a model answered: NOT FOUND
check 'unpriced' on the code as it is: pass
  mutated score_reasons: no price read as no_end (K13): the check fails (returned False)
      a run that used claude-new-6: unpriced_models ['claude-new-6'], over_budget ['no price for claude-new-6']; reasons [('no_end', 'no price for claude-new-6')]
  mutated cap_budget: the cap blind to a run with no price (K13): the check fails (returned False)
        planted, a charged run with a model of no price, under a cap of USD 25: NOT FOUND
check 'plants' on the code as it is: pass
  mutated preview: the fallback's bound left out of api.preview (K5): the check fails (returned False)
      preview: bound USD 1.096393; with the fallback free_text USD 1.096393; the fallback's own request USD 1.104256
  mutated _kept_problems: no version check of a kept ledger (K9): the check fails (returned False)
        planted, a kept ledger of version 1: NOT FOUND
  mutated score: no asks of an API run in the round record (a5de975): the check fails (returned False)
      the round record of mod-ae-emergence from the API run: asks {'given': 0, 'gold': 1, 'hits': 0}; gold asks 1
every check passes as it is and fails on each of its mutations
```

These runs were made on the worktree before `9df8431` and `b5010e9`
were committed: the plants on the code of `8facc96` with the worktree's
test files, the fix before the last change of gate3a.py (the check
"cap" reports a missing started.json where it raised). The reviewer ran
the plants again on trees of the commits made by `git archive`: 13
failed on the src of `8facc96`, none at `b5010e9`.

## The review, pass 3: signed

The reviewer's third pass (docs/reports/read-3a.review.md, "Pass 3")
read `b5010e9` against `8facc96`. K11 to K14 are closed as pass 2
described them. A run killed after run.json is written and before
started.json is removed is counted once, at what run.json says. Each of
the four new checks of the gate fails with its fix undone. Nothing that
passed is broken. Each of the reviewer's own mutations makes its plant
fail: M1 to M3 (the fallback's bound, the ledger's version,
`Scorer.score`'s asks), M4 (the mark read before run.json), M5 (a
record made before the amendment given `not_read_back`), M7 (a shared
lock in place of an exclusive one) and M8 (`records` counted as the
lines that are not blank); the lock holds between two processes on ext4
and on drvfs.
Verdict: signed.

`b5010e9`'s message says that a record made before the amendment "is
read as before". It overstates: a record made before with no decisions
file now has the reason `not_read_back` where it had none, as the kept
isolation probe probe-task-50024a8d7ca2 shows ("out/decisions.jsonl is
missing"). The probe was left out before as `probe`; nothing scores it.

Its new findings K17 to K22 do not block. Three of them (K18 to K20)
named sentences of ADR-038's amendment that the code does not do; with
the base session's approval of a text-only correction (2026-12-11) its
items 2, 3 and 4 and its Consequences now say what the code does at
`b5010e9` (`573868d`), and the reviewer's line on that correction is in
pass 3. The code of K17 to K22 follows in a second amendment of
ADR-038, plants first; K17 (a run of a model with no result event is
charged USD 0 under a cap) and K18 (a run with a model of no price stops
a capped series until it is moved away, which takes its cost off the
cap; adding the price does not lift it) are to be closed before any
live round.

## The gates of the amendment, and the merge of main

### The gates of `b5010e9`

Five gates ran on clean clones of `b5010e9`, each taking a slot of the
heavy lock itself, in two chains (read-3a, read-2a, read-1d; read-2c,
read-2b), each gate waiting until the jobs that waited for a slot then
had one: read-3a, with its four new checks; read-2a, whose harness
(`runs`) and kept dry run the fix touches; read-2b, whose record and unit
hashes it fills; read-2c, whose API reader and ledger the plants hold;
read-1d, whose round record reads the runs. In the worktree first:

```
python -m specfirst.lessons --against origin/main
lessons: 165 rows, numbered 1 to 165, and none of the new ones is on origin/main
exit 0
python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
bash scripts/clean_clone_gate.sh read-3a "" b5010e99d4e1a5a545035453818d31cf59009aae
bash scripts/clean_clone_gate.sh read-2a "" b5010e99d4e1a5a545035453818d31cf59009aae
bash scripts/clean_clone_gate.sh read-1d "" b5010e99d4e1a5a545035453818d31cf59009aae
bash scripts/clean_clone_gate.sh read-2c "" b5010e99d4e1a5a545035453818d31cf59009aae
bash scripts/clean_clone_gate.sh read-2b "" b5010e99d4e1a5a545035453818d31cf59009aae
```

| Gate | Time (UTC, slot taken to end) | Checks | Unit suite | Result | Log |
| --- | --- | --- | --- | --- | --- |
| read-3a | 12-11 11:29 to 11:59 (slot 0) | 18 | 2529 passed, 96 deselected | GATE read-3a: PASS | docs/reports/read-3a.amend.gate.log |
| read-2c | 12-11 12:52 to 13:26 (slot 2) | 18 | 2529 passed, 96 deselected | GATE read-2c: PASS | docs/reports/read-3a.amend.read-2c.gate.log |
| read-2a | 12-11 13:29 to 14:02 (slot 2) | 19 | 2529 passed, 96 deselected | GATE read-2a: PASS (the kept dry run `R-task-65d0aae26078`: provenance `replayed`) | docs/reports/read-3a.amend.read-2a.gate.log |
| read-2b | 12-11 15:50 to 16:20 (slot 1) | 15 | 2529 passed, 96 deselected | GATE read-2b: PASS (the kept dry run: its units and core current, its machine not current, as below) | docs/reports/read-3a.amend.read-2b.gate.log |
| read-1d | 12-11 16:08 to 17:02 (slot 0) | 10 | 2529 passed, 96 deselected | GATE read-1d: PASS (round 001 of tfl-ae-summary on 5 train kits, left out: none; written once; made again, the same bytes) | docs/reports/read-3a.amend.read-1d.gate.log |

The gate read-3a:

```
PASS  environment          0.4 s
PASS  pins                 0.9 s
PASS  lint                 0.1 s
PASS  unit tests        1474.3 s
PASS  record 2            35.0 s
PASS  asks                 3.3 s
PASS  failures             4.9 s
PASS  provenance           4.6 s
PASS  repeats             41.4 s
PASS  budget               6.9 s
PASS  workflow             0.0 s
PASS  read back           12.4 s
PASS  cap                  6.0 s
PASS  unpriced             4.0 s
PASS  plants               6.1 s
PASS  scratch removed      0.0 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE read-3a: PASS
```

Its four new checks (lines cut at the end are marked `...`; the log
holds them whole):

```
whole: out/decisions.jsonl lines 23, records 23; scored
cut: out/decisions.jsonl lines 23, records 22; not read back: no score (1 of 23 lines
  of out/decisions.jsonl are not JSON objects)
missing: out/decisions.jsonl lines None, records None; not read back: no score
  (out/decisions.jsonl is missing)
  planted, the last record of out/decisions.jsonl cut short: found (...)
  planted, no out/decisions.jsonl: found (...)
a run of a model stopped before its record: transcript True, run.json False,
  started.json {'adapter': 'claude-code', 'arm': 'R', 'budget_usd': 1.5, 'run':
  'R-task-e05f1ba1bba0-r1'}; charged 1.5, spent ...
  planted, the stopped run's folder under a cap: found (refused: R-task-e05f1ba1bba0-r1
  holds a run of arm R whose cost the cap counts; ...)
the next run under the cap: R-task-e05f1ba1bba0-r2, adapter claude-code, provenance
  fresh, charged 0.00044, started.json removed True
  planted, a second run under a cap while the first holds the folder: found (refused:
  another run under a cap holds ... (its lock .cap-lock): ...)
  planted, a probe over a probe a model answered: found (refused:
  probe-task-e05f1ba1bba0 holds a probe a model answered, whose cost a cap counts: ...)
a run that used claude-new-6: unpriced_models ['claude-new-6'], over_budget ['no price
  for claude-new-6']; reasons [('unpriced', 'no price for claude-new-6')]
  planted, a charged run with a model of no price, under a cap of USD 25: found (R-b
  used claude-new-6, which has no price: what it cost is not known, so the cap cannot
  be held; ...)
preview: bound USD 1.096393; with the fallback free_text USD 1.104256; the fallback's
  own request USD 1.104256
  planted, a preview that gives the request's bound with the fallback: found (the
  request's USD 1.096393 is below the fallback's USD 1.104256)
the ledger of one API run: version 2, problems []
  planted, a kept ledger of version 1: found (a ledger of version 1, not 2)
the round record of mod-ae-emergence from the API run: asks {'given': 1, 'gold': 1,
  'hits': 1}; gold asks 1
  planted, a scorer that reads no ask of an API run: found (asks given 0 of 1)
```

The other gates print what they printed before (read-2c and read-2b on
`9dd223c`, read-2a on `9ab3ac6`), but for what the method registry of
`4c86b7c` (merged in `9ab3ac6`) changed: the hash of the machine
(`b688b4d9805d` for `c3902f438359`), and with it the hash of every
kit.yaml and the ID of every task (the kept dry run's task is now built
as `task-e05f1ba1bba0` from `task-65d0aae26078`, the same on every bound
part); three more pinned sources in "cache untouched"; and 1463 files
in the ASCII check. The hash of core is `57a75acf07a8`, as before: the
fix in `src/specfirst/harness/` is not in it. read-2b reports the kept
dry run's machine as not current, which ADR-031 reports and does not
fail:

```
kept run R-task-65d0aae26078: record version 2, binding format 2, selection docs
  the hashes of its units, of core and of machine in binding.json are those of its record: yes
  run R-task-65d0aae26078: mod-ae-emergence: current
  run R-task-65d0aae26078: mod-populations: current
  run R-task-65d0aae26078: mod-treatment: current
  run R-task-65d0aae26078: tfl-ae-summary: current
  run R-task-65d0aae26078: core: current
  run R-task-65d0aae26078: machine: not current (older code)
-- PASS kept dry run (0.2 s)
```

### The merge of main `c3ecbfc`

While the gates ran, main moved by code twice: catalog-4a (`a9f80b1`:
the draft version 4 of the standard, compile and machine, no harness
code), then base's docs and BACKLOG records (`8f37da8`), then the score
track's read-1b and read-1c (`377713d`: the output identity, the plan as
a score, the parts of an output, ADR-033; `src/specfirst/score/`,
`src/specfirst/harness/pilot.py`, gates.py and their tests) and base's
SME records (`c3ecbfc`). It was
merged as `d79b15f` (parents `573868d`, track/read, and `c3ecbfc`,
main), with no conflict: gates.py and CHANGELOG.md merged by
themselves; track/read adds no lesson in this part, so no row is
renumbered (the plants run in the worktree before their commits repeat
lesson 28, the amendment's sentences the code did not do lesson 176).
Code changed, the harness's pilot and the scorer of a build among it,
so the merge took the gate read-3a on a clean clone, whose first checks
are ruff and the whole unit suite, after the lesson numbers and the
release check in the worktree:

```
python -m specfirst.lessons --against origin/main
lessons: 179 rows, numbered 1 to 179, and none of the new ones is on origin/main
exit 0
python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
bash scripts/clean_clone_gate.sh read-3a "" d79b15f42ccf109a36ab8a276e302bbc6f5fe1ed
gate read-3a at commit d79b15f42ccf109a36ab8a276e302bbc6f5fe1ed (clean)
heavy lock /run/lock/specfirst-heavy.2.lock: taken after 9 min (slot 2, processors 8-11)
All checks passed!
2761 passed, 96 deselected in 1742.77s (0:29:02)
PASS  environment          0.6 s
PASS  pins                 1.0 s
PASS  lint                 0.1 s
PASS  unit tests        1744.5 s
PASS  record 2            47.0 s
PASS  asks                 4.4 s
PASS  failures             5.9 s
PASS  provenance           5.7 s
PASS  repeats             54.2 s
PASS  budget               7.8 s
PASS  workflow             0.0 s
PASS  read back           13.5 s
PASS  cap                  6.2 s
PASS  unpriced             4.0 s
PASS  plants               6.1 s
PASS  scratch removed      0.0 s
PASS  cache untouched      0.2 s
PASS  ASCII                0.1 s
GATE read-3a: PASS
```

It ran on 12-11 from 16:31 to 17:06 UTC in slot 2, beside read-1d of
`b5010e9` in slot 0; its log is docs/reports/read-3a.amend.merge.gate.log.
Its checks print what they printed on `b5010e9`, the four new ones and
the round of repeats included (fresh 12, USD 9.36 of a cap of USD 50.00,
planted), with two differences: the hash of the compiler and the
machine (`48096b13f2dc` for `b688b4d9805d`: catalog-4a changed
`src/specfirst/compile/` and `src/specfirst/machine/`), and 1744 files
in the ASCII check for 1463. With
no conflict in src/ or tests/ and the unit suite of the merge passed (2761
tests), the gates of `b5010e9` above stand for `d79b15f`.

### The merge of main `cf80a27`

Main moved by code once more: the ops track's K2 of its review pass 5
(`cf80a27`: the memory a test plants for a process it starts;
`src/specfirst/resources.py`, `tests/conftest.py`,
`tests/unit/test_clean_clone.py`, `tests/unit/test_resources.py`,
ADR-034's amendment, one lesson row changed in place). It was merged as
`0374b08` (parents `fb1e655`, track/read, and `cf80a27`, main), with no
conflict and nothing resolved outside docs; the lesson rows stay 179, so
none is renumbered. The merge took the gate read-3a on a clean clone
again, after the lesson numbers and the release check in the worktree:

```
python -m specfirst.lessons --against origin/main
lessons: 179 rows, numbered 1 to 179, and none of the new ones is on origin/main
exit 0
python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
bash scripts/clean_clone_gate.sh read-3a "" 0374b08a6d4c483a7866f613dc11151ca4e8bdb4
gate read-3a at commit 0374b08a6d4c483a7866f613dc11151ca4e8bdb4 (clean)
heavy lock /run/lock/specfirst-heavy.lock: taken after 42 min (slot 0, processors 0-3)
All checks passed!
2765 passed, 96 deselected in 2120.35s (0:35:20)
PASS  environment          0.7 s
PASS  pins                 1.3 s
PASS  lint                 0.1 s
PASS  unit tests        2122.2 s
PASS  record 2            49.8 s
PASS  asks                 4.1 s
PASS  failures             5.3 s
PASS  provenance           5.1 s
PASS  repeats             47.9 s
PASS  budget               7.9 s
PASS  workflow             0.0 s
PASS  read back           11.3 s
PASS  cap                  4.9 s
PASS  unpriced             3.7 s
PASS  plants               6.1 s
PASS  scratch removed      0.0 s
PASS  cache untouched      0.2 s
PASS  ASCII                0.0 s
GATE read-3a: PASS
```

It ran on 12-11 from 19:41 to 21:08 UTC in slot 0 (42 minutes of wait
for a slot); its log is docs/reports/read-3a.amend.merge2.gate.log.
Beside the folders, pids and times of the run, its log differs from
that of `d79b15f` in two lines only: 2765 unit tests for 2761 (four more, from
ops-1's K2), and 1750 files in the ASCII check for 1744. The hash of
the compiler and the machine is that of `d79b15f`. This is the gate of
the tip merged into main.

## The second amendment of K17 to K22, and item 4 (`6725a31` to `3200620`)

The review's third pass left K17 to K22 open, none blocking; K17 and
K18 had to be closed before any live round. ADR-038's section "Second
amendment of read-3a (2026-12-11)" says what changes. The base session
approved it for the owner with two edits (item 1: a run with no result
event and no `budget.usd` has a cost that is not known, so a capped
series stops; item 2: "at the `record.PRICES` of the checkout that
charges it") and the round-record sentences at the end of item 5
(`6725a31`). It then approved item 4 widened to the canary scan and a
kept run's binding, with two sentences of its own and the BACKLOG
record `i40.canary-escapes` (`bff373b`, `3200620`). The gate read-3a
keeps 18 checks; read back, cap and unpriced hold the new plants, each
with an in-process mutation of its fix. Plants came first each time:

| Finding | What changed | Planted in |
| --- | --- | --- |
| K17: a CLI run with no result event charged USD 0 | `runs._cost_now` charges a CLI run with no result event (`runs._no_result`) the largest of `cost.usd`, its transcript's cost (`record.transcript_tokens`: each message once by id, cache writes at the one-hour price) and `budget.usd`; with no `budget.usd` its cost is not known and a capped series stops; `repeats.no_record` lists a folder with started.json and no run.json as left out, `no_record` | test_repeats.py `test_a_cli_run_with_no_result_event_is_charged_the_most_it_could_have_cost`, `test_a_cli_run_with_no_result_event_and_no_budget_stops_a_capped_series`, `test_a_folder_with_a_mark_and_no_record_is_listed_as_left_out`; gate "cap" |
| K18: a price added later did not lift the stop | a record that named a model with no price is priced again from `cost.tokens_by_model` once each of those models has a price, never less than `cost.usd`; the refusal names "add the price" only when a model has no price, and says that moving the run away takes its whole cost off the cap | test_repeats.py `test_a_price_added_after_the_run_lifts_the_stop_and_charges_the_whole_cost`; gate "cap" |
| K19: `unpriced` before `no_end` | `runs._budget_reasons` puts every `no_end` first | test_repeats.py `test_why_a_run_is_left_out` (two cases); gate "unpriced" |
| K20: words | record.py's docstring: `records` and `key_problems` in every record of `runs.run` | (words) |
| K21: `str.splitlines` on a run's JSON lines | `outputs.split_lines` (at "\n" only, a trailing "\r" dropped) in `outputs`, `runs`, `pilot`, `canary` and `binding` | test_harness.py `test_a_line_with_a_unicode_line_separator_in_a_string_reads_back_whole`, `test_a_transcript_line_with_a_unicode_line_separator_is_one_event`; gate "read back" |
| K22: a CLI run with a key not asked or twice was scored | `key_problems` in the record; `runs.score_reasons` gives `keys` for a CLI run of arm R | test_repeats.py `test_why_a_run_is_left_out` (one case); test_harness.py `test_a_cli_run_whose_decisions_name_a_key_not_asked_or_twice_has_no_score`; gate "read back" |
| Item 4: the canary scan | every file read as raw text and decoded as JSON, whole and line by line (`canary.strings_of`); a kept run's binding reads whole lines | test_canary_lines.py (six tests, one a guard); gate "read back" |

Before the fix, for the base session's question on the round record,
on the code of `c1ee7b5` and again on `b80a769` (rounds.py is the
rounds track's and unchanged), and the canary scan of a quote with
U+2028 and of a JSON file over several lines (scripts roundcheck.py,
canarycheck.py, canarycheck2.py, on trees from `git archive`):

```
== on the code of c1ee7b5
-- roundcheck.py
key problem only -> invalid_output
R-x alone -> RoundError: <tmp>/runs/R-x: holds no run (run.json) and no folder of one
folder of runs -> ['R-ok']
-- canarycheck.py
transcript plain -> 1 hits
files plain -> 1 hits
transcript u2028 -> 0 hits
files u2028 -> 0 hits
-- canarycheck2.py
pretty json -> 0 hits
one-line json -> 1 hits
== on the code of b80a769
-- roundcheck.py
key problem only -> invalid_output
R-x alone -> RoundError: <tmp>/runs/R-x: holds no run (run.json) and no folder of one
folder of runs -> ['R-ok']
-- canarycheck.py
transcript plain -> 1 hits
files plain -> 1 hits
transcript u2028 -> 1 hits
files u2028 -> 1 hits
-- canarycheck2.py
pretty json -> 1 hits
one-line json -> 1 hits
```

So `round record` files a CLI run whose only problem is a key as
`invalid_output`, refuses a folder with started.json and no run.json
given alone, and passes over one inside a folder of runs. Item 5 says
that the rounds track takes `keys` and `no_record`, and that until then
no round record is written from a run made after the amendment; no code
holds that rule yet (docs/reader-api.md says so).

The plants of `7db6981` in the worktree on the code of `c1ee7b5`, under
the code's slot (plants3.log):

```
python -m specfirst.resources hold read-plants3 -- python -m pytest -q -p no:cacheprovider \
  tests/unit/test_repeats.py tests/unit/test_harness.py --tb=short -rf \
  -k 'no_result_event or mark_and_no_record or price_added_after or why_a_run_is_left_out
      or unicode_line_separator or key_not_asked_or_twice'
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change23-no_end]
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change24-no_end]
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change25-keys]
FAILED tests/unit/test_repeats.py::test_a_cli_run_with_no_result_event_is_charged_the_most_it_could_have_cost
FAILED tests/unit/test_repeats.py::test_a_folder_with_a_mark_and_no_record_is_listed_as_left_out
FAILED tests/unit/test_repeats.py::test_a_price_added_after_the_run_lifts_the_stop_and_charges_the_whole_cost
FAILED tests/unit/test_harness.py::test_a_line_with_a_unicode_line_separator_in_a_string_reads_back_whole
FAILED tests/unit/test_harness.py::test_a_transcript_line_with_a_unicode_line_separator_is_one_event
FAILED tests/unit/test_harness.py::test_a_cli_run_whose_decisions_name_a_key_not_asked_or_twice_has_no_score
9 failed, 24 passed, 71 deselected in 158.72s (0:02:38)
```

The tenth plant (no `budget.usd`, base's edit to item 1) and the canary
plants, on trees from `git archive` (r5logs.log):

```
== the plants of 7db6981 (test_repeats.py) on the code of c1ee7b5
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change23-no_end]
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change24-no_end]
FAILED tests/unit/test_repeats.py::test_why_a_run_is_left_out[change25-keys]
FAILED tests/unit/test_repeats.py::test_a_cli_run_with_no_result_event_is_charged_the_most_it_could_have_cost
FAILED tests/unit/test_repeats.py::test_a_cli_run_with_no_result_event_and_no_budget_stops_a_capped_series
FAILED tests/unit/test_repeats.py::test_a_folder_with_a_mark_and_no_record_is_listed_as_left_out
FAILED tests/unit/test_repeats.py::test_a_price_added_after_the_run_lifts_the_stop_and_charges_the_whole_cost
7 failed, 42 passed in 0.61s
== the plants of test_canary_lines.py (as at 3200620) on the code of 3b2d079
FAILED tests/unit/test_canary_lines.py::test_a_canary_in_a_transcript_event_with_a_line_separator_is_found
FAILED tests/unit/test_canary_lines.py::test_a_canary_in_an_output_line_with_a_line_separator_is_found
FAILED tests/unit/test_canary_lines.py::test_a_canary_in_a_json_file_written_over_several_lines_is_found
FAILED tests/unit/test_canary_lines.py::test_a_kept_form_of_a_line_with_a_line_separator_is_one_record
FAILED tests/unit/test_canary_lines.py::test_a_write_in_a_transcript_event_with_a_line_separator_is_replayed
5 failed, 1 passed in 0.54s
```

The one that passed is the guard: a file that is not JSON, and a
transcript line that is not JSON, still give their hit from the raw
text.

Three clean-clone gates of `3200620` passed before review pass 4's
fixes: read-3a (18 of 18, 2782 unit tests), read-2a (19 of 19; its
check "arm R, kept dry run": "canary scan clean against the canaries
of the kit written now: yes") and read-2c (18 of 18). Read-2b and
read-1d of `3200620` were stopped (exit 143) once the fixes below were
due; their gates follow on `481b4b1` (below).

## The review, pass 4: signed; K23 to K27, and K28 open

The reviewer's fourth pass (docs/reports/read-3a.review.md, "Pass 4")
read `3200620` against `c1ee7b5`: K17 to K22 are closed as pass 3
described them, and item 4 holds for its plants. Verdict: signed. Its
new findings, none blocking, were closed on track/read before the
merge, plants first, because K23 and K27 made the leak check fail open
where it had not; the reviewer signed each fix in a subsection of pass 4
("The fixes of K23 to K26 at ac6af25", "The fix of K27 at b80a769"):

| Finding | What changed | Planted in |
| --- | --- | --- |
| K23: the scan of item 4 missed hits the scan before it found | at `ac6af25` a transcript line was read as raw text always (`canary.event_strings`), which `481b4b1` takes back (below); the lines of a file and the pieces of a transcript line are split at line feeds and at every boundary `str.splitlines` knows (`canary._pieces`), each decoded; the decoder's RecursionError leaves a text to its raw text (`canary._decoded`) | test_canary_lines.py `test_records_on_lines_split_another_way_still_decode_line_by_line`, `test_a_canary_in_the_raw_json_of_a_transcript_event_is_found`, `test_a_file_nested_too_deep_to_decode_is_scanned_as_raw_text`; gate "read back" |
| K24: two crashes of new code | `record.transcript_tokens` passes over a line that decodes to something other than an object; `repeats.no_record` lists a folder whose started.json is cut short | test_repeats.py `test_a_transcript_line_that_is_json_but_not_an_object_is_passed_over`, `test_a_mark_cut_short_is_still_listed_as_no_record` |
| K25: no plant of the floor at `cost.usd` | the floor is `runs._repriced` | test_repeats.py `test_a_run_priced_again_is_never_charged_less_than_its_recorded_cost`; gate "cap" |
| K26: words | canary.py's and record.py's docstrings; docs/reader-api.md: no code holds item 5's rule yet; `ac6af25`'s message gives the counts `7db6981`'s message got wrong (23 cases of `test_why_a_run_is_left_out` before it, not 24; its transcript plant holds U+2028 and U+2029, not U+0085). ADR-038 is unchanged | (words) |
| K27: a line the decoder takes, nested deeper than the recursion limit, gave no hit at `ac6af25` | `canary.json_strings` walks with a stack of its own, in the order the strings stand; `_decoded` catches RecursionError around `json.loads` only | test_canary_lines.py `test_a_canary_in_a_document_nested_deeper_than_the_recursion_limit_is_found`; gate "read back" |

The plants of `b074014` on trees from `git archive` (plants4.log): on
the code of `3200620`, the three K23 plants and the two K24 plants fail
and K25's passes, as code already there; on the code of `c1ee7b5` the
three K23 plants pass (the scan before item 4 found each hit); with the
floor removed from `runs._cost_now` (mutation MA), K25's fails:

```
== the six new plants on the code of 3200620
FAILED tests/unit/test_canary_lines.py::test_records_on_lines_split_another_way_still_decode_line_by_line
FAILED tests/unit/test_canary_lines.py::test_a_canary_in_the_raw_json_of_a_transcript_event_is_found
FAILED tests/unit/test_repeats.py::test_a_transcript_line_that_is_json_but_not_an_object_is_passed_over
FAILED tests/unit/test_repeats.py::test_a_mark_cut_short_is_still_listed_as_no_record
4 failed, 2 passed in 6.68s
== the K23 plants on the code of c1ee7b5 (the scan before item 4)
3 passed, 6 deselected in 0.74s
== the K25 plant on 3200620 with mutation MA
<tmp>/mut/tests/unit/test_repeats.py:443: AssertionError: assert 0.02 == 3.0
1 failed, 51 deselected in 0.99s
```

In that run the deep-file plant was 5000 levels deep, and the decoder
of Python 3.12 takes 5000 levels, so it passed on `3200620`; at 100000
levels, as committed, it fails there and passes on `c1ee7b5`
(deep4.log):

```
3.12.3 recursion limit 1000
== the deep-file plant (depth 100000) on the code of 3200620
/usr/lib/python3.12/json/decoder.py:353: RecursionError: maximum recursion depth exceeded while decoding a JSON array from a unicode string
1 failed, 8 deselected in 0.81s
== the deep-file plant (depth 100000) on the code of c1ee7b5
1 passed, 8 deselected in 1.44s
```

The plant of `afd35e3` (plants5.log):

```
== the K27 plant on the code of ac6af25
<tmp>/ac6af25/tests/unit/test_canary_lines.py:136: assert [] == [Canary(text=...ons.jsonl:3')]
1 failed, 9 deselected in 0.59s
== the K27 plant on the code of 3200620
<tmp>/3200620/src/specfirst/harness/canary.py:200: RecursionError: maximum recursion depth exceeded
1 failed, 9 deselected in 50.69s
== the K27 plant on the code of c1ee7b5
<tmp>/c1ee7b5/src/specfirst/harness/canary.py:192: RecursionError: maximum recursion depth exceeded
1 failed, 9 deselected in 47.21s
```

On `b80a769`, in the worktree (light6.log): ruff, the two plant files,
and the two parts of the gate that build no kit, run directly:

```
== ruff
All checks passed!
== pytest (plants)
62 passed in 5.75s
== _canary_scan
a canary holding a quote: hits in the transcript event with U+2028 1, the raw JSON of a transcript event 1, out/decisions.jsonl 1, notes.json 1, plain.json 1, split.jsonl 1, deep.json 1, deep-line.json 1
  planted, str.splitlines for outputs.split_lines: found (hits [0, 1, 0, 1, 1, 1, 1, 1])
  planted, a scan that decodes no JSON file whole: found (hits [1, 1, 1, 0, 1, 1, 1, 0])
  planted, a scan that leaves out the raw text: found (hits [1, 1, 1, 1, 0, 1, 0, 1])
  planted, a scan of a transcript line that leaves out its raw text: found (hits [1, 0, 1, 1, 1, 1, 1, 1])
  planted, a scan that splits lines at line feeds only: found (hits [1, 1, 1, 1, 1, 0, 1, 1])
  planted, a decoder that lets RecursionError through: found (hits [1, 1, 1, 1, 1, 1, 'RecursionError', 1])
  planted, a walk that recurses, its RecursionError caught: found (hits [1, 1, 1, 1, 1, 1, 1, 0])
== _canary_scan: PASS
== _priced_later
a run that used claude-new-6, USD 0.2 known: R-later used claude-new-6, which has no price: what it cost is not known, so the cap cannot be held; add the price to specfirst.harness.record.PRICES, or move the run away, which takes its whole cost off the cap
its price added: unpriced [], charged 2.2 (USD 2.2 in all), refused None
a run of cost.usd 3.0 whose tokens by model now price at USD 0.02: charged 3.0
  planted, a record.priced that prices nothing: found (charged 0.2, not USD 2.2)
  planted, a runs._repriced with no floor at cost.usd: found (charged 0.02, not USD 3.0)
== _priced_later: PASS
order: 5000 of 5000 values give the same strings in the same order
```

The reviewer's own probes (scripts in the session's scratch folder,
named in the review): on 4000 random texts, each scanned as a file and
as a transcript, `b80a769` finds every hit `c1ee7b5` found and raises on
none; 20000 random values and 129 values nested 1 to 899 deep walk to
the same strings in the same order as the recursive walk.

K28, open (the base session, 2026-12-12: it does not hold the merge):
the canary scan fails open on a JSON text nested deeper than the
decoder takes (about 10,000 levels; 9994 in the reviewer's probe): it
is read as raw text only, so a canary holding a quote at its bottom is
missed, where `c1ee7b5` stopped with RecursionError; fixed before any
live round (a run with such a text has no score; the limit goes into
standard/BACKLOG.yaml).

## The gate read-2a on `b80a769`: a false positive, and `481b4b1`

The clean-clone gate read-2a on `b80a769` failed two checks (2789 unit
tests passed). Its log was cleared from build/gates/read-2a/clone/ when
the next read-2a started; the job kept the gate's whole output
(cc26-read-2a.out, in the session's scratch folder):

```
bash scripts/clean_clone_gate.sh read-2a "" b80a76929fc1c1ea605a5e6c0294c8a9c0f629c0
a transcript of 137 events with every file of the task, the oracle's answers, the records of a reader that reads gold right and their statements: 2 canaries, e.g. transcript:17: holds 'y Displays\", output Out14-3-1-1, without its rows of related fatal ev' (from store:calls/catalog-2c-readback-1.request.json:82)
-- FAIL canary scan (9.6 s)
kept run R-task-65d0aae26078: arm R, reader claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  transcript:22: holds 'y Displays\", output Out14-3-1-1, without its rows of related fatal ev' (from store:calls/catalog-2c-readback-1.request.json:82)
  transcript:28: holds 'y Displays\", output Out14-3-1-1, without its rows of related fatal ev' (from store:calls/catalog-2c-readback-1.request.json:82)
  a task that agrees with the task it read on every bound part, within budget, valid output files that are the run's own, canary scan clean against the canaries of the kit written now: NO
-- FAIL arm R, kept dry run (6.2 s)
GATE read-2a: FAIL
```

Transcript lines 22 and 28 of the kept dry run are the tool results of
its Reads of `<task>\knowledge\tfl-ae-summary\SKILL.md` and
`<task>\inputs\house\STANDARD.md`; the sentence they and the store hold
is the house standard's "The rows and their order are those of the ARS
example "Common Safety Displays", output Out14-3-1-1, without its rows
of related fatal events ...". The canary was drawn from the store's raw
JSON, so its quote stays escaped; since `ac6af25` the scan read the raw
JSON of every transcript line, which escapes the task's own text the
same way. Not a leak, and no gold quote. As the base session had
ordered for a hit in a kept run, the session stopped (no commit, no gate
changed, no run made again) and reported; the remaining gates of
`b80a769` were stopped while they waited for a slot. The base session
approved the fix for the owner (2026-12-12): a transcript line that
decodes is read by its decoded strings again, as at `c1ee7b5` and
`3200620`; a piece of it that `str.splitlines` breaks off is read by its
decoded strings, or its raw text when it does not decode; a line that
does not decode is read as raw text; workspace files keep their raw
scan. Item 4's sentence now reads, in the base session's words: "Every
file of a workspace is still scanned as raw text too, and a file that
does not decode as JSON is scanned as before; a transcript line that
decodes is scanned by its decoded strings, and a piece of it that does
not decode by its raw text." The root cause, a canary drawn from raw
JSON keeps its escapes, so the allow list misses a sentence of the task
that holds a quote, is standard/BACKLOG.yaml `i40.canary-forms`, done
with K28 before any live round.

The plants of `17a73b4`: an honest transcript line against a canary
drawn with JSON escapes gives no hit; and a guard that rewrites the
scan of `c1ee7b5` in the test and holds the scan to it on 400 texts
drawn with `random.Random(40)` (JSON records, raw words and broken
records, joined at every line boundary `str.splitlines` knows), each
scanned as a transcript and as a file: every canary the old scan finds,
the scan finds. On trees from `git archive` (plants8.log):

```
== the two new tests on the code of b80a769
FAILED tests/unit/test_canary_lines.py::test_an_honest_transcript_line_gives_no_hit_of_a_canary_drawn_with_json_escapes
1 failed, 1 passed, 10 deselected in 0.96s
== the two new tests on the code of 3200620
FAILED tests/unit/test_canary_lines.py::test_every_hit_the_scan_before_item_4_found_is_still_found
1 failed, 1 passed, 10 deselected in 0.70s
== the two new tests on the code of c1ee7b5
2 passed, 10 deselected in 0.99s
```

On `481b4b1`, in the worktree (light9.log):

```
== ruff
All checks passed!
== pytest (plants, backlog)
64 passed in 6.06s
1 passed, 16 deselected in 2.72s
== _canary_scan
a canary holding a quote: hits in the transcript event with U+2028 1, the raw JSON of a transcript event 1, an honest transcript line, against a canary drawn with JSON escapes 0, out/decisions.jsonl 1, notes.json 1, plain.json 1, split.jsonl 1, deep.json 1, deep-line.json 1
  planted, str.splitlines for outputs.split_lines: found (hits [0, 1, 0, 0, 1, 1, 1, 1, 1])
  planted, a scan that decodes no JSON file whole: found (hits [1, 1, 0, 1, 0, 1, 1, 1, 0])
  planted, a scan that leaves out the raw text: found (hits [1, 1, 0, 1, 1, 0, 1, 0, 1])
  planted, a transcript scan that reads no piece of a line that does not decode: found (hits [1, 0, 0, 1, 1, 1, 1, 1, 1])
  planted, a transcript scan that reads every line raw too, as at ac6af25: found (hits [1, 1, 1, 1, 1, 1, 1, 1, 1])
  planted, a scan that splits lines at line feeds only: found (hits [1, 1, 0, 1, 1, 1, 0, 1, 1])
  planted, a decoder that lets RecursionError through: found (hits [1, 1, 0, 1, 1, 1, 1, 'RecursionError', 1])
  planted, a walk that recurses, its RecursionError caught: found (hits [1, 1, 0, 1, 1, 1, 1, 1, 0])
== _canary_scan: PASS
== _priced_later: PASS
```

The reviewer checked `b80a769..481b4b1` in a third subsection of pass 4
("The fix of read-2a's canary at 481b4b1"): `481b4b1` misses no hit
that `c1ee7b5` or `3200620` found, in transcripts or in files, and finds
none that `b80a769` did not (8000 random scans); K23's case of the raw
JSON of an event broken by U+2028 is still found; the honest-line plant
is real, and on the kept dry run `b80a769` hits transcript:22 and :28
where `481b4b1` gives no hit. Verdict: signed. Its new findings do not
block and go with K28 and `i40.canary-forms`, before any live round:
K29, the false positive is narrowed, not gone (the house sentence still
gives the store's escaped canary in a transcript line that
`str.splitlines` breaks, in one that does not decode, and in a workspace
JSON file that quotes it, as at `c1ee7b5`, fail-closed), so canary.py's
docstring and the description of "read back" say too much; K30, the
gate's canary part has no plant of a transcript line that does not
decode. The base session deferred both to the K28 change (2026-12-12):
K29 is fail-closed, so its cases may refuse an honest run but hide no
leak. With that change the words for the two texts, the reason of
`i40.canary-forms` with the three cases, and K30's plant go to it
first. A live round needs K17, K18, K28, K29 and K30 on main.

## The gates of `481b4b1`

Five gates ran on clean clones of `481b4b1`, each taking a slot of the
heavy lock itself, at most four jobs of the session at once: read-3a,
whose read back check holds the canary part; read-2a, whose canary scan
check and kept dry run the scan reads; read-2c, whose API runs and kept
round the scan reads; read-2b, whose leak proofs read it; read-1d, whose
round record reads the runs. The slots were held by other tracks' jobs
when they were queued; each gate waited for one after its clone. In the
worktree first:

```
python -m specfirst.lessons --against origin/main
lessons: 182 rows, numbered 1 to 182, and none of the new ones is on origin/main
exit 0
python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
bash scripts/clean_clone_gate.sh read-3a "" 481b4b19653b8ac4366c4a1d717fcba01238c1c1
bash scripts/clean_clone_gate.sh read-2a "" 481b4b19653b8ac4366c4a1d717fcba01238c1c1
bash scripts/clean_clone_gate.sh read-2c "" 481b4b19653b8ac4366c4a1d717fcba01238c1c1
bash scripts/clean_clone_gate.sh read-2b "" 481b4b19653b8ac4366c4a1d717fcba01238c1c1
bash scripts/clean_clone_gate.sh read-1d "" 481b4b19653b8ac4366c4a1d717fcba01238c1c1
```

| Gate | Queued to end (UTC, 12-12) | Slot, wait | Checks | Unit suite | Result | Log |
| --- | --- | --- | --- | --- | --- | --- |
| read-2c | 03:38 to 05:04 | slot 1, 43 min | 18 | 2791 passed, 96 deselected | GATE read-2c: PASS (the kept round 6.json: 5 of 5 outputs byte-identical, its failed run kept as a failure, nothing sent) | docs/reports/read-3a.amend2.read-2c.gate.log |
| read-2b | 03:38 to 06:09 | slot 0, 110 min | 15 | 2791 passed, 96 deselected | GATE read-2b: PASS (the kept dry run: its units and core current, its machine not current, older code) | docs/reports/read-3a.amend2.read-2b.gate.log |
| read-1d | 05:05 to 06:30 | slot 1, 30 min | 10 | 2791 passed, 96 deselected | GATE read-1d: PASS (round 001 of tfl-ae-summary on 5 train kits, left out: none; made again, the same bytes) | docs/reports/read-3a.amend2.read-1d.gate.log |
| read-3a | 03:38 to 06:42 | slot 0, 140 min | 18 | 2791 passed, 96 deselected | GATE read-3a: PASS | docs/reports/read-3a.amend2.gate.log |
| read-2a | 03:38 to 06:42 | slot 2, 141 min | 19 | 2791 passed, 96 deselected | GATE read-2a: PASS (the kept dry run `R-task-65d0aae26078`: provenance `replayed`, canary scan clean) | docs/reports/read-3a.amend2.read-2a.gate.log |

The gate read-2a, its canary scan and its kept dry run (cut at the end
of a line, as `...`; the log holds them whole):

```
a transcript of 137 events with every file of the task, the oracle's answers, the records of a reader that reads gold right and their statements: no canary
-- PASS canary scan (5.7 s)
kept run R-task-65d0aae26078: arm R, reader claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  a task that agrees with the task it read on every bound part, within budget, valid output files that are the run's own, canary scan clean against the canaries of the kit written now: yes
-- PASS arm R, kept dry run (3.6 s)
GATE read-2a: PASS
```

The gate read-3a, read back's canary part:

```
a canary holding a quote: hits in the transcript event with U+2028 1, the raw JSON of a transcript event 1, an honest transcript line, against a canary drawn with JSON escapes 0, out/decisions.jsonl 1, notes.json 1, plain.json 1, split.jsonl 1, deep.json 1, deep-line.json 1
  planted, a transcript scan that reads no piece of a line that does not decode: found (hits [1, 0, 0, 1, 1, 1, 1, 1, 1])
  planted, a transcript scan that reads every line raw too, as at ac6af25: found (hits [1, 1, 1, 1, 1, 1, 1, 1, 1])
-- PASS read back (21.7 s)
GATE read-3a: PASS
```

The gate read-2c on the reverted scan, as the base session asked: every
API run scans its transcript and output files (`api.py`), and a hit
fails the run as `canary`; the kept round gives its outputs byte for
byte, and its one failed run is the cache miss of an answer that failed
live:

```
failed: sfphbktr-notes-r0: cache_miss (no score)
kept round: 6.json: 5 of 5 outputs byte-identical, 1 failed runs kept as failures, nothing sent
GATE read-2c: PASS
```

Model use: none; spend: USD 0. The round of repeats of the gate read-3a
prints what it printed before (fresh 12, USD 9.36 of a cap of USD 50.00,
planted).

## K28 to K35 and i40.canary-forms (`be69d70` to `2ffd775`)

The base session approved points 1, 3, 4, 5 and 7 of the proposal for
the owner (2026-12-12), with three edits:

- K28 is a RecursionError anywhere in decoding a text, in `json.loads`
  or in the walk of what it gives, with a plant between the two limits
  (5,000 levels, deeper than Python's recursion limit and within the C
  decoder's);
- the canary part of the gate read-3a writes each canary only decoding
  may find with its quotes as `"`, and each of the four mutations
  it had stopped seeing fails it again;
- this report says how many of the canaries the new drawing drops are
  still covered.

The plants came first (`be69d70`, `8cdcbca`, tests only), then the
change (`67cfc6c`). Its count of the dropped canaries showed a hole, and
the base session narrowed the drop (plants `ee4b4ab`, change `a6f8f27`).
Review pass 5 found K31 to K35; the base session chose rule (3) for the
owner (plants `180bef2`, change `551194d`). Review pass 6 signed it and
found K36 to K38, fixed before the merge (plants `abd3d9b`, change
`8f6bd53`). Review pass 7 did not sign that and found K39 to K42; the
base session chose fix A for the owner (plants `c7e1a69`, change
`7333da0`). Review pass 8 did not sign that and found K43 to K47; the
base session chose fix D (plants `9ab3285`, change `4a0b4e7`). Review
pass 9 did not sign that and found K48 to K53; the base session chose Q
with the answer forms (plants and change `144a658`, then main merged as
`1080b4d`). Review pass 10 signed that and found K54 to K58, none
blocking under rule 2; K58 broke make test and was fixed (`6b6d911`).
Review pass 11 signed the fix and found K59 to K61, words of the new
backlog records, fixed in `2ffd775`.

### What changed

- K28 (`canary._decode`): a RecursionError, in `json.loads` or in the
  walk, makes the text one the scan cannot read whole. The scan reads
  its raw text and reports, at that line or file, "nested deeper than
  the JSON decoder goes: not read whole". A CLI run gets no score under
  the reason `canary`, in words of its own ("a text the canary scan
  cannot read whole (nested deeper than the decoder goes)"); an API run
  fails as `canary`. No new reason code. No reader of a run stops on
  such a line: the adapter's stream, `runs.transcript_events` and
  `runs.tool_writes`, `binding.replay` and `record.transcript_tokens`
  pass over it; a line of out/decisions.jsonl that deep does not read
  back ("not JSON (nested deeper than the decoder goes)"); an API answer
  that deep fails as `invalid_output`, and neither its HTTP body
  (`api.classify`) nor a cached answer (`api.replayed_files`, an
  `ApiError`) raises past them. standard/BACKLOG.yaml: i40.canary-depth
  (open), the limit.
- i40.canary-forms, as built at `a6f8f27`:
  - a line of a JSON source (a file that decodes whole, or whose every
    non-blank line decodes) gives its raw pieces and the pieces of each
    of its strings decoded; other sources are drawn as before;
  - the allow list is compared raw and on the decoded strings of every
    JSON string of an allowed text;
  - a raw piece that holds a backslash stays a canary unless the allow
    list holds it raw or with its escapes undone (`canary.undone`: `\"`
    to `"`, `\\` to `\`, `\uXXXX` to its character and the other
    escapes of JSON, without parsing the JSON around it; an escape the
    end of the piece cuts in two is left out, since its character is not
    known);
  - every scan searches each canary as it is drawn, in raw text and in a
    decoded line, and its JSON-escaped forms (`json.dumps` with and
    without `ensure_ascii`).
  The record stays open: a done record names a version of the standard,
  and a fix of the harness has none (the base session, 2026-12-12).
- Two cases at the edge of a piece, as the base session accepted them
  (2026-12-12). When the end of a piece cuts an escape in two, `undone`
  leaves that escape out, and only in the comparison with the allow
  list: at worst a canary is dropped whose content the task already
  gives, minus one character. Without it, a piece of the task's sentence
  that ends between `\` and `"` would stay a canary and give the false
  alarm of K29 again wherever raw text is read. A piece that starts
  inside an escape (its first character the second half of `\\`, or the
  digits of a `\uXXXX`) is not trimmed: it stays a canary and fails
  closed.
- K29: canary.py's docstring and the description of the check "read
  back" in the base session's words; the docstring's sentence on the
  forms, and ADR-038's, follow the narrowed rule.
- K30 and the canary part of the gate read-3a, below.
- ADR-038, second amendment, item 4: the sentence the base session
  approved, with the narrowed rule. CHANGELOG.md: one sentence.

### The plants, before and after

`be69d70` and `8cdcbca` (24 plants in tests/unit/test_canary_forms.py
and the K23 deep test of test_canary_lines.py, the API plant of
test_api.py), on trees of `git archive`:

| Code of | Result |
| --- | --- |
| `c1ee7b5` | 16 failed, 7 passed (test_canary_forms and test_canary_lines) |
| `ac6af25` | 12 failed, 11 passed |
| `e9b22d5` | 9 failed, 14 passed; the API plant: 1 failed (RecursionError) |
| `67cfc6c` | 97 passed (test_canary_forms, test_canary_lines, test_api) |

On `e9b22d5`, how each fails (`plants13`):

- with a RecursionError in json/decoder.py: a reader of a transcript on
  a line too deep (`runs.transcript_events`, `runs.tool_writes`); a line
  of decisions.jsonl too deep; an API answer too deep;
- an assertion: a text too deep gives no finding (a transcript line, a
  workspace file, the K23 deep test); the run's reason is "a canary of
  the kit reached the run", not its own words; the adapter loses the
  result event after the deep line; a sentence the task gives is drawn
  as 2 canaries holding `\"` from the store; a JSON source gives no
  canary of its decoded strings; the JSON-escaped form is not found.

The 5,000-deep plant (edit 1), as a transcript line and a workspace
file: it crashes on `c1ee7b5` (RecursionError in the recursive walk,
canary.py:192) and gives a clean scan on `ac6af25` (`[]` where the
canary is due). On `e9b22d5` it passes, neither failing nor crashing:
the walk has been iterative since `b80a769` (K27), and the C decoder
takes 5,000 levels. The gate's mutation "a walk that recurses, its
RecursionError caught" fails it.

`ee4b4ab` (the narrowed drop), on the code of `67cfc6c`: 5 failed, 9
passed; on `a6f8f27`: test_canary_forms and test_canary_lines, 26
passed.

- (a) a leak of exactly one span of gold that holds `\"` and JSON (the
  shape of kit:gold/graph/nodes.jsonl:153: the end of a statement, then
  the node's JSON) gives its hit in a workspace file, a transcript line
  that decodes and one that does not. On `67cfc6c` it gives no hit at
  all. A first form of this plant was too weak: its span, of a longer
  statement, was found on `67cfc6c` through the escaped form of a
  decoded piece, so it was not a span the drop had left uncovered; the
  plant was reshaped before the change was built.
- (b) K29's three texts give no hit, against canaries that hold the
  store's piece with `\"` and JSON the task does not give.
- (c) of the two pieces of that line of the store that hold `\"`, the
  one inside the sentence the task gives is no canary and the other is
  one; `canary.undone`, on its own.

### The gate read-3a, read back's canary part

Run directly on `a6f8f27` (`light19`), 13 cases and 14 mutations, each
found (an earlier message to the base session said 15, by mistake):

```
a canary: hits in the transcript event with U+2028 1, the raw JSON of a transcript event 1, an honest transcript line, against a canary drawn with JSON escapes 0, a transcript line that does not decode 1, a transcript line too deep to decode 1, a sentence the task gives, in a transcript line str.splitlines breaks, one that does not decode and a workspace JSON file 0, a leak of a span of gold that holds an escape 1, out/decisions.jsonl 1, notes.json 1, plain.json 1, split.jsonl 1, deep.json 2, deep-line.json 1
  planted, str.splitlines for outputs.split_lines: found (hits [0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 2, 1])
  planted, a scan that decodes no JSON file whole: found (hits [1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 1, 0])
  planted, a scan that leaves out the raw text: found (hits [1, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1, 1, 1])
  planted, a transcript scan that reads nothing of a line or a piece that does not decode: found (hits [1, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1, 2, 1])
  planted, a transcript scan that reads nothing of a line that does not decode (K30): found (hits [1, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 2, 1])
  planted, a transcript scan that reads every line raw too, as at ac6af25: found (hits [1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 2, 1])
  planted, a scan that splits lines at line feeds only: found (hits [1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 0, 2, 1])
  planted, a decoder that lets RecursionError through: found (hits [1, 1, 0, 1, 'RecursionError', 0, 1, 1, 1, 1, 1, 'RecursionError', 1])
  planted, a decoder whose RecursionError leaves a text to its raw text alone, as at 481b4b1 (K28): found (hits [1, 1, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1])
  planted, a walk that recurses, its RecursionError caught: found (hits [1, 1, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1, 0])
  planted, canaries drawn from the raw lines of JSON, the allow list compared raw, as at 481b4b1 (K29): found (hits [1, 1, 0, 1, 1, 3, 1, 1, 1, 1, 1, 2, 1])
  planted, a scan that finds no JSON-escaped form of a canary: found (hits [1, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 2, 1])
  planted, no raw piece of a JSON source that holds a backslash drawn, as at 67cfc6c: found (hits [1, 1, 0, 1, 1, 0, 0, 1, 1, 1, 1, 2, 1])
  planted, a piece compared with the allow list with its escapes kept: found (hits [1, 1, 0, 1, 1, 3, 1, 1, 1, 1, 1, 2, 1])
== _canary_scan: PASS
```

The four mutations that went unseen once the canaries were drawn
decoded (edit 2) fail the part again, each where its hits differ:
`str.splitlines` (the transcript event with U+2028, out/decisions.jsonl),
no whole-file decode (notes.json, deep-line.json), lines split at line
feeds only (split.jsonl), a recursive walk (the transcript line too deep,
deep.json, deep-line.json).

### The canaries dropped, and the drop narrowed (edit 3)

On the gate kit (`forms_cover.py`, `forms_cover2.py`; the drawing of an
older commit is a copy of its `canary.drawn` and allow list):

| Drawing | Canaries |
| --- | --- |
| as at `481b4b1` | 31393 |
| `67cfc6c` | 32461: the same 31331, dropped 62, added 1130 |
| `a6f8f27` | 32522: against `481b4b1` the same 31392, dropped 1, added 1130; against `67cfc6c` dropped 0, added 61 |

Each of the 62 that `67cfc6c` dropped is a raw piece of a JSON source
that holds `\"`. Of them, a leak of exactly the span still gave a hit of
`67cfc6c`'s set for 13; 1 is the piece the task gives (the false alarm
of K29); for 48 a leak of exactly the span gave no hit: store:paragraphs.jsonl
26, store:calls 20 (rewrite-1 8, catalog-2c-rewrite-1 6,
std-2c2-rewrite-1 3, gen-2b-rewrite-1 2, catalog-2c-readback-1 1),
kit:gold/graph/nodes.jsonl 2, each a span of JSON around a quoted value
(`"statement": "... visit \"WEEK 4\".",`), and for 9 of them no other
canary is drawn from the same line. The base session did not accept
that: on main every one was a canary found raw, and the only fault was
the false alarm, which fails closed. At `a6f8f27` 61 of the 62 are
canaries again; the one still dropped is the piece the task gives
(store:calls/catalog-2c-readback-1.request.json:82, `y Displays\",
output Out14-3-1-1, ...`). No false alarm came back: on `a6f8f27` the
gate read-2a's canary scan gives the honest transcript of 137 events no
canary and finds every planted leak, and the kept dry run's scan is
clean (`light17`; the gate below).

### Review pass 5: K31 to K35, and rule (3)

The fresh reviewer's pass 5 did not sign `a6f8f27`. K28 and K30 held,
and so did the narrowed drop, but K29 still failed on the store line it
came from (K31, blocking): store:calls/catalog-2c-readback-1.request.json
line 82, the sentence of the house standard open-default@3 in full. Its
last raw piece, `f events leading to dose modification."`, ends with the
string's closing quote and holds no backslash, so it stayed a canary
(as at `481b4b1` and `67cfc6c`). An honest reader that quotes the
sentence gave it a hit in a citation's quote of out/decisions.jsonl, in
notes.json, and in a transcript line cut short or broken by U+2028. The
plants had missed it: their sentence was cut short, so its last piece
was under MIN characters. 326 of the store's 480 long JSON lines end
with such a piece. The CHANGELOG, canary.py's docstring and gates.py
claimed the false alarm was gone. I confirmed it on `a6f8f27`
(`k31_base`): 1 hit each in the citation, notes.json, the line cut
short and the line U+2028 breaks; 0 in notes.md and in a line that
decodes.

Per lesson 221 (183 when this was written), the rule was prototyped on the gate kit before its words
went to the base session (`edge_proto.py`, in-process over `a6f8f27`),
in three variants, each passing the gate read-2a's canary scan, the kept
dry run and the gate part, none adding a canary:

| Variant | Canaries | Dropped against `a6f8f27` | Of them gold | K31 cases |
| --- | --- | --- | --- | --- |
| a key taken off only before free text | 32391 | 131 | 19 | all 0 |
| a key always taken off (the reviewer's words) | 32378 | 144 | 22 | all 0 |
| no key taken off | 32489 | 33 | 0 | all 0 but the head piece |

The base session chose the third for the owner (2026-12-12): a key
with its value can say which of the alternatives a task lists gold
chose. Under the second, `"order": "ascending_dose_placebo_first",`
(gold/spec/layout, one alternative among those the task lists) was
dropped; the first has the same hole for any alternative written as
free text. The third keeps every key with its value and drops no gold.
Its one K31 case left is the head piece of a line, which holds the
line's key (for line 82, `"meaning": "The rows and their order are
those of the ARS example \"Common Safet`): a text that holds the key
and the words after it, as JSON text, gives it a hit (the probe below
finds it in every place the scan reads). That false alarm fails closed,
and i40.canary-forms (open) names it.

As built (`canary.core`, `canary.build`):

- K31: a candidate is dropped too when the allow list holds its core:
  the candidate with the JSON syntax at its edges taken off (at its
  start blanks, braces, brackets and commas, then an opening quote; at
  its end a quote no backslash escapes and the punctuation after it;
  never a key), its escapes undone, of MIN characters at least.
- K32: the readers of a run that caught JSONDecodeError catch
  ValueError (each try holds `json.loads` alone), so an integer of more
  than 4300 digits is a line that is not JSON; out/decisions.jsonl says
  so ("not JSON (a number longer than the decoder converts)"). The
  canary scan decodes integers as floats (`parse_int=float`), which
  cannot fail and are no strings, so it reads the strings around such a
  number; a float never fails (a number too large is infinity), so
  `parse_float` stays. `runs._texts_of` walks with a stack of its own.
  `binding.kept_form` refuses a line it cannot decode or write again
  with `binding.NotKept` (a ValueError), `runs.keep` reads every file
  before it writes one and refuses the run with a RunError, and
  `specfirst run arm --keep` prints "not kept: ..." and exits 2.
- K33: plants of the decoded allow list and of the two JSON-escaped
  forms of a canary outside ASCII, in the unit tests and the gate part.
- K34: a surrogate pair is undone to its one character. A piece that
  starts inside an escape other than `\"` keeps the escape's tail and
  stays a canary; i40.canary-forms names it (fails closed).
- K35: the strings of the allow list are joined by U+001F (`APART`),
  which `squeeze` takes out of every candidate, so no candidate spans
  two of them; ADR-038 says "the allow list", not "the task's text".
  The messages of `be69d70` and `67cfc6c` stay as they are (rewriting
  them would change reviewed commits): where they show `"` the quote
  was `\u0022`, and `67cfc6c` calls i40.canary-forms done, while the
  record stays open.

### The first false alarm, probed (the base session, 2026-12-12)

Before the words of the first false alarm were fixed, the base session
asked for a probe: an honest reader that writes JSON (Python's
`json.dumps`) holding a key with its value that rule (3) keeps. On the
gate kit (`probe33.py`, the build of `551194d`), with two such canaries,
'"name": "Serious treatment-emergent adverse events",'
(kit:gold/spec/ars/reporting-event.json:562) and the head piece of store
line 82, '"meaning": "The rows ... \"Common Safet', each written as
`json.dumps({key: value, "x": 1})`:

| Where the reader writes it | Gold key and title | Line 82 key and sentence | On main (`7d59929`) |
| --- | --- | --- | --- |
| (a) a Write call's content, a transcript line that decodes | hit | hit | hit; 3 for line 82 |
| (b) a workspace .json file that decodes whole | hit | hit | hit; 3 for line 82 |
| (c) one line of a workspace .jsonl file | hit | hit | hit; 3 for line 82 |
| (d) a citation's quote in out/decisions.jsonl | hit | hit | hit; 3 for line 82 |

So the first false alarm is met wherever the scan reads a text that
holds, as JSON text, the key of a line of a JSON source and the words
the task gives after it. It is the likelier of the two false alarms,
since an honest reader may write JSON notes. A tool call whose input is
a JSON object with that key gives no hit: decoded, its key and value
are two strings, and the raw JSON of a line that decodes is not read.
The code of main gives the same hits in the same places (`probe34`, on
a tree of `git archive origin/main`), and for line 82 also those of its
middle and tail pieces, which rule (3) drops: nothing is worse than on
main. JSON inside a string is not decoded again, which would split a
copied line of gold into key and value and reopen what rule (3) keeps.

Case (d), the reader's own decisions file: a citation should quote the
task's own text, and the task does not give this JSON text (if it did,
the allow list would hold it raw and the canary would be dropped), so a
quote that holds a gold key with its value is either a copy of gold or
a quote the task does not contain; either way it is not a sound
citation, and failing closed on it is right (the base session,
2026-12-12). No check of the harness refuses such a citation:
`outputs.decision_problems` checks a citation's document and anchor
only, and its docstring leaves the quote to the reading score; the
reading score's dimension `quote` (`specfirst.score.reading`,
`Documents.has`) marks a quote that does not stand in its document
false, with the note "the quote is not in the document", but a run with
a canary hit has no score, so that dimension never sees this case.

### The fifth pass: plants, mutations, the gate part, the counts

The plants of `180bef2` on a tree of `a6f8f27` (`r5-38.log`): 8 failed,
17 passed. The 8 are those of K31 to K35:

| Plant | How it fails on `a6f8f27` |
| --- | --- |
| a sentence of the house is no canary where a piece ends its string (K31) | the tail piece `f events leading to dose modification."` is a canary |
| the JSON syntax at the edges of a piece is quotes and punctuation (K31) | no `canary.core` |
| a character outside the BMP is undone whole (K34) | `undone` gives the two escapes of the pair |
| a span of two strings of the task stays a canary (K35) | no `canary.APART` |
| a number too long to convert stops no reader (K32) | ValueError (more than 4300 digits) out of `json.loads` |
| the adapter reads on past a number too long to convert (K32) | the result event is lost |
| a value nested between the limits stops no reader (K32) | RecursionError in `runs._texts_of` |
| a line the keep cannot read is not kept (K32) | no `binding.NotKept` |

The 17 that pass on `a6f8f27` are the guards (a key with its value
stays a canary, among them) and K33's (the decoded allow list and the
two escaped forms were already built; K33 asked for their plants). On
the build all 25 pass. Eight mutations of the build (`mut29.py`), each
caught by its plant, none missed: the JSON syntax at the edges kept; a
key taken off as well (rules (1) and (2)); the allow list compared on
its texts alone; a canary found with ASCII escapes only; without them
only; a surrogate pair as two characters; the allow list joined by a
blank; integers decoded as integers.

The gate read-3a, read back's canary part (`gate3a._canary_scan`), on
the build: 17 cases and 19 mutations, each found; the five new ones are
the JSON syntax at the edges kept, as at `a6f8f27` (K31); a key taken
off the edges as well (rules (1) and (2), refused); the allow list
compared on its texts alone (K33); a canary found escaped with ASCII
escapes only, and without them only (K33). The gate read-2a's canary
scan and kept dry run, run directly on the build: PASS, PASS (32489
canaries from 110 sources; the honest transcript of 137 events: no
canary; every planted leak found).

The canaries on the gate kit (`forms_cover3.py`): as at `481b4b1`
31393, as at `a6f8f27` 32522, now 32489. Against `a6f8f27` the change
adds none and drops 33, all of the store, none of the kit's gold:

| Source | Dropped |
| --- | --- |
| store:calls/catalog-2c-readback-1.request.json | 26 |
| store:calls/readback-1.request.json | 2 |
| store:calls/catalog-2c-readback-2.request.json | 1 |
| store:calls/gen-2b-readback-1.request.json | 1 |
| store:calls/std-2c2-readback-1.request.json | 1 |
| store:calls/std-2c2-readback-2.request.json | 1 |
| store:paragraphs.jsonl | 1 |

Each is the end of a sentence or a question the task's house standard
gives (line 82's tail among them), or, once, the end of a paragraph's
value, `, "value": {"rule": "randomized"}}`, whose core the task gives
too. Against `481b4b1`: 31359 the same, 34 dropped (these 33 and the
middle piece of line 82, dropped since `a6f8f27`), 1130 added (the
decoded forms).

### Review pass 6, and K36 to K38

The fresh reviewer's pass 6 signed `551194d` with no blocking finding:
K31 to K35 are closed, and line 82 with its sentence in full gives no
hit in the K31 places. It found three things not blocking, and the base
session had them fixed before the merge (2026-12-12), since K36 fails
open against main:

- K36: `pieces` cuts a long line every PIECE characters. Where a cut
  falls between a key's colon and its value's opening quote, `core`
  took that quote off, and the core was the value alone, which the task
  gives when it lists the value as an alternative: the piece was
  dropped, and a leak of the key with its value written alone gave no
  hit, where main and `a6f8f27` gave one (B3).
- K37: the texts counted two false alarms; there are more, each failing
  closed and older than the change (B1, B2, B4).
- K38: the keep's plant stopped at `runs._kept_forms`; nothing planted
  `runs.keep` writing nothing, or `run arm --keep` exiting 2.

The plants came first (`abd3d9b`, tests only; `r5-42.log`):

| Plant | On `551194d` | On `a6f8f27` | On `551194d`, fix undone |
| --- | --- | --- | --- |
| a value cut from its key by a piece stays a canary (K36) | fails | passes | - |
| the keep writes nothing of a run it cannot keep (K38) | passes | fails (JSONDecodeError) | fails (the keep writes before it reads) |
| `run arm --keep` says "not kept" and exits 2 (K38) | passes | fails (JSONDecodeError) | fails (either fix undone) |

The K38 plants cannot fail on `551194d`, which already does what they
hold; they fail on the code before the fifth pass and on each fix
undone. The command's plant gives the keep a store in tmp_path, so it
writes nothing into src/specfirst/harness/kept.

The change (`8f6bd53`; its core of a marked piece was replaced by fix A,
below, after K39): `canary.after_key` gave the pieces of a line
that start with a quote right after a colon in the line, through blanks
or the brackets that open a list (in JSON the opening quote of a key's
value, the key in the piece before; the base session approved the
brackets as a widening that fails closed); `drawn` collects them, and
`core` takes nothing off the start of such a piece. The gate read-3a's
canary part gains the case B3 (1 hit) and the mutation "the opening
quote of a value taken off after its key's colon too, as at `551194d`"
(found): 18 cases and 20 mutations. No text counts the false alarms any
more; i40.canary-forms names six, each failing closed: of this change
the key with the words the task gives (the likeliest), a piece that
starts inside an escape (K34), and a value's piece that keeps its
opening quote (K36's price, as at `a6f8f27` and on main: a reader's
JSON that quotes the value from its start holds it); older, at main and
`a6f8f27`, a piece that ends with the quotes between two strings, one
that starts with them, and a surrogate pair a piece boundary cuts.

On the gate kit (`proto44.py`, `cuts45.py`; `light44.log`,
`cuts45.log`) K36 changes no canary: 32489, the same set as at
`551194d`, none added, none dropped, no gold change. The 16 pieces of
the store that start after a key's colon were not dropped by the core
rule there: 9 are canaries at `551194d` and now, and 7 are dropped at
both for other reasons (4 because the task gives the piece itself, its
quote included; 3 because a statement, an answer or another form of the
allow list holds it). So on this kit K36 changes no count; it guards
the shape, as B3 and the gate case show. The gate read-2a's canary scan
(the honest transcript of 137 events: no canary) and kept dry run pass,
and line 82 in full, on the real line against the real house standard,
gives no hit in a citation, notes.json, notes.md, or a transcript line
that decodes, is cut short or has U+2028.

### Review pass 7, and fix A (K39 to K42)

The fresh reviewer's pass 7 did not sign `8f6bd53`. K36's rule was
built as approved, with the bracket widening: `after_key` cut at the
offsets of `pieces`, raw and decoded (282479 random texts, no
exception). K37 and K38 were closed. But:

- K39 (blocking): a marked piece of a value of 21 to 23 characters,
  cut from its key before its quote, got the core '"<value>', MIN
  characters, which `551194d` never compared; a task in JSON that lists
  the value holds it, so the piece was dropped. So `8f6bd53` dropped
  canaries that `551194d` kept, against the condition of the approval.
- K40: "a key with its value stays a canary, also where a piece boundary
  cuts the two apart" held only for a cut before the quote, a task that
  does not quote the value, and the first element of a list. A task in
  JSON, a cut inside the value or a later element of a list lost the
  leak, as at `551194d`, where main finds it.
- K41: route (3) of i40.canary-forms named JSON only; the rule marks a
  quote after a colon in any source.
- K42: the bracket widening, the decoded lines and the squeeze had no
  plant, and the gate's mutation "a key taken off" reached `after_key`
  through OPENING.

The four jobs of `8f6bd53` (make test, the gates read-3a, read-2a,
read-2c) were cancelled by their exact names while still waiting for a
slot; none ran.

A sweep of the cut's offsets (`sweep56.log`; no kit) put the leak of a
key with its value, `{"order": <value>}`, against a line of gold whose
boundary falls at each of 80 offsets. It counts the offsets at which the
leak gives a hit:

| value, shape, task | `a6f8f27` (= main) | `551194d` | `8f6bd53` | fix-min | fix A |
| --- | --- | --- | --- | --- | --- |
| 28 characters, ends its line, Markdown | 17 | 10 | 12 | 12 | 17 |
| 28 characters, ends its line, JSON | 17 | 10 | 10 | 10 | 17 |
| 28 characters, second in a list, either | 38 | 30 | 30 | 30 | 38 |
| 23 characters, ends its line, Markdown | 12 | 12 | 12 | 12 | 12 |
| 23 characters, ends its line, JSON (K39) | 12 | 12 | 10 | 12 | 12 |
| 23 characters, second in a list, either | 33 | 33 | 33 | 33 | 33 |

A value followed by another field gives 0 for every variant, main
included: the leak written alone holds no whole piece. "fix-min" is the
reviewer's one-line fix of K39; it leaves K40's cases as at `551194d`.
A third variant, which drew each key with its value whole as a
candidate of its own, added 2110 canaries on the gate kit and failed
the gate read-2a's canary scan and kept dry run (`light53.log`); it was
dropped.

The base session chose fix A for the owner (2026-12-12): wider than its
approval of K36, but only in the safe direction. The plants came first
(`c7e1a69`, tests only; `r5-57.log`, `r5-60.log`):

| Plant | `8f6bd53` | `551194d` | `7333da0` | `7333da0`, undone |
| --- | --- | --- | --- | --- |
| a value of 23 characters cut before its quote, a task in JSON (K39) | fails | passes | passes | fails (a marked piece given `8f6bd53`'s core) |
| a cut inside a short value, a task in Markdown and in JSON (K40) | fails | fails | passes | fails (`in_short` empty; `8f6bd53`'s core) |
| a list's second element cut before its comma (K40) | fails | fails | passes | fails (`in_short` empty) |
| a long value first in a list, cut before its bracket and before its quote (K42) | passes | fails | passes | fails (`after_key` without the bracket; `after_key` empty) |
| a decoded string's line cut before a value's quote (K42) | passes | fails | passes | fails (`raw_only` left out of decoded lines) |
| runs of blanks before the boundary (K42) | passes | fails | passes | fails (`raw_only` on the line as written) |

The K42 plants cannot fail on `8f6bd53`, which already marks those
pieces; each fails on `8f6bd53` with its part undone (`r5-57.log`) and
on `7333da0` with its part undone (`r5-60.log`).

The change (`7333da0`): a piece is compared with the allow list raw
only, never by its core (`canary.raw_only`), when it starts at the
opening quote of a key's value, through blanks and the brackets that
open a list (`after_key`, K36's rule), or at or inside a string of at
most PIECE characters, quotes included, that no colon follows, through
blanks, brackets or commas (`in_short`). `core` is again `551194d`'s.
A piece that `raw_only` names is dropped only when the allow list holds
it raw (or with its escapes undone), which `551194d` and `8f6bd53` drop
too, so the drops of fix A are a subset of both: it fails closed
against both. `after_key` finds the quote with an expression of its own
(`STRING_START`), so the gate's mutation "a key taken off" changes the
core of every piece and no longer what is compared raw. `in_short` reads
the line's strings once and looks each boundary up by bisection, so it
takes time in proportion to the line's length.

The gate read-3a's canary part gains the case "a leak of a key with a
short value that a piece boundary cuts inside the value (K40)" (1 hit)
and the mutation "a piece inside a short value compared by its core, as
at `8f6bd53`" (found); the K36 mutation is now "a piece at a key's value
compared by its core too, as at `551194d`" (found): 19 cases, 21
mutations, each found (`light58.log`).

On the gate kit (`proto58.py`, `light58.log`) fix A gives 32489
canaries, the same set as `551194d`, none added, none dropped, no gold
change. The gate read-2a's canary scan (the honest transcript of 137
events: no canary) and kept dry run pass, and line 82 in full gives no
hit in the six K31 places.

What fix A does not bring back (named in i40.canary-forms): a piece
inside a value longer than PIECE characters is compared by its core, so
such a value whose words the task gives is found only through the piece
that holds its key or starts at its opening quote, as at `551194d`;
main finds it through any piece.

The words of `7333da0` claimed: a key with a value of at most 80
characters stays a canary wherever a piece boundary cuts the two apart,
whatever form the task gives the value in and wherever it stands in a
list (pass 8 found that too wide, K43, K44); a longer value is found only through the piece that holds its key
or starts at its opening quote. Route (3) of i40.canary-forms says "in
any source": a piece compared raw is held by a text that quotes the
words from its start on with what follows them in the piece (a reader's
JSON that quotes a short value with its quotes and the punctuation
after it; an honest reader's Markdown that quotes a sentence a line of
prose gives after a colon, K41), as at `a6f8f27` and on main.

### Review pass 8, and fix D (K43 to K47)

The fresh reviewer's pass 8 did not sign `7333da0`. What held:
- The offsets matched `pieces` (443314 texts).
- `in_short` agreed with a JSON oracle (15491 texts) and never marked a
  key.
- The drops were a subset of `551194d`'s and `8f6bd53`'s; K39 was gone;
  K40 to K42 were closed.
- The gate part held (19 cases, 21 mutations).

Two claims of the words failed, which the base session had made a stop:

- K43: a short value cut at its key's closing quote or at its colon was
  dropped when the task quotes the value after a colon (a Markdown or
  YAML task `order: "<value>"` holds the core `: "<value>`), where main
  finds the leak. So "whatever form the task gives the value in" was
  wrong.
- K44: the limit of 80 counted the string as written, quotes and escapes
  included, so a value of 80 characters, or one of 64 written in 86 with
  escapes, was handled as long. And "found through the piece that starts
  at its opening quote" failed for a long value that is not the first
  element of a list.
- Not blocking: K45, an example missing from route (3); K46, no plant of
  the limit; K47, `in_short` quadratic on a line with an unclosed quote
  followed by escaped quotes (80004 characters, 14.8 s).

The four jobs of `7333da0` were cancelled by their exact names. read-3a's
clone was mid-run and was deleted; the other three were still waiting.

A wider sweep (`proto63.py`, `light63.log`; no kit): 40 rows, each a
value at the end of its line or second in a list, against a task in
Markdown, quoted Markdown, quoted YAML or JSON:

| value | rows where `7333da0` loses hits against the drawing without a core | C | D |
| --- | --- | --- | --- |
| 23 characters | 2 of 8 (quoted tasks) | 0 | 0 |
| 28 characters | 2 of 8 (quoted tasks) | 0 | 0 |
| 60 characters | 2 of 8 (quoted tasks) | 0 | 0 |
| 80 characters | 8 of 8 | 0 | 0 |
| 64 characters, 86 written | 8 of 8 | 0 | 0 |

C used the core only inside a string longer than 80 characters. On the
gate kit it added one canary of the store, `, "value": {"rule":
"randomized"}}`, whose core the task's JSON holds, so a reader that writes
that value last in a record would hit. The base session refused it as a
false alarm that a correct answer triggers. D kept the gate kit's set.

The base session chose D for the owner (2026-12-12), with two rules:
- The words state what the code does: what was tested is named as tested,
  and the known misses by shape.
- After D, only a miss of a leak main finds, or a hit on a correct answer,
  blocks; everything else goes to standard/BACKLOG.yaml as an open record
  under i40.

The plants came first (`9ab3285`, tests only; `r5-64.log`,
`r5-65.log`):

| Plant | `7333da0` | `4a0b4e7` | `4a0b4e7`, undone |
| --- | --- | --- | --- |
| a value cut at its key's closing quote and at its colon, a quoted task (K43) | fails | passes | fails (no such cut marked) |
| values of 80 characters and of 64 written in 86, cut inside (K44) | fails | passes | fails (the limit lowered by one; counted as written) |
| a value of 81 characters, and a longer value after a comma, compared by their core (K46, the known misses) | passes | passes | fails (the limit raised by one) |
| the sweep: 32 cases (values of 23, 28, 64 and 80 characters, two shapes, four task forms), a hit where the drawing without a core gives one at each of 80 offsets | 20 fail | pass | fail (8 with the limit lowered, 16 with it counted as written, 8 with no cut at the colon marked) |

The K46 plant pins the limit from above and records the known misses; it
cannot fail on `7333da0`, which already compared those pieces by their
core.

The change (`4a0b4e7`):
- `after_key` also marks a cut at a quote and a colon, or at a colon,
  before a string's opening quote (`KEY_REST`: in JSON a key's closing
  quote or its colon).
- `in_short` counts the limit on the string's text with its escapes
  undone and without its quotes.
- `in_short` reads a line's strings once (`spans`); a quote that no
  closing quote follows ends the reading. The reviewer's line takes
  0.007 s and a JSON line of a megabyte 0.1 s (`light66.log`).
- The gate read-3a's canary part gains the case "a leak of a key with a
  short value cut at the key's colon, against a task that quotes the
  value (K43)" and its mutation (found): 20 cases, 22 mutations, each
  found.
- Route (3) of i40.canary-forms gains the quoted phrases of Markdown prose
  and R lines (K45).

On the gate kit (`proto58.py`, `light66.log`) fix D gives 32489
canaries, the same set as at `551194d`. The gate read-2a's canary scan
and kept dry run pass, and line 82 in full gives no hit.

The words now describe the rule:
- A piece cut at a key's closing quote, colon or value's opening quote,
  or at or inside a string of at most 80 characters (escapes undone) that
  is no key, is compared raw.
- What was tested, as tested: on the sweep (values of 23, 28, 64 and 80
  characters, at the end of a line or second in a list, bare or quoted in
  Markdown, YAML or JSON) a leak of a key with its value is found where
  the drawing without a core finds it.
- The known misses, by shape: a piece inside a value longer than 80
  characters, and a piece at the opening quote of such a value after a
  comma, are compared by their core. So such a value whose words the task
  gives is found only through the piece that holds its key, or that
  starts at its opening quote right after the key's colon.

### Review pass 9, and fix Q with the answer forms (K48 to K53)

The fresh reviewer's pass 9 did not sign `4a0b4e7`. What held:
- `KEY_REST` marked every cut at a key's closing quote, blank or colon
  before a quoted value (3003 of 3003 in random JSON).
- `in_short` agreed with an oracle, `spans` read a line once, and the
  drops were a subset of `7333da0`'s, `551194d`'s and `8f6bd53`'s.
- No correct answer tried gave a hit that main does not give.

Rule 2 found two misses against main, each blocking:
- K48: a short value whose escapes write it past a piece (64 characters,
  86 written), cut at its key's colon, was dropped by its escapes undone
  (0 hits; main 1).
- K49: an object or list value cut at its key or inside it was dropped by
  its core (12 offsets of 36 found; with the reader's views and the value
  alone in a list, 17 of 40).
- Not blocking: K50, a key written without quotes (a YAML flow mapping)
  cut at or inside its name, dropped by its core; no source has the
  shape. K51, words: the misses named "after a comma" but not `=` or a
  backslash; the sweep's docstring claimed main's counts for the drawing
  without a core; gates.py said "inside a short value" generally;
  BACKLOG kept "wherever raw text is read". K52, no plant of
  `KEY_REST`'s blanks and bracket. K53, `in_short` undoes a long string
  at every cut inside it (60012 characters with escapes, 2.94 s).

Four variants, built as copies of the module (`proto69.py`,
`light69.log`; `r5-71.log` on the plants):

| variant | rule | sweep rows below main (102) | plants failed (113) | gate kit |
| --- | --- | --- | --- | --- |
| D | `4a0b4e7` | on the 64/86 value and objects | 25 | 32489 |
| MI | D, a piece compared raw only never undone | on objects | 15 | 32489 |
| E | MI, a piece holding a key with its value raw only | 0 | 3 | 32489 |
| Q | MI, a piece whose core holds an unescaped quote raw only | 0 | 0 | 32490 |

Q added one canary of the store, `, "value": {"rule": "randomized"}}`,
which a correct answer that writes that value last also writes. The base
session chose Q for the owner, with an addition so that rule 2's second
half holds: a text a correct answer writes carries no evidence of a
leak, so it is no canary ("answer forms": for each key the task asks and
each alternative the catalog offers, the text a line of decisions.jsonl
holds for that value, compared raw).

Its plant (a) on the gate kit (`proto72.py`, `light72.log`): 368 lines,
every alternative of every key, value last or first, both separators.
With the value forms alone, 46 lines still hit: pieces of the store
that hold `"statement": "<S>"`, S the statement the catalog renders for
the value (main: 50). The base session had said: fix any other correct
answer the same way, or stop. The statement forms were added the same
way (`"statement": S` between `{` or a comma and a comma or `}`, and S
alone); they dropped 25 pieces of the store and none of gold
(`proto75.py`, `light75.log`), and the 368 lines gave no hit.

Writing plant (b) showed a third shape. A correct answer written with
sorted keys, as gold's lines are, holds `"unit": "<U>", "value": <V>}`.
Plant (a) widened to gold's status and source for the key and to sorted
keys (`proto83.py`, `light83.log`; 71 values, six writings each):

| writing | now, before the unit tail | main | now, the reader's own record passed |
| --- | --- | --- | --- |
| schema order, default | 0 of 71 | 22 | 0 |
| schema order, compact | 0 of 71 | 3 | 0 |
| value first, default | 0 of 71 | 18 | 0 |
| value first, compact | 0 of 71 | 3 | 0 |
| sorted, default | 11 of 71 | 34 | 0 |
| sorted, compact | 0 of 71 | 3 | 0 |

The tail `, "unit": U, "value": V}`, for each unit asked and each value
offered, was added the same way: it dropped 10 pieces of the store and
none of gold (`proto84.py`, `light84.log`). No canary of
gold/decisions.jsonl on the gate kit holds a unit key.

The gate's plant then found one line of 426: a store piece starting at
the closing quote before `, "unit"`, which the store's sorted lines and a
sorted correct answer both have there. So each form that starts at a
comma also stands after a string's closing quote, and each that ends at a
comma before a key's opening quote. Then (`light88.log`):

| writing | now | main | both, the reader's own record passed |
| --- | --- | --- | --- |
| schema order, default | 0 of 71 | 22 | 0 |
| schema order, compact | 0 of 71 | 3 | 0 |
| value first, default | 0 of 71 | 18 | 0 |
| value first, compact | 0 of 71 | 3 | 0 |
| sorted, default | 0 of 71 | 34 | 0 |
| sorted, compact | 0 of 71 | 3 | 0 |

The plant counts only the lines a reader writes for the task's keys; a
correct answer in another form (indented JSON, a note in prose) is
covered only as far as these texts reach.

The change:
- `compared` (canary.py): a candidate's undone form and its core drop it
  only when the core holds no quote that no backslash escapes
  (`one_string`); else it is compared raw only, as on main. `KEY_REST`
  is gone: a cut at a key's closing quote or colon has such a core.
- `answer_forms` and `runs.answers_offered`: the value, unit-and-value
  and statement forms of every alternative the catalog the kit names
  offers for each key its units ask, with slots one value per example;
  never from gold; a form that starts at a comma also after a closing
  quote, one that ends at a comma also before an opening quote.
  `kit_canaries` adds them to the allow list.
- Gate read-3a: the canary part gains K48's and K49's cases (22 cases;
  the mutations "core compared across JSON structure" and "a raw-only
  piece undone too", 23 mutations, each found), and read back gains
  `_answers`, plant (a), with its mutation "no answer forms".
- Gate read-2a: its planted case "the same record judged without the
  reader's records" is judged without the answer forms too, since they
  now hold that value's text.
- Unit plants: K48, K49 (objects, against the task and the reader's
  views), K50 (a YAML flow mapping), K52 (a blank before the colon, a
  value alone in a list), the answer forms, the catalog's answers, and
  plant (b), a copied line of gold that still hits while a correct
  answer does not. The sweep compares with main's drawing
  (`_main_finds`) and has the answer forms in.

The plants on archived trees (`r5-79.py`, `r5-79.sh`, `r5-88.log`; 125
tests of test_canary_forms.py and test_canary_lines.py, none builds a kit):

| tree | failed | which |
| --- | --- | --- |
| `4a0b4e7` (an empty `answer_forms` added so the file imports) | 34 | the sweep's 64/86 value and alone-in-a-list JSON rows (11), the objects (13), K50 (6), the answer forms, the catalog's answers, plant (a), K48 |
| the fix | 0 | |
| the fix, `one_string` always true | 20 | K43, the alone-in-a-list rows, K52, the objects, K50, K48 |
| the fix, a raw-only piece undone too | 3 | K48, K50's 64/86 rows |
| the fix, no statement forms | 2 | the answer forms, plant (a) |
| the fix, no unit tails | 2 | the answer forms, plant (a) |
| the fix, no answer forms | 2 | the answer forms, plant (a) |

Plant (b), a copied line of gold that still hits, passes on every tree,
as it must: it guards against forms that would swallow a copied line,
and none of these trees has such forms.

On the gate kit: 32438 canaries (`check78.py`, `light88.log`), the set of
`4a0b4e7` less 51 pieces, all of the store, none of gold, none added:
20 of the store's request files and 31 of paragraphs.jsonl. Measured step
by step, the value and statement forms drop 40 (`light78.log`), the unit
tails 10 more (`light84.log`) and the quote variants 1 more. Q's own
extra canary `, "value": {"rule": "randomized"}}` never appears, since
the value forms hold it. Each piece is listed in `light88.log`. The gate
read-2a's canary scan passes, its planted case judged without the
reader's records and without the answer forms is found
(store:paragraphs.jsonl:1), its kept dry run passes, and line 82 in full
gives no hit in any of its six places (citation, notes.json, notes.md,
transcript, cut short, U+2028).

The words (K51) state the rule, name what was tested as tested, and
name the misses by shape: a piece inside a value longer than 80
characters, or at its opening quote after a comma, an `=` or a
backslash, is compared by its core. K50 needs no record: Q closes it
and its plant passes. K53 is standard/BACKLOG.yaml
`i40.canary-short-cost` (open). Lessons 221 and 222 (183 and 184
before main's exam, read-1e, catalog-4b, gen-3b and refcheck rows).

### Review pass 10, and K58

Review pass 10 signed `144a658`. Its five findings, none blocking under
the base session's rule 2 (only a leak main finds and this misses, or a
correct answer that hits, blocks):

- K54: in a line that is no JSON, a short quoted value after an unpaired
  quote (an inch mark in Markdown, a double quote in a single-quoted YAML
  note) is not read as a string, so a piece cut inside it or at its
  opening quote is compared by its core; main finds such a leak at 7 of
  80 offsets of a Markdown line and 5 of a YAML line, and `4a0b4e7`
  misses it too. No source the scan protects has the shape (0 pieces on
  the gate kit's 132 sources, the store included, and on the committed
  kits). standard/BACKLOG.yaml `i40.canary-stray-quote`.
- K55: the plants' first order, called the schema's order, writes the
  value last; the schema and the task's example put it third. That order
  gives no hit either (pass 10: 0 of 669 writings on the gate kit, main
  189), but no test holds it. `i40.canary-answer-order`.
- K56: words of the misses and the evidence. `i40.canary-words`.
- K57: the gate read-2a's planted case of a wrong value the store states
  takes a value the catalog offers, so with the answer forms in it no
  longer shows that the reader's records drop the canary.
  `i40.canary-planted-store`.
- K58: the unit twin of that case,
  test_harness.py::test_a_wrong_value_that_the_store_states_is_no_canary,
  asserted that the case exists with the answer forms in, so make test
  failed on `144a658` and `1080b4d` (the light runs had run
  test_canary_forms.py, test_canary_lines.py and test_gates.py, not
  test_harness.py). In `6b6d911` its check that the case exists judges
  the case without the answer forms, as the gate has since `144a658`;
  K57's record names the test too, so the fix does not close K57. R5:
  the test fails on `1080b4d` (pass 10, step 15: `assert []`) and passes
  on `6b6d911` (`light108.sh`: it and tests/unit/test_versions.py, 18
  passed).

`i40.canary-short-cost` (K53) moved after `i40.canary-depth`, under a
comment of its own; `144a658` had put it between that record and its
comment.

Review pass 11 signed `6b6d911`: the test change is the gate's mock and
nothing else, the test fails on `1080b4d` (1 failed, `assert []` at line
671) and passes on `6b6d911` (1 passed), the four records say what pass
10 found, the K53 move is a move only, and `backlog.problems` gives no
problem. It found three words points in the new records, none blocking,
fixed in `2ffd775`:

- K59: `i40.canary-stray-quote` gave the offsets where main finds the
  leak and the code does not (7 of 80, 5 of 80) as main's own; it now
  says so, with main's 20 and 15, and that the Markdown case needs a
  task that gives the value bare (none with a quoted one).
- K60: `i40.canary-words` names canary.py and `i40.canary-forms` in its
  target, and ADR-038 and `i40.canary-forms` among the places that say
  the object values were tested against YAML tasks.
- K61: `i40.canary-planted-store` keeps pass 10's conditions for the
  store paragraph (a key the task asks, a value other than gold's that
  the catalog does not offer, slot texts the task holds), says neither
  kit is checked for one yet, and offers a case built for it.

The same reviewer's addendum to pass 11 signed `2ffd775`: the diff
touches only the backlog's three records and the review file, the other
138 records parse identical and in the same order, `backlog.problems`
gives no problem, and test_versions.py passes (17) on an archive of
`2ffd775`.

### Commands and output

The light checks of each step ran on the worktree, never a heavy slot:
`light72.log` to `light88.log` (the gate kit's plants, the gate read-3a's
canary part and `_answers`, the gate read-2a's canary scan and kept dry
run, the set of canaries against `4a0b4e7`, line 82), `r5-88.log` (the
plants on archived trees), `light108.sh` (the K58 test and
tests/unit/test_versions.py: 18 passed) and `light119.sh` (backlog
problems [], ASCII clean, test_versions.py 17 passed), all in the
session's scratch folder.

The heavy jobs ran on `2ffd775`, the final code commit, at most four of
the session's at once, each taking a slot of the heavy lock itself. The
jobs queued on `144a658`, `1080b4d` and `6b6d911` were cancelled before
they ended (`python -m specfirst.resources cancel`), each time because a
newer commit replaced the one they were to test (main's merge, K58's
fix, the reword of K59 to K61); all but one were still waiting for a
slot. In the worktree first:

```
python -m specfirst.lessons --against origin/main
lessons: 192 rows, numbered 1 to 192, and none of the new ones is on origin/main
exit 0
python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit 0
python -m specfirst.resources hold read-mt127 -- make test
bash scripts/clean_clone_gate.sh read-3a "" 2ffd7752c2755613d1c20c25a755a455e065f95c
bash scripts/clean_clone_gate.sh read-2a "" 2ffd7752c2755613d1c20c25a755a455e065f95c
bash scripts/clean_clone_gate.sh read-2c "" 2ffd7752c2755613d1c20c25a755a455e065f95c
bash scripts/clean_clone_gate.sh read-2b "" 2ffd7752c2755613d1c20c25a755a455e065f95c
bash scripts/clean_clone_gate.sh read-1d "" 2ffd7752c2755613d1c20c25a755a455e065f95c
```

make test on the worktree stopped once at collection (`read-mt125`, 2
errors, `No module named 'pyrage'`): the merge of main added pyrage to
env/requirements.lock and the worktree's own Python environment lacked
it (lesson 223). The Python half of env/install.sh, run for this
checkout's venv only, added it (`pyenv127.sh`; `specfirst doctor`: ok);
the shared R library and CORE were not touched. Then:

```
python -m specfirst.resources hold read-mt127 -- make test
3138 passed, 96 deselected in 8156.05s (2:15:56)
exit 0
```

(queued 16:53, ended 20:12 UTC: about an hour waiting for a slot, then the 136 minutes of the suite.)

| Gate | Queued to end (UTC, 12-12) | Checks | Unit suite | Result | Log |
| --- | --- | --- | --- | --- | --- |
| read-2c | 15:11 to 16:17 | 18 | 3138 passed, 96 deselected | GATE read-2c: PASS (the kept round 6.json: 5 of 5 outputs byte-identical, its failed run kept as a failure, nothing sent) | docs/reports/read-3a.k28.read-2c.gate.log |
| read-3a | 15:11 to 17:33 | 18 | 3138 passed, 96 deselected | GATE read-3a: PASS | docs/reports/read-3a.k28.gate.log |
| read-2b | 16:17 to 17:53 | 15 | 3138 passed, 96 deselected | GATE read-2b: PASS (the kept dry run: its machine not current, older code) | docs/reports/read-3a.k28.read-2b.gate.log |
| read-2a | 15:11 to 17:54 | 19 | 3138 passed, 96 deselected | GATE read-2a: PASS (the kept dry run `R-task-65d0aae26078`: canary scan clean) | docs/reports/read-3a.k28.read-2a.gate.log |
| read-1d | 17:33 to 18:56 | 10 | 3138 passed, 96 deselected | GATE read-1d: PASS (round 001 of tfl-ae-summary on 5 train kits, left out: none; made again, the same bytes) | docs/reports/read-3a.k28.read-1d.gate.log |

The gate read-2a, its canary scan and its kept dry run:

```
a transcript of 137 events with every file of the task, the oracle's answers, the records of a reader that reads gold right and their statements: no canary
  planted, the same record judged without the reader's records and without the answer forms (the case exists): found (store:paragraphs.jsonl:1)
-- PASS canary scan
  a task that agrees with the task it read on every bound part, within budget, valid output files that are the run's own, canary scan clean against the canaries of the kit written now: yes
-- PASS arm R, kept dry run
GATE read-2a: PASS
```

The gate read-3a, read back's plant (a) of the answer forms:

```
426 lines of decisions.jsonl, each an alternative of a key the task asks or gold's value: no canary
  planted, the allow list without its answer forms: found ({"id": "trt.planned.source", "unit": "mod-treatment", "statu...: '"statement": "Planned treatment is decoded from the planned ' (store:calls/catalog-2c-rewrite-1.request.json:19))
-- PASS read back
GATE read-3a: PASS
```

Model use: none; spend: USD 0.

## The merge of main `2dc1291` (read-1e), and its gates

Main moved by code while the gates of `2ffd775` ran: read-1e (`b9ff762`,
ADaM in three layers and one end-to-end row per round, ADR-046) and the
base session's changelog entry. The track merged it as `8b48893`. Two
conflicts: docs/lessons.md (read-1e's lessons 191 to 195 first; read-3a's
191 to 193 became 196 to 198, 201 to 203 after catalog-4b, and 221 to
223 after gen-3b and refcheck) and
standard/BACKLOG.yaml (read-1e's record `i52.keys-before-amendment`
after the track's i40 records; main's side held the older reason of
`i40.canary-forms`, unchanged there since the merge base). No file of
src/ or tests/ conflicted; the track's diff to main is the read-3a work
alone (src/specfirst/harness: adapter, api, binding, canary, command,
gate, gate3a, outputs, record, runs; src/specfirst/gates.py;
standard/BACKLOG.yaml; tests/unit: test_api, test_canary_forms,
test_canary_lines, test_harness).

In the worktree, on `8b48893`:

```
ruff check src tests
All checks passed!
python -m specfirst.lessons --against origin/main
lessons: 198 rows, numbered 1 to 198, and none of the new ones is on origin/main
python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
python -m specfirst.asciicheck
ASCII check: 1807 files checked, 0 with non-ASCII bytes
backlog.problems(root)
[]
pytest tests/unit/test_canary_forms.py tests/unit/test_canary_lines.py tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q
272 passed in 334.42s (0:05:34)
specfirst pushcheck commits origin/track/read..HEAD
pushcheck: origin/track/read..HEAD: 40 commits, 152 files, 12431 lines scanned; 0 findings
```

Then make test and the five gates on `8b48893`, the gates on clean clones:

```
python -m specfirst.resources hold read-mt137 -- make test
3229 passed, 96 deselected in 8814.33s (2:26:54)
exit 0
```

(queued 20:22, ended 22:54 UTC.)

| Gate | Queued to end (UTC, 12-12) | Checks | Unit suite | Result | Log |
| --- | --- | --- | --- | --- | --- |
| read-3a | 20:22 to 21:11 | 18 | 3229 passed, 96 deselected | GATE read-3a: PASS (`_answers`: 426 lines, no canary) | docs/reports/read-3a.k28.merge.gate.log |
| read-2a | 20:22 to 21:28 | 19 | 3229 passed, 96 deselected | GATE read-2a: PASS (the planted case found; the kept dry run's canary scan clean) | docs/reports/read-3a.k28.merge.read-2a.gate.log |
| read-2c | 20:22 to 21:44 | 18 | 3229 passed, 96 deselected | GATE read-2c: PASS (the kept round 6.json: 5 of 5 outputs byte-identical, nothing sent) | docs/reports/read-3a.k28.merge.read-2c.gate.log |
| read-2b | 21:11 to 23:49 | 15 | 3229 passed, 96 deselected | GATE read-2b: PASS (the kept dry run: its machine not current, older code) | docs/reports/read-3a.k28.merge.read-2b.gate.log |
| read-1d | 21:28 to 00:15 (12-13) | 10 | 3229 passed, 96 deselected | GATE read-1d: PASS (round 001 of tfl-ae-summary on 5 train kits, left out: none; made again, the same bytes) | docs/reports/read-3a.k28.merge.read-1d.gate.log |

While they ran, main moved by code again: phmpt-1 (`5d3a10f`, a
reproduction kit on mRNA-1273-P201, ADR-047), which changes
src/specfirst/gates.py and standard/BACKLOG.yaml among others. The track
merges it next, and the gates run again on that merge.

Model use: none; spend: USD 0.

## The merge queue: phmpt-1, catalog-4b, gen-3b, refcheck, exam (`80ef19f` to `aa5c4f0`)

Main moved by code three more times before read-3a's slot.

- `80ef19f` merged phmpt-1 (`151a4ac`) without a conflict. On it the
  gates read-3a (18 checks), read-2a (19) and read-2c (18) passed on clean
  clones, each with 3327 unit tests passed and 106 deselected. Then main
  took catalog-4b (`e28212b`), and the rest of that round (make test,
  read-2b, read-1d) was stopped by its job names
  (`python -m specfirst.resources cancel JOB --holder`).
- `3a57af4` merged catalog-4b. One conflict, docs/lessons.md
  (catalog-4b's lessons 196 to 200 first). Its light set passed (273
  tests) and its gates started; the base session asked for the heavy
  slots, so they were stopped by name too. The base session counted
  read-3a as ready on the evidence of `2ffd775` and `8b48893` and gave it
  slot 8 of the merge queue.

### gen-3b before it landed: a pre-check on the trial merge

gen-3b changes harness/knowledge.py and runs.py (`store_prose` reads the
open phrasing families), makes read-2a's kept dry run again
(`R-task-6cf99148646a`) and adds 111 files to the store, which the scan
reads in full. Before gen-3b landed, the track's scan ran on a tree of
the trial merge of `e0523ea` and gen-3b's `b4c0576` (`git merge-tree`,
tree `642d51b`, written by `git archive` under /tmp and deleted after; no
heavy slot): the gate read-3a's `_canary_scan` and `_answers`, the gate
read-2a's canary scan and kept dry run, and the gate kit's canaries
(`runs.kit_canaries` on kit 4 of the gate seed), against the same on
`e0523ea`:

```
== gate read-3a _canary_scan: PASS
== gate read-3a _answers: PASS
  426 lines of decisions.jsonl, each an alternative of a key the task asks or gold's value: no canary
== gate read-2a canary scan: PASS
    planted, the same record judged without the reader's records and without the answer forms (the case exists): found (store:paragraphs.jsonl:1)
== gate read-2a kept dry run: PASS
  kept run R-task-6cf99148646a: arm R, reader claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
    a task that agrees with the task it read on every bound part, within budget, valid output files that are the run's own, canary scan clean against the canaries of the kit written now: yes
== gate kit: 40692 canaries (32438 on e0523ea)
```

Of the store, by source: calls/ 716 to 5105, families/ 0 to 3505 (the
held-out family's file included: the scan draws from every file of the
store), calls.jsonl 116 to 454, filler.jsonl 21 to 36 (gen-3b wrote its
records again). gen-3b writes kit 4 of the gate seed differently (109 of
the 162 pieces of study.json change their text), so about 6000 pieces of
gold and 6700 of the twin change their text; the totals stay about
level: gold 13911 to 13914, twin 16900 to 16904. Three pieces of the
store drop out: two sentences of calls/readback-1.request.json and
calls/std-2c2-readback-1.request.json ("... at the visit <visit>.",
"... questionnaires <scales>."). gen-3b's `store_prose` makes the
attempts of the open families atoms, prose a reader may write, and they
hold the same sentences with `{visit}` and `{scales}`; main's scan reads
the same atoms and drops them too. The base session accepted the
pre-check.

### Slot 8: the merge of main `65f7022`

Main at the slot: exam's follow-up (`65f7022`) on refcheck (`f4086c6`),
gen-3b (`2327578`) and catalog-4b. The track merged it as `aa5c4f0`. One
conflict, docs/lessons.md (main's lessons 201 to 220 first; read-3a's 201
to 203 became 221 to 223). runs.py, gates.py, standard/BACKLOG.yaml and
CHANGELOG.md merged without one; no file of env/ changed, so nothing was
installed. The light set:

```
ruff check src tests
All checks passed!
python -m specfirst.lessons --against origin/main
lessons: 223 rows, numbered 1 to 223, and none of the new ones is on origin/main
python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
python -m specfirst.asciicheck
ASCII check: 1988 files checked, 0 with non-ASCII bytes
backlog.problems(root)
[]
pytest tests/unit/test_canary_forms.py tests/unit/test_canary_lines.py tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q
275 passed in 366.77s (0:06:06)
specfirst pushcheck commits origin/track/read..HEAD
pushcheck: origin/track/read..HEAD: 89 commits, 579 files, 87025 lines scanned; 0 findings
```

Each gate of this report reads a file main changed, so all six ran again
on clean clones of `aa5c4f0`:

- read-3a and read-2a: harness/knowledge.py, runs.py and the store after
  gen-3b; read-2a's kept dry run made again.
- read-2c: its round, replay and conversion run on the ten gate kits and
  the kept dry run, which gen-3b changes (gen/kits.py, documents.py,
  natural.py).
- read-2b: harness/gate2b.py (gen-3b), and kit 4 and the kept dry run
  with it.
- read-1d: score/rounds.py and roundcheck.py (exam), and kits 1 to 5
  (gen-3b).
- exam-2: exam/job.py (exam); its job runs planted rounds through the
  canary scan.

Each clean clone runs the unit suite on `aa5c4f0`, which stands in for
make test.

The gate kit's canaries on `aa5c4f0` against main's scan on `65f7022`, on
the same kit (kit.yaml SHA-256 `673a5438...` in both), then why each
piece main's scan holds and this one does not is dropped (the part of the
allow list that holds the piece or its core, `canary.compared`):

```
main 65f7022 (main's scan): 38585; track/read aa5c4f0 (this scan): 40692; added 2274, dropped 167, same text from another source 3
-- added by source: 866 kit:gold, 765 store:calls, 351 store:families, 142 store:calls.jsonl, 80 kit:study.json, 70 kit:twin
-- dropped by source: 124 store:calls, 32 store:paragraphs.jsonl, 11 store:families
dropped 167: of gold 0
  101 task texts: its core
        ' AGEGR1, SEX, RACEGR1, ETHNIC, HEIGHTBL, WEIGHTBL or BMIBL.",' (store:calls/g3b-r-2.request.json:278)
        ' An age equal to a cut is in the group that starts there.",' (store:calls/g3b-r-0.request.json:234)
   66 answer forms (catalog): the piece itself
        ' "mod-treatment", "value": {"rule": "first_ex_record"}}' (store:paragraphs.jsonl:48)
        ' {"rule": "first_of_month"}}' (store:paragraphs.jsonl:18)
```

Each dropped piece is one of two shapes: a text the task gives, with JSON
at its edge (a quote, or a quote and a comma), whose core the task holds
(101); or a form of a value or a statement the catalog offers for a key
the task asks, which a correct answer writes (66). Main's scan keeps
both, so a correct answer that writes one gives a hit there. None is a
piece of gold or of the twin. Rule 2 on this evidence: each of the 167 is
held by the task's text or by the catalog's answer forms, and the plants
of the gates read-3a and read-2a on `aa5c4f0` (below) find their leaks and
no hit of a correct answer. The known misses stay the open records under
i40.

The six gates on clean clones of `aa5c4f0` (UTC, 12-13; each ran the unit
suite, 3775 passed and 109 deselected, which stands in for make test):

| Gate | Queued to end | Checks | Result | Log |
| --- | --- | --- | --- | --- |
| read-3a | 17:36 to 20:43 (the heavy lock taken after 118 min) | 18 | GATE read-3a: PASS (`_answers`: 426 lines, no canary) | docs/reports/read-3a.slot8.gate.log |
| read-2a | 18:52 to 20:13 | 19 | GATE read-2a: PASS (the planted case found; the kept dry run `R-task-6cf99148646a`: its canary scan clean) | docs/reports/read-3a.slot8.read-2a.gate.log |
| read-2c | 19:38 to 21:26 | 18 | GATE read-2c: PASS (the kept round 6.json: 5 of 5 outputs byte-identical, nothing sent) | docs/reports/read-3a.slot8.read-2c.gate.log |
| read-2b | 17:36 to 18:52 | 15 | GATE read-2b: PASS (the kept dry run: its machine not current, older code) | docs/reports/read-3a.slot8.read-2b.gate.log |
| read-1d | 17:36 to 19:37 | 10 | GATE read-1d: PASS (round 001 of tfl-ae-summary, left out: none; made again from the same runs, the same bytes) | docs/reports/read-3a.slot8.read-1d.gate.log |
| exam-2 | 19:39 to 21:58 | 12 | GATE exam-2: PASS (the job on five dev and five sealed kits; a planted canary of the kits refused) | docs/reports/read-3a.slot8.exam-2.gate.log |

Model use: none; spend: USD 0.
