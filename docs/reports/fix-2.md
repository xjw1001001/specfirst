# fix-2: issues #64 and #68

Track fix2, branch `track/fix2` from `main` at `cbe417c`, 2026-12-14.
Commit of record: `0386295`, the fix of exam-1's seen-list plant on the
merge of main 5c7bef6. The code of issues #64 and #68 is gated on
`9255205` (the merge of main 3096574 into `4e05ecf`); see Gates.

| Issue | What is done | Left for later |
| --- | --- | --- |
| #64 A missing AE column drops the whole AE summary | A variable the SDTM lacks and SDTMIG v3.4 does not require now takes out only the analyses and rows that read it. The output keeps the rest, with a footnote that names the variable. `specfirst compile --sdtm-columns DIR` reads the columns of an SDTM folder. ADR-014, amendment of fix-2; SME-140. | The generator still compiles without the columns (BACKLOG i25.gen-sdtm-columns, open). |
| #68 Five M1 units have no reading notes | `harness.knowledge.UNITS` lists the nine units of an M1 kit. The five new skills are rendered from catalog@3. `run task --condition notes` and `run arm --arm S` work on an M1 kit. The four slice skills and the kept dry run do not change. ADR-049, second amendment of decision 10. | Pruning the six items with held-out evidence alone: catalog@4, frozen on 2026-12-14, keeps them, so it takes a later version (point D of the review list). |

Verdict: pass. read-2a, read-2b, read-1a and std-2d pass on clean clones
of `9255205`, exam-1 on one of `0386295`; `make test` passes on
`9255205`; CI passes on both; the review is signed (pass 3).

The issues stay open; the base session and the owner close them.

## What changed

