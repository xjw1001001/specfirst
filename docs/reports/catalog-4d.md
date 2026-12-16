# catalog-4d: the slice on version 4

ADR-030, decision 7, and its amendment of catalog-4d (PLAN.md section 11.3);
the items "For catalog-4d" of docs/state/std.md. Version 4 (`catalog@4`,
`open-default@4`) was frozen on 2026-12-14 and merged into main as `a4bf421`
(ADR-029, "The freeze of 2026-12-14").

## The plan and the base session's answers (2026-12-14)

The catalog4 session sent the plan, the gate list and the costs to the base
session on 2026-12-14. The base session approved it by recommendation, for the
owner, under the delegation of 2026-12-07:

- P1, A: the gates that build the pilot once its records are proposed pass
  `--allow-proposed`, and their logs say so.
- P2, A: the records of generated kits, HAND01 and SEP01 carry no review,
  count as proposed, and their grids carry the footnote "Unconfirmed
  decisions" (decision 1, option A). ADR-030, decision 7, records it as
  "decided by the base session for the owner on 2026-12-14, option A".
- P3, A: BACKLOG `i43.arm-map` in part 4d1.
- P4, A: generated gold ADaM keeps its column labels, in part 4d2, so that
  kit bytes change once.
- P5: the natural form's model calls under a cap of USD 3 in all, set in the
  run's own flag, the spend reported after; the kept dry run's remake under
  the standing pre-approval.
- P6: two parts. 4d1, code on the version-3 slice, changes no kit, task or
  kept-run bytes and runs now; 4d2, the move, writes its code now and runs its
  gates and merges after real-4, fix-1, fix-2, read-3b, gen-rest's fix and
  read-3c have landed. The re-pinning of 4d2 (the four `SLICE_*` hashes of
  tests/unit/test_gen_scopes.py, std-2d's matrix, kits/cdiscpilot01,
  HAND01's cells) is approved as the one planned change of slice bytes.

## Part 4d1: code on the version-3 slice

No kit, task, kept run or score changes: the slice stays on the version-3
pair, and each change below is reached only by a build or a reader over
`catalog@4`, or gives the same on the slice's data (shown per item).

### What changed

1. **The readers of record version 2.** Six readers compared a catalog's
   record schema with version 1 alone and took version 2 (`catalog@4`) for
   version 0 (docs/state/std.md, "Readers of `record_schema`"):
   score/scorer.py (arm C's record of the oracle's answer),
   harness/oracle.py (the ask to cite), harness/outputs.py (a reader's
   records), harness/task.py (TASK.md's words and the schemas a task may
   ship), harness/gate.py (the gate's ask) and edit/loop.py (an edit's and a
   custom record). They read `records.split` now. A reader's record of
   version 2 may not carry `review` (`outputs.MACHINE_FIELDS_V2`): a review
   is a person's, by a role of the catalog (ADR-029, decision 2), and a
   reader who wrote one would take its record out of the footnote. A task of
   version 2 ships `decision-record.v2.schema.json`, which the task's list of
   allowed paths now names (`task.RECORD_SCHEMAS`).
2. **The planned arms as columns** (catalog@4's `tfl.columns.arms`, BACKLOG
   `i42.planned-arms`). A build over `catalog@4` (`gen.gold.planned_columns`)
   lists the groups of a treatment grouping from the planned arms
   (`gen.gold.planned_values`): an arm without a value in the analysis set
   takes the value its subjects have in ADSL; an arm that no subject entered
   is headed by the protocol's name (`label` of the arm: the design's
   description in `gen.gold.arms_of`, the stated design's name or ARM in
   `separate.pilot_arms`), with a count of 0. An arm someone entered keeps
   the grouping's value as its header; ADR-030, decision 5, takes every
   header from the arms, which is left for part 4d2 with the reference's
   columns (review F6 and F7). A grouping that names no arm
   (sex, an age group) is as before. The gold of a generated kit
   (`gen.gold.show`), the reader's build (`score.candidate`) and the rebuild
   (`edit.rebuild`) read it; a build over an earlier version takes the arms
   found in the data, as before.
