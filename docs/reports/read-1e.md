# read-1e: ADaM in three layers, and one end-to-end row per round (issue #52)

Track rounds, worktree `specfirst-rounds`, branch `track/rounds`. Choices:
docs/decisions/ADR-046.md (approved 2026-12-09) and its amendment after
score-parts (approved 2026-12-11), both by the base session for the owner,
under the owner's delegation for issues #34 to #58. Folder:
docs/rounds/README.md. Review: docs/reports/read-1e.review.md (rule R7).
Gate: `specfirst gate read-1e`.

No model was called. Every run of the tests and of the gate is of arm S,
arm C, or the stub reader (a reader that writes what gold says). Spend:
USD 0.

## What the part holds, by the acceptance points

| Issue #52, point | How it is held | Where |
| --- | --- | --- |
| mark each ADaM variable with its layer, from the gold graph | `layers.mark`: printed (an analysis behind a gold cell reads it, in any role, or a column such an analysis reads derives from it), used (an analysis of the reporting event reads it; or a decision of the gold vector sets it, one of its working columns, or a column it derives from; or a column so used derives from it), conformance (the rest) (ADR-046, decision 1); the same on the gold of stage C and of stage T (review F1, below) | test_layers.py; gate check "layers on kits": the columns by layer of 5 kits on both datasets |
| the share of equal values per layer, on the visible data and the twin | `layers.score` per dataset: `{right, of}` per layer, the values that wait, the results `{right, of, extra}` (decisions 2 and 3); `specfirst score kit` prints the line after each arm and stage (amendment, point 1); the round record holds them per line as `build.<dataset>.adam` and `.ard` | test_layers.py; test_score_kit.py; "layers on kits"; "end-to-end rows" |
| conformance is CORE findings, credited to no one | the layer is counted and credited to no one; `adam.core` is null: CORE v1.0.0 has no rules for ADaMIG (decision 3) | schema; docs/rounds/README.md |
| a planted error in a variable no output reads moves layer 2 or 3 only | the gold ADaM with one value of a used column changed, built through stage T: `used` moves, `printed`, the results and the cells do not; the same for a conformance column (decision 7) | "layers on kits": 10 plants of each, all found |
| a planted error in a layer 1 variable moves layer 1 and the cells | one value of a printed column changed, built the same way: `printed`, the results and the cells move | "layers on kits": 10 plants, all found |
| the row is the same on a second build (P1) | each kit's layers marked again on a second machine: the same; the round record made again from the same runs: the same bytes (read-1d's check) | "layers on kits"; "round record" |
| an end-to-end row per round and input set | a line of the round record (one per input set and arm, ADR-031) reads as one row per dataset: decisions right, ADaM printed, results, cells, outputs by verdict, with the parts and the plan of ADR-033 beside them (decision 5; amendment, points 2 and 3); `specfirst round show FILE...` prints the rows (amendment, point 7) | "end-to-end rows"; test_rounds.py |
| the unit hashes of every unit on the path | `conditions.path`: each unit whose decisions reach an element on the path of a gold cell of the unit, with its hash now (amendment, point 4); a run that holds another hash of one is left out as `not_current` (point 5); the content check holds the path (point 6) | "end-to-end rows" (3 plants); "content check"; test_rounds.py |

The schema `specfirst/round@0` takes `build.<dataset>.adam`, `.ard` and
`conditions.path` (decision 6). No round file is committed (below), so
round@0 takes them. `build.parts`, `build.verdicts` and `build.planning`
were typed in round@0 by read-1d and are now filled.

## Commands and output

### Run 1 (on fee64ee): 2 tests failed

The test files read-1e touches, under one slot of the heavy lock (slot 1,
taken after 21 min), on fee64ee, a commit nobody edited while it ran
(lesson 191):

```
$ python -m specfirst.resources hold rounds-read1e-test -- python -m pytest -q -p no:cacheprovider tests/unit/test_rounds.py tests/unit/test_layers.py tests/unit/test_score_kit.py tests/unit/test_progress.py tests/unit/test_schemas.py tests/unit/test_roundledger.py tests/unit/test_score_hand.py tests/unit/test_gates.py tests/unit/test_layout.py
...
>           assert record["left_out"]["not_current"] == left, change.__name__
E           AssertionError: other_off_path
E           assert 1 == 0

tests/unit/test_rounds.py:205: AssertionError
=========================== short test summary info ============================
FAILED tests/unit/test_rounds.py::test_a_line_reads_as_one_path_on_both_datasets
FAILED tests/unit/test_rounds.py::test_a_run_holding_another_hash_of_a_unit_on_the_path_is_not_current
2 failed, 517 passed in 3365.27s (0:56:05)
```

The path did not name the round's own unit: "Found on the way", below.

### Run 2 (on 298a552): the round tests and the two new checks of the gate

Under one slot (slot 2, taken after 122 min), on 298a552: test_rounds.py,
then the checks "layers on kits" and "end-to-end rows" as the gate calls
them (`specfirst.score.layergate.layers_check` and `rows_check`, then
`roundgate.cleanup`). The lines that name the gate kits by ID are cut
(`...`):

The command, as the job script gave it to `resources hold` (the script
cds into the worktree, sources scripts/env.sh and checks HEAD before and
after):

```
$ python -m specfirst.resources hold rounds-read1e-test2 -- bash -c '
python -m pytest -q -p no:cacheprovider tests/unit/test_rounds.py -rf --tb=short 2>&1 | tail -n 80
tests=${PIPESTATUS[0]}
[ "$tests" -eq 0 ] || exit "$tests"
python - <<PY
import sys
from specfirst.paths import repo_root
from specfirst.score import layergate, roundgate
root = repo_root()
try:
    one = layergate.layers_check(root, print)
    print(f"== layers on kits: {one}")
    two = layergate.rows_check(root, print)
    print(f"== end-to-end rows: {two}")
finally:
    roundgate.cleanup()
sys.exit(0 if one and two else 1)
PY'
```

