# Review of read-1e (issue #52, ADR-046)

Reviewer: a fresh-context session (rule R7). Correctness only, no style.

Commit reviewed: 55c3ea0602a1bbda781f362db340e4e3d27f57fd (branch
track/rounds). The work package is `git diff origin/main...55c3ea0` (main
at cf80a27 merged in as 336291e); its code last changed in 298a552. The
report docs/reports/read-1e.md is committed with its clean-clone section,
its `git ls-files` output and two lines of docs/state/read.md still
placeholders (CLONE_GATE, LSFILES, READ1E_GATE, READ1E_MERGE), as expected.

Read: CLAUDE.md; PLAN.md 9.3; ADR-046 (decisions 1 to 9 and the amendment
after score-parts, points 1 to 8); ADR-039's amendment of read-1e; ADR-033
(parts, verdicts, planning); ADR-037 decision 15; ADR-016 decision 4;
docs/rounds/README.md; docs/state/read.md section "rounds"; lessons 180 to
182; the report; the diff of src, tests, standard, docs/decisions,
docs/rounds, CLAUDE.md and CHANGELOG.md: layers.py, layergate.py,
scorer.py, rounds.py, roundcheck.py, roundgate.py, roundledger.py, kit.py,
report.py, the gate read-1e in gates.py, round.schema.json and its
examples, test_layers.py, test_rounds.py, test_roundledger.py,
test_score_kit.py, the progress fixtures of rounds; and what they rest on:
candidate.py (Build, `_build`, `_adam`, `vector`, pending), compiler.py
(pending mode, `bind_tables`, `manifest`), gen/gold.py (`reach`,
compile.json), attribute.py (`analysis_parts`), harness/runs.py
(`score_reasons`, `no_score`), harness/api.py (`_failure`, `classify`),
harness/outputs.py (`key_problems`). The logs of the executor's runs:
C:\Users\<user>\AppData\Local\Temp\claude\s\660678083762\scratchpad\
read1e-test.log, read1e-test2.log and fulltest3.log.

## Commands and output

Under WSL in /mnt/d/trial_work/specfirst-rounds after `. scripts/env.sh`,
HEAD 55c3ea0, `git status --short` empty before; after, this file only. `<scratch>` is
C:\Users\<user>\AppData\Local\Temp\claude\s\660678083762\scratchpad; my
probes are there (rv_*.py). No kit was written by me outside the heavy
lock; the full test_rounds.py and the gate checks are the executor's run 2
on 298a552 (read1e-test2.log: test_rounds 36 passed, "layers on kits" and
"end-to-end rows" True) and CI.

Light tests by node ID (lesson 119; the 18 tests of test_rounds.py that
take no kit fixture, listed in <scratch>\review-ids.txt):

```text
$ python -m pytest -q -p no:cacheprovider tests/unit/test_layers.py \
    tests/unit/test_schemas.py tests/unit/test_roundledger.py $(cat review-ids.txt)
273 passed in 79.95s (0:01:19)
$ ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 1751 files checked, 0 with non-ASCII bytes
$ git ls-files docs/rounds/
docs/rounds/README.md
$ gh run list --repo xjw1001001/specfirst --branch track/rounds
ci on 298a552: success (2779 passed, 36 skipped, 96 deselected)
ci on 55c3ea0: in progress at the time of this review
ci on fee64ee: failure (the two tests of run 1, as the report says)
```

Mutation check of ADR-039's read-1e amendment, point 1 (the base
session's point a). The tree of 55c3ea0 was extracted to /tmp/rounds-review
(`git archive`), each line of the rule undone alone there, and three no-kit
tests run there (`test_the_kind_of_a_run_without_a_score_is_the_first_reason_of_no_score`,
`test_every_reason_and_failure_a_run_can_record_is_a_kind_a_round_counts`,
`test_a_round_holds_an_api_run_that_failed_sealed_or_without_its_task_folder`;
`python <scratch>/rv_mutate.py`; the folder was deleted afterwards):

```text
specfirst imported from /tmp/rounds-review/src/specfirst/__init__.py
baseline: exit 0: 3 passed
probe: exit 1 (FAILS, found)
sealed: exit 1 (FAILS, found)
canary: exit 1 (FAILS, found)
task_folder: exit 1 (FAILS, found)
not_read_back: exit 1 (FAILS, found)
not_read_back (CLI): exit 1 (FAILS, found)
no_end (end): exit 1 (FAILS, found)
no_end (over budget): exit 1 (FAILS, found)
command: exit 1 (FAILS, found)
tools: exit 1 (FAILS, found)
failure_kind strips failed:: exit 1 (FAILS, found)
NO_SCORE without sealed|canary|task_folder|not_read_back|no_end|command|tools: each exit 1 (found)
restored: exit 0: 3 passed
```

A reason added to the rule (`python <scratch>/rv_mutate2.py`):

```text
a literal pair: exit 1 (found)
a pair whose kind is a name: exit 0 (NOT FOUND)
an API failure: exit 1 (found)
```

The layers without `derives_from` edges and working columns, as a gold
build of stage T holds them (`python <scratch>/rv_tmark.py`: the hand-made
gold of test_layers.py with `edges` and `through` emptied):

```text
marked otherwise: [('adam:ADAE.ASTDT', 'printed', 'conformance'),
  ('adam:ADSL.ARM', 'printed', 'conformance'), ('adam:ADSL.BMIBL', 'used', 'conformance'),
  ('adam:ADSL.HEIGHTBL', 'used', 'conformance'), ('adam:ADSL.RACEFL', 'used', 'conformance')]
```

The same on a kit (`python -m specfirst.resources hold rounds-review-staget
-- python <scratch>/rv_staget.py`: one kit without R, the layers of the
gold of stage C and of stage T, arm C's shares at both stages) was queued
at 23:54Z, had no slot 85 minutes later while later jobs took the slots,
and was cancelled (`resources cancel`, exit 15, nothing written). F1
rests on the code read and the probe above.

A dataset that waits as a whole (`python <scratch>/rv_waitds.py`: the
hand-made gold, a candidate without ADAE, pending `adam:ADAE` as the
compiler writes it, then pending each column of ADAE):

```text
whole ADAE waits: {'printed': {'right': 12, 'of': 24}, 'conformance': {'right': 6, 'of': 12}, 'waiting': 0}
each ADAE column waits: {'printed': {'right': 12, 'of': 12}, 'conformance': {'right': 6, 'of': 6}, 'waiting': 18}
```

The content check on the fixtures and examples (`python
<scratch>/rv_fixtures.py`): the three progress fixtures of rounds and the
three valid examples give `[]`; their `adam` and `ard` are counts, their
`path` keys units, their values hashes of the form of a placeholder.

## What holds

- Decision 1 (`layers.mark`, on a stage-C gold build): printed is the
  `derives_from` closure of what the analyses behind gold cells read, in any
  role; used is what any analysis reads, or a column whose own, working or
  upstream column a decision binds, closed under `derives_from`;
  conformance the rest. Every output column of gold has one layer.
  test_layers.py plants each kind and each way of being used.
- Decisions 2 and 3: values matched on the record keys both tables hold; a
  missing dataset, a missing column, or other records give the whole as
  wrong; a column that waits leaves `of` and is counted in `waiting`; the
  ARD rows of an analysis that waits leave `of`, extra rows apart;
  `core` is always null; conformance is printed as credited to no one and
  is in no row of `round show`; attribution is untouched.
- Amendment points 4 to 6 (`layers.on_path`, `rounds.path_of_units`): the
  elements are the output, `analysis_parts` of each analysis behind a cell,
  the closure of what those analyses read with each column's working
  columns, and the layout of the output's unit; the binds come from the
  kit's gold/spec/compile.json (`compiler.bind_tables` fills ARS and
  layout binds; the scorer's compile holds ADaM binds only, lesson 182).
  `not_current` leaves out a run holding another hash of a unit on the
  path, not one holding no hash of it; own unit, core and machine as
  before. The strict check holds each path hash to the checkout, the
  committed check to its form; a key that is no unit is refused without
  repeating it.
- Amendment points 2 and 3: parts over the outputs produced, verdicts over
  the outputs of gold, planning filtered to the family's own variants (a
  module all); `_add` lets a None add nothing and never replace a dict, so
  planning is the sum over the runs whose plan was read and null when none
  was; `adam` and `ard` are of the kit and summed over scored runs.