- `src/specfirst/compile/compiler.py`: `_without_what_is_gone` now treats
  an analysis that reads a column the SDTM cannot give like one that waits
  for a decision. It goes with its row, and so do the analyses that refer
  to it. The output goes as a whole only when its header count or every
  row goes; then the old message "X is not produced: ..." stands. Per
  missing variable: one warning and one footnote (`absent_footnote`) that
  names the rows taken out as the table shows them (`_rows_taken_out`: a
  row's label, else its block's section, else its analysis's name).
  `sdtm_columns(folder)` reads the columns of an SDTM folder.
- `src/specfirst/cli.py`: `specfirst compile --sdtm-columns DIR`; the
  compile prints its warnings.
- `src/specfirst/harness/knowledge.py`: `UNITS` (nine units, `SLICE` the
  four of the kept dry run); `CATALOG_RUNS["catalog@3"]` 22 runs (was 16);
  `NOTE_RUNS` and `note_runs` (read only while the version is frozen).
- `skills/`: five new SKILL.md files (below).
- `src/specfirst/gates.py`: the text of read-2a's check "skills".
- Texts: ADR-014 (amendment of fix-2), ADR-049 (second amendment of
  decision 10), docs/state/sme-review.md (SME-140), standard/BACKLOG.yaml
  (i25.sdtm-columns done, i25.gen-sdtm-columns open), CLAUDE.md (the
  compile line), CHANGELOG.md.
- Tests: `tests/unit/test_ae_column_gaps.py` and
  `tests/unit/test_m1_notes.py` (new), `tests/unit/test_sdtm_gaps.py`
  (changed: a row that reads a missing variable now goes with a footnote).
- `src/specfirst/exam/gate1.py` (`0386295`, at the base session's word,
  outside the two issues): exam-1's check "seen list" plants its bad row
  with `plant_seen_row` (load the rows, add one, write them back) instead
  of replacing the text `seen: []`, and fails by name when the planted
  file is unchanged. Test: `tests/unit/test_exam1_seen_plant.py` (new).
  Lessons 235 and 236.

## Tests first (rule R5)

The three test files, copied into a clone of `main` at `cbe417c`
(`/root/scratch/fix2-main`), with main's code:

```text
$ PYTHONPATH=/root/scratch/fix2-main/src pytest -q -p no:cacheprovider tests/unit/test_m1_notes.py tests/unit/test_ae_column_gaps.py tests/unit/test_sdtm_gaps.py
FAILED tests/unit/test_m1_notes.py::test_the_units_of_the_notes_are_those_of_an_m1_kit
FAILED tests/unit/test_m1_notes.py::test_the_task_of_condition_notes_ships_every_unit_of_an_m1_kit
FAILED tests/unit/test_m1_notes.py::test_arm_s_runs_on_an_m1_kit_with_the_notes
FAILED tests/unit/test_m1_notes.py::test_every_skill_is_its_rendering_and_leaks_nothing
FAILED tests/unit/test_m1_notes.py::test_every_item_of_the_new_notes_has_its_provenance_and_none_is_from_a_kit
FAILED tests/unit/test_m1_notes.py::test_the_items_to_prune_of_the_new_units_are_rendered_as_catalog_3_states_them
FAILED tests/unit/test_m1_notes.py::test_a_run_only_a_note_of_a_frozen_version_said_is_named_with_that_note
FAILED tests/unit/test_ae_column_gaps.py::test_a_missing_column_takes_out_the_rows_that_read_it[AEACN]
FAILED tests/unit/test_ae_column_gaps.py::test_a_missing_column_takes_out_the_rows_that_read_it[AEREL]
FAILED tests/unit/test_ae_column_gaps.py::test_a_missing_column_takes_out_the_rows_that_read_it[AESDTH]
FAILED tests/unit/test_ae_column_gaps.py::test_a_missing_column_takes_out_the_rows_that_read_it[AESER]
FAILED tests/unit/test_ae_column_gaps.py::test_specfirst_compile_takes_the_columns_of_an_sdtm_folder
FAILED tests/unit/test_ae_column_gaps.py::test_the_columns_of_an_sdtm_no_row_needs_take_out_no_row
FAILED tests/unit/test_sdtm_gaps.py::test_a_carried_variable_that_is_not_required[AEACN]
FAILED tests/unit/test_sdtm_gaps.py::test_a_carried_variable_that_is_not_required[AEREL]
FAILED tests/unit/test_sdtm_gaps.py::test_a_carried_variable_that_is_not_required[AESDTH]
FAILED tests/unit/test_sdtm_gaps.py::test_a_carried_variable_that_is_not_required[AESER]
17 failed, 17 passed in 111.18s (0:01:51)
```

The 17 that pass on main guard what does not change: the slice skills
that the kept dry run read (test_m1_notes), a missing AESEV or AEOUT (no
row reads it), a table every row of which reads the missing variable
(still not produced), and the older cases of test_sdtm_gaps.

Three tests were added after the review (its finding 6), on a family made
by hand, without a kit: an analysis that refers to one the SDTM cannot
give goes with its row; a block is named by its section, and a variable
SDTMIG does not have gets no core designation; a folder without SDTM files
is refused. On main, and on a plant of the fix that drops the propagation
of what the SDTM cannot give (run from a copy of the tree, since pytest
puts the tree's own src first):

```text
$ (main clone cbe417c, the test file copied in) pytest -q tests/unit/test_ae_column_gaps.py -k 'refers_to_one or named_by_its_section or without_sdtm_files' -rf
FAILED tests/unit/test_ae_column_gaps.py::test_an_analysis_that_refers_to_one_the_sdtm_cannot_give_goes_with_its_row
FAILED tests/unit/test_ae_column_gaps.py::test_a_block_is_named_by_its_section_and_a_variable_sdtmig_lacks_by_no_core
FAILED tests/unit/test_ae_column_gaps.py::test_the_columns_of_a_folder_without_sdtm_files_are_refused
3 failed, 9 deselected in 1.14s
$ (plant: the fix without the propagation of what the SDTM cannot give) pytest -q tests/unit/test_ae_column_gaps.py -k refers_to_one -rf
E       AssertionError: assert ['An_N', 'An_... 'An_SER_PCT'] == ['An_N', 'An_ANY']
FAILED tests/unit/test_ae_column_gaps.py::test_an_analysis_that_refers_to_one_the_sdtm_cannot_give_goes_with_its_row
1 failed, 11 deselected in 1.31s
```

On the fix, `make test` first ran on `42f8b26` and failed one test of
the pending path (lesson 235):

```text
$ make test
>       _add_footnotes(elements["outputs"], output, notes)
                       ^^^^^^^^^^^^^^^^^^^
E       KeyError: 'outputs'
src/specfirst/compile/compiler.py:1110: KeyError
FAILED tests/unit/test_pending_v0.py::test_a_family_that_keeps_its_header_loses_one_analysis
1 failed, 4323 passed, 109 deselected in 10656.07s (2:57:36)
exit 2
```

The footnote step read `elements["outputs"]` even with no footnote to add,
and the family made by hand in that test has no outputs. `4e05ecf` adds
the footnote only when there is one; every case that passed is unchanged.
The test files that call the changed functions, and the pending and
compile tests, on `4e05ecf`:

```text
$ pytest -q -p no:cacheprovider tests/unit/test_pending_v0.py tests/unit/test_pending.py tests/unit/test_sdtm_gaps.py tests/unit/test_ae_column_gaps.py tests/unit/test_compile.py
68 passed in 590.37s (0:09:50)
exit 0
```

`make test` on `9255205`, the commit the code of #64 and #68 is gated on:

```text
at 9255205 Merge origin/main (3096574: gen-f8) into track/fix2
$ make test
4328 passed, 109 deselected in 11271.44s (3:07:51)
exit 0
```

## The repro, before and after (rule R8)

Two kits written once with `with_r=False` under /root/scratch/fix2-kits:
`m1-kit-001` (kit 1 of the seed gen-2c, train, scope m1) and
`slice-kit-004` (kit 4 of the seed unit-ae-gaps, train, the slice; the
kit of tests/unit/test_ae_column_gaps.py). Main is the clone at `cbe417c`.

Issue #68, on m1-kit-001. Before (main):

```text
$ specfirst run task /root/scratch/fix2-kits/m1-kit-001 --condition notes --tasks /root/scratch/fix2-repro-main/tasks
specfirst.harness.task.TaskError: no skill skills/mod-demographics/SKILL.md: write it first (`specfirst run skills --write`)
exit 1
$ specfirst run arm /root/scratch/fix2-kits/m1-kit-001 --arm S --tasks /root/scratch/fix2-repro-main/tasks --runs /root/scratch/fix2-repro-main/runs
specfirst.harness.task.TaskError: no skill skills/mod-demographics/SKILL.md: write it first (`specfirst run skills --write`)
exit 1
```

After (the fix, e3a17fd):

```text
$ specfirst run task /root/scratch/fix2-kits/m1-kit-001 --condition notes --tasks /root/scratch/fix2-repro-fix/tasks
task task-3b246dc27bc6: /root/scratch/fix2-repro-fix/tasks/task-3b246dc27bc6, 101 files, 63 decisions of mod-treatment, mod-populations, mod-demographics, mod-ae-emergence, mod-bds-visits, tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit; input set docs
holds only what a reader may see
exit 0
$ specfirst run arm /root/scratch/fix2-kits/m1-kit-001 --arm S --tasks /root/scratch/fix2-repro-fix/tasks --runs /root/scratch/fix2-repro-fix/runs
  output files: valid
  task folder: holds only what a reader may see
  canary scan: 73273 canaries from 217 files; clean
  RUN S-task-3b246dc27bc6: PASS
exit 0
```

The task of condition `catalog` is the same on main and on the fix:

```text
$ specfirst run task /root/scratch/fix2-kits/m1-kit-001 --condition catalog --tasks /root/scratch/fix2-repro-main/tasks
task task-5256a5c0baec: /root/scratch/fix2-repro-main/tasks/task-5256a5c0baec, 92 files, 63 decisions of mod-treatment, mod-populations, mod-demographics, mod-ae-emergence, mod-bds-visits, tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit; input set docs
$ specfirst run task /root/scratch/fix2-kits/m1-kit-001 --condition catalog --tasks /root/scratch/fix2-repro-fix/tasks
task task-5256a5c0baec: /root/scratch/fix2-repro-fix/tasks/task-5256a5c0baec, 92 files, 63 decisions of mod-treatment, mod-populations, mod-demographics, mod-ae-emergence, mod-bds-visits, tfl-demographics, tfl-ae-summary, tfl-ae-soc-pt, tfl-vitals-by-visit; input set docs
```

Issue #64, the scorer's path, on slice-kit-004 (its rows: ANY, RELATED,
FATAL, FATAL_RELATED), one AE column removed at a time. `scorer64.py`, a
scratch script outside the repository, builds the kit's gold decisions on
the scorer's chain (`score.kit.machine_of(root, kit).build`) with the
kit's visible SDTM, its AE without one of AESEV, AEOUT, AESER, AEREL,
AEACN, AESDTH, and prints the row labels and footnotes of Out_AESUM and
what is not produced (lines for AESEV, AEOUT and AEACN left out here: they
are the same as AESER's). Before (main):

```text
$ python scorer64.py /root/scratch/fix2-kits/slice-kit-004
no AESER: ok=True; Out_AESUM: rows ['Any adverse event', 'Related adverse event', 'Fatal adverse event', 'Fatal related adverse event'], footnotes []; not produced: {}
no AEREL: ok=True; Out_AESUM: no grid; not produced: {'Out_AESUM': 'Out_AESUM is not produced: its analysis An_AESUM_RELATED reads ADAE.RELGR1, which is left out: the SDTM AE has no AEREL (Expected in SDTMIG v3.4)'}
no AESDTH: ok=True; Out_AESUM: no grid; not produced: {'Out_AESUM': 'Out_AESUM is not produced: its analysis An_AESUM_FATAL reads ADAE.AESDTH, which is left out: the SDTM AE has no AESDTH (Permissible in SDTMIG v3.4)'}
```

After (the fix):

```text
no AESER: ok=True; Out_AESUM: rows ['Any adverse event', 'Related adverse event', 'Fatal adverse event', 'Fatal related adverse event'], footnotes []; not produced: {}
no AEREL: ok=True; Out_AESUM: rows ['Any adverse event', 'Fatal adverse event'], footnotes ['Not shown: Related adverse event; Fatal related adverse event, because the SDTM AE has no AEREL (Expected in SDTMIG v3.4).']; not produced: {}
no AESDTH: ok=True; Out_AESUM: rows ['Any adverse event', 'Related adverse event'], footnotes ['Not shown: Fatal adverse event; Fatal related adverse event, because the SDTM AE has no AESDTH (Permissible in SDTMIG v3.4).']; not produced: {}
```

No row of this kit reads AESER or AEACN, and none reads AESEV or AEOUT:
those four builds are the same on main and on the fix. The test module
gives the kit every row, so each of the four carried variables takes rows.

Issue #64, `specfirst compile`, the kit's decisions on its SDTM without
AESER. Before (main):

```text
$ specfirst compile --decisions /root/scratch/fix2-kits/slice-kit-004/gold/decisions.jsonl --defaults --out /root/scratch/fix2-repro-main/compile-no-AESER
compiled 61 decisions into 32 files in /root/scratch/fix2-repro-main/compile-no-AESER
$ (the ADaM run of compile-no-AESER/adam on compile-no-AESER/sdtm, as score.candidate runs it)
ADaM run: RunnerError: ADAE: the run failed with 1 issues; first issue: {'severity': 'error', 'phase': 'validation', 'condition': 'unknown_field', ... 'message': 'AE.AESER is not a known field or reference at columns.AESER.derivation.source', ...
$ specfirst compile ... --sdtm-columns /root/scratch/fix2-repro-main/compile-no-AESER/sdtm
specfirst: error: unrecognized arguments: --sdtm-columns /root/scratch/fix2-repro-main/compile-no-AESER/sdtm
exit 2
```

After (the fix):

```text
$ specfirst compile --decisions /root/scratch/fix2-kits/slice-kit-004/gold/decisions.jsonl --defaults --out /root/scratch/fix2-repro-fix/compile-no-AESER --sdtm-columns /root/scratch/fix2-repro-fix/compile-no-AESER/sdtm
compiled 61 decisions into 32 files in /root/scratch/fix2-repro-fix/compile-no-AESER
warning: ADAE.AESER is left out: the SDTM AE has no AESER (Expected in SDTMIG v3.4)
exit 0
$ (the ADaM run of compile-no-AESER/adam on compile-no-AESER/sdtm, as score.candidate runs it)
ADaM run: ok: ADSL 32 columns, ADAE 28 columns, ADVS 25 columns
```

Without the option the fix compiles as main does, and the ADaM run still
fails on AESER:

```text
$ specfirst compile --decisions /root/scratch/fix2-kits/slice-kit-004/gold/decisions.jsonl --defaults --out /root/scratch/fix2-repro-fix/compile-no-AESER
compiled 61 decisions into 32 files in /root/scratch/fix2-repro-fix/compile-no-AESER
exit 0
$ (the ADaM run of compile-no-AESER/adam on compile-no-AESER/sdtm, as score.candidate runs it)
ADaM run: RunnerError: ADAE: the run failed with 1 issues; first issue: {'severity': 'error', 'phase': 'validation', 'condition': 'unknown_field', ... 'message': 'AE.AESER is not a known field or reference at columns.AESER.derivation.source', ...
```

(Lines marked `...` are cut; the full lines are in the scratch logs.)

## Issue #68: the notes of the five units

Each skill is rendered by `specfirst run skills --write` from catalog@3
(the catalog of the M1 scope, `specfirst-m1` version 3) and the house
`open-default@3`. Per question it gives the alternatives with their
statements and the house default (the catalog entry and the house), and
"Where it is stated", "Words to look for" and "Traps" from
`standard/catalog@3/knowledge/<question>.md`. No item comes from a kit.

| Unit | Questions (knowledge notes of catalog@3) |
| --- | --- |
| mod-demographics | demo.age.groups, demo.race.pooling, demo.baseline.record, demo.bmi.rule |
| mod-bds-visits | bds.timepoint.handling, bds.baseline.rule, bds.window.table, bds.window.tiebreak, bds.unscheduled.use, bds.eot.record |
| tfl-demographics | tfl.output.include, tfl.population, tfl.columns.arms, tfl.columns.total, tfl.denominator, tfl.percent.format, tfl.quantile.definition, tfl.rounding.rule, tfl.decimals.rule, tfl.pvalue.format, tfl.demog.rows, tfl.demog.stats, tfl.tests.include |
| tfl-ae-soc-pt | tfl.output.include, tfl.population, tfl.columns.arms, tfl.columns.total, tfl.percent.format, tfl.rounding.rule, tfl.ae.socpt.sort, tfl.ae.socpt.threshold, tfl.ae.socpt.counts |
| tfl-vitals-by-visit | tfl.output.include, tfl.population, tfl.columns.arms, tfl.columns.total, tfl.rounding.rule, tfl.decimals.rule, tfl.vs.scope, tfl.vs.layout |

```text
$ specfirst run skills
skills: rendered, Agent Skill format, no leak of the store
notes: every item has its evidence, and no new item of a draft was learned from held-out evidence alone
exit 0
$ git diff --stat origin/main -- skills/mod-treatment skills/mod-populations skills/mod-ae-emergence skills/tfl-ae-summary skills/core-reader src/specfirst/harness/kept
(no output: the same bytes)
```

### Unit hashes (read-2b)

```text
$ for u in mod-treatment mod-populations mod-demographics mod-ae-emergence mod-bds-visits tfl-demographics tfl-ae-summary tfl-ae-soc-pt tfl-vitals-by-visit; do specfirst unit hash $u; done
# main clone cbe417c, then the fix e3a17fd
mod-treatment        main: 66ba06a232a6bfd0e09aeec87a2c912e2d2f978c24c28532362ff05f0e1b97a5  mod-treatment
                     fix:  66ba06a232a6bfd0e09aeec87a2c912e2d2f978c24c28532362ff05f0e1b97a5  mod-treatment  (same)
mod-populations      main: f2d0afb042599f4fc9a03680ba312155ff77834d5ae7db832766f5b2e02d1381  mod-populations
                     fix:  f2d0afb042599f4fc9a03680ba312155ff77834d5ae7db832766f5b2e02d1381  mod-populations  (same)
mod-demographics     main: a47ca4131609c4838a01d4884b32c34a9925ebaf9bdbaccda908e7f8c991828e  mod-demographics
                     fix:  b7a1feff8524c0e2c4d0902a0031ec3bf136199a40d740594b583a59d3626162  mod-demographics  (changed)
mod-ae-emergence     main: 230d80ceb478541a8e856883bb5e61ebd92fedc052fda45caefec99ad51a87af  mod-ae-emergence
                     fix:  230d80ceb478541a8e856883bb5e61ebd92fedc052fda45caefec99ad51a87af  mod-ae-emergence  (same)
mod-bds-visits       main: e6daa97787b965d26bff3a1c619172abf375102adb8f9e64d8f2803bb00cb617  mod-bds-visits
                     fix:  f112263da9801266f7a9f98a073c58a17fe171cbf02311243c0d0c11c39a9984  mod-bds-visits  (changed)
tfl-demographics     main: 331a2f14ae8a35bf7d254f136a47e736fd336d4113ce154b271c7173378e26fa  tfl-demographics
                     fix:  87c00949ca6a67539a109bf426cdb32a11f3ff46fb4c493507cc6b557ffbc862  tfl-demographics  (changed)
tfl-ae-summary       main: 4a79d4512cedaf4466dd72f2793c4b22042524a505cc349342a734322f85c2ee  tfl-ae-summary
                     fix:  4a79d4512cedaf4466dd72f2793c4b22042524a505cc349342a734322f85c2ee  tfl-ae-summary  (same)
tfl-ae-soc-pt        main: 1ebe01b4b140f27724dd62798afe96ae63319a081c7c4d16ba7afe6eebe9c321  tfl-ae-soc-pt
                     fix:  b772839065f104ef1110a881998598494bd0ce0dc912b5b1f2287c3106d3524e  tfl-ae-soc-pt  (changed)
tfl-vitals-by-visit  main: c001f3c57c40627ff7f037d10c16381d9d4439dbaa48921f0ded8ed270cfab48  tfl-vitals-by-visit
                     fix:  e5d94a982f73a06e7c57af846cfab356e9e365398233b4055337cf5a2a6e7f91  tfl-vitals-by-visit  (changed)
```

The five new units change; the four of the slice do not. read-2a's check
"arm R" holds the kept dry run (gate log below).

### Six items to prune, rendered as catalog@3 states them

`specfirst run provenance` lists nine items to prune (catalog@1 to @3,
reconstructed provenance, held-out evidence alone). Six belong to the
questions of the new units; each is rendered in the skill of every new
unit that asks its question. Each is to prune, Tier C pilot evidence only
(ADR-041):

| Item | Question | Units |
| --- | --- | --- |
| 95a2101919fb | demo.bmi.rule | mod-demographics |
| 6352f0cb5ff7 | tfl.ae.socpt.sort | tfl-ae-soc-pt |
| db4dd918cf06 | tfl.ae.socpt.sort | tfl-ae-soc-pt |
| 376d019956f0 | tfl.percent.format | tfl-demographics, tfl-ae-soc-pt |
| 906690bb7dd1 | tfl.percent.format | tfl-demographics, tfl-ae-soc-pt |
| caa8321785e7 | tfl.percent.format | tfl-demographics, tfl-ae-soc-pt |

The other three (ae.teae.no_start, pop.efficacy.rule, trt.end.source)
were already in slice skills, which do not change.
`test_the_items_to_prune_of_the_new_units_are_rendered_as_catalog_3_states_them`
holds the six to the provenance's list and to the skills.

```text
$ specfirst run provenance
catalog@3: 522 items, 32 new, 4 removed; items with evidence that is public 513, train 0, held out 16
to prune (items of catalog@1 to catalog@3, whose provenance was reconstructed, with held-out evidence alone): 9
  catalog@1: tfl.ae.socpt.sort 6352f0cb5ff7 (line 14): a new item whose only evidence is held out (a dev, test or sealed kit, or a study of tier B or C); plant the pattern in a train kit and cite it: ...
  catalog@2: tfl.ae.socpt.sort db4dd918cf06 (line 18): ...
  catalog@2: tfl.percent.format 376d019956f0 (line 19): ...
  catalog@2: tfl.percent.format 906690bb7dd1 (line 17): ...
  catalog@2: tfl.percent.format caa8321785e7 (line 29): ...
  catalog@3: ae.teae.no_start 6e37299ba6ed (line 18): ...
  catalog@3: demo.bmi.rule 95a2101919fb (line 19): ...
  catalog@3: pop.efficacy.rule a46c0db46b0c (line 21): ...
  catalog@3: trt.end.source 04d7083c79e3 (line 24): ...
provenance: ok
exit 0
```

### The leak check: 8 runs

The new skills quote 8 runs of the family m1's templates. Six stand in
catalog@3 phrasings and are named in `CATALOG_RUNS["catalog@3"]` (16 to
22). Two stand only in reading notes and are named one by one in
`NOTE_RUNS["catalog@3"]`, read only while catalog@3 is frozen. The note's
text is older than the family line:

| Run | Note | Note first committed | Family line first committed |
| --- | --- | --- | --- |
| from baseline next to each other | knowledge/tfl.vs.layout.md | 9a4b09f, 2026-11-11 (std-1) | c51f3b7, 2026-12-09 (gen-3b) |
| is used if two are equally | knowledge/bds.window.tiebreak.md | 9a4b09f, 2026-11-11 (std-1) | c51f3b7, 2026-12-09 (gen-3b) |

```text
$ git log --reverse -S "next to each other" --format='%h %ad %s' --date=short -- src/specfirst/gen/rewrites/families/m1.jsonl
c51f3b7 2026-12-09 gen-3b: the families m1 and m2 and the stand-in h0-test of catalog@3, read back
$ git log --reverse -S "next to each other" --format='%h %ad %s' --date=short -- standard/catalog standard/catalog@1/knowledge standard/catalog@3/knowledge
9a4b09f 2026-11-11 std-1: catalog, standard form, compiler and house standard (draft for N1)
869b8c0 2026-11-21 catalog-2a: versioned folders, defaults in the house, the checks of the versions (ADR-020)
44e076a 2026-12-05 std-2c: catalog@3 and open-default@3 as drafts, copies of version 2
$ git log --reverse -S "two are equally" --format='%h %ad %s' --date=short -- src/specfirst/gen/rewrites/families/m1.jsonl
c51f3b7 2026-12-09 gen-3b: the families m1 and m2 and the stand-in h0-test of catalog@3, read back
$ git log --reverse -S "two are equally" --format='%h %ad %s' --date=short -- standard/catalog standard/catalog@1/knowledge standard/catalog@3/knowledge
9a4b09f 2026-11-11 std-1: catalog, standard form, compiler and house standard (draft for N1)
44e076a 2026-12-05 std-2c: catalog@3 and open-default@3 as drafts, copies of version 2
$ git show 869b8c0:standard/catalog@1/knowledge/bds.window.tiebreak.md | grep -n "two are"
15:- `closest_then_earlier`: "the value closest to the target day is used; if two are equally
```

(`-S` skips 869b8c0 for the second run because the move to catalog@1 kept
its count; `git show` finds it there.)

## Issue #64: what changes where

- HAND01 (tests only): without AESER the summary loses "Serious adverse
  event" and "Serious related adverse event"; without AEREL, "Related
  adverse event" and "Serious related adverse event"; without AEACN, the
  discontinuation row; without AESDTH, "Fatal adverse event". Without
  AESEV, AEOUT or AESOC it is built as gold.
- Generated kits: every generated SDTM has every carried AE variable, so
  no row goes. `test_the_columns_of_an_sdtm_no_row_needs_take_out_no_row`:
  kit 4's SDTM lacks VS.VSTPT and the domain QS, and `--sdtm-columns`
  takes out no analysis, row or footnote.
- The reproduction kits (`specfirst reproduce`): same report bytes on
  main and on the fix.
- The pilot (std-2b, std-3): not reached, below.
- `specfirst compile` now prints its warnings, those of arstext too, with
  or without the option; only what it prints changes, not its files.
- With `--sdtm-columns` the binds are computed on that SDTM too. On kit 4
  pop.efficacy.rule then also binds the AE summary: its alternative
  post_baseline_records_of_scales reads QS, which the kit lacks, so that
  alternative would take the summary out. compile.json and the ARS
  descriptions name it. Without the option nothing changes.

```text
$ specfirst reproduce pharmaverse-generic   # main, then the fix
reproduce pharmaverse-generic: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
$ specfirst reproduce mrna-1273-p201-d57    # main, then the fix
reproduce mrna-1273-p201-d57: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
$ cmp main/pharmaverse-generic.json fix/pharmaverse-generic.json && echo "the same bytes"
the same bytes
$ cmp main/mrna-1273-p201-d57.json fix/mrna-1273-p201-d57.json && echo "the same bytes"
the same bytes
```

(The report.json of each run; the two PASS lines each stand once for main
and once for the fix in the log.)

### Do std-2b and std-3 reach the changed code?

No. `pilotreach.py`, a scratch script outside the repository, built on
main and on the fix, with `rebuild.study(root, name).machine` and each
study's own SDTM, the default vector, each scripted edit of std-2b and each
of std-3's seeded random edits (`rebuild.sample_edits`, seed std-3: 8 on
cdiscpilot01, 12 on sep01). It counted outputs not produced for a variable
left out, warnings of rows taken out and footnotes "Not shown". Every count
is 0, and the two runs print the same lines.

- std-2b: none of its edits on cdiscpilot01 or sep01 makes an output read
  a variable the SDTM lacks, so no build enters the new branch.
- std-3: the same for its 20 random edits. The sample is the same on main
  and on the fix: `sample_edits` keeps a value whose compile succeeds, and
  fix-2 turns no success into a failure or back.

```text
$ python pilotreach.py <checkout>   # main clone cbe417c, then the fix
cdiscpilot01: columns left out by the default vector: none
cdiscpilot01 default: failure=None; outputs 3 built, 0 not produced, 0 of them for a variable left out; 0 warnings of rows taken out; 0 footnotes 'Not shown'
cdiscpilot01 teae-window: ... (cut: each of the 35 builds prints these counts, all 0)
   random-1 sets date.studyday.origin=dm_rfstdtc
...
sep01 random-12: failure=None; outputs 1 built, 0 not produced, 0 of them for a variable left out; 0 warnings of rows taken out; 0 footnotes 'Not shown'
$ diff pilotreach-main.log pilotreach-fix.log   # without the lines of the lock
(no difference)
```

## Gates

On clean clones (`scripts/clean_clone_gate.sh`) of `9255205`, and exam-1
again of `0386295`, logs in
docs/reports/:

| Gate | Log | Result |
| --- | --- | --- |
| read-2a | fix-2.read-2a.9255205.gate.log | PASS, 19 checks: among them `skills` (core-reader and the notes of the nine units, the leak check), `arm S`, `arm R, stub reader` and `arm R, kept dry run` |
| read-2b | fix-2.read-2b.9255205.gate.log | PASS, 15 checks: among them `unit hashes` and `kept dry run` |
| exam-1 | fix-2.exam-1.9255205.gate.log | FAIL, on main 3096574 as well: 10 of 11 checks pass; `seen list` fails on one of its plants (below) |
| exam-1 | fix-2.exam-1.0386295.gate.log | PASS, 11 checks: among them `unit tests` (the whole unit suite) and `seen list` (the plant refused, below) |
| read-1a | fix-2.read-1a.9255205.gate.log | PASS, 14 checks: among them `unit tests`, `hand-made study`, `planted defects`, `pilot` and `kits of gen-2a` |
| std-2d | fix-2.std-2d.9255205.gate.log | PASS, 11 checks: among them `unit tests`, `by result`, `matrix`, `reproducible` and `planted defects` |

exam-1's check `seen list`:

```text
seen list kits/seen.yaml: 16 rows, 4 kits
...
seen list: ok
  planted, a row with a kit ID, a train split and no date: NOT REFUSED:
  planted, a seed file of fewer than 32 characters (the gate seed): refused (...)
  planted, the wrong seed file: refused (...)
  planted, a unit no catalog has: refused (...)
...
-- FAIL seen list (0.3 s)
```

The plant (src/specfirst/exam/gate1.py, line 373) replaces the text
`seen: []` of a copy of kits/seen.yaml with a bad row. Since main's
c6bd75b (2026-12-14, the four dev kits of ADR-016 marked seen) the list
has rows, the text is gone, and the plant changes nothing. fix-2 changes
neither kits/seen.yaml nor src/specfirst/exam/ nor gen/splits.py. The
plant alone, on a git archive of each commit (`exam1plant.py`, a scratch
script that calls `gate1._seen_root`, makes the same replacement and
holds `splits.problems` to the same words):

```text
$ (on a git archive of 3096574) PYTHONPATH=src python exam1plant.py
kits/seen.yaml holds the text 'seen: []': False
the plant changed the file: False
  planted, a row with a kit ID, a train split and no date: NOT REFUSED:
exit 0
$ (on a git archive of 9255205) PYTHONPATH=src python exam1plant.py
kits/seen.yaml holds the text 'seen: []': False
the plant changed the file: False
  planted, a row with a kit ID, a train split and no date: NOT REFUSED:
exit 0
```

The base session confirmed it and asked fix-2 to fix the plant, as its own
commit, tests first: `0386295` (lesson 236). `tests/unit/test_exam1_seen_plant.py`
on a git archive of main 5c7bef6 and on the worktree before the fix
(`r5exam.sh`, a scratch script that copies the test file into the archive):

```text
$ (on a git archive of origin/main 5c7bef6, with the new test file) pytest -q -p no:cacheprovider tests/unit/test_exam1_seen_plant.py
E       assert (1 == 1 and False)
E        +  where 1 = len(['  planted, a row with a kit ID, a train split and no date: NOT REFUSED: '])
E       AttributeError: <module 'specfirst.exam.gate1' from '/root/scratch/fix2-r5exam/src/specfirst/exam/gate1.py'> has no attribute 'plant_seen_row'
FAILED tests/unit/test_exam1_seen_plant.py::test_the_plant_adds_its_row_whether_the_list_is_empty_or_not[rows]
FAILED tests/unit/test_exam1_seen_plant.py::test_a_plant_that_changes_nothing_fails_the_check_by_name
2 failed, 1 passed in 12.32s
exit 1
```

(Lines marked `...` are cut; the full lines are in the gate log. The case
`[empty]` passes on main: the old plant still worked on a list
that holds `seen: []`.) After the fix:

```text
$ (the worktree) pytest -q -p no:cacheprovider tests/unit/test_exam1_seen_plant.py
3 passed in 7.10s
exit 0
$ pytest -q -p no:cacheprovider tests/unit/test_exam1_seen_plant.py tests/unit/test_seen.py tests/unit/test_provenance.py
65 passed in 19.22s
exit 0
$ python -c 'gate1.seen_list(root, print)'   # the check alone, on this checkout
seen list kits/seen.yaml: 16 rows, 4 kits
seen list: ok
  planted, a row with a kit ID, a train split and no date: refused (kits/seen.yaml: row 17: the kit is not 64 hexadecimal digits (its seed_sha256))
  ...
seen list: PASS
```

On a clean clone of `0386295` the gate exam-1 passes, its check
`seen list` included (fix-2.exam-1.0386295.gate.log, lines 161 to 175):

```text
gate exam-1 at commit 0386295c0610868c2204cf9d7bfa9e7ef4a31915 (clean)
...
seen list kits/seen.yaml: 16 rows, 4 kits
...
seen list: ok
  planted, a row with a kit ID, a train split and no date: refused (kits/seen.yaml: row 17: the kit is not 64 hexadecimal digits (its seed_sha256))
...
-- PASS seen list (0.3 s)
...
GATE exam-1: PASS
```

Between `9255205` and `0386295`: main 5c7bef6 merged in (`96014f9`;
gen-f8b, gated on its own track: every study of its corpus of 199 written
again with the same bytes; the kits of the seed gen-2a, which read-2a,
read-2b and read-1a write, are slice kits and run none of the recipes it
changed; GENERATOR and the unit hashes unchanged) and the fix of the plant
(src/specfirst/exam/gate1.py, its test, lesson 236). std-2d reads the
pilot only, and the run of exam-1 on `0386295` runs the whole unit suite.
At the base session's word, and checked by review pass 3 (P1), the runs
on `9255205` stand.

The light set and lesson 231's check (A5-adapted), on `0386295` with
this report and the state file as they were before their commit:

```text
$ make lint
All checks passed!
$ make ascii
ASCII check: 2113 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 236 rows, numbered 1 to 236, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst run skills
skills: rendered, Agent Skill format, no leak of the store
notes: every item has its evidence, and no new item of a draft was learned from held-out evidence alone
$ specfirst run provenance
provenance: ok
$ SPECFIRST_STRICT=1 python -m pytest tests/pilot -k A5-adapted -q -p no:cacheprovider
1 passed, 5 deselected in 10.54s
```

Each exited 0. On e3a17fd the A5 check printed its counts:

```text
compared 372 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
```

CI on `9255205`: workflow `ci` (run 49506843462; jobs `checks` and
`pushcheck`) and workflow `reader` (run 49506843509), both success. From
the log of `checks`:

```text
ASCII check: 2100 files checked, 0 with non-ASCII bytes
All checks passed!
4290 passed, 38 skipped, 109 deselected in 3938.43s (1:05:38)
lessons: 234 rows, numbered 1 to 234, and none of the new ones is on origin/main
```

(2100 files: CI's checkout has neither this report nor the review yet.)
On `42f8b26` the job `checks` failed the same test as `make test`
(`1 failed, 4285 passed, 38 skipped`); on `4e05ecf` both workflows
passed.

CI on `0386295`: workflow `ci` (run 49607907831) and workflow `reader`
(run 49607907791), both success. From the logs of `checks` and
`pushcheck`:

```text
All checks passed!
4300 passed, 38 skipped, 109 deselected in 2657.44s (0:44:17)
pushcheck: the event 'push': 2 commits, 4 files, 91 lines scanned; 0 findings
pushcheck: the tree of HEAD: 1 commit, 2108 files, 608994 lines scanned; 0 findings
```

## Limits

- Which rows go and the footnote's words are SME-140, recommended, pending
  SME review.
- The unit test of #68 uses a kit of the slice whose kit.yaml lists the
  nine units of an M1 kit (an M1 kit takes about seven minutes to write).
  The real M1 kit, m1-kit-001, is in the repro above.
- A reader of an M1 kit still meets these 8 runs both in its notes and in
  the documents. They are short generic phrases, recorded as known, and
  not a reason to rewrite the families (the store is append-only).
- The generator still compiles without the SDTM columns
  (i25.gen-sdtm-columns): no generated kit plants a missing column today.
- Until a version after catalog@4 drops them (catalog@4, frozen, keeps
  them), the six items to prune reach the runs of condition `notes` on M1
  kits, as the three of the slice already reach slice runs.
- The review (docs/reports/fix-2.review.md): pass 1's findings 1 to 4
  and 6 to 8 are fixed in `0eb1457`, pass 2's N1 and N2 in `42f8b26`,
  pass 3's P1 and P2 in this report and the state file; finding 5 is
  settled in part: the two scratch scripts are described where their
  output stands, and cut lines are marked. Pass 3's P3 (read
  `elements["outputs"]` inside the guard, so that elements without
  outputs fail loudly) is not taken: it is a change of compiler.py after
  its gates, and the compiler gives every family each list of
  `ARS_LISTS`, `outputs` among them (compiler.py, line 947). The message
  of `4e05ecf` says lesson 233; the row is 235 since the merges of main.
- Spend: 0. No live run, no API key; arm S and stubs only.

## Merge note

- `track/fix2` holds main at 5c7bef6 (merged in `96014f9`): until main
  moves, a merge into main takes this branch's tree as it stands.
- Files shared with other work: CLAUDE.md (the compile line),
  docs/state/sme-review.md (SME-140 and the counts: 95 points, fix 1),
  CHANGELOG.md (three bullets under Fixed), standard/BACKLOG.yaml
  (i25.sdtm-columns done, i25.gen-sdtm-columns open), docs/lessons.md
  (rows 235 and 236). A later merge of another track renumbers its own rows.
- No file of fix-1 (harness/task.py, harness/runs.py, compile/gate.py,
  machine/rengine.py) or of real-4 (machine/build.py, csr.py,
  accepted.py); nothing under gen/, standard/methods/ or harness/kept/.
  Of exam/, only `seen_list` of src/specfirst/exam/gate1.py and a new
  function and constant beside it, at the base session's word.
- The hashes of five units change (mod-demographics, mod-bds-visits,
  tfl-demographics, tfl-ae-soc-pt, tfl-vitals-by-visit). The four units
  of the slice and the core reader keep theirs, so the kept dry run and
  its binding are current; GENERATOR, the method registry and every
  generated kit are unchanged.
- Decision records: ADR-014, amendment of fix-2; ADR-049, second
  amendment of decision 10. Both approved by the base session for the
  owner on 2026-12-14; ADR-014's text was made more precise after the
  approval (points 2 and 3, its first and last paragraphs), for the base
  session to confirm.