Its output:

```
....................................                                     [100%]
36 passed in 2272.03s (0:37:52)
...
train kit 1: arms S and C, the stub reader on docs, person, extra:shells: passed
train kit 2: arms S and C, the stub reader on docs, person, extra:shells: passed
train kit 3: arms S and C, the stub reader on docs, person, extra:shells: passed
train kit 4: arms S and C, the stub reader on docs, person, extra:shells: passed
train kit 5: arms S and C, the stub reader on docs, person, extra:shells: passed
dev kit 5: arm S: passed
  kit-001, visible: columns by layer {'printed': 17, 'used': 30, 'conformance': 14}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADAE.AESDTH): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEACN): moved conformance -- found
  kit-001, twin: columns by layer {'printed': 17, 'used': 30, 'conformance': 14}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADAE.AESDTH): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEACN): moved conformance -- found
  kit-002, visible: columns by layer {'printed': 21, 'used': 27, 'conformance': 13}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADAE.AEACN): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEBODSYS): moved conformance -- found
  kit-002, twin: columns by layer {'printed': 21, 'used': 27, 'conformance': 13}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADAE.AEACN): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEBODSYS): moved conformance -- found
  kit-003, visible: columns by layer {'printed': 21, 'used': 27, 'conformance': 12}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADAE.AESER): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEBODSYS): moved conformance -- found
  kit-003, twin: columns by layer {'printed': 21, 'used': 27, 'conformance': 12}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADAE.AESDTH): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEBODSYS): moved conformance -- found
  kit-004, visible: columns by layer {'printed': 23, 'used': 25, 'conformance': 13}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADAE.AESER): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEBODSYS): moved conformance -- found
  kit-004, twin: columns by layer {'printed': 23, 'used': 25, 'conformance': 13}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADAE.AESDTH): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEBODSYS): moved conformance -- found
  kit-101, visible: columns by layer {'printed': 15, 'used': 32, 'conformance': 14}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADAE.AESDTH): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEACN): moved conformance -- found
  kit-101, twin: columns by layer {'printed': 15, 'used': 32, 'conformance': 14}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADSL.EFFFL): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEACN): moved conformance -- found
== layers on kits: True
  round 001 of tfl-ae-summary (table_family), train: one end-to-end row per line
    docs C C notes none -: runs 5
      visible  decisions 35/35  ADaM printed 14641/14641  results 191/191  cells 105/105  outputs identical 5, accepted 0, differs 0
      twin     decisions 35/35  ADaM printed 16451/16451  results 191/191  cells 105/105  outputs identical 5, accepted 0, differs 0
    docs R C notes stub claude-opus-5-5: runs 5
      visible  decisions 35/35  ADaM printed 14641/14641  results 191/191  cells 105/105  outputs identical 5, accepted 0, differs 0
      twin     decisions 35/35  ADaM printed 16451/16451  results 191/191  cells 105/105  outputs identical 5, accepted 0, differs 0
    docs S C notes none -: runs 5
      visible  decisions 16/35  ADaM printed 13991/14226  results 26/157 (+107)  cells 21/88  outputs identical 0, accepted 0, differs 5
      twin     decisions 16/35  ADaM printed 15633/15949  results 20/157 (+107)  cells 14/88  outputs identical 0, accepted 0, differs 5
    extra/outputs,shells,start R C notes stub claude-opus-5-5: runs 5
      visible  decisions 14/14  ADaM printed 14641/14641  results 191/191  cells 105/105  outputs identical 5, accepted 0, differs 0
      twin     decisions 14/14  ADaM printed 16451/16451  results 191/191  cells 105/105  outputs identical 5, accepted 0, differs 0
    person/outputs,start R C notes stub claude-opus-5-5: runs 5
      visible  decisions 30/30  ADaM printed 14641/14641  results 191/191  cells 105/105  outputs identical 5, accepted 0, differs 0
      twin     decisions 30/30  ADaM printed 16451/16451  results 191/191  cells 105/105  outputs identical 5, accepted 0, differs 0
    units on the path: mod-ae-emergence 230d80ceb478, mod-populations f2d0afb04259, mod-treatment 66ba06a232a6, tfl-ae-summary 4a79d4512ced
  planted, a run with another hash of mod-ae-emergence, on the path: found (left out as not_current)
  planted, a key of the path that is no unit: found (conditions/path: a key is no unit of a catalog)
  planted, a hash of the path that is not the checkout's: found (conditions/path/mod-ae-emergence: not that of the checkout now)
== end-to-end rows: True
```

On the rows: arm S counts fewer values, results and cells than arms C and
R because what it leaves without a value waits and is not counted (the
values that wait stand in `adam.waiting` and `outputs.waiting`); the
results it gives that gold has not are the `+107`.

### Review pass 1, the fix, and run 3 (on cc223c4)