- Decision 7 and amendment point 8 (layergate.py): the marking is the
  stage-C gold's; each plant is the gold ADaM with one value of a non-key
  column changed, built at stage T; a used or a conformance plant holds
  only if it moved exactly its own layer, a printed plant only if it moved
  printed, results and cells and no other layer, so none passes without a
  move. The honest unchanged ADaM must move nothing. P1 uses a second
  `Machine`, whose build and compile caches are its own. An empty layer is
  said and skipped. Record keys (`RECORD_KEYS` present) are never changed.
- Decision 5, amendment point 7: `rows` prints one line per line of runs
  and one per dataset, "no run scored" for a line without a build, then the
  units on the path; `round show` prints nothing of a record the content
  check refuses but its number of problems.
- Decision 6: round@0 gains `build.<dataset>.adam` and `.ard` and
  `conditions.path` (with `kit_sets` of decision 8); all counts, null or
  hashes; path keys held to the units of the catalogs by the check.
  `git ls-files docs/rounds/` names the README alone, so round@0 may take
  them.
- The base session's point 8: `not_read_back` is in `NO_SCORE` and covers a
  CLI record that holds answers (planted); `unpriced` is no reason on main
  (an API run over budget is scored, `runs.score_reasons` reads
  `over_budget` for the CLI only). The source-reading test is not vacuous:
  its guard sets fail when the parse finds nothing (see N3 for what it
  misses).
- Privacy (ADR-016 decision 4): the report cuts the gate's lines that name
  kits; the layer counts it shows are of the five train kits; no kit ID,
  seed, decision ID or canary in the diff's tests, fixtures, lessons,
  state or report (of the kit-ID-form strings of these files, those in
  test_rounds.py are not in this diff, and test_roundledger.py's is made
  up for a plant).
- CLAUDE.md is 59 lines; CHANGELOG lists ADR-046.

## Findings

F1. Blocking. At stage T the layers are marked on a gold build that has no
`derives_from` edges and no working columns. `scorer.staged`
(src/specfirst/score/scorer.py:123-127) builds the stage-T gold on the
ADaM given; `Machine._build` then skips `_adam` (candidate.py:495-498),
and only `_adam` sets `edges` and `through` (candidate.py:539-540).
`layers.mark` (layers.py:84-108) reads both, and `scorer.run` passes that
gold to `layers.score` (scorer.py:208, :229), for `score kit`'s stage-T
lines (kit.py) and for every stage-T line of a round (rounds.Scorer.score).
Failing input: any stage-T run (`run arm --stage T`) in a round, or
`specfirst score kit`. On the stage-T gold a column that a printed column
derives from and no analysis reads directly moves from printed to
conformance, and a column used only through `derives_from` or a working
column moves from used to conformance (probe rv_tmark: ASTDT and ARM
printed to conformance; BMIBL, HEIGHTBL, RACEFL used to conformance). So
the stage-T line counts the same kit's ADaM in other layers than the
stage-C line, against decision 1 (the closure of `derives_from`) and
amendment point 3 ("of the kit"); conformance, credited to no one, takes
values that reach printed numbers. A committed round with a stage-T line
would keep those counts for good (no round file ever changes). Nothing
sees it: test_score_kit.py checks the text of the stage-T line, not its
counts against stage C; the gate's rounds are all stage C, and
`layers_check` marks on the stage-C gold (layergate.py:172). The same
gold makes `on_path` (layers.py:111-145) find no closure and no working
column at stage T. Fix: give the stage-T gold the `edges` and `through`
of the stage-C gold it is made from (in `staged`), or mark on the stage-C
gold; plant: in test_score_kit.py (its fixture scores both stages) the
`of` of each layer of arm C is the same at stages C and T, and the layer
of every column is the same on the two gold builds.

N1. Non-blocking. A dataset left out as a whole for a decision without a
value is counted wrong, not waiting. The compiler's pending mode writes
`adam:<DATASET>` for it (compiler.py:584); `layers.score` takes only
column keys (layers.py:209, `column in waits`), so every value of that
dataset counts as wrong in its layer and `waiting` stays 0 (probe
rv_waitds). Not reachable on today's slice (ADSL and ADAE: no decision
without a value writes their keys, order or row templates), reachable once
one does. Fix: count every column of a dataset whose `adam:<DATASET>`
waits as waiting; plant it in test_layers.py.

N2. For the base session, its point b. ADR-037 decision 15 voids an API run
whose decisions.jsonl holds a second record of a key or a key the task
does not ask (`outputs.key_problems`, api.py:888), because these change
which decisions the scorer reads, and keeps the two readers comparable. A
CLI run with the same file is scored by `runs.no_score`, and so by the
round: the scorer takes the first record of a key (candidate.py:276), so
a CLI reader that writes a value and then corrects it is scored on the
first, where the API run is `invalid_output`. ADR-039's amendment point 1
("A CLI run whose output files have a problem is scored") holds for the
other problems, not for these two. The round takes no_score's rule on
purpose (the ledger and `run repeats` count the same runs), so the fix is
the read track's: a reason for a CLI run's key problems in
`score_reasons`, and the amendment's sentence naming the exception.

N3. The source-reading test (point 8) catches a reason written as a literal
pair or a `_failure("...")` call; a kind passed by name escapes it (probe:
"a pair whose kind is a name", NOT FOUND), as do kinds inside a
conditional expression or a `.get` default in `classify` (today
`spend_limit`, `http_error` and the stop reasons, which `API_FAILURES`
lists by hand). Sound for the code as it is; the report's suggestion that
runs.py export its kinds would close it.

