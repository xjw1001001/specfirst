# read-1b Output identity, the cut of a kit, the facts of the design, and the plan as a score: report

Date: 2026-12-07. Branch: `track/score`, from `main` `ba9e1bb`. Issue #38.
Decisions: docs/decisions/ADR-033.md, decisions 1 to 4 (decisions 5 to 7
are read-1c's, issue #50, docs/reports/read-1c.md). ADR-033 was approved
2026-12-07 by the owner's standing answer, through the base session.

## Verdict

Items 1, 2, 3 and 5 of issue #38 hold, each check planted first (rule
R5): one variant ID per output, refused when two outputs share it; a cut
that takes every component of a table or none; the pilot task reads its
features from `design.features` of kit.yaml; the plan scored by recall and
precision over variant IDs, what is missing or extra named by its axis;
outputs paired by their ID. Item 4, the reading rule, is not this part.
The gate read-1b passes on a clean clone of `66a3fe7`, the last commit
that changes code or a test, and so do the nine other gates that read the
pilot's kit.yaml or score with the changed scorer (below, "The gate").
A fresh-context review signed: pass 2 on conditions G1 to G4, pass 3 on
condition H1, all met (below, "The review"). Not covered: a variant in
the catalog and `tfl.output.include` per variant, the reading rule, the
round record (issue #47), a run on the pilot made before `pilot-2`, and
the features on the review page (below, "What it does not do" and
"Limits").

`PLAN.md`, `standard/schemas/` and every frozen version of the standard
are not changed; nor is the method registry, a byte of a generated kit, of
a reader task or of the kept dry run of read-2a. No model was called and
nothing was spent. Nothing was written into the fetch cache; no R package
was installed.

## What issue #38 asks for, and where it is

| Item of the issue | State | Where |
| --- | --- | --- |
| 1. An output ID is the family plus a variant key (subset, population, period or data cut, layout component) | Five closed axes in a fixed order: `subset`, `population`, `period`, `cut`, `component`; the variant ID `tfl-ae-soc-pt[subset=serious][cut=final]`; a family of the catalog or `custom:<slug>`. `parse` reads an ID back and refuses one whose axes stand in another order or twice, so one output has one ID | `src/specfirst/outputid.py`; `tests/unit/test_outputid.py` |
| 1. (cont.) Each is an output with its own layout | The pilot kit names the family and the variant of each of its ten outputs (below); a kit whose outputs share a variant ID, or that names a table both whole and in components, is refused; every output names a family, or none does | `kits/cdiscpilot01/kit.yaml`; `src/specfirst/kit.py` (`Display.variant`, `Kit.variants`); `tests/unit/test_kit.py` |
| 2. `specfirst kit` refuses a cut that takes only some components | `specfirst kit cut <kit> --outputs ID...` gives the outputs a task takes, each with its variant ID, and refuses a cut that takes some components of a table and not all, an output the kit lacks, an output taken twice, and a kit that does not say which output each is | `src/specfirst/kit.py` (`cut`, `run_cut`); `src/specfirst/cli.py`; `tests/unit/test_kit.py`, `tests/unit/test_outputid.py` |
| 2. (cont.) The pilot task reads its features from `kit.yaml` | `design.features` of the kit (the design record of ADR-030, of which this part writes the features only); `specfirst.harness.pilot.write` cuts the kit for its one output and copies the features into the manifest of the pilot folder (`pilot-2`); a run is scored with the features of the folder it read | `src/specfirst/score/pilot.py` (`features`, `feature_problems`); `src/specfirst/harness/pilot.py` (`write`, `features_of`); `tests/unit/test_harness_pilot.py`, `tests/score/test_score_pilot.py` (P3) |
| 3. Precision and recall over variant IDs; missing and extra by axis | `outputid.plan`; the build score's `planning` and its lines: recall (outputs of gold that are planned) and precision (the same, of the outputs planned); what is missing or extra listed by the axis on which it differs from the nearest output of the other side, or by `family` | `src/specfirst/outputid.py` (`Planning`, `plan`); `src/specfirst/score/scorer.py` (`planned`, `planning`); `src/specfirst/score/build.py`; `tests/unit/test_outputid.py`, `tests/unit/test_score_hand.py` |
| 4. The reading rule (plan a repeat at another data cut only when the documents name it) | Not in this part: a text of the reading notes and of the next catalog version (ADR-033, "What it does not do"; the base session's scope, 2026-12-07) | - |
| 5. Pair made and delivered outputs by output ID, never by order | `build.score` takes two maps keyed by output ID; the kit refuses an ID listed by two reporting events | `src/specfirst/score/build.py`; `tests/unit/test_score_parts.py::test_outputs_are_paired_by_their_id_never_by_their_order`; `tests/unit/test_kit.py::test_an_output_id_names_one_output_of_the_kit` |

Gate: `specfirst gate read-1b` (`src/specfirst/gates.py`): environment,
pins, lint, unit tests, output identity, planning, pilot, pilot tests,
cache untouched, ASCII.

## The outputs of the pilot kit

Per recommendation, pending SME review (SME-55):

    Out14-1-1      tfl-demographics
    Out14-3-1-1    tfl-ae-summary
    Out14-3-2-1    tfl-ae-soc-pt
    Out14-3-3-1a   tfl-vitals-by-visit[component=horizontal]
    Out14-3-3-1b   tfl-vitals-by-visit[component=vertical]
    Out14-3-01     custom:efficacy-ancova[period=week-24]
    Out14-3-03     custom:efficacy-ancova[period=week-8]
    Out14-3-05     custom:efficacy-ancova[period=week-16]
    Out14-3-11     custom:efficacy-mmrm
    Out14-3-13     custom:efficacy-categorical

The four families that are not `custom:` are the four table families of
catalog@3, the catalog the kit names; `tests/unit/test_kit.py` holds the
two lists against each other. The axes and their order are SME-54.

The cut, in place:

```
$ specfirst kit cut cdiscpilot01 --outputs Out14-3-1-1
kit cdiscpilot01: Out14-3-1-1 = tfl-ae-summary
kit cdiscpilot01: the cut takes 1 of 10 outputs, every component of each table it takes
exit 0
$ specfirst kit cut cdiscpilot01 --outputs Out14-3-3-1b Out14-3-3-1a
kit cdiscpilot01: Out14-3-3-1a = tfl-vitals-by-visit[component=horizontal]
kit cdiscpilot01: Out14-3-3-1b = tfl-vitals-by-visit[component=vertical]
kit cdiscpilot01: the cut takes 2 of 10 outputs, every component of each table it takes
exit 0
$ specfirst kit cut cdiscpilot01 --outputs Out14-3-3-1a
kit cdiscpilot01: cut refused: tfl-vitals-by-visit is one table in 2 components: the cut takes Out14-3-3-1a and leaves Out14-3-3-1b; take every component or none
exit 1
$ specfirst kit cut cdiscpilot01 --outputs Out14-3-01
kit cdiscpilot01: Out14-3-01 = custom:efficacy-ancova[period=week-24]
kit cdiscpilot01: the cut takes 1 of 10 outputs, every component of each table it takes
exit 0
$ specfirst kit cut cdiscpilot01 --outputs Out14-9-9
kit cdiscpilot01: cut refused: the kit has no output Out14-9-9
exit 1
$ specfirst kit cut cdiscpilot01
kit cdiscpilot01: cut refused: name the outputs the cut takes (--outputs ID...)
exit 1
$ specfirst kit assemble no-such-kit --outputs Out14-3-01
kit assemble: --outputs is an option of `kit cut` only
exit 2
$ specfirst kit lock no-such-kit --outputs Out14-3-01
kit lock: --outputs is an option of `kit cut` only
exit 2
```

The last two name a kit that does not exist: `--outputs` is refused
before any kit is read, so neither command touches a kit.

The three tables of the analysis of covariance are one family at three
weeks: a cut may take one of them, as the fourth command shows. An ID read
back:

```
parse('tfl-ae-soc-pt[subset=serious][cut=final]') -> Variant(family='tfl-ae-soc-pt', key=(('subset', 'serious'), ('cut', 'final')))
parse('tfl-ae-soc-pt[cut=final][subset=serious]') refused: 'tfl-ae-soc-pt[cut=final][subset=serious]': each axis stands once, in the order subset, population, period, cut, component (this output is tfl-ae-soc-pt[subset=serious][cut=final])
```

The ID form was sent to the base session for issue #51 (the input sets of
a kit list its planned outputs by variant ID).

## The features of the design

The ten values `PILOT_FEATURES` held in `src/specfirst/score/pilot.py` on
`main` (`ba9e1bb`, lines 218 to 224) stand, unchanged, under
`design.features` of `kits/cdiscpilot01/kit.yaml`: all ten true
(`design.always`, `randomized`, `multiple_arms`, `has_exposure`,
`has_efficacy_set`, `collects_adverse_events`, `collects_vital_signs`,
`has_bds_parameters`, `fixed_visits`, `unscheduled_visits`).
`score.pilot.features(root)` reads them from the kit of a root, and
`edit.rebuild.pilot_vector` and `gen.separate.pilot_matrix` call it with
their own root (they imported `PILOT_FEATURES`). `PILOT_FEATURES` stays in
`score.pilot` as a view of the kit of this checkout for a caller without a
root; no module of `src/` reads it now. `tests/unit/test_kit.py` holds the
ten values as written (all true), that `pilot.features(root) ==
kit.features == dict(pilot.PILOT_FEATURES)`, and that every design feature
of catalog@3 is stated, and no other. A top-level `features` is refused.

A change of std's file. std-3 (the edit loop, merged into this branch with
main `d386251`) added a third caller: `edit.loop.known_records` read
`PILOT_FEATURES` for the house defaults of the pilot. It now calls
`score.pilot.features(root)` with its own root, two lines and a comment
(the base session's answer, 2026-12-08; the rest of `edit/loop.py` is
std's, and catalog4 plans changes of `edited_record` and `custom_record`
there for catalog-4d). The test that holds decision 3 was written first:
`test_kit.py` lists the modules of `src/specfirst/` other than
`score/pilot.py` that name `PILOT_FEATURES`, and asserts none. On std-3's
`loop.py` it failed. One hold of the heavy lock ran the plant, the fix and
the tests after it; its whole output is docs/reports/read-1b.loop.log
(it keeps the last lines of each pytest run only: six of the first, by
`tail -6`, eight of the second, by `tail -8`):

