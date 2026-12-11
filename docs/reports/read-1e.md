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
| mark each ADaM variable with its layer, from the gold graph | `layers.mark`: printed (an analysis behind a gold cell reads it, in any role, or a column it derives from), used (a decision of the gold vector writes it, or a working column of it), conformance (the rest) (ADR-046, decision 1) | test_layers.py; gate check "layers on kits": the columns by layer of 5 kits on both datasets |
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
(lesson 180):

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

```
$ python -m specfirst.resources hold rounds-read1e-test2 -- python -m pytest -q -p no:cacheprovider tests/unit/test_rounds.py -rf --tb=short
....................................                                     [100%]
36 passed in 2272.03s (0:37:52)
$ python -c 'layergate.layers_check(root, print); layergate.rows_check(root, print)'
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

The full unit tests on the code of the merge run in the clean-clone gate
(its check "unit tests"), below.

### The gate on a clean clone

CLONE_GATE

## The base's two points before "ready"

1. Round files committed, at the merge:

```
$ git ls-files docs/rounds/
LSFILES
```

   The README alone: round@0 takes the keys of decision 6 as its
   recommendation says.

2. `unpriced` and `not_read_back` in `rounds.FAILURES`. `not_read_back`
   (an API run, or a CLI run whose record holds answers, not all read
   back into output files) is in `rounds.NO_SCORE`, planted since e899295.
   `unpriced` is not a reason on main (cf80a27): `runs.score_reasons` gives
   none for an API run whose model the price list does not know; the run is
   marked over budget ("no price for ...") and scored, as `runs.no_score`
   says. It comes with read-3's K13 (on `track/read`). A new test,
   test_every_reason_and_failure_a_run_can_record_is_a_kind_a_round_counts,
   reads the reasons of `runs.score_reasons`, the failures the API reader
   writes (`_failure`) and the kinds of `api.classify` from their source and
   holds each in `rounds.NO_SCORE` or `rounds.FAILURES`, so whichever of
   read-3 and rounds lands second must add `unpriced` to `NO_SCORE`; it also
   holds a CLI record whose answers are not all read back as
   `not_read_back`. Every failure kind on main is in `rounds.FAILURES`; a
   CLI run records no failure kind.

## Found on the way, fixed here

- The full make test of the merge of main through e2cae97 failed eight
  tests of test_progress.py: site-2's `progressgate._round` copied the dev
  example's `kit_sets` into a train round, which decision 8 refuses. Fixed
  in e216239 (lesson 181).
- Run 1 failed two tests of the round record: the path did not name the
  round's own unit. The scorer's compile (`Machine.compile`) binds the
  ADaM columns a decision writes and nothing more; the ARS elements and the
  parts of layout a decision sets are added by `compiler.bind_tables`,
  which the kit ran when it was written (gold/spec/compile.json). So no
  table family's decision was on the path. The path now reads each
  decision's binds there (298a552), the file test_score_kit.py already
  holds `kits.OWNING_LAYER` against; the amendment's "the compile of the
  gold vector" is that file. The tests of `layers.on_path` had passed on
  binds written by hand (lesson 182).
- `CHANGELOG.md` did not list ADR-046 after the merge of main
  (`python -m specfirst.release check` failed); listed in b3af128.

## Found, for other tracks (not changed here)

- Base: the "Gates passed" list of `CHANGELOG.md` lacks read-1d (its
  report and review are on main), and "Schema versions" lacks round@0.
- Read track: `runs.py` could export its reasons of no score as a
  constant; the round's test reads them from the source of
  `score_reasons` meanwhile.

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