The fresh-context review of 55c3ea0 did not sign: F1 (below, "The
review's findings"). The plants came first, in a commit of their own
(5672405, tests only); the fix is edaed33. Each fix was then undone alone
on a copy of the tree under /tmp (src, tests, standard, skills, PLAN.md,
pyproject.toml, third_party/sources.yaml), and the plant beside it run
there (`python <scratch>/mutate.py <copy> <fix>`, then pytest with
`PYTHONPATH=<copy>/src`; the copy deleted afterwards):

```
== ruff: All checks passed!
== worktree
3 passed, 34 deselected in 35.67s
31 passed in 4.41s
== each fix undone alone (specfirst from the copy: yes)
fail closed undone: refuses_a_run_whose_reason: 1 failed, 36 deselected in 1.35s | E       AssertionError: Regex pattern did not match. E         Expected regex: 'no kind a round counts'
keys kind undone: refuses_a_run_whose_reason or first_reason_of_no_score: 2 failed, 35 deselected in 1.12s | E       AssertionError: assert {'canary', 'c... 'probe', ...} == {'canary', 'c...ad_back', ...}
unpriced kind undone: every_reason_and_failure or first_reason_of_no_score: 2 failed, 35 deselected in 0.68s | E           AssertionError: unpriced
no_record refusal undone: refuses_a_run_whose_reason: 1 failed, 36 deselected in 1.36s | E           Failed: DID NOT RAISE RoundError
stage T edges undone: stage_t_is_marked: 1 failed, 30 deselected in 0.90s | E       AssertionError: assert {'adam:ADAE.A...ormance', ...} == {'adam:ADAE.A...printed', ...}
whole dataset waits undone: waits_as_a_whole: 1 failed, 30 deselected in 0.82s | E       assert 0 == 18
specfirst imported from /tmp/specfirst-rounds-before/src/specfirst/__init__.py
removed /tmp/specfirst-rounds-before: yes
```

(`<scratch>` is C:\Users\<user>\AppData\Local\Temp\claude\s\660678083762\scratchpad.)
The worktree lines are the kit-free plants of test_rounds.py and all of
test_layers.py. A first run of the copy lacked skills/ and third_party/:
two of its lines failed on that, not on their plants, and are not counted.

Run 3: the test files the fix touches and read-3's plants of its
amendment (test_api, test_harness, test_ledger, test_repeats: the base's
"whichever of you merges second runs both sets of plants on the merge"),
then the full `make test`, then `make lint`, under one slot, on cc223c4
(the merge of main c1ee7b5 below, the plants, the fix, the review file),
a commit nobody edited while it ran:

```
$ bash <scratch>/fixtest.sh
== commit cc223c4 start 01:39:32
$ python -m specfirst.resources hold rounds-fix-test -- bash -c '...'
heavy lock /run/lock/specfirst-heavy.3.lock: taken after 110 min (slot 3, processors 12-15)
$ python -m pytest -q tests/unit/test_layers.py tests/unit/test_score_kit.py \
    tests/unit/test_rounds.py tests/unit/test_api.py tests/unit/test_harness.py \
    tests/unit/test_ledger.py tests/unit/test_repeats.py tests/unit/test_roundledger.py \
    tests/unit/test_schemas.py tests/unit/test_gates.py
...
588 passed in 4433.51s (1:13:53)
== light tests exit 0 end 04:57:54
$ make test
...
2841 passed, 96 deselected in 6499.90s (1:48:19)
== make test exit 0 end 06:56:36
== hold exit 0
$ make lint
All checks passed!
== make lint exit 0
== HEAD at the end cc223c4 (start cc223c4), changed files 0
```

### The full unit tests before read-1e's code (on 481d23a)

main through 377713d (score-parts) merged; light set, then `make test`,
then `make lint`, under one slot:

```
$ make test
...
2802 passed, 96 deselected in 7046.87s (1:57:26)
$ make lint
All checks passed!
```

### The merge of main (cf80a27) into the branch

336291e merges main at cf80a27 (ops-1 K2: `src/specfirst/resources.py`,
`tests/conftest.py`, two test files, docs). No conflict.

```
$ python -m specfirst.lessons --against origin/main
lessons: 181 rows, numbered 1 to 181, and none of the new ones is on origin/main
$ make ascii
ASCII check: 1750 files checked, 0 with non-ASCII bytes
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
```

### The merge of main (c1ee7b5) into the branch

96a3f0b merges main at c1ee7b5 (read-3a's amendment, K11 to K14:
`runs.score_reasons` gives `unpriced`, `_read_back` gives `not_read_back`
for a CLI run, started.json marks a run before its record; gates.py,
docs/state/read.md, CHANGELOG.md). No conflict. Not docs only, so the
full `make test` and `make lint` ran on it (run 3, above).

### The merge of main (7d59929) into the branch

a0fa8b6 merges main at 7d59929: read-3a's second
amendment of ADR-038, K17 to K30 (`runs.score_reasons` gives `keys` from
a record's `key_problems`; `_budget_reasons` puts every `no_end` before
`unpriced`; `run repeats` lists a folder with started.json and no
run.json as left out, `no_record`; harness files, gates.py, docs). One
conflict, docs/lessons.md: both sides kept, and read-1e's lessons 180 to
183 renumbered 183 to 186 after main's last, 182 (the review file of pass
1 names them by their old numbers; after the merge of track/exam, below,
they are 191 to 194). Not docs only: the full `make test`
runs on it in the clean-clone gate below.

The window of point 4 closed at 7d59929, where read-3's second amendment
is on main (the base, 2026-12-12). Read-3's own window (ADR-038, second
amendment, item 5: no round record from a run made after it until the
rounds track takes `keys` and `no_record`) closes when read-1e is on
main. A record made before that amendment has no `key_problems` and
reads as before: such a run with a key twice is still scored on its
first record of the key. A live round stays held until K28, K29 and K30
of read-3a's review are on main (the base).

That residual is the record `i52.keys-before-amendment` of
standard/BACKLOG.yaml (open, layer code, ADR-039; the base, 2026-12-12).
No run a round can count today is such a run with a key problem. The runs
of round 001 are made by the gate at the checkout's code, so their records
hold `key_problems`, and the stub reader writes each asked key once, from
gold (`gate.reader_records`). The kept runs of read-2a:

```
$ python <scratch>/keptkeys.py      (on 8016f2b)
R-task: purpose read, arm R, key_problems in record: False, task keys 23, decision lines 23, key problems found now 0, no_score False
probe-: purpose read, arm R, key_problems in record: False, task keys 22, decision lines 0, key problems found now 0, no_score True
```

The kept run of arm R was recorded before the amendment: no
`key_problems` in its record, and `outputs.key_problems` finds none in its
out/decisions.jsonl against the keys of its task.json. The kept probe
writes no decisions and has no score. The record is for later rounds over
old folders.

The record held by the backlog's check (the gate check "backlog" of the
standard) and the tests that read the file, on this commit's tree:

```
$ python -c "from pathlib import Path; from specfirst.compile import backlog; print('backlog problems:', backlog.problems(Path('.')))"
backlog problems: []
$ python -m pytest -q tests/unit/test_versions.py tests/unit/test_catalog4.py tests/unit/test_progress.py
148 passed in 220.15s (0:03:40)
$ make ascii
ASCII check: 1765 files checked, 0 with non-ASCII bytes
```

Every reason and failure name main gives at 7d59929 against the kinds of
a round, read from the source as the guard reads it, with the kind tables
of the API reader (`RETRIED`, `NOT_SENT`, `BY_STATUS`, `BY_STOP`):

```
$ python <scratch>/names.py      (on 8016f2b; its src/ is a0fa8b6's)
score_reasons gives: ['canary', 'command', 'keys', 'no_end', 'not_read_back', 'sealed', 'task_folder', 'tools', 'unpriced']
purposes other than read: ['probe']
API reader failures: ['api_error', 'authentication', 'billing', 'cache_miss', 'canary', 'connection', 'invalid_output', 'invalid_request', 'invalid_response', 'max_tokens', 'no_key', 'no_time', 'not_found', 'overloaded', 'permission', 'rate_limited', 'refusal', 'request_too_large', 'schema_limits', 'sealed', 'spend_limit', 'task_folder']
not in NO_SCORE (reasons): []
not in FAILURES (API): []
in NO_SCORE, given by no reason or purpose: ['no_record']
```

None is unknown. `http_error` and `unexpected_stop` are defaults of
`.get` the source reading misses (review N3); both are in
`rounds.API_FAILURES` by name. A failure kind of no kind refuses the
round all the same (`make`).

Adapted on the merge, in test_rounds.py: the kind test plants `keys`
through a record (`key_problems`), beside the plant through
`score_reasons`, and `no_record` is the one kind of `rounds.NO_SCORE` no
record gives; the guard requires `keys` among the reasons it reads, and
reads `_budget_reasons`.