```
$ python -m pytest -q -p no:cacheprovider --tb=line \
    "tests/unit/test_kit.py::test_the_pilot_kit_says_which_output_each_is_and_states_its_design"
      Left contains one more item: 'edit/loop.py'
      Use -v to get more diff
/mnt/d/trial_work/specfirst-score/tests/unit/test_kit.py:590: AssertionError: assert ['edit/loop.py'] == []
=========================== short test summary info ============================
FAILED tests/unit/test_kit.py::test_the_pilot_kit_says_which_output_each_is_and_states_its_design
1 failed in 7.99s
```

With `known_records` calling `features(root)`, the tests of the files this
change and std-3 touch pass, in place, on the merge `790cfc5` with the
change (committed as `66a3fe7`):

```
$ python -m pytest -q -p no:cacheprovider --tb=short tests/unit/test_kit.py \
    tests/unit/test_edit.py tests/unit/test_outputid.py \
    tests/unit/test_score_parts.py tests/unit/test_score_hand.py
175 passed in 283.23s (0:04:43)
```

The test holds that the name is written, not that the value is read: a
comment that names `PILOT_FEATURES` fails it, and it sits in the test of
the pilot kit, so the asserts after it do not run when it fails (review
pass 3, H4; left as it is). No unit test reaches the changed line: the
gate std-3, which runs the edit loop on the pilot, is in the list of gates
below for that change, and its SHA-256s of the pilot's demo are compared
with those of docs/reports/std-3.gate.log (H2).

