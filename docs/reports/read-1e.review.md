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