Both sets of plants on the merge (the base's "whichever of you merges
second runs both sets of plants on the merge"): read-3a's plant files of
its second amendment hold no kit (test_repeats, test_canary_lines) and
ran with read-1e's kit-free plants; test_harness's run in the full
`make test` of the clean-clone gate.

```
$ bash <scratch>/quick.sh      (a0fa8b6 and this commit's test_rounds.py)
== make lint
All checks passed!
== make ascii
ASCII check: 1765 files checked, 0 with non-ASCII bytes
== lessons
lessons: 186 rows, numbered 1 to 186, and none of the new ones is on origin/main
== release
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
== plants
$ python -m pytest -q tests/unit/test_rounds.py -k "every_reason_and_failure or first_reason_of_no_score or refuses_a_run_whose_reason"
3 passed, 34 deselected in 31.33s
$ python -m pytest -q tests/unit/test_layers.py
44 passed in 3.22s
== read-3a plants of its second amendment (kit-free)
$ python -m pytest -q tests/unit/test_repeats.py tests/unit/test_canary_lines.py
64 passed in 4.89s
```

The plant of `keys` through a record fails with `keys` taken out of
`rounds.NO_SCORE` alone (then restored):

```
$ python -m pytest -q tests/unit/test_rounds.py -k first_reason_of_no_score
E           AssertionError: keys
E           assert ('keys: x: no score' is not None and 'keys' in ('api_error', 'authentication', 'billing', 'cache_miss', 'canary', 'command', ...))
1 failed, 36 deselected in 4.43s
```

The full unit tests of the final commit run again in the clean-clone gate
(its check "unit tests"), below.

### The gate on a clean clone

On 8016f2b, then the final commit of the code (this docs commit adds the
BACKLOG record, the report and the state only): `scripts/clean_clone_gate.sh
read-1e` on slot 1 of the heavy lock, queued 07:07:35Z, the slot taken
after 105 minutes, ended 09:51:57Z (2026-12-12). Every check passed. From
the script's output and build/gates/read-1e/clone/gate.log (the lines
that name the kits of the gate's seeds left out):

```
$ bash scripts/clean_clone_gate.sh read-1e
heavy lock /run/lock/specfirst-heavy.1.lock: taken after 105 min (slot 1, processors 4-7)
commit:     8016f2bec69f0fe5bd0cb1043d7ae2c7aea953b0
$ git -C /tmp/specfirst-clean-5OuQWG/specfirst checkout --quiet --detach 8016f2bec69f0fe5bd0cb1043d7ae2c7aea953b0
$ bash env/install.sh
python lock: 23 packages pinned, 0 differ
R lock: 99 packages pinned, 0 differ
CDISC CORE v1.0.0 at f3282a0d870b: 0 differ
...
fetch: every pin verified

$ specfirst gate read-1e --clean
gate read-1e at commit 8016f2bec69f0fe5bd0cb1043d7ae2c7aea953b0 (clean)
== [4/12] unit tests: pytest -m "not evidence" -q
2880 passed, 96 deselected in 1552.48s (0:25:52)
-- PASS unit tests (1554.0 s)
== [5/12] layers on kits: specfirst.score.layergate.layers_check: ...
train kit 1: arms S and C, the stub reader on docs, person, extra:shells: passed
...
dev kit 5: arm S: passed
  kit-001, visible: columns by layer {'printed': 17, 'used': 30, 'conformance': 14}; second build the same; the gold ADaM given unchanged: all right
    planted, a value of a printed column (adam:ADAE.AESDTH): moved printed, results, cells -- found
    planted, a value of a used column (adam:ADAE.AEDECOD): moved used -- found
    planted, a value of a conformance column (adam:ADAE.AEACN): moved conformance -- found
...
-- PASS layers on kits (113.9 s)
== [6/12] end-to-end rows: specfirst round record and round show on the 25 runs: ...
    docs S C notes none -: runs 5
      visible  decisions 16/35  ADaM printed 13991/14226  results 26/157 (+107)  cells 21/88  outputs identical 0, accepted 0, differs 5
      twin     decisions 16/35  ADaM printed 15633/15949  results 20/157 (+107)  cells 14/88  outputs identical 0, accepted 0, differs 5
...
  planted, a run with another hash of mod-ae-emergence, on the path: found (left out as not_current; unchanged, in the round of the 25 runs, not left out)
  planted, a key of the path that is no unit: found (conditions/path: a key is no unit of a catalog)
  planted, a hash of the path that is not the checkout's: found (conditions/path/mod-ae-emergence: not that of the checkout now)
-- PASS end-to-end rows (154.3 s)
== [7/12] content check: ...
the record of tfl-ae-summary on 5 kits: 0 problems
the same record as a sealed round with its freeze tag: 0 problems
...
-- PASS content check (24.6 s)
== [8/12] round record: ...
round 001 of tfl-ae-summary (table_family): 5 train kits, 5 lines
...
  left out: none; cost USD 0.0066
written again: exit 1 (round record: tfl-ae-summary/round-001.json exists: a round record is written once)
made again from the same runs: the same bytes
-- PASS round record (808.3 s)
...
PASS  environment          0.5 s
PASS  pins                 1.3 s
PASS  lint                 0.1 s
PASS  unit tests        1554.0 s
PASS  layers on kits     113.9 s
PASS  end-to-end rows    154.3 s
PASS  content check       24.6 s
PASS  round record       808.3 s
PASS  rounds frozen        1.2 s
PASS  scratch removed      0.1 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE read-1e: PASS

clean clone gate read-1e: PASS (clone: /tmp/specfirst-clean-5OuQWG/specfirst)
copied: the clone's build/gates/read-1e/ to build/gates/read-1e/clone/ here
clone deleted: /tmp/specfirst-clean-5OuQWG
```

The unit tests of the clean clone are those of 8016f2b, so they cover the
merge of 7d59929 (a0fa8b6) and the plant of `keys` through a record (the
base: no second `make test` in the worktree). CI on 8016f2b: ci
(48945219116) and reader (48945219176), success.

### The merge of track/exam (9fc57fd) into the branch

At the base's word (2026-12-12), 9fc57fd merges track/exam at ee5b7da
(exam-1 and exam-2, its code final at 3fc0610) before exam lands, so the
gates run on the code main will hold. Five files conflicted, and each kept
both sides:

- src/specfirst/score/scorer.py: `Result` holds read-1e's `layers`, then
  exam's `split` and `seen`; its one construction passes
  `split=case.split, seen=case.seen`, and read-1e's `gold_binds` follows.
- src/specfirst/score/rounds.py: the docstring keeps read-1e's paragraph
  on the rows and exam's on `seen`; the places named and left empty are
  `review` and `pilot_p2`.
- CLAUDE.md and docs/rounds/README.md: both lines.
- docs/lessons.md: exam's lessons 183 to 190 kept; read-1e's rows
  renumbered 191 to 194, and the references in this report and the state
  with them (review P3-N3).

On the resolved merge, before its commit: `make lint`, all checks passed;
`make ascii`, 1801 files, 0 with non-ASCII bytes; the lessons, 194 rows
numbered 1 to 194; `python -m specfirst.release check` refused the merge
before its commit ("[Unreleased]: lists ADR-041, which git did not add in
the history up to HEAD") and held after it; the plants of point 4 in
test_rounds.py, test_layers.py (44 passed), test_repeats.py with
test_canary_lines.py (66 passed), test_seen.py with test_progress.py (85
passed).

### Review pass 3: the exam job's kit sets (915bed4, 0f5369f, 7bae15f)

Review pass 3 on 9fc57fd was not signed (P3-F1): exam's
`job.record_round` called `rounds.make` without `kit_sets`, and read-1e's
`make` refuses a dev or sealed round that does not name how its kit sets
are held (ADR-046 decision 8), so every round the exam job writes would
have been refused. exam's own test of the step stood in for `make` with
the signature `make` had on exam's branch, so it passed on the merge too
(lesson 195). The base approved the fix in this branch (2026-12-12):
`kit_sets="seeds"` in `record_round` and nothing else in job.py, a test
through the real `make` on a dev and a sealed round, and one test that a
call without `kit_sets` fails.

Plants first (915bed4): test_exam_job.py's stand-ins take `kit_sets` as a
keyword and assert "seeds"; test_rounds.py runs `record_round` through the
real `make` on a dev round and a sealed one, and through a wrapper that
drops `kit_sets`. On 915bed4, held (rounds-p3f1-test):

```
$ python -m pytest -q tests/unit/test_exam_job.py::test_the_record_step_writes_one_record_per_unit_and_prints_counts \
    tests/unit/test_rounds.py::test_the_exam_jobs_record_step_names_seeds_to_make_on_a_dev_and_a_sealed_round \
    tests/unit/test_rounds.py::test_the_exam_jobs_record_step_without_kit_sets_fails_through_the_real_make
E       AssertionError: ['exam: FAILED (TypeError)']
E           AssertionError: ['exam: FAILED (RoundError)']
FAILED tests/unit/test_exam_job.py::test_the_record_step_writes_one_record_per_unit_and_prints_counts
FAILED tests/unit/test_rounds.py::test_the_exam_jobs_record_step_names_seeds_to_make_on_a_dev_and_a_sealed_round
2 failed, 1 passed in 183.38s (0:03:03)
```

The fix (0f5369f): `rounds.make(..., freeze or None, kit_sets="seeds")`
in `record_round`, and the local `rows` of `rounds.make` renamed
`seen_rows`, as it shadowed the module's function of `round show` (review
P3-N1). The same three tests after it: `3 passed in 1367.93s (0:22:47)`.
`record_round` makes one record per unit of the runs' task, so the test
through the real `make` scored every unit, on both rounds. 7bae15f gives
the test's copied run one unit, and the test asserts the one record it
writes; the three tests, held, on 7bae15f:

```
$ python -m specfirst.resources hold rounds-p3f1-test -- ...      (the same three tests, then make test)
heavy lock /run/lock/specfirst-heavy.3.lock: taken after 59 min (slot 3, processors 12-15)
...                                                                      [100%]
3 passed in 270.06s (0:04:30)
```

The other callers of `rounds.make` pass `kit_sets` or make train rounds
(reviewer, pass 3b): `specfirst round record` passes "ledger", gate3a's
round and test_api.py's are of train kits.

### The merge of main (449dcaf) into the branch

6bec739 merges main at 449dcaf: exam's merge b3e7a87 (exam-1 and exam-2)
and exam's state after it (17bc6c3). Beyond what the branch had from
track/exam, main brings docs only:

```
$ git diff --stat 7bae15f 6bec739 -- src tests r standard env scripts
$ git diff --stat 7bae15f 6bec739
 docs/reports/exam-1.gate.log  | 94 +++++++++++++++++++++----------------------
 docs/reports/exam-1.md        | 32 ++++++++++++++-
 docs/reports/exam-1.review.md | 76 ++++++++++++++++++++++++++++++++++
 docs/reports/exam-2.gate.log  | 92 +++++++++++++++++++++---------------------
 docs/reports/exam-2.md        | 36 ++++++++++++++++-
 docs/state/exam.md            | 48 +++++++++++++++-------
 6 files changed, 267 insertions(+), 111 deletions(-)
```

So the gates on 7bae15f, below, hold for it (the base, 2026-12-12), and
the docs-only checks ran on the merge:

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1801 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 194 rows, numbered 1 to 194, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q
147 passed in 366.33s (0:06:06)
```

### The gates on 7bae15f, the final commit of the code

The merge of main above changes no file under src/, tests/, r/,
standard/, env/ or scripts/, and this docs commit only the ID of one
record of standard/BACKLOG.yaml there. On 7bae15f, each with a slot of
the heavy lock (the gate's lines that name the kits of its seeds left
out):

```
$ python -m specfirst.resources hold rounds-p3f1-test -- ...      (the three tests above, then make test; make lint after)
== make test start 2026-12-12T13:20:30Z
3115 passed, 96 deselected in 8957.17s (2:29:17)
== make test exit 0 end 2026-12-12T15:54:56Z
All checks passed!
== HEAD at the end 7bae15f (start 7bae15f), changed files 0

$ bash scripts/clean_clone_gate.sh read-1e
heavy lock /run/lock/specfirst-heavy.3.lock: taken after 5 min (slot 3, processors 12-15)
commit:     7bae15ff4c659141dcf125b30e5e497b10135a2b
== [4/12] unit tests: pytest -m "not evidence" -q
3115 passed, 96 deselected in 1898.58s (0:31:38)
...
PASS  environment          0.5 s
PASS  pins                 2.4 s
PASS  lint                 0.2 s
PASS  unit tests        1899.9 s
PASS  layers on kits     103.4 s
PASS  end-to-end rows    148.1 s
PASS  content check       23.0 s
PASS  round record       932.6 s
PASS  rounds frozen        1.3 s
PASS  scratch removed      0.1 s
PASS  cache untouched      0.2 s
PASS  ASCII                0.1 s
GATE read-1e: PASS
clean clone gate read-1e: PASS
== read-1e clean clone exit 0 at 2026-12-12T13:15:35Z

$ bash scripts/clean_clone_gate.sh exam-2
heavy lock /run/lock/specfirst-heavy.3.lock: taken after 213 min (slot 3, processors 12-15)
commit:     7bae15ff4c659141dcf125b30e5e497b10135a2b
== [4/12] unit tests: pytest -m "not evidence" -q
3115 passed, 96 deselected in 2997.51s (0:49:57)
...
== [8/12] the job: exam kits, round (a planted API), record as processes on five dev kits, then on five sealed kits held to their freeze tag; their output against #47's content check
  exam kits: 5 dev kits written, a process of its own: passes
  exam round: the reader through a planted API, counts only: passes
  exam record: 4 round records, written once: passes
    mod-ae-emergence/round-001.json: split dev, freeze None, 5 kits, 1 lines, left out 0 (set_unknown 0)
      #47's check of a committed record: passes
...
  a sealed round:
  exam kits: 5 sealed kits written, the code that of the freeze gate-freeze-1: passes
  exam round: the sealed kits through a planted API: passes
    mod-ae-emergence/round-002.json: split sealed, freeze gate-freeze-1, 5 kits, 1 lines
...
  exam record: 4 sealed round records, kept: passes
...
-- PASS the job (613.8 s)
...
PASS  environment          0.8 s
PASS  pins                 2.6 s
PASS  lint                 0.1 s
PASS  unit tests        2999.4 s
PASS  seeds                1.3 s
PASS  not run              0.0 s
PASS  refusals             5.0 s
PASS  the job            613.8 s
PASS  workflow             0.4 s
PASS  scratch removed      0.4 s
PASS  cache untouched      0.4 s
PASS  ASCII                0.0 s
GATE exam-2: PASS
clean clone gate exam-2: PASS
== exam-2 clean clone exit 0 at 2026-12-12T16:58:14Z
```

The gate exam-2's check "the job" runs the exam job's record step, through
the real `make`, on a dev round and on a sealed one held to its freeze
tag: at 9fc57fd both would have been refused (P3-F1).

## The base's two points before "ready"

1. Round files committed, at the merge:

```
$ git ls-files docs/rounds/      (6bec739, the merge of main; the docs commit after it adds no round file)
docs/rounds/README.md
```

   The README alone: round@0 takes the keys of decision 6 as its
   recommendation says.

2. `unpriced` and `not_read_back` in `rounds.FAILURES`: both are, with a
   plant each. `not_read_back` (an API run, or a CLI run whose record
   holds answers or whose out/decisions.jsonl does not read back) has been
   in `rounds.NO_SCORE` since e899295. `unpriced` came to main with
   read-3a's amendment (c1ee7b5) after this point was asked; rounds lands
   second, so it adds it (edaed33). The guard,
   test_every_reason_and_failure_a_run_can_record_is_a_kind_a_round_counts,
   reads the reasons of `runs.score_reasons` from their source. Its first
   form read literal pairs only and missed both of read-3a's new reasons:
   `unpriced` stands in a conditional expression and the CLI's
   `not_read_back` in the helper `_read_back`. It is widened (5672405) to
   read both branches of a conditional, a name the module binds to a
   string, and the functions of `runs` that `score_reasons` calls by name,
   and it now asserts `unpriced` is found. The CLI plants of test_rounds.py
   were adapted to main's `_read_back`: the record of a run that is scored
   shows its decisions read back (`outputs.decisions.jsonl`: lines and
   records); three records that do not read back (lines that are no JSON
   object, no file, not UTF-8) and one with no `outputs` are planted as
   `not_read_back`. Every failure kind the API reader writes on main is in
   `rounds.FAILURES`; a CLI run records no failure kind.

## Found on the way, fixed here

- The full make test of the merge of main through e2cae97 failed eight
  tests of test_progress.py: site-2's `progressgate._round` copied the dev
  example's `kit_sets` into a train round, which decision 8 refuses. Fixed
  in e216239 (lesson 192).
- Run 1 failed two tests of the round record: the path did not name the
  round's own unit. The scorer's compile (`Machine.compile`) binds the
  ADaM columns a decision writes and nothing more; the ARS elements and the
  parts of layout a decision sets are added by `compiler.bind_tables`,
  which the kit ran when it was written (gold/spec/compile.json). So no
  table family's decision was on the path. The path now reads each
  decision's binds there (298a552), the file test_score_kit.py already
  holds `kits.OWNING_LAYER` against; the amendment's "the compile of the
  gold vector" is that file. The tests of `layers.on_path` had passed on
  binds written by hand (lesson 193).
- `CHANGELOG.md` did not list ADR-046 after the merge of main
  (`python -m specfirst.release check` failed); listed in b3af128.
- The "Gates passed" list of `CHANGELOG.md` lacked read-1d (its report and
  review are on main), and "Schema versions" lacked round@0: both added in
  the docs commit after 6bec739, at the base's word (2026-12-12).
- exam's record step of the job called `rounds.make` without `kit_sets`
  (review P3-F1): fixed in 0f5369f, plants first (lesson 195; above,
  "Review pass 3").

## Read-3's reasons, and the round fails closed

ADR-039, amendment of read-1e, point 4 (approved 2026-12-12 by the base
session for the owner, with three edits of its words). Asked by the base
session for the owner after read-3's second amendment of ADR-038:

- `rounds.NO_SCORE` takes `unpriced` (read-3a's amendment, on main) and
  `keys` (out/decisions.jsonl names a key twice or a key the task does not
  ask for), read-3's second amendment, not on main yet; also `no_record`
  (started.json and no run.json), a name the content check knows, which no
  round counts: such a folder refuses the round. `keys` is planted through a stand-in for
  `runs.score_reasons`, as read-3 gives it, not through read-3's code: a
  kind the round counts, which the content check takes in `failed`.
  round.schema.json is unchanged: its `failed` counts take a pattern, and
  the closed list is the content check's (`rounds.FAILURES`).
- `rounds.make` refuses a run whose reason for no score is no kind of
  `rounds.FAILURES`, before anything is counted; the refusal names neither
  the kind nor the run.
- `rounds.find_runs` refuses a folder with started.json and no run.json,
  given or in a folder given. Before, a folder of runs skipped it without
  a word. The refusal says the run may still have cost money (read-3
  charges its whole budget against the cap, the most it could have
  cost), that a round counts
  no run it cannot read, and that a run moved away is in no round record,
  so it is named, with what it may have cost, in the round's report. It
  names no folder, whose name may hold its kit's ID. read-3a's gate makes
  a round of its folder runs-api, which holds no such folder.
- Whether a run is scored is `runs.no_score`, never the record's `passed`:
  read-1e did so already. A CLI run whose only problem of its output files
  is not of its keys (a citation, say) is scored: the output-problem case
  of test_the_kind_of_a_run_without_a_score_is_the_first_reason_of_no_score
  and the plant "output" of
  test_a_round_leaves_out_the_runs_no_score_leaves_out (a copy of the
  stub's run that says `passed: false`, counted on its line).

Plants: test_a_round_refuses_a_run_whose_reason_it_does_not_count (new),
test_the_kind_of_a_run_without_a_score_is_the_first_reason_of_no_score and
the guard, each failing with its fix undone alone (run 3, above).

Until read-3's second amendment of ADR-038 is on main, no round record is
written: before it, a CLI run whose decisions repeat a key or name one not
asked for is scored on its first record of the key (review N2; point 4).

## The review's findings (pass 1, on 55c3ea0)

- F1 (blocking), fixed in edaed33. At stage T the scorer builds the gold
  vector again on the stage-C gold's ADaM (`scorer.staged`), and a build
  on given ADaM runs no ADaM (`Machine._build`): it had no `derives_from`
  edges and no working columns. `layers.mark` and `layers.on_path` read
  both, so on a stage-T line a column a printed column derives from went
  to conformance, as did a column used only through derivation or a
  working column, and a decision bound to such a column left the path.
  `staged` now gives the stage-T gold the stage-C gold's edges and
  working columns (the same values each time: the build is cached).
  Attribution reads them too, but at stage T both builds stand on the same
  ADaM, so it finds no ADaM difference to walk either way. Plants:
  test_the_gold_of_stage_t_is_marked_and_walked_as_the_gold_of_stage_c
  (test_layers.py, a machine that builds as `Machine._build` does) and, on
  a kit, test_the_gold_of_both_stages_has_one_layer_per_column_and_one_path
  and the per-layer `of` of arm C equal at both stages (test_score_kit.py).
  The gate's rounds are of stage C, which is why nothing there saw it
  (lesson 194).
- N1, fixed in edaed33: a dataset left out as a whole (`adam:<DATASET>`
  in the candidate's pending) counts every value of it as waiting, not
  wrong. Plant: test_a_dataset_that_waits_as_a_whole_leaves_every_count_and_is_counted_apart.
- N2, for the read track: a CLI run whose decisions.jsonl holds a key
  twice or a key the task does not ask for is scored on the first record,
  where an API run with the same file is `invalid_output`. read-3's reason
  `keys` closes it for a run recorded after ADR-038's second amendment,
  and point 4 of ADR-039's amendment states the exception; a record made
  before it reads as before (standard/BACKLOG.yaml
  `i52.keys-before-amendment`, open).
- N3: the guard now reads conditional expressions, names bound to strings
  and the helpers of `runs`; the kinds `api.classify` gives as a `.get`
  default (`unexpected_stop`, `http_error`) stay listed by hand in
  `rounds.API_FAILURES`. runs.py exporting its reasons would close it
  (below, for other tracks).
- N4: docs/rounds/README.md now says that `round record --out` of a dev or
  test round still appends its line to the ledger.
- N5: the first row of the table above names the whole of decision 1's
  `used`; run 2 shows the command as given to `resources hold`.
- N6: the two stale lines of "Left open" in docs/state/read.md are gone.
- N7: test_a_decision_that_binds_one_element_alone_is_on_the_path_exactly_when_it_is
  (test_layers.py) binds one element alone to a decision for each kind of
  element on the path (the output, the analysis, its analysis set, data
  subset, method and grouping, a column it reads, one that column derives
  from, a working column), and four that are on no path; the gate's plant
  of `not_current` now also holds that the same run, unchanged, is not
  left out in the round of the 25 runs. round.schema.json has no invalid
  examples for the new keys: standard/schemas/ changes only through an ADR,
  and the content check's plants hold `adam.core` and `conditions.path`.

## Found, for other tracks (not changed here)

- Exam (review P3-N2): the content check takes a line whose `seen`
  exceeds its `of`, or whose `of` is not the line's `kits`; the round
  schema's text still says `seen` is null until exam is on main, with no
  example of a filled `seen`. The schema changes only through an ADR.
- Read track: `runs.py` could export its reasons of no score as a
  constant; the round's test reads them from the source of
  `score_reasons` meanwhile (review N3).
- Read track (review N2): a CLI run with a key twice or a key the task
  does not ask for is scored on its first record; read-3's `keys` closes
  it for a run recorded after ADR-038's second amendment. A record made
  before it reads as before: `i52.keys-before-amendment` (open), for
  later rounds over old folders.

## Limits

- `adam.core` is null until a CORE pin with ADaMIG rules (ADR-006).
- The path is the gold vector's (the kit's compile): an element a
  candidate's other value binds and gold does not is not on it.
- A unit outside a run's task scope is scored with the checkout's own
  version, which `conditions.path` names (amendment, point 5).
- `adam` and `ard` are of the kit's whole ADaM and ARD, whatever the unit
  (amendment, point 3): a table family's line counts columns that only
  another unit's outputs print.
- No round file is committed in #52: the gate writes its rounds to scratch,
  and the first committed round comes from read-3's fresh runs.

## For the owner

Nothing waits on the owner. ADR-046 and its amendment were approved
through the base session under the owner's delegation for this wave. The
layers follow PLAN.md 9.3 as written; the conformance layer is credited
to no one, and its CORE count stays empty until CORE has rules for ADaM.
