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