3. **The warning of an arm with subjects and none in a set** (the base
   session's answer of 2026-12-14, with the fix of the zero-dose control: "a
   warning, and a problem under --strict when the arm has subjects in ADSL
   but none in the set"). `gen.gold.planned_values` gives it for a compiled
   build (`Shown.warnings`, the reader's build's `warnings`), where nothing
   reads it yet and where it reads the grouping's own variable over the
   union of the sets of the analyses (so an arm whose subjects have no
   actual treatment counts as an arm nobody entered, and an arm missing
   from one of two sets that share the grouping gives no warning): part
   4d2 brings it to ADSL's planned arm by set and into the kit writer's
   record (review F4 and F5). `machine.build.planned_arm_warnings` gives it
   for a kit of real data from `Kit.design.arms` and ADSL (ARMCD, or ARM by
   the arm's name), one line per arm and analysis set an analysis uses;
   `specfirst build <kit>` prints it and lists it in the manifest
   (`warnings`, only when there is one), and `--strict` fails the build
   (`build.strict_failure`). The first commit read every set of the event
   and so stopped the pilot's build: its safety event defines an ITT set,
   on ADSL.ITTFL, that no analysis uses and the build does not load
   (review F1). The pilot has none: its three arms have subjects in every
   set its analyses use (shown below).
4. **The stated design** (`kitdesign.parse`): the feature
   `design.ascending_dose_cohorts` true is refused under the model
   `parallel` or `single_group` (review F7 of catalog-4c). One way only:
   sequential cohorts of one dose (by age) and an ascending-dose crossover
   stay design records (review F9; per recommendation, pending SME
   review). The pilot's kit.yaml states `design.crossover` and
   `design.ascending_dose_cohorts` in part 4d2, not here:
   `score.pilot.feature_problems` holds the pilot's features to the design
   features of its pair's catalog, which is `catalog@3` until the pilot moves.
5. **The generator's rule of a record with a dose**
   (`gen.reference.dosed`, catalog-4c's report, "Where else the rule is
   written"). The reference and the probe finders know catalog@4's rule
   now and take the rule of the catalog they read: the reference that of
   the default pair (catalog@3 until part 4d2 moves the pair, then
   catalog@4 with no further change), the finders that of the catalog the
   study's design names (`present.catalog_version`). The two rules take the
   same records of every subject of the ten studies of the seed gen-2a
   (visible SDTM and twin), so no kit of that seed changes its truth when
   the pair moves; for the kits of other seeds (gen-2c's, the dev and test
   seeds) the claim rests on the argument that the generator writes PLACEBO
   and gives an active subject dose zero only beside a dose, not on the
   test (review F11); a study whose placebo is spelt Placebo fails the comparison (its planted
   test). Taking catalog@4's rule for a study of catalog@3 was tried first
   and broke the planted change `no_dose` of the probe
   no_exposure_end_date (tests/unit/test_gen_probes.py, F9): a subject of
   an active arm whose every record has dose zero has no dose by
   catalog@3's rule and counts as dosed by catalog@4's (its second known
   gap, SME-130), so the finder no longer saw the change. That plant must
   take another form in part 4d2, when the slice's designs name catalog@4
   (EXDOSE missing rather than zero, for one), and so must
   `plant_vitals.treatment_ends` and its check of a last record of dose
   zero, which read `present.with_dose` record by record.
6. **One rule of the stamp** (BACKLOG `i35.one-stamp-rule`, ADR-030,
   decision 1): the stamp is the last footnote, in `compile.unconfirmed` and
   in `score.parts`; the same words in another place are a footnote of the
   table. `score.parts.BUILD_STAMP`, which no code read, is gone.
7. **The arm map** (BACKLOG `i43.arm-map`): `build.csr_against` passes
   `csr.compare` the kit's planned arms by code and name (`build.arm_map`),
   which the entry `arm_code_vs_name` of accepted@1 reads, and with it the
   facts that may never differ (`accepted.facts`): a column label's `arm`
   fact is now the arms it names, and a footnote's adds them; before, both
   were empty in every kit check. All 16 arm column labels of the pilot's
   efficacy grids gain an arm fact (review F8). A verdict moves only where
   the CSR's text names an arm otherwise than ours; the gates issue-43 and
   real-5b compare the pilot's grids with the CSR, and their verdicts per
   output are held to those of their last logs on main below. The planted
   defects of D15 (tests/defects/test_defects.py) now give the comparison
   the kit's arm map, as the gate does.

### The review and what changed after it

The first review of part 4d1 (docs/reports/catalog-4d.review.md, of
`c3e4406`) did not sign it. Fixed: F1 (the pilot's build stopped on the
warning: the warning reads the sets the analyses use, and loads the columns
of their conditions only); F2 (two tests of tests/unit/test_kit_design.py
compared whole arms: `pilot_arms` now gives the arms read from the data a
`label` too, ARM, so the stated design and the data give the same arms
again, and the tests name the label); F3 (tests now hold the manifest's
`warnings` from `build_results`, `--strict` (`build.strict_failure`),
`csr_comparison` passing the arm map and the Workbench's default of
`planned_columns`; held by reading only: `gen.gold.build` passing
`planned_columns(catalog)`, `score.candidate` and `edit.rebuild` passing it
and the candidate's warnings, each one line beside the Workbench's, and
`specfirst build` passing `strict=args.strict` (cli.py) to `build`, which
calls `strict_failure` on its record); F9 (the
rule of item 4 one way). Named for part 4d2 in docs/state/std.md, list "For
catalog-4d, from catalog-4c": F4 and F5 (item 3), F6 and F7 (item 2), F11
(item 5). F8: item 7. F10: that list now says per item what 4d1 did.
F12: the base session confirms the text of its answers when it merges.

After review pass 2, CI's unit tests on the push of `284d4e0` (run
49542922364) failed one test,
tests/unit/test_score_kit.py::test_a_kit_is_read_as_a_case: it held each
arm of `score.kit`'s case to the keys code, dose and names, and
`gen.gold.arms_of` now gives `label` too. The unit suite had not run to its
end on the part (its first run stopped at the failure of lesson 240, its
second was stopped with every heavy job by a restart of the app), and the
reviews and the fix's checks ran the test files the part touched. Fixed in
the test: an arm has the four keys, and its label is one of its names
(`7f46098`). The commit's message says no gate runs that file; that is
wrong: the check "unit tests" of nearly every gate runs the whole suite
(`pytest -m "not evidence" -q`, `gates._unit_tests`), and a search for
`unit/` in src/specfirst/gates.py does not find it. The gate catalog-4c on
`5b03d21` failed that check on the same test, `1 failed, 4361 passed, 109
deselected in 3924.03s` (docs/reports/catalog-4d.catalog-4c.5b03d21.gate.log;
its other 19 checks passed). The other nine gates on `5b03d21` were stopped
before their clones started (both waited for a slot), and all ten were run
again on `7f46098`, which holds the fix and the merge of main `5c7bef6`
(gen-f8b). Lesson 241.

### Tests first (R5)

Each new test on main `eb99e42` (a `git archive` of the commit into the
session's scratch folder, the part's test files copied in, `SPECFIRST_ROOT`
set to it), then on the worktree, at the first commit `c3e4406`
(scratchpad r5_4d1.sh):

```
$ pytest tests/unit/test_records_v2_readers.py   # on main eb99e42
FAILED tests/unit/test_records_v2_readers.py::test_a_reader_record_of_version_2_without_the_machines_fields_is_valid
FAILED tests/unit/test_records_v2_readers.py::test_a_reader_does_not_fill_the_machines_fields_or_a_review[...]
FAILED tests/unit/test_records_v2_readers.py::test_an_answer_of_version_2_cites_an_answered_ask
FAILED tests/unit/test_records_v2_readers.py::test_the_oracle_names_the_ask_to_cite_under_version_2
FAILED tests/unit/test_records_v2_readers.py::test_a_task_of_version_2_describes_source_and_scoring
FAILED tests/unit/test_records_v2_readers.py::test_arm_c_records_the_oracles_answer_as_stated_under_version_2
FAILED tests/unit/test_records_v2_readers.py::test_the_edit_loop_writes_records_of_version_2
9 failed, 1 passed in 16.51s
$ pytest tests/unit/test_kit_design.py -k ascending_dose_cohorts or agree   # on main eb99e42
FAILED tests/unit/test_kit_design.py::test_a_record_that_is_not_a_design_record_is_refused[...]
2 failed, 1 passed, 43 deselected in 4.34s
$ pytest tests/unit/test_gen_with_dose.py   # on main eb99e42
ERROR tests/unit/test_gen_with_dose.py
1 error in 5.19s
$ pytest tests/unit/test_unconfirmed.py -k one_rule   # on main eb99e42
FAILED tests/unit/test_unconfirmed.py::test_one_rule_of_the_stamp_for_the_build_and_the_scorer[...]
6 failed, 15 deselected in 2.83s
$ pytest tests/unit/test_arm_map.py   # on main eb99e42
FAILED tests/unit/test_arm_map.py::test_the_arm_map_of_a_kit_is_its_planned_arms_by_code_and_name
FAILED tests/unit/test_arm_map.py::test_a_kit_without_planned_arms_has_no_arm_map
FAILED tests/unit/test_arm_map.py::test_the_comparison_with_a_csr_is_given_the_arm_map
3 failed, 1 passed in 4.05s
$ pytest tests/unit/test_gen_gold.py -k planned or nobody or set_is_a_warning   # on main eb99e42
FAILED tests/unit/test_gen_gold.py::test_only_catalog_4_takes_the_planned_arms_as_columns
FAILED tests/unit/test_gen_gold.py::test_a_planned_arm_nobody_entered_is_a_column_with_a_count_of_0
FAILED tests/unit/test_gen_gold.py::test_a_planned_arm_with_subjects_and_none_in_the_set_is_a_warning
FAILED tests/unit/test_gen_gold.py::test_planned_values_keep_a_grouping_that_names_no_arm
4 failed, 9 deselected in 6.11s
$ pytest tests/unit/test_planned_arm_warning.py   # on main eb99e42
FAILED tests/unit/test_planned_arm_warning.py::test_an_arm_with_subjects_and_none_in_the_set_is_listed
FAILED tests/unit/test_planned_arm_warning.py::test_an_arm_nobody_entered_and_arms_in_the_set_are_not
FAILED tests/unit/test_planned_arm_warning.py::test_without_armcd_the_arm_is_read_by_its_name
FAILED tests/unit/test_planned_arm_warning.py::test_a_kit_without_planned_arms_gives_no_warning
FAILED tests/unit/test_planned_arm_warning.py::test_the_build_command_takes_strict
5 failed in 4.75s
$ pytest tests/unit/test_records_v2_readers.py   # on the worktree
10 passed in 14.25s
$ pytest tests/unit/test_kit_design.py -k ascending_dose_cohorts or agree   # on the worktree
3 passed, 43 deselected in 3.54s
$ pytest tests/unit/test_gen_with_dose.py   # on the worktree
10 passed in 16.73s
$ pytest tests/unit/test_unconfirmed.py -k one_rule   # on the worktree
6 passed, 15 deselected in 3.00s
$ pytest tests/unit/test_arm_map.py   # on the worktree
4 passed in 3.63s
$ pytest tests/unit/test_gen_gold.py -k planned or nobody or set_is_a_warning   # on the worktree
4 passed, 9 deselected in 11.27s
$ pytest tests/unit/test_planned_arm_warning.py   # on the worktree
5 passed in 4.68s
```

The tests that pass on main hold what was true before as well: in
test_records_v2_readers the reader's record of version 1, in test_arm_map
the reading of the entry arm_code_vs_name itself, in test_kit_design a
parallel model without the feature. The test file of the warning was
written again after review F1 (below); its first form is the one above.

The tests of the fix of review pass 1 on `c3e4406` (the same way), then on
the merge `5b03d21` (scratchpad r5_fix.sh):

```
$ pytest tests/unit/test_planned_arm_warning.py   # on c3e4406
FAILED tests/unit/test_planned_arm_warning.py::test_a_set_no_analysis_uses_is_not_read
FAILED tests/unit/test_planned_arm_warning.py::test_an_arm_with_subjects_and_none_in_the_set_is_listed
FAILED tests/unit/test_planned_arm_warning.py::test_by_armcd_where_adsl_has_it
FAILED tests/unit/test_planned_arm_warning.py::test_an_arm_nobody_entered_and_a_kit_without_planned_arms_give_none
FAILED tests/unit/test_planned_arm_warning.py::test_strict_fails_the_build_on_a_warning_of_the_manifest[warnings0-True-False]
FAILED tests/unit/test_planned_arm_warning.py::test_strict_fails_the_build_on_a_warning_of_the_manifest[warnings1-False-False]
FAILED tests/unit/test_planned_arm_warning.py::test_strict_fails_the_build_on_a_warning_of_the_manifest[warnings2-True-True]
7 failed, 2 passed in 6.09s
$ pytest tests/unit/test_arm_map.py -k kit_check   # on c3e4406
1 passed, 4 deselected in 3.47s
$ pytest tests/unit/test_gen_gold.py -k workbench_takes   # on c3e4406
2 passed, 13 deselected in 4.20s
$ pytest tests/unit/test_kit_design.py -k agree or refused or keep_an_arm or gave   # on c3e4406
FAILED tests/unit/test_kit_design.py::test_a_model_and_the_features_that_agree_are_read[sequential_cohorts-features2]
FAILED tests/unit/test_kit_design.py::test_a_model_and_the_features_that_agree_are_read[crossover-features3]
FAILED tests/unit/test_kit_design.py::test_the_pilot_record_gives_the_arms_its_data_gave
3 failed, 26 passed, 19 deselected in 6.57s
$ pytest tests/unit/test_separation.py -k order_of_the_dose   # on c3e4406
FAILED tests/unit/test_separation.py::test_the_arms_of_a_study_come_from_dm_and_ex_in_the_order_of_the_dose
1 failed, 35 deselected in 5.72s
$ pytest tests/unit/test_planned_arm_warning.py   # on the merge 5b03d21
9 passed in 4.58s
$ pytest tests/unit/test_arm_map.py -k kit_check   # on the merge 5b03d21
1 passed, 4 deselected in 3.82s
$ pytest tests/unit/test_gen_gold.py -k workbench_takes   # on the merge 5b03d21
2 passed, 13 deselected in 4.12s
$ pytest tests/unit/test_kit_design.py -k agree or refused or keep_an_arm or gave   # on the merge 5b03d21
29 passed, 19 deselected in 4.88s
$ pytest tests/unit/test_separation.py -k order_of_the_dose   # on the merge 5b03d21
1 passed, 35 deselected in 4.57s
```

On `c3e4406` the warning's tests fail on the unused ITT set (F1) or on the
missing `build.strict_failure`; test_the_pilot_record_gives_the_arms_its_data_gave
of test_kit_design and the arm test of test_separation on the missing
`label` of the data path (F2; the first arm test of test_kit_design reads
the stated design, which had its label at `c3e4406` already); the two designs the rule now accepts (F9). Three tests of wiring that
`c3e4406` already had pass there (the arm map of `csr_comparison`, the
Workbench's default, the manifest's warnings); each fails on its plant in
a copy of `5b03d21` (scratchpad plant_fix.py, one plant at a time, the file
restored after each):

```
plant: csr_comparison gives csr_against no arm map: tests/unit/test_arm_map.py -k kit_check -> 1 failed, 4 deselected in 4.38s
plant: the Workbench builds the found arms by default: tests/unit/test_gen_gold.py -k workbench_takes -> 1 failed, 1 passed, 13 deselected in 4.90s
plant: build_results keeps no warning in the manifest: tests/unit/test_planned_arm_warning.py -k record_each_warning -> 1 failed, 8 deselected in 4.37s
plant: strict does not fail the build: tests/unit/test_planned_arm_warning.py -k strict_fails -> 1 failed, 2 passed, 6 deselected in 4.43s
```

### The checks of part 4d1

CHECKS_OUTPUT