N4. `round record --out DIR` of a dev or test round needs `--ledger` and
appends the round's line after writing the record into DIR
(rounds.py:1067-1071), though the record is not in the checkout. A
preview to scratch then holds that round number and its kit sets in the
ledger: the real record of the same number is refused ("in the ledger
already"), and `round check --ledger` reports nothing about a line
without a committed record. Say so in docs/rounds/README.md, or append
only when the record goes into the checkout.

N5. The report. Its first table describes `used` as "a decision of the gold
vector writes it, or a working column of it" (docs/reports/read-1e.md:18);
decision 1 also counts a column an analysis reads, one that derives from
a decided column, and one a used column derives from. Run 2's second
command is shown as `python -c 'layergate.layers_check(root, print); ...'`,
not as the command given to `resources hold` (rule R8). After F1, the
report needs the run of the changed code.

N6. docs/state/read.md "Left open", lines 933 and 936, predate the
amendment of ADR-039: API runs are no longer `set_unknown` (point 2: a
record of version 1), and provenance is read through `runs.provenance`
(point 3), not "run.json or api.json".

N7. Plants. test_each_element_of_a_path_is_planted_away_alone
(test_layers.py:319) takes away an edge, a working column, the analysis
set and the layout; the output element, the data subset, the method, the
groupings and the analysis itself are not planted alone, as the
amendment's "each element of a path taken away alone" reads. The gate's
plant of `not_current` (layergate.py, `rows_check`) has no honest copy
beside it (test_rounds.py has one). round.schema.json has no invalid
example for the new keys (`adam.core` not null, a missing `path`).

## Verdict

F1 changes the counts of every stage-T line of a round and of `score kit`
at stage T; its fix is small and should come with its plant before the
merge. N1 to N7 may stay; N2 is for the base session and the read track.
The clean-clone gate of the final commit is still to run.

Not signed: F1 must be fixed

## Pass 2 (on a6fbc13)

Commit reviewed: a6fbc13d00f5960c97b373ab4eb5861610c4404f (branch
track/rounds), the delta 55c3ea0..a6fbc13: 5672405 (plants), edaed33 (the
fix), cc223c4 (pass 1, the text above, left as it is: its lessons 180 to
183 are read-1e's 183 to 186 now), 9f058b9 (N4 to N7; ADR-039, amendment
of read-1e, point 4), 8016f2b (`keys` planted through a record), a6fbc13
(report, state, BACKLOG record), and the merges 96a3f0b (main c1ee7b5) and
a0fa8b6 (main 7d59929). The work package against main: `git diff 7d59929
a6fbc13`.

Read: the diffs of the five commits of read-1e; the remerge diffs of the
two merges; ADR-039 point 4; runs.score_reasons, `_budget_reasons`,
`_read_back`, `_made` (the record of a run), the charge of a mark
(`started.json`); repeats.marked_folders, no_record, collect;
gate.reader_records; outputs.key_problems; attribute.`_prepare` and
`_other_data` (the other readers of Build.edges and through); the report's
sections added since 55c3ea0; docs/state/read.md section "rounds";
docs/rounds/README.md; docs/lessons.md; the last record of
standard/BACKLOG.yaml; build/gates/read-1e/clone/gate.log.

### Commands and output (pass 2)

Git with Windows git from Git Bash; Python under WSL in
/mnt/d/trial_work/specfirst-rounds after `. scripts/env.sh`. HEAD a6fbc13,
`git status --short` empty before; after, this file only. My scripts are
in <scratch>\rv-f1 (<scratch> as above). One mistake of mine: I first
wrote a script to <scratch>\keptkeys.py, over the read-1e session's script
of that name (its keptkeys.sh calls it; its output is in the report). The
file now holds my script, which takes the same folder by default; the
first form is lost.

The merges:

```
$ git log --format='%h %p %s' -1 a0fa8b6; git log --format='%h %p %s' -1 96a3f0b
a0fa8b6 9f058b9 7d59929 Merge main into track/rounds: read-3a's second amendment of ADR-038 (7d59929)
96a3f0b 55c3ea0 c1ee7b5 Merge origin/main into track/rounds: main at c1ee7b5 (read-3a's amendment, K11 to K14)
$ git show --remerge-diff --format= 96a3f0b | grep '^diff --git\|CONFLICT'
$ git show --remerge-diff --format= a0fa8b6 | grep '^diff --git\|CONFLICT'
diff --git a/docs/lessons.md b/docs/lessons.md
remerge CONFLICT (content): Merge conflict in docs/lessons.md
$ diff <(git show 9f058b9:docs/lessons.md | grep '^| 18[0-3] | read-1e |' | sed -E 's/^\| [0-9]+ \|//') \
       <(git show a6fbc13:docs/lessons.md | grep '^| 18[3-6] | read-1e |' | sed -E 's/^\| [0-9]+ \|//') \
  && echo "rows 183-186 at a6fbc13 = rows 180-183 at 9f058b9, numbers aside"
rows 183-186 at a6fbc13 = rows 180-183 at 9f058b9, numbers aside
$ diff <(git show 7d59929:docs/lessons.md) <(git show a6fbc13:docs/lessons.md | grep -v '^| 18[3-6] | read-1e |') && echo "main's file kept whole"
main's file kept whole
$ git diff --stat 8016f2b a6fbc13
 docs/reports/read-1e.md | 147 +++++++++++++++++++++++++++++++++++++++++++++---
 docs/state/read.md      |  33 ++++++++---
 standard/BACKLOG.yaml   |   4 ++
```

96a3f0b is git's own merge (an empty remerge diff); a0fa8b6 resolves its
one conflict by keeping both sides and renumbering read-1e's rows. Neither
merge changes code of its own.

1. F1 and the plants, on a narrow copy. Copied to /tmp/rv-f1 and nothing
else of the tree: old/score/{scorer,layers,rounds}.py (`git show
5672405:src/specfirst/score/<file>`, the code before edaed33),
new/score/{the same} (`git show a6fbc13:...`), tests/conftest.py,
tests/unit/test_layers.py, tests/unit/test_rounds.py (a6fbc13), and a
conftest.py that puts $RV_OVERLAY first on `specfirst.score.__path__`.
The rest is imported from the worktree (SPECFIRST_ROOT the worktree). The
five plants of 5672405 as they stand at a6fbc13:

```
$ cd /tmp/rv-f1 && RV_OVERLAY=/tmp/rv-f1/old/score python -m pytest -q -p no:cacheprovider -c /dev/null --rootdir=/tmp/rv-f1 \
    tests/unit/test_layers.py::test_the_gold_of_stage_t_is_marked_and_walked_as_the_gold_of_stage_c \
    tests/unit/test_layers.py::test_a_dataset_that_waits_as_a_whole_leaves_every_count_and_is_counted_apart \
    tests/unit/test_rounds.py::test_the_kind_of_a_run_without_a_score_is_the_first_reason_of_no_score \
    tests/unit/test_rounds.py::test_every_reason_and_failure_a_run_can_record_is_a_kind_a_round_counts \
    tests/unit/test_rounds.py::test_a_round_refuses_a_run_whose_reason_it_does_not_count
/tmp/rv-f1/old/score/scorer.py /tmp/rv-f1/old/score/layers.py /tmp/rv-f1/old/score/rounds.py   (the modules imported)
E         {'adam:ADSL.HEIGHTBL': 'conformance'} != {'adam:ADSL.HEIGHTBL': 'used'}
E         {'adam:ADSL.RACEFL': 'conformance'} != {'adam:ADSL.RACEFL': 'used'}
E         {'adam:ADSL.BMIBL': 'conformance'} != {'adam:ADSL.BMIBL': 'used'}
E         {'adam:ADSL.ARM': 'conformance'} != {'adam:ADSL.ARM': 'printed'}
E         {'adam:ADAE.ASTDT': 'conformance'} != {'adam:ADAE.ASTDT': 'printed'}
E       assert 0 == 18
E           AssertionError: keys
E       AssertionError: ['keys', 'unpriced']
E         Expected regex: 'no kind a round counts'
E         Actual message: 'no run of tfl-ae-summary has its kit: a round has a split, no record'
FAILED tests/unit/test_layers.py::test_the_gold_of_stage_t_is_marked_and_walked_as_the_gold_of_stage_c
FAILED tests/unit/test_layers.py::test_a_dataset_that_waits_as_a_whole_leaves_every_count_and_is_counted_apart
FAILED tests/unit/test_rounds.py::test_the_kind_of_a_run_without_a_score_is_the_first_reason_of_no_score
FAILED tests/unit/test_rounds.py::test_every_reason_and_failure_a_run_can_record_is_a_kind_a_round_counts
FAILED tests/unit/test_rounds.py::test_a_round_refuses_a_run_whose_reason_it_does_not_count
5 failed in 26.74s
$ ... RV_OVERLAY=/tmp/rv-f1/new/score ...   (the same five)
/tmp/rv-f1/new/score/scorer.py /tmp/rv-f1/new/score/layers.py /tmp/rv-f1/new/score/rounds.py
5 passed in 30.46s
```

The F1 plant fails before the fix on exactly the five columns pass 1's
probe moved (ASTDT and ARM from printed, BMIBL, HEIGHTBL and RACEFL from
used). Each line of the fix undone alone on the new copy
(<scratch>\rv-f1\mutate.py; each replacement asserted to occur once), the
same five plants:

```
M1 scorer.staged: no copy of the stage-C edges and through  FAILED stage_t_is_marked...           1 failed, 4 passed
M2 layers.score: a column of a dataset that waits whole     FAILED waits_as_a_whole...            1 failed, 4 passed
M3 make: the refusal of a kind not in FAILURES             FAILED refuses_a_run_whose_reason...  1 failed, 4 passed
M4 find_runs: the children with started.json alone          FAILED refuses_a_run_whose_reason...  1 failed, 4 passed
M5 find_runs: the folder given with started.json alone      FAILED refuses_a_run_whose_reason...  1 failed, 4 passed
M6 NO_SCORE without keys                                    FAILED first_reason, every_reason, refuses  3 failed, 2 passed
M7 NO_SCORE without unpriced                                FAILED first_reason, every_reason     2 failed, 3 passed
M8 NO_SCORE without no_record                               FAILED first_reason                   1 failed, 4 passed
M9 NO_SCORE without not_read_back                           FAILED first_reason, every_reason     2 failed, 3 passed
removed /tmp/rv-f1: yes
```

At 5672405 itself the F1 plants read `staged["T"].name` (test_layers) and
`gold["T"].name` (test_score_kit); Build has no such field
(candidate.py:142, `data: str`), so there they failed on AttributeError
before their F1 assertion. edaed33 changed both to `.data` (its message
says so). The run above uses a6fbc13's tests, so the failure it shows is
F1's. The kit plants of test_score_kit
(test_the_gold_of_both_stages_has_one_layer_per_column_and_one_path; the
per-layer `of` equal at C and T in
test_each_arm_prints_adam_by_layer_after_its_build_scores) write a kit:
not run by me, before or after. They passed in the clean-clone gate's
unit tests on 8016f2b (point 5) and in CI. That they fail before the fix
is read from the code, not run: a build on given ADaM never calls `_adam`,
the one place that sets `edges` (candidate.py, `_build`), so `gold["T"].edges
== gold["C"].edges and gold["C"].edges` cannot hold there. The other
readers of the stage-T gold's edges and through are unchanged in effect:
attribution walks them only from an ADaM column that differs
(`_other_data`), and at stage T the candidate is built on the same ADaM.

2. The light tests and checks on a6fbc13 (the 18 kit-free tests of
test_rounds.py from pass 1 plus the new kit-free one):

```
$ python -m pytest -q -p no:cacheprovider tests/unit/test_layers.py tests/unit/test_roundledger.py \
    tests/unit/test_schemas.py tests/unit/test_repeats.py <19 node IDs of test_rounds.py>
341 passed in 95.21s (0:01:35)
$ ruff check .
All checks passed!
$ make ascii
ASCII check: 1765 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 186 rows, numbered 1 to 186, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ git rev-parse --short origin/main; git merge-base --is-ancestor origin/main a6fbc13 && echo yes
7d59929
yes
```

3. The kinds, through records, on a6fbc13:

```
$ python - <<EOF   (an inline script: prints the tables, then failure_kind of a record with
                    key_problems, and of one over budget with a model unpriced)
NO_SCORE ('probe', 'sealed', 'canary', 'task_folder', 'not_read_back', 'no_end', 'unpriced', 'keys', 'no_record', 'command', 'tools')
API_FAILURES ('api_error', 'authentication', 'billing', 'cache_miss', 'connection', 'http_error', 'invalid_output', 'invalid_request', 'invalid_response', 'max_tokens', 'no_key', 'no_time', 'not_found', 'overloaded', 'permission', 'rate_limited', 'refusal', 'request_too_large', 'schema_limits', 'sealed', 'spend_limit', 'task_folder', 'unexpected_stop')
missing from FAILURES: []
keys: [('keys', 'a key twice')] keys
budget order: [('no_end', 'usd over'), ('unpriced', 'no price for m')] no_end
$ python -c '... the API reader tables against rounds.FAILURES'
RETRIED ['api_error', 'connection', 'overloaded', 'rate_limited']
NOT_SENT ['cache_miss', 'no_key', 'no_time', 'schema_limits']
BY_STATUS ['authentication', 'billing', 'invalid_request', 'not_found', 'permission', 'request_too_large']
BY_STOP ['max_tokens', 'ok', 'refusal']
not in FAILURES: ['ok']
```

`ok` is classify's success, no failure. The guard's reading of source,
on a stand-in module (<scratch>\rv-f1\n3mod.py, n3check.py):

```
$ python n3check.py
['a_kind', 'b_kind', 'helper_kind', 'literal_kind', 'named_kind']
given: ['a_kind', 'attribute_kind', 'attribute_kind', 'b_kind', 'built_kind', 'built_kind', 'helper_kind', 'helper_kind', 'listed_kind', 'listed_kind', 'literal_kind', 'literal_kind', 'named_kind', 'named_kind']
```

A literal, a bound name, both branches of a conditional and a helper of
the module are read; an attribute, a comprehension and an f-string are
not. Such a kind refuses the round in `make` (M3), so a miss fails closed.

4. The BACKLOG record's claims, on a6fbc13:

```
$ python <scratch>/rv-f1/keptkeys.py src/specfirst/harness/kept
R-task purpose read arm R key_problems in record: False task keys 23 unique 23 decision lines 23 found now [] no_score None
probe- purpose read arm R key_problems in record: False task keys 22 unique 22 decision lines 0 found now [] no_score not read back: no score (out/decisions.jsonl is missing)
$ python -c "from pathlib import Path; from specfirst.compile import backlog; print('backlog problems:', backlog.problems(Path('.')))"
backlog problems: []
$ grep -n '"key_problems"' src/specfirst/harness/runs.py
602:        "key_problems": outputs.key_problems(task.folder / tasks.OUT, task.keys),
```

runs.py:602 is in `_made`, the record of every run `runs.run` makes, the
stub's included (adapter "stub", line 575), so the gate's round-001 runs,
made at the checkout's code, hold `key_problems`. `gate.reader_records`
writes one record per gold decision whose key the task asks (`if key not
in keys: continue`), and gold holds one decision per catalog key
(`gen.decisions.vector` walks `catalog.keys()`): each asked key at most
once, none not asked. The kept probe has no out/decisions.jsonl and
no score. Every claim holds.

5. The gate and CI:

```
$ head -1 build/gates/read-1e/clone/gate.log; tail -1 build/gates/read-1e/clone/gate.log
gate read-1e at commit 8016f2bec69f0fe5bd0cb1043d7ae2c7aea953b0 (clean)
GATE read-1e: PASS
$ grep -c '^PASS ' build/gates/read-1e/clone/gate.log; grep 'passed, ' build/gates/read-1e/clone/gate.log
12
2880 passed, 96 deselected in 1552.48s (0:25:52)
$ python <scratch>/rv-f1/excerpt.py docs/reports/read-1e.md build/gates/read-1e/clone/gate.log
excerpt lines: 65 script's own lines: 13 not in the log in order: []
kit IDs in the log: 6
of them in the report: []
seed lines of the log in the report: []
$ gh run view 48945219116 --json name,headSha,conclusion,...; gh run view 48945219176 ...   (output abridged)
{"conclusion":"success","headSha":"8016f2bec69f0fe5bd0cb1043d7ae2c7aea953b0","name":"ci"}      (jobs checks, pushcheck: success)
{"conclusion":"success","headSha":"8016f2bec69f0fe5bd0cb1043d7ae2c7aea953b0","name":"reader"}
$ gh run list --commit a6fbc13d00f5960c97b373ab4eb5861610c4404f --json databaseId,name,status,conclusion   (abridged)
48960180427 ci in_progress (pushcheck success, checks running); 48960180493 reader success
```

excerpt.py holds every line of the report's gate block that is not the
clean-clone script's own output (13 lines: lock, clone, install, copy) to
gate.log, in order, and looks for each kit ID of the log in the report.

6. Privacy and the base's points:

```
$ git diff 55c3ea0 a6fbc13 -- <read-1e's 16 files of the delta> | grep '^+' | grep -oE '\bsf[a-z0-9]{6}\b' | sort | uniq -c
      2 sfaaaaaa
$ git ls-tree -r --name-only a6fbc13 -- docs/rounds/; git ls-files docs/rounds/
docs/rounds/README.md
docs/rounds/README.md
$ git log --oneline -S'"not_read_back"' -- src/specfirst/score/rounds.py | tail -1
e899295 read-1e: a round leaves out the runs runs.no_score leaves out; a kept run is replayed
```

`sfaaaaaa` is test_rounds.py's planted record, no kit's. The added lines
of the delta also hold no seed, no decision ID beside a class or status of
a dev kit and no canary string (searched for dev, seed, canary, class and
the classes; what matches names kinds and checks, and "dev kit 5: arm S"
is the gate's line, a kit number). Outside the delta and not read-1e's:
lesson 91 (d881552, std-2c2) names two kits of the gate seed by ID, one of
them dev.

7. Lessons: rows 183 to 186 of docs/lessons.md are read-1e's, text
unchanged (above). Every reference outside docs/lessons.md:

```
$ git grep -nE "[Ll]essons? 18[0-6]\b|lessons 18[0-6] (to|and)" a6fbc13 -- . ':!docs/lessons.md'   (each line cut and annotated)
docs/reports/read-1e.md:38:(lesson 183):          a worktree edited while its test waited: right
docs/reports/read-1e.md:273: read-1e's lessons 180 to 183 renumbered 183 to 186: right
docs/reports/read-1e.md:502: (lesson 184), progressgate._round and kit_sets: right
docs/reports/read-1e.md:512: (lesson 185), binds written by hand: right
docs/reports/read-1e.md:577: (lesson 186), stage T: right
docs/reports/read-1e.review.md:15 and :143: pass 1's numbers, on purpose
docs/state/read.md:1068: read-1e's lessons 180 to 183 are 183 to 186: right
docs/state/read.md:1091: (lesson 185), the path from compile.json: right
docs/state/read.md:1148: (lesson 184), a train round's kit_sets: right
```

### What holds (pass 2)

- F1: `scorer.staged` gives the stage-T gold the stage-C gold's `edges`
  and `through`; the layers and the path are those of stage C. The plant
  fails before and passes after; undone alone, the copy is caught (M1).
  The kit plants passed in the gate's unit tests and CI.
- N1: a column of a dataset whose `adam:<DATASET>` waits counts as
  waiting (M2).
- N3, as noted: the guard reads literals, bound names, conditionals and
  the module's helpers; what it misses refuses the round in `make`.
  `http_error` and `unexpected_stop` stay in API_FAILURES by name.
- N4: docs/rounds/README.md says what the code does: `round record --out`
  appends the ledger line (rounds.py `main`), a second record of that
  number is "in the ledger already" (roundledger.py:238), and
  `against_committed` looks only from committed records to the ledger.
- N5: row 1 of the report names decision 1's whole `used`; run 2 shows
  the command given to `resources hold`.
- N6: the two stale lines are gone from "Left open".
- N7: 13 cases bind one element alone (9 kinds on the path, 4 off it);
  the gate's `not_current` plant holds the honest run too, and gate.log
  shows it ("unchanged, in the round of the 25 runs, not left out"). The
  schema's invalid examples stay out (standard/schemas/ needs an ADR) and
  stand in the state's "Left open".
- ADR-039 point 4 against the code: NO_SCORE takes `unpriced` and `keys`;
  FAILURES = NO_SCORE and API_FAILURES; `make` refuses a run whose kind is
  in neither, after the scope check and before its own cost is added, so
  nothing is written, in words that name neither kind nor run; `find_runs` refuses a folder given
  with started.json and no run.json, or one among its children, with
  NO_RECORD, which names no folder and says the whole budget is charged
  (runs.py, the mark's `budget_usd`); `no_record` is in NO_SCORE and no
  record gives it (`score_reasons` never names it).
- Main's second amendment: `score_reasons` gives `keys` from
  `key_problems`; `_budget_reasons` puts every `no_end` before `unpriced`
  (a run over budget with a model unpriced is `no_end`); every reason and
  purpose it gives and every failure the API reader writes is a kind of
  FAILURES. `repeats.marked_folders` and `rounds._no_record` look where
  each reads runs: repeats at */ and */*/ (run_folders), rounds at the
  folder given and its children (find_runs). A started.json two levels
  down is not seen by rounds, nor is a run.json there: rounds counts no
  run it does not read, as point 4 says ("among the runs given, or given
  alone").
- The BACKLOG record: every claim holds (point 4 above); the check
  passes.
- The gate: gate.log names 8016f2b, 12 checks PASS, 2880 unit tests; the
  report's excerpt is in the log line for line and names no kit ID of the
  gate's seeds; CI on 8016f2b success (ci, reader). a6fbc13 adds docs and
  the BACKLOG record only.
- Privacy: none in the delta (point 6).
- The base's two points: `git ls-files docs/rounds/` names the README
  alone, as the report shows; `unpriced` and `not_read_back` are in
  FAILURES, each planted, each caught undone alone (M7, M9).
- Lessons 183 to 186 and every reference to them are right.

### Findings (pass 2)

None blocks.

P2-N1. The BACKLOG record i47.keys-before-amendment has `issue: 47` and
the comment "#47 (read-1e)". read-1e is issue #52; #47 (the round record,
read-1d) is closed (`gh issue view 47`: CLOSED; 52: OPEN), and the file's
header says the issue keeps the discussion. `issue: 52`, or a comment
that names #52 as where it was found, would fit the file's other records.

P2-N2. The report's findings list says of N2 "read-3's reason `keys`
closes it", and "Found, for other tracks" the same. It closes it for runs
recorded after ADR-038's second amendment; a record made before reads as
before (the report's merge section, the state and i47 say so). The two
bullets could name the residual and i47.

P2-N3. A record, no defect: at 5672405 the F1 plants failed on
`Build.name`, not on F1 (point 1); the plants as fixed in edaed33 fail on
F1 before the fix and pass after.

P2-N4. docs/state/read.md holds the placeholders PASS2 (line 1047) and
READ1E_MERGE (line 1078), to be filled after this pass and the merge.

Not checked by me: the kit plants of test_score_kit before the fix (read
from the code, point 1) and after it (the gate and CI ran them); the gate
itself (its log read, not rerun); CI's run of a6fbc13 (in progress when
this was written; its reader run passed); the merge of main after exam.

### Verdict (pass 2)

F1 is fixed with its plants; N1, N4 to N7 are closed and N3 stands as
noted; ADR-039 point 4 matches the code and main's second amendment; the
BACKLOG record's claims hold; the gate on 8016f2b passed and a6fbc13
changes docs and the backlog only. For a6fbc13; the merge of main after
exam is looked at then if it touches code.

Signed

## Pass 3 (on 9fc57fd, the merge of track/exam)

Commit reviewed: 9fc57fd (the merge of track/exam ee5b7da, exam's code final
at 3fc0610, into track/rounds 3e21efe, which is a6fbc13 and pass 2's notes).
What was looked at: the resolution of its src/ conflicts and what the
auto-merged parts change of what read-1e reads, plants or fails closed on.
The worktree was not edited (a held `make test` runs in it); Python ran
read-only with PYTHONDONTWRITEBYTECODE=1, and my scratch folders under /tmp
are removed. Scripts: <scratch>\rv-f1 (<scratch> as above).

### Commands and output (pass 3)

```
$ git log --format='%h %p %s' -1 9fc57fd
9fc57fd 3e21efe ee5b7da Merge track/exam into track/rounds: exam-1 and exam-2 (ee5b7da; code at 3fc0610)
$ git show --remerge-diff --format= 9fc57fd | grep '^diff --git\|CONFLICT'
diff --git a/CLAUDE.md b/CLAUDE.md
remerge CONFLICT (content): Merge conflict in CLAUDE.md
diff --git a/docs/lessons.md b/docs/lessons.md
remerge CONFLICT (content): Merge conflict in docs/lessons.md
diff --git a/docs/reports/read-1e.md b/docs/reports/read-1e.md
diff --git a/docs/rounds/README.md b/docs/rounds/README.md
remerge CONFLICT (content): Merge conflict in docs/rounds/README.md
diff --git a/docs/state/read.md b/docs/state/read.md
diff --git a/src/specfirst/score/rounds.py b/src/specfirst/score/rounds.py
remerge CONFLICT (content): Merge conflict in src/specfirst/score/rounds.py
diff --git a/src/specfirst/score/scorer.py b/src/specfirst/score/scorer.py
remerge CONFLICT (content): Merge conflict in src/specfirst/score/scorer.py
```

scorer.py: `Result` keeps read-1e's `layers` and exam's `split` and `seen`,
in that order, and the return passes `shares` as the 11th positional
argument, then `split=` and `seen=` by name. The only construction of a
`scorer.Result` in src/ and tests/ is that return (`git grep -nE
"\bResult\(|scorer\.Result"`: the other `Result(` calls are classes of
fetch, machine.ard, pushcheck and recompute). `scorer.Case` gains `split` and
`seen` before `outputs`; its two constructions (score/kit.py, score/hand.py)
use names only. On HAND01, in memory, as merged:

```
$ python <scratch>/rv-f1/resultcheck.py
fields: ['case', 'arm', 'stage', 'reading', 'builds', 'owners', 'axes', 'silent', 'behind', 'pending', 'layers', 'split', 'seen']
pending: dict []
layers: ['twin', 'visible'] ['adam', 'ard']
split, seen: dev ('planted-unit',)
without layers: {} None ()
```

rounds.py: the conflict is the module's docstring alone. The resolution keeps
read-1e's rows paragraph and exam's `seen` paragraph, and the places left
empty are `review` and `pilot_p2`: `seen` and read-1e's parts, verdicts and
planning are filled. CLAUDE.md keeps read-1e's `round record ... [--ledger
FILE]`, `round check [--ledger FILE]` and `round show`, without exam's
`[--freeze TAG]` (read-1e's `round record` refuses --freeze), and adds exam's
`seen` sentence and its exam-1 and exam-2 commands. docs/rounds/README.md
keeps both bullets. The lessons:

```
$ diff <(git show 3e21efe:docs/lessons.md | grep '^| 18[3-6] | read-1e |' | sed -E 's/^\| [0-9]+ \|//') \
       <(git show 9fc57fd:docs/lessons.md | grep '^| 19[1-4] | read-1e |' | sed -E 's/^\| [0-9]+ \|//') \
  && echo "read-1e rows 191-194 = its rows 183-186 at 3e21efe"
read-1e rows 191-194 = its rows 183-186 at 3e21efe
$ diff <(git show ee5b7da:docs/lessons.md) <(git show 9fc57fd:docs/lessons.md | grep -v '^| 19[1-4] | read-1e |') && echo "exam's file kept whole"
exam's file kept whole
$ git grep -nE "[Ll]essons? 1(8[0-9]|9[0-9])\b|lessons 1[89][0-9] (to|and)" 9fc57fd -- docs/reports/read-1e.md docs/state/read.md ...
docs/reports/read-1e.md:38:(lesson 191):
docs/reports/read-1e.md:273:conflict, docs/lessons.md: both sides kept, and read-1e's lessons 180 to
docs/reports/read-1e.md:502:  in e216239 (lesson 192).
docs/reports/read-1e.md:512:  binds written by hand (lesson 193).
docs/reports/read-1e.md:577:  (lesson 194).
docs/state/read.md:1074:  read-1e's lessons 180 to 183 are 191 to 194 (after main's 180 to 182
docs/state/read.md:1098:  each kit's gold/spec/compile.json (lesson 193); a run holding another
docs/state/read.md:1155:  a train round's `kit_sets` is null (fixed in read-1e, lesson 192).
```

Each reference names the row it means. Report line 273 is the merge of
7d59929 ("renumbered 183 to 186"), true when written.

The auto-merged parts. `git diff 3e21efe 9fc57fd -- src/specfirst/score/rounds.py`
touches the docstring, an import (`gen.splits as seenlist`), `kit_seeds`,
`seen_of` and `_line`'s `seen` only: `find_runs`, `_no_record`, the refusal
of a kind outside FAILURES in `make`, NO_SCORE and FAILURES, `path_of_units`
and the layers are as signed. layers.py and `scorer.staged` are unchanged.
In harness/repeats.py exam adds `Draw.seed`, a `seeds` map in `collect` and
`seen` in `summary` and `lines`; `marked_folders` and `no_record`, which point
4 relies on, are unchanged. read-1e's lines of score/kit.py (`layers=True`,
"by layer") and of report.py ("by layer") stand beside exam's `seen_root` and
`seen_cell`.

`seen` in a round record: `seen_of` gives `{"seen": k, "of": n}`, two counts
from `splits.seen_count` over the seed_sha256 of the line's scored kits; no
hash or seed is written (exam's test `assert kit_sha not in json.dumps(record)`).
The schema (`oneOf` null or {seen, of}, counts, no other key) and the content
check, on a valid example of round.examples.json:

```
$ python <scratch>/rv-f1/seencheck.py
kits of line 0: 5
null -> 0 problems []
{"seen": 0, "of": 5} -> 0 problems []
{"seen": 1, "of": 5} -> 0 problems []
{"seen": 8, "of": 1} -> 0 problems []
{"seen": 0, "of": 5, "kit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa -> 9 problems ['schema: lines/0/seen: breaks `oneOf`']
{"seen": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa -> 6 problems ['schema: lines/0/seen: breaks `oneOf`']
{"seen": 1.5, "of": 5} -> 6 problems ['schema: lines/0/seen: breaks `oneOf`']
```

A hash or a key beside the two counts is refused; a count above `of`, or an
`of` other than the line's kits, is taken.

exam's `exam record` against read-1e's `rounds.make`. exam/job.py
`record_round` calls `rounds.make(root, unit, number, [runs], Path(kits_dir),
freeze or None)`, with no `kit_sets`. read-1e's `make` (ADR-046, decision 8;
20b1679) refuses a sealed round unless `kit_sets == "seeds"` and a dev or test
round when `kit_sets` is None. On stand-in kits (a kit.yaml of each split and
one run of it; no kit written; the round stops at the split check):

```
$ python <scratch>/rv-f1/examcall.py /tmp/rv-p3
dev as exam calls it -> RoundError: a dev or test round names how its kit sets are held: kit_sets 'ledger' (round record --ledger) or 'seeds' (the
dev kit_sets='seeds' -> made
sealed as exam calls it -> RoundError: a sealed round is written by the exam job (specfirst exam record, ADR-041), which holds its kit sets by its se
sealed kit_sets='seeds' -> made
train as exam calls it -> made
train kit_sets='seeds' -> made
removed /tmp/rv-p3: yes
```

`record_round` catches the error and prints "exam: FAILED (RoundError)". So
at 9fc57fd the exam job writes no record of a dev or a sealed round, and the
gate exam-2 fails its checks "exam record: N round records, written once"
and "exam record: N sealed round records, kept" (sealgate.py: a dev round of
5 kits, freeze None, and a sealed round of the freeze FREEZE). Neither the
unit tests nor the gate read-1e can see it: test_exam_job.py puts a stand-in
for `rounds.make` that takes no `kit_sets`, and the gate read-1e runs no step
of exam. docs/state/exam.md lists the change as a follow-up "when read-1e's
`conditions.kit_sets` (round@0, ADR-046) is on main"; docs/state/read.md's
"Left open" names it too. With exam merged into this branch, that time is
now: once this merge reaches main, the job's paid round (`exam round`) would
run and its record step would then fail.

### Findings (pass 3)

P3-F1 (blocking). exam's `job.record_round` calls `rounds.make` without
`kit_sets`; read-1e's `make` refuses every dev and sealed round so called
(above). The fix is exam's follow-up: `kit_sets="seeds"` in
`record_round`, with a test on a dev and a sealed round through the real
`rounds.make`, the stand-in of test_exam_job.py taking `kit_sets`. Then the
gate exam-2 on the merge, before main.

P3-N1. In `rounds.make`, `rows = seenlist.load(root)` binds a local of the
name of the module's `rows` (the lines of `round show`). Nothing in `make`
calls `rows()`, so nothing breaks today; a later call there would get the
list. `seen_rows` would avoid it.

P3-N2. The content check takes a `seen` whose `seen` exceeds its `of`, or
whose `of` is not the line's `kits` (above). The schema's description still
says "Null until that is on main", and round.examples.json has no example of
a `seen` that is not null. Exam's part; standard/schemas/ changes through an
ADR.

P3-N3. The report's paragraph on the merge of 7d59929 says read-1e's
lessons were renumbered 183 to 186. They are 191 to 194 now. The state says
so, but the report has no section on 9fc57fd yet.

What holds: the two src/ conflicts are resolved as both sides meant
(`Result` field order and its one construction checked by running it);
read-1e's plants and fail-closed rules are untouched; ADR-039 point 4's
`marked_folders`/`no_record` are untouched; no round record carries a hash
or a seed through `seen`; CLAUDE.md, docs/rounds/README.md and the lessons
are merged right. Not run by me: make test and the clean-clone gate on
9fc57fd (queued), the gate exam-2.

Not signed: at 9fc57fd exam's record_round calls rounds.make without kit_sets, so every dev and sealed round of the exam job is refused (P3-F1); pass kit_sets="seeds", with a test through the real make, before main

## Pass 3b (on 0f5369f, the fix of P3-F1)

The fix of P3-F1, on 0f5369f (915bed4, plants; 0f5369f, fix; both on top of
9fc57fd). As before, nothing in the worktree was edited, and Python and ruff
ran read-only (PYTHONDONTWRITEBYTECODE=1, `ruff --no-cache`).

```
$ git log --format='%h %p %s' 9fc57fd..0f5369f
0f5369f 915bed4 read-1e: the exam job's record step names its kit sets to make (review P3-F1, P3-N1)
915bed4 9fc57fd read-1e: plants of the exam job's record step against make's kit_sets (review P3-F1)
$ git diff 9fc57fd 0f5369f -- src | grep '^[-+]' | grep -v '^+++\|^---'
-            made = [rounds.make(root, unit, number, [runs], Path(kits_dir), freeze or None)
+            made = [rounds.make(root, unit, number, [runs], Path(kits_dir), freeze or None,
+                                kit_sets="seeds")
-    rows = seenlist.load(root)
+    seen_rows = seenlist.load(root)  # not `rows`: the function of `round show`
-                          seen_of(rows, unit, [kit_seeds[ident] for ident in per_kit.get(key, {})]))
+                          seen_of(seen_rows, unit,
+                                  [kit_seeds[ident] for ident in per_kit.get(key, {})]))
$ ruff check --no-cache src/specfirst/exam/job.py src/specfirst/score/rounds.py tests/unit/test_rounds.py tests/unit/test_exam_job.py
All checks passed!
non-ASCII bytes in the four files: 0
```

1. The fix is the one argument. It is right for every round the exam job
writes. ADR-046 decision 8 says "seeds" for every round the exam job writes
(a dev or test seed of kits/seeds/, and every sealed round). `make` refuses
a sealed round unless kit_sets is "seeds", and refuses a dev or test round
when kit_sets is None; it takes "seeds" for both; and it writes
`kit_sets: None if split == TRAIN else kit_sets`, so a train round with
"seeds" gets null. That last case is test_make_records_how_the_kit_sets_of_a_round_are_held
(`train ... kit_sets="seeds"` gives `None`). My stand-in run of pass 3
(examcall.py) gave the same for dev, sealed and train. Exam's freeze check of
a sealed record (`freeze.record_problems`) holds the unit, core and machine
hashes and every held file of the checkout to the tag. So the hashes of
`conditions.path`, computed from those files, are held too.

2. The other callers of `rounds.make` (`git grep -nE "rounds\.make\(" 0f5369f
-- src tests`):
- harness/gate3a.py:955 and tests/unit/test_api.py:878 run on kit 4 of
  their seed (`NUMBERS = (4, 5)`, `_kits(root)[0]`, "kit 4 is the train kit
  of read-2a"). Their runs are on that kit only, so the round is train and
  needs no kit_sets.
- score/roundgate.py and layergate.py are read-1e's own (read-1d's gate
  checks and read-1e's). They held under the kit_sets rule in the gate
  read-1e on 8016f2b, and neither has changed since (`git diff --stat
  8016f2b 0f5369f` on them is empty). gate3a.py's change since then is
  exam's two lines, not near its call.
- rounds.py:1112 (`round record`) passes "ledger".
- The tests of test_rounds.py name kit_sets where a round is not train, or
  expect a refusal that comes before it (a mix of splits, a freeze on train).

3. No exam caller is missed. Every exam path to a round record goes through
the one call in `job.record_round`:
- `specfirst exam record` (exam/command.py:114);
- the workflow's step "exam record", which runs that command;
- the gate exam-2's record steps (sealgate.py:481 through `_step`, and
  :349, the log plant).

No other file of src/specfirst/exam calls `rounds.make` or `rounds.write`
(`git grep -nE "rounds\.|record_round" 0f5369f -- src/specfirst/exam .github/workflows/exam.yml`).
sealgate's planted change of the scorer appends a line to rounds.py in a
scratch repository, so read-1e's changes to that file do not touch it.

4. The plants test what they say.
- test_exam_job.py: both stand-ins take `kit_sets` keyword-only with no
  default. A call without it raises TypeError, which `record_round` turns
  into "exam: FAILED (TypeError)" (plants3.log, before the fix). The first
  stand-in records the value (`asked == ["seeds", "seeds"]`). The loop's
  `assert kit_sets == "seeds"` fails inside `record_round`, whose
  `except Exception` prints "exam: FAILED (AssertionError)", so every case
  of the loop differs from what it expects. A wrong value is caught as well
  as a missing one.
- test_rounds.py `_exam_round` runs `job.record_round` through the real
  `find_runs` and `make` on a dev or sealed copy of the kit. It takes out
  `rounds.write` (whose content check holds five kits),
  `rounds.content_problems` and `freeze.record_problems`, and nothing that
  reads kit_sets. `make` runs no content check of its own (it is in
  `write`), so the positive test fails on nothing but `make`'s rules.
  Before the fix it failed on the dev round, "exam: FAILED (RoundError)".
  Its sealed case ("freeze-1", which the job's TAG takes) reaches `make`.
  The without-kit_sets test shows that: it passed before the fix with
  RoundError on both rounds.
- A stand-in can hide this again only in test_exam_job.py. The positive
  test of test_rounds.py uses no stand-in of `make` and fails if
  `record_round` drops or changes kit_sets. The without-kit_sets test fails
  if `make` stops refusing.

5. P3-N1 is done (`seen_rows`). P3-N2 stays with exam, as the base told it.
P3-N3 (the report's lesson numbers on the merge of 7d59929, and no section
on 9fc57fd) is not in these commits. Still open, docs only:
docs/state/exam.md "Follow-ups" (lines 88 to 90) and docs/state/read.md
"Left open" (line 1130) still list `kit_sets="seeds"` as to do.

6. Nothing else of the merge blocks, on what I read: the conflicts and the
auto-merged code of pass 3, and this fix.

The runs after the fix (scratchpad\fixtest3.log, build/gates/read-1e/,
build/gates/exam-2/):
the plants passed after the fix; make test, lint and the two gates had not
ended when this was written. fixtest3.log:

```
== plants start 2026-12-12T11:43:58Z
...                                                                      [100%]
3 passed in 1367.93s (0:22:47)
== plants exit 0
== make test start 2026-12-12T12:08:48Z
``` build/gates/read-1e/clean-clone.log and
build/gates/exam-2/clean-clone.log show both gates still waiting for a slot.
The copy of the gate read-1e on 8016f2b in build/gates/read-1e/clone/ is
gone: the clean-clone script clears it when it starts (lesson 177). Its
lines stand in the report. The coordinator adds the results.

Findings (pass 3, the fix): P3-F1 is closed by 0f5369f with its plants; P3-N1
is closed. P3-N4 (docs): the two state files above still list the change as a
follow-up; they could say it was done in 0f5369f. P3-N2 (exam) and P3-N3
(report) stand.

The fix is the one argument the contract needs, for every round the exam
job writes, and its plants fail without it, through the real `make` as well
as through the stand-ins. This signature is for 0f5369f. It holds only if the
make test, the gate read-1e and the gate exam-2 on 0f5369f pass (the
plants passed after the fix, above). If any of them fails, this is not signed.

Signed

### On 7bae15f (added by the coordinator)

7bae15f follows 0f5369f and changes tests/unit/test_rounds.py alone: the
run the record step's test copies names the one unit under test, so the
real `make` scores it once on each round, and the test asserts that one
record is written. The three plants took 22:47 on 0f5369f and 4:30 on
7bae15f. Asked about it, the reviewer answered (2026-12-12) that the
signature of pass 3b carries to 7bae15f: its parent is 0f5369f, it changes
only tests/unit/test_rounds.py (7 lines added, 1 removed) and nothing under
src/, the positive test is stricter than the membership check before it,
and both exam tests still go through the real `make`; the signature still
waits on the runs below.

The runs pass 3b waits on, on 7bae15f:

- make test, held, after the three plants (3 passed in 270.06s):
  `3115 passed, 96 deselected in 8957.17s (2:29:17)`; make lint, all
  checks passed; HEAD 7bae15f at the start and at the end, no file
  changed.
- `scripts/clean_clone_gate.sh read-1e`: `GATE read-1e: PASS`, 12 checks;
  unit tests `3115 passed, 96 deselected in 1898.58s (0:31:38)`.
- `scripts/clean_clone_gate.sh exam-2`: `GATE exam-2: PASS`, 12 checks;
  unit tests `3115 passed, 96 deselected in 2997.51s (0:49:57)`; its check
  "the job" wrote the four records of a dev round and the four of a sealed
  round (freeze gate-freeze-1) through the record step.

6bec739 merges main at 449dcaf (exam's merge b3e7a87 and exam's state
after it): docs only beyond track/exam (docs/reports/exam-1 and exam-2,
docs/state/exam.md), so the gates on 7bae15f hold (the base, 2026-12-12).

P2-N1 is closed: the BACKLOG record is `i52.keys-before-amendment`, issue
52, with its comment line kept, in the docs commit after 6bec739 (the
base, 2026-12-12: no new pass for a docs-only rename of an ID). The same
commit takes P3-N3 (the report's sections on 9fc57fd and after) and P3-N4
(docs/state/read.md and docs/state/exam.md say the change is done).
P3-N2 is exam's and stands (docs/state/exam.md, Follow-ups).