The key is `design.features`, not a top-level `features` (the base
session's answer, 2026-12-07): `design` is the record that catalog4's part
4c fills with `model`, `cites`, `arms` and `periods`. `parse_kit` reads
`design.features` only and leaves the other keys to that code. On
catalog@4, which adds `design.crossover` and
`design.ascending_dose_cohorts`, `feature_problems` refuses the kit until
it states them: the part that moves the kit to that catalog states them.

The manifest of the pilot folder carries the same key. A run on the pilot
is scored with the features of the folder it read, checked by the SHA-256
of its kit.yaml in the run record; a folder written before `pilot-2`, a
folder that is gone, and a folder written again are refused, each with the
advice to make the run again.

## The plan, scored both ways

The issue's invented example is held in `tests/unit/test_outputid.py` and
in the gate's check "planning" on the hand-made study HAND01:

```
== [6/10] planning: specfirst.score.gate.planning: recall and precision over variant IDs, on HAND01 and on the example of the issue
  HAND01, the control, visible: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned
  HAND01, the control, twin: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned
  HAND01, planted, tfl.output.include = not_included, visible: planned outputs: recall 0 of 1 outputs in gold; precision none to judge (no output planned)
  HAND01, planted, tfl.output.include = not_included, visible: planned outputs, missing: on the axis family: tfl-ae-summary
  HAND01, planted, visible: produced 0 of 1
  HAND01, planted, tfl.output.include = not_included, twin: planned outputs: recall 0 of 1 outputs in gold; precision none to judge (no output planned)
  HAND01, planted, tfl.output.include = not_included, twin: planned outputs, missing: on the axis family: tfl-ae-summary
  HAND01, planted, twin: produced 0 of 1
HAND01: the control plans the one output of gold: yes; planted, a reading that leaves the output out is missing it, by its family: yes
  the example of the issue: planned outputs: recall 4 of 4 outputs in gold; precision 4 of 6 outputs planned
  the example of the issue: planned outputs, extra: on the axis cut: tfl-ae-soc-pt[cut=final], tfl-ae-soc-pt[subset=serious][cut=final]
  planted, one variant of a family not planned: planned outputs: recall 3 of 4 outputs in gold; precision 3 of 3 outputs planned
  planted, one variant of a family not planned: planned outputs, missing: on the axis subset: tfl-ae-soc-pt[subset=serious]
the example of the issue scores recall 4 of 4 and precision 4 of 6, the two extra on the axis cut: yes; planted, a variant that pairing by family would not miss is missing on the axis subset: yes
-- PASS planning (3.8 s)
```

(From the clean-clone gate read-1b on `66a3fe7`, docs/reports/read-1b.gate.log.)
The issue's example scores the plan both ways: recall 4 of 4, since every
output of gold is planned, and precision 4 of 6, since two planned outputs
gold lacks are extra, both on the axis `cut`. Paired by family alone the
plan would look complete: both families of gold are planned and no family
is extra. The plant leaves out the serious
variant of `tfl-ae-soc-pt`: pairing by family would still find a
`tfl-ae-soc-pt`, while the variant ID finds it missing on the axis `subset`.
On HAND01 the control plans the one output of gold. A reading that sets
`tfl.output.include` to `not_included` misses it on the axis `family`, and
the build score says the same (`produced 0 of 1`). The gate read-1a, in
its check "standard alone", prints the control's line (`planned outputs:
recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned`) for each
of its four build scores of HAND01, two stages on the visible data and the
twin (docs/reports/read-1c.read-1a.gate.log).

## Planted defects (rule R5)

Each check counts only after it fails on a plant:

| Check | Planted | Seen |
| --- | --- | --- |
| A variant ID | an unknown axis, a value that is no slug, a family that is an output ID, a family or value with a line break, a key that is no mapping | `IdentityError`, each naming its problem |
| Reading an ID back | axes in another order, one axis twice, a bracket left open, an axis without a value, a space, an empty text, no text | `IdentityError` |
| The outputs of a kit | two outputs with one variant ID; a table named whole and in components; one output with a family and another without; an output ID listed by two reporting events | `KitError` |
| The cut | a cut that takes `Out14-3-3-1a` alone; an output the kit lacks; an output taken twice; a kit whose outputs name no family; a cut that names no output | refused, exit 1 |
| The options of `kit` | `--outputs` with `kit assemble` or `kit lock` | refused, exit 2 |
| The gate's check "identity" | a misspelt family (`tfl-ae-sumary`) in the pilot's kit.yaml, which the parser and the cut take | `NO (unknown: tfl-ae-sumary)`, the check fails |
| The features | the features at the top of the manifest (refused: they stand under `design.features`); an empty map; a value "yes"; a list; a key that is no text; a design record that is no mapping; a feature the catalog does not name; `design.randomized` left out | `KitError`, `feature_problems` |
| The features a run takes | the folder written again (another SHA-256); a folder of `pilot-1`; a feature "yes"; the features at the top of the folder's manifest; a design record that is a list; the folder gone; a run that names no folder; a folder written for a task whose output is one component of the vital signs table, or whose family is not its output's | `PilotTaskError` |
| The plan | `tfl.output.include` = `not_included` planted in the control: the output is missing on the axis `family`, produced 0; an under-plan missing on the axis `subset`; the issue's over-plan extra on the axis `cut` | the planning lines (above) |
| The gate's check "planning" | the scorer of the issue, which pairs outputs by family (`outputid.plan` replaced) | the issue's over-plan reads as a plan without an extra output, the check fails |
| Pairing by ID | outputs paired by their order | two false differences, strict 0 of 2 |
| The limit of decision 4 | a waiting output that gold lacks | not counted as planned (`planned(waits, {}) == {}`): held as a limit, not a plant |

## The gates that read kit.yaml

The change adds keys to `kits/cdiscpilot01/kit.yaml` (`family` and
`variant` per output, `design.features`) and nothing else. Twelve gates
read that file:

| Gate | What it reads of the pilot kit | Run again on a clean clone? |
| --- | --- | --- |
| real-1 | kit, P1, P2, trace | No: real-3 runs these checks and more on the same kit and build |
| real-2 | kit, P1, P2, trace, results, method vectors, defects | No: real-3 runs them |
| real-3a | kit, P1, P2, trace, results, grids, defects | No: real-3 runs them |
| real-3 | every check of the pilot's build: kit, P1, P2, trace of the grids, results, grids, recompute, review, decisions, pilot tests, planted defects | Yes |
| real-5a | Tables 14-3.01, 14-3.03 and 14-3.05 against the CSR | No: the build reads none of the new keys (below), and real-3 and real-5b run the build of all ten outputs, P1 and P2 |
| real-5b | the efficacy tables, E22, CMH | Yes |
| issue-29 | recompute of the pilot's build | No: real-3 runs recompute; the other checks read the build, not kit.yaml |
| issue-31 | the review page of the pilot's build | No: real-3 runs review |
| std-2a | the check by result on the pilot | No: it reads the outputs and records of the kit, which keep their meaning; no feature |
| std-2b | the rebuild of the pilot's vector | Yes: `pilot_vector` reads the features of the kit (`features(root)`) |
| std-2d | the pilot's own matrix | Yes: `own_matrix` reads `pilot_vector`, so the features |
| std-3 | the edit loop on the pilot | Yes: `known_records` reads the features of the kit (`features(root)`), and the loop rebuilds `pilot_vector` (merged with main `d386251`) |

And the gates of this track that score the pilot or a generated kit with
the changed scorer: read-1a, read-1b, read-1c, read-2a; and read-2c (main
`9d41fad`), whose check "round" scores an answered run with it
(`harness.api.score`: `scorer.run`, `report.lines`; review pass 3, H1).
Ten gates in all on clean clones of the final commit (below; the base
session approved the list on 2026-12-07, std-3 in it on 2026-12-08, and
read-2c, for H1, on 2026-12-08). The gates of the catalog catalog-2a,
catalog-2b and std-2c1 read only the labels a kit names, in their check
"frozen" (`catalog` and `house`, `kit_labels` of `compile/versions.py`),
which this change leaves as they are; std-1 has no such check.

The build reads none of the new keys. Every reader of a variant or of the
features of a real kit, in place (`grep -rn "\.variant\b\|\.variants()\|kit\.features\|\.features\b" src/specfirst`,
the generator's own `designs.features` of a sampled design left out):
`kit.py` (the parser, the refusals, `cut`, `run_cut`), `score/gate.py`,
`score/pilot.py`, `score/scorer.py`, `score/kit.py` and
`harness/pilot.py`; `edit/rebuild.py`, `edit/loop.py` and
`gen/separate.py` call `score.pilot.features(root)`. No module of `src/specfirst/machine/`,
`recompute/` or `viewer/` reads them.

Nothing binds the bytes of the pilot's kit.yaml:

- `specfirst kit lock` rewrites the `files:` block, which stays the last
  key; nothing before it is touched and the change ran no lock.
- `specfirst build` writes `kit_manifest_sha256` into build.json, and
  `compare_builds` holds it only against another build of the same
  checkout (P1); no file of the repository holds that hash.
- The kept dry run of read-2a is bound to the kit.yaml of generated kit 4
  of the seed of gen-2a (ADR-017), not to the pilot's.
- The check "frozen" compares the git trees of `standard/` versions;
  `kits/` is not among them.

## The gate

`scripts/clean_clone_gate.sh read-1b` on a clean clone of `66a3fe7`, the
last commit of this branch that changes code or a test (the commits after
it change documents only): `GATE read-1b: PASS`, 10 of 10 checks
(docs/reports/read-1b.gate.log, 2026-12-08). The unit tests, `pytest -m
"not evidence" -q`, the test of decision 3 among them: `2195 passed, 77
deselected in 940.22s (0:15:40)`. The check "output identity":

```
== [5/10] output identity: specfirst.score.gate.identity: specfirst kit cut cdiscpilot01; the features of the design
  Out14-1-1 = tfl-demographics
  Out14-3-1-1 = tfl-ae-summary
  Out14-3-2-1 = tfl-ae-soc-pt
  Out14-3-3-1a = tfl-vitals-by-visit[component=horizontal]
  Out14-3-3-1b = tfl-vitals-by-visit[component=vertical]
  Out14-3-01 = custom:efficacy-ancova[period=week-24]
  Out14-3-03 = custom:efficacy-ancova[period=week-8]
  Out14-3-05 = custom:efficacy-ancova[period=week-16]
  Out14-3-11 = custom:efficacy-mmrm
  Out14-3-13 = custom:efficacy-categorical
kit cdiscpilot01: 10 of 10 outputs say which output they are, in 9 tables; no two are one output, and every family is a table family of specfirst-m1@3 or custom: yes
  kit cdiscpilot01: Out14-3-3-1a = tfl-vitals-by-visit[component=horizontal]
  kit cdiscpilot01: Out14-3-3-1b = tfl-vitals-by-visit[component=vertical]
  kit cdiscpilot01: the cut takes 2 of 10 outputs, every component of each table it takes
  kit cdiscpilot01: cut refused: tfl-vitals-by-visit is one table in 2 components: the cut takes Out14-3-3-1a and leaves Out14-3-3-1b; take every component or none
  kit cdiscpilot01: Out14-3-1-1 = tfl-ae-summary
  kit cdiscpilot01: the cut takes 1 of 10 outputs, every component of each table it takes
a cut takes the two components of the vital signs table together: yes; planted, a cut that takes the first alone is refused: yes; the task of the pilot, Out14-3-1-1, is a cut: yes
kit cdiscpilot01 states 10 features of its design, every design feature of the catalog and no other: yes; planted, a kit that leaves out design.always: refused (the design feature design.always is not stated)
-- PASS output identity (0.4 s)
```

The ten lines are the table of the pilot's outputs above. "planning" is
quoted above. "pilot" prints the report of arm S on the pilot with the
lines of the parts of read-1c, and "pilot tests" (`SPECFIRST_STRICT=1
pytest tests/score -s -q`; P1 to P4, P3 holding `cut` and
`design.features`): `4 passed in 4.81s`.

The other nine gates, each on a clean clone of `66a3fe7`, each with
`GATE <wp>: PASS`, each set against the last log of the same gate on
`main`:

| Gate | Log | Against `main`'s last log of the gate |
| --- | --- | --- |
| read-1c | docs/reports/read-1c.gate.log | a gate of this branch: the parts (docs/reports/read-1c.md, "The gate") |
| read-1a | docs/reports/read-1c.read-1a.gate.log | docs/reports/std-2d.read-1a.gate.log: no check loses a line; "standard alone" adds the lines of the plan and of the parts of its four build scores of HAND01, "pilot" those of the parts; "kits of gen-2a" prints its 253 lines as on `main`, every kit and both sweeps (docs/reports/read-1c.md, "The gate") |
| std-3 | docs/reports/read-1b.std-3.gate.log | docs/reports/std-3.gate.log: every check prints the same lines, among them those of "P1 of the loop", the 12 files of the demo folder each with its SHA-256 (decisions.view.json `39afd4f8...`, index.html `cf9cd8ed...`): H2 holds |
| std-2d | docs/reports/read-1b.std-2d.gate.log | docs/reports/std-3.std-2d.gate.log: "by result", "matrix", "reproducible" and "planted defects" print the same lines; "matrix" writes the pilot's own matrix with SHA-256 `c9de2262...`, and the 137 builds in full give the same bytes; what differs is what was added since: the unit tests (2195 passed, not 1959) and the maintained files "kit" and "ASCII" check (1334, not 1302) |
| std-2b | docs/reports/read-1b.std-2b.gate.log | docs/reports/std-3.std-2b.gate.log: every check prints the same lines; "rebuild" and "P1 of the diff" pass |
| real-3 | docs/reports/read-1b.real-3.gate.log | docs/reports/std-2c2.real-3.0529164.gate.log: P1, P2, the trace of the grids, the results, the grids, the recompute, the review, the decisions and the planted defects print the same lines; what differs is what was added since: two lines of "environment" (the free disk and memory, and the slot of the heavy lock: ADR-034), the unit tests (2195 passed, not 1800), the maintained files "kit" checks for study data (1334, not 1242) and the Python files "pilot tests" compares with the sources (241, not 215) |
| real-5b | docs/reports/read-1b.real-5b.gate.log | docs/reports/std-2d.real-5b.gate.log: P1, P2, the trace, the results, the efficacy tables, E22, CMH, the decisions and the planted defects print the same lines; two counts of files differ, the maintained files "kit" checks for study data (1334, not 1262) and the Python files "pilot tests" compares with the sources (241, not 216): files added since, by the merges of `main` and by this branch |
| read-2a | docs/reports/read-1b.read-2a.gate.log | docs/reports/read-2c.merged.read-2a.gate.log: no check loses a line; the build scores of arm S, arm C, the stub reader and the kept dry run add the lines of the plan and of the parts; "arm R, kept dry run" finds the kept run the same on every bound part (docs/reports/read-1c.md, "The gate") |
| read-2c | docs/reports/read-1b.read-2c.gate.log | docs/reports/read-2c.merged.gate.log: every check prints the same lines but "no key", which reads 431 text files, not 422; "round" scores its five answered runs (planted answers, no call) with this branch's scorer and prints its 24 lines as on `main`: H1 holds |

Each comparison is the output of docs/reports/read-1b.compare.sh, in
docs/reports/read-1b.compare.log with its command. The script reads the
two logs only; it masks times, temporary folders, free space, memory, the
lock file of the slot and the name of the environment, and it counts the
lines of the checks environment, unit tests and ASCII without showing
them, since those print counts that grow with every merge of `main`.

### The merges of `main`

After the gates, `main` was merged into the branch nine times. Each
time this branch's lessons were numbered again to follow those of
`main`; they are now 174 to 176, and 177 to 179 are three lessons of
these merges.

| Merge | What `main` brought | Conflicts | Run on the merge |
| --- | --- | --- | --- |
| `ba10a99` | read-2b, repo-1, site-1, read-1d, methods, ops' amendment of ADR-034 | CLAUDE.md, docs/lessons.md, docs/state/read.md | `make lint` passed; `make test` stopped when `main` moved |
| `cf5b83b` | site-2 | docs/lessons.md | `make test` lost when the app restarted (2026-12-09) |
| `13da6ac` | real-6 (ADR-042) | src/specfirst/kit.py, docs/lessons.md | the gates read-1b and real-6 on clean clones: PASS |
| `6e26406` | issue-32, the survival methods (ADR-045) | docs/lessons.md | none: `main` moved by documents while `make test` waited for a slot |
| `47b05a2` | the base session's documents | none | `make test` lost in the restart of the machine (2026-12-10), started again on slot 2 and stopped when `main` moved by code |
| `6a33d19` | ops-1's second amendment of ADR-034 (four slots), the base session's documents | docs/lessons.md | the lessons, the strict pilot tests, the gate read-1b on a clean clone: PASS |
| `6acdc19` | read-3a (ADR-038) | CLAUDE.md, docs/lessons.md, docs/state/read.md | the gates read-1b and read-1c on clean clones: PASS |
| `9a417f4` | catalog-4a, the draft version 4 (ADR-029) | CLAUDE.md, docs/lessons.md | `make test` and `make lint` on a clean clone (the gate read-1b): PASS |
| `812da34` | the base session's documents, four records of standard/BACKLOG.yaml | none | the base session's light set and tests/unit/test_versions.py: PASS once CHANGELOG.md lists ADR-033 |

`13da6ac` is the one merge whose conflict was in code. Both sides added
a field to `Kit` (src/specfirst/kit.py): this branch `features`
(`design.features`, decision 2), real-6 `compile` (`build.compile`,
ADR-042). Both are kept and `parse_kit` reads both; the kit of the pilot
states 10 features and compiles nothing, pharmaverse-generic compiles
ADSL, ADAE and ADVS and states no features. The gates the conflict
touches, on clean clones of `13da6ac`:

```
$ scripts/clean_clone_gate.sh read-1b /mnt/d/trial_work/specfirst/.git 13da6ac2d569a7f0ee500bfe33d9bf882cea6c57
2481 passed, 91 deselected in 1141.80s (0:19:01)
GATE read-1b: PASS
clean clone gate read-1b: PASS
$ scripts/clean_clone_gate.sh real-6 /mnt/d/trial_work/specfirst/.git 13da6ac2d569a7f0ee500bfe33d9bf882cea6c57
2481 passed, 91 deselected in 1131.03s (0:18:51)
reproduce pharmaverse-generic: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
14 passed in 307.65s (0:05:07)
GATE real-6: PASS
clean clone gate real-6: PASS
```

The logs: docs/reports/read-1b.13da6ac.gate.log and
docs/reports/read-1b.13da6ac.real-6.gate.log (10 of 10 checks each; the
14 tests of real-6's "planted defects" each see their plant).

In `6e26406` the method registry gained three entries
(`estimate.km_product_limit`, `test.logrank`, `model.cox_ph`), which
changes `registry_sha256` in every generated kit.yaml. No gate of this
branch reads it, and the records bound to the registry, read-2a's kept
dry run and read-2c's kept replies, keep (docs/reports/issue-32.md,
"What a change of the registry does to kept records").

On `6a33d19`, with the four slots of the code:

```
$ python -m specfirst.lessons
lessons: 161 rows, numbered 1 to 161
$ python -m specfirst.resources hold score-pilot-tests -- env SPECFIRST_STRICT=1 python -m pytest tests/pilot -s -q
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
6 passed in 76.90s (0:01:16)
$ scripts/clean_clone_gate.sh read-1b /mnt/d/trial_work/specfirst/.git 6a33d192584ede95ad729c355ceb13e072810241
All checks passed!
2514 passed, 96 deselected in 1178.96s (0:19:38)
4 passed in 7.80s
GATE read-1b: PASS
clean clone gate read-1b: PASS
```

In `6acdc19` git merged src/specfirst/gates.py and
src/specfirst/harness/pilot.py by itself. The pilot's `score` now
refuses a run with no score (`runs.no_score`, read-3a) before it reads
the features the task took along (`features_of`, decision 3), and names
the run's provenance on its first and last line; the local import of
`runs` in `features_of` is dropped, since `main` imports it at module
level. read-3a changed the scorer's report and the round record
(src/specfirst/score/report.py, src/specfirst/score/rounds.py), so both
gates of this branch ran again:

```
$ scripts/clean_clone_gate.sh read-1b /mnt/d/trial_work/specfirst/.git 6acdc19930e3f9130fda7d3032839d9f548f8b33
All checks passed!
2587 passed, 96 deselected in 1420.10s (0:23:40)
4 passed in 6.94s
GATE read-1b: PASS
clean clone gate read-1b: PASS
$ scripts/clean_clone_gate.sh read-1c /mnt/d/trial_work/specfirst/.git 6acdc19930e3f9130fda7d3032839d9f548f8b33
All checks passed!
2587 passed, 96 deselected in 1687.78s (0:28:07)
every defect that applies is planted on HAND01, detected and attributed: yes
GATE read-1c: PASS
clean clone gate read-1c: PASS
```

The logs: docs/reports/read-1b.6acdc19.gate.log (10 of 10 checks) and
docs/reports/read-1b.6acdc19.read-1c.gate.log (12 of 12; in its check
"parts" each of W1 to W3 is found in its own part and in no other).

In `9a417f4` (catalog-4a) the conflicts were in CLAUDE.md and the
lessons only; src/specfirst/cli.py and src/specfirst/gates.py merged by
themselves, and nothing in src/specfirst/score or the harness changed,
so the gates on `6acdc19` stand. `make test` and `make lint` ran on a
clean clone of the merge, as the checks "unit tests" (`pytest -m "not
evidence" -q`) and "lint" (`ruff check .`) of the gate read-1b:

```
$ scripts/clean_clone_gate.sh read-1b /mnt/d/trial_work/specfirst/.git 9a417f4611e987e9aff72fb17a1c9e82fb9c20a4
All checks passed!
2743 passed, 96 deselected in 1719.34s (0:28:39)
4 passed in 6.74s
GATE read-1b: PASS
clean clone gate read-1b: PASS
```

The log: docs/reports/read-1b.9a417f4.gate.log (10 of 10 checks).

The base session's light set, run on `812da34`, found what nine merges
and their unit tests had not: CHANGELOG.md, which repo-1 brought after
this branch began, did not list ADR-033 (lesson 179). Its line went
under "Decision records", read-1b and read-1c under "Gates passed", and
what the scorer now gives under "Added":

```
$ python -m specfirst.release check
release: [Unreleased]: git added ADR-033 in the history up to HEAD; the changelog does not list them
release: FAILED
```

and with the lines:

```
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m pytest tests/unit/test_release.py -q
12 passed in 3.33s
```

On `ce5662c`, the merge `812da34` with these lines, the light set and
tests/unit/test_versions.py (`main` had moved by documents and records
of the BACKLOG only, after the full suite passed on `9a417f4`):

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1743 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 179 rows, numbered 1 to 179, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py tests/unit/test_versions.py -q
164 passed in 435.89s (0:07:15)
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 25 commits, 145 files, 14311 lines scanned; 0 findings
```

### The merge into `main`

`track/score` was pushed at `aa4e70a`, then merged into `main` as
`377713d`: first parent `8f37da8`, second `aa4e70a`, the tree of
`aa4e70a` (the commit `git merge --no-ff` would make):

```
$ specfirst pushcheck commits origin/track/score..HEAD
pushcheck: origin/track/score..HEAD: 286 commits, 1383 files, 118104 lines scanned; 0 findings
   2017b9b..aa4e70a  HEAD -> track/score
$ specfirst pushcheck commits origin/main..377713d27cc23ad4a02c9f0089f7ff1487cc03c0
pushcheck: origin/main..377713d27cc23ad4a02c9f0089f7ff1487cc03c0: 27 commits, 146 files, 14330 lines scanned; 0 findings
   8f37da8..377713d  377713d27cc23ad4a02c9f0089f7ff1487cc03c0 -> main
$ gh run view <id> --json workflowName,headSha,conclusion
ci 377713d completed success
reader 377713d completed success
pages 377713d completed success
```

## What it does not do

- No variant in the catalog, and no `tfl.output.include` per variant
  (BACKLOG `i23.table-variants`, `i23c.output-inclusion`).
- No reading rule for the reader (item 4 of the issue).
- No round record (issue #47): it can take `planning` as it is.

## The review

docs/reports/read-1b.review.md, by a fresh context. Pass 1 (on `b339de6`)
did not sign: F1, a waiting output that gold does not name is never
counted as planned, with nine notes (F2 to F10). The fixes are `c8f0ddd`:
F1 stated as a limit of ADR-033 decision 4 and held by a test, F2 to F9
fixed, F10 passed by the base session to issue #44. Pass 2 (on `c8f0ddd`)
signed on four conditions of the documents, G1 to G4, met in `14b22e0`:
ADR-033 and this report say the rebuild and the matrix of the pilot call
`features(root)` (G1; the base session took the new wording under the same
approval), the cut's output quoted again (G2), the table of plants of
pass 2 (G3), the gates of the catalog that read a kit's labels (G4). G5,
that the planning plant holds only that the check fails, is a note.

Pass 3 (on `66a3fe7`, after the merges of main `d386251`, std-3, and
`9d41fad`, read-2c) checked the change of std's `edit/loop.py`, its test
and both merges, and signed on one condition, H1: read-2c's check "round"
scores an answered run with this track's scorer, so read-2c is a gate of
the final commit, with the base session's answer (2026-12-08; met, above).
H2, that no test runs the changed line, is met by the gate std-3: its
SHA-256s are those of `main` (above). H3: the quoted blocks of the
paragraph on `edit/loop.py` name their log and say what they keep, and
catalog4's change of that file is stated as a plan (`2017b9b`). H4, that
the test holds the name and not a read, is left as it is. H5, that
`specfirst edit` and `specfirst rebuild` do not catch `PilotError`, is
older than this part and is left for later (docs/state/read.md). No
signature covers the gates; they are above.

## For the owner

Nothing to approve beyond ADR-033, approved 2026-12-07 by the owner's
standing answer, through the base session. For the review of a subject
matter expert, per recommendation until then: SME-54 (the five axes of a
variant and their order) and SME-55 (the family and the variant of each of
the ten outputs of the pilot kit, the custom efficacy families and the
vital signs as two components of one table).

## Limits

- A run of arm R on the pilot made before `pilot-2` (the one of the report
  slice-ae-summary) cannot be scored again: its folder states no features.
  Its numbers stand in that report.
- A generated kit's outputs carry no key: its variant ID is its family.
- An output that waits for a decision without a value and that gold does
  not have is not counted, neither planned nor more (ADR-033, decision 4;
  held by `test_the_planned_outputs_are_read_from_the_compiled_layouts`).
  No scope scored today reaches it.
- The pilot folder's kit.yaml is a protected file of a run on the pilot,
  and the canary scan takes its lines of 24 characters or more as canaries.
  Its new lines (for example `design.multiple_arms: true`) are among them:
  a reader of arm R on the pilot that writes such a line would be flagged.
  To know before the next paid run on the pilot (review, F10).
- The review page (`src/specfirst/viewer/model.py`, issue #31) still reads
  no features of the study ("no kit states them yet"), so its decision
  sheet lists every entry whatever its `applies_when`. Reading
  `design.features` there would change the page and the gates issue-31
  and real-3: a follow-up, not this part.
