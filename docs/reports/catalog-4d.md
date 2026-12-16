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
   build: `Shown.warnings`, which nothing reads yet, and the reader's
   build's `warnings`, which the rebuild's diff and `--full` read (the
   rebuild makes them too from part 4d1b, section "Part 4d1b"). It reads the
   grouping's own variable over the union of the sets of the analyses (so an
   arm whose subjects have no actual treatment counts as an arm nobody
   entered, and an arm missing from one of two sets that share the grouping
   gives no warning): part 4d2 brings it to ADSL's planned arm by set and
   into the kit writer's record (review F4 and F5).
   `machine.build.planned_arm_warnings` gives it for a kit of real data from
   `Kit.design.arms` and ADSL (ARMCD, or ARM by the arm's name), one line
   per arm and analysis set an analysis uses; `specfirst build <kit>` prints
   it and lists it in the manifest (`warnings`, only when there is one), and
   `--strict` fails the build (`build.strict_failure`). The first commit
   read every set of the event and so stopped the pilot's build: its safety
   event defines an ITT set, on ADSL.ITTFL, that no analysis uses and the
   build does not load (review F1). The pilot has none: its three arms have
   subjects in every set its analyses use (shown below).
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

Review pass 3, of the merge `0e1fbea` of main `9354d14` (with `59cc1a8`,
`7f46098`, `07d6a1e` and `e4d335f`), signed with conditions. P3-1: the
rebuild's `_tables` (edit/rebuild.py) does not pass `built.warnings` to
`resolve_groupings`, as score.candidate does, so over catalog@4 an edit
whose build has a planned arm's warning would fail `rebuild --full` and
`edit --full` with "warnings: differ", and without `--full` its diff would
list the warning as gone (the catalog4 session's reproduction, 2026-12-16;
section "Open points"); the version-3 slice has no planned columns and so no
such warning. Named in docs/state/std.md for part 4d1b, and fixed there with
a test that fails first (section "Part 4d1b" below); the three texts that
said nothing reads these warnings now say what does (the comment at the
rebuild's pending warnings, `gen.gold.planned_values`' docstring, std.md).
In src these are comments only, in edit/ and gen/, outside the unit hashes
(which cover compile/ and machine/). P3-2 and P3-3: the merge section below
says why the kept gates stand, what main changed in task.py and cli.py, and
that the stamp has two writers.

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

The part's gates (docs/state/std.md, catalog-4d: catalog-4c, read-1a,
read-2a, real-3, std-2a, std-2b, gen-2a, std-3, and issue-43 and real-5b for
the arm map) ran on clean clones of `7f46098`, two at a time in the mode
`code` (scratchpad chain11.sh). `7f46098` holds the part, the fixes of both
reviews, the merge of main `5c7bef6` (gen-f8b) and the fix of the CI
failure above; `07d6a1e` adds documents only. All ten pass. The logs:
docs/reports/catalog-4d.<wp>.7f46098.gate.log. Per gate, its checks and the
count of its unit tests (scratchpad gateblocks.sh):

```text
$ bash scripts/clean_clone_gate.sh catalog-4c <repository> 7f46098b8e5453fcef900908737ddfd2c2e9e19d
gate catalog-4c at commit 7f46098b8e5453fcef900908737ddfd2c2e9e19d (clean)
-- PASS environment (0.7 s)
-- PASS pins (1.8 s)
-- PASS lint (0.2 s)
-- PASS unit tests (3758.3 s)
-- PASS frozen (0.2 s)
-- PASS catalog (1.4 s)
-- PASS public sources (0.0 s)
-- PASS round trip (0.5 s)
-- PASS yamaa check (22.4 s)
-- PASS yamaa run (15.1 s)
-- PASS ARS schema (1.5 s)
-- PASS house standard (1.1 s)
-- PASS migration (0.6 s)
-- PASS backlog (0.3 s)
-- PASS defaults (0.0 s)
-- PASS templates (0.3 s)
-- PASS review list (0.1 s)
-- PASS stated design (0.4 s)
-- PASS cache untouched (0.7 s)
-- PASS ASCII (0.1 s)
GATE catalog-4c: PASS
4369 passed, 109 deselected in 3756.52s (1:02:36)
```

```text
$ bash scripts/clean_clone_gate.sh read-2a <repository> 7f46098b8e5453fcef900908737ddfd2c2e9e19d
gate read-2a at commit 7f46098b8e5453fcef900908737ddfd2c2e9e19d (clean)
-- PASS environment (0.8 s)
-- PASS pins (1.3 s)
-- PASS lint (0.1 s)
-- PASS unit tests (4063.2 s)
-- PASS kit (25.7 s)
-- PASS skills (4.5 s)
-- PASS task (0.3 s)
-- PASS oracle (0.2 s)
-- PASS adapter (0.0 s)
-- PASS budget (0.0 s)
-- PASS output files (2.1 s)
-- PASS canary scan (22.2 s)
-- PASS arm S (61.8 s)
-- PASS arm C (7.7 s)
-- PASS arm R, stub reader (122.3 s)
-- PASS arm R, kept dry run (7.5 s)
-- PASS scratch removed (0.1 s)
-- PASS cache untouched (0.7 s)
-- PASS ASCII (0.1 s)
GATE read-2a: PASS
4369 passed, 109 deselected in 4061.10s (1:07:41)
```

```text
$ bash scripts/clean_clone_gate.sh std-2b <repository> 7f46098b8e5453fcef900908737ddfd2c2e9e19d
gate std-2b at commit 7f46098b8e5453fcef900908737ddfd2c2e9e19d (clean)
-- PASS environment (0.7 s)
-- PASS pins (1.2 s)
-- PASS lint (0.2 s)
-- PASS unit tests (4061.2 s)
-- PASS rebuild (293.6 s)
-- PASS P1 of the diff (312.8 s)
-- PASS planted defects (58.9 s)
-- PASS cache untouched (0.7 s)
-- PASS ASCII (0.2 s)
GATE std-2b: PASS
4369 passed, 109 deselected in 4059.07s (1:07:39)
```

```text
$ bash scripts/clean_clone_gate.sh gen-2a <repository> 7f46098b8e5453fcef900908737ddfd2c2e9e19d
gate gen-2a at commit 7f46098b8e5453fcef900908737ddfd2c2e9e19d (clean)
-- PASS environment (0.6 s)
-- PASS pins (1.5 s)
-- PASS lint (0.1 s)
-- PASS registry (0.1 s)
-- PASS unit tests (3622.9 s)
-- PASS method vectors (36.2 s)
-- PASS pilot tests (96.2 s)
-- PASS kits (405.3 s)
-- PASS separation (81.5 s)
-- PASS engines (0.1 s)
-- PASS splits (1.5 s)
-- PASS cache untouched (0.5 s)
-- PASS ASCII (0.1 s)
GATE gen-2a: PASS
4369 passed, 109 deselected in 3621.01s (1:00:21)
```

```text
$ bash scripts/clean_clone_gate.sh issue-43 <repository> 7f46098b8e5453fcef900908737ddfd2c2e9e19d
gate issue-43 at commit 7f46098b8e5453fcef900908737ddfd2c2e9e19d (clean)
-- PASS environment (0.7 s)
-- PASS pins (1.8 s)
-- PASS lint (0.1 s)
-- PASS unit tests (3665.7 s)
-- PASS frozen (0.2 s)
-- PASS catalogue (0.1 s)
-- PASS kit (0.3 s)
-- PASS P1 determinism (64.3 s)
-- PASS completeness (0.1 s)
-- PASS efficacy (6.1 s)
-- PASS efficacy 5b (5.3 s)
-- PASS texts (5.4 s)
-- PASS planted defects (285.1 s)
-- PASS cache untouched (0.6 s)
-- PASS ASCII (0.1 s)
GATE issue-43: PASS
4369 passed, 109 deselected in 3663.88s (1:01:03)
```

```text
$ bash scripts/clean_clone_gate.sh real-5b <repository> 7f46098b8e5453fcef900908737ddfd2c2e9e19d
gate real-5b at commit 7f46098b8e5453fcef900908737ddfd2c2e9e19d (clean)
-- PASS environment (0.6 s)
-- PASS pins (1.6 s)
-- PASS lint (0.1 s)
-- PASS registry (0.1 s)
-- PASS unit tests (4184.8 s)
-- PASS method vectors (35.7 s)
-- PASS kit (0.6 s)
-- PASS P1 determinism (80.2 s)
-- PASS P2 reproduction (0.8 s)
-- PASS trace (10.4 s)
-- PASS results (7.0 s)
-- PASS efficacy (7.1 s)
-- PASS E22 hint (7.1 s)
-- PASS CMH (0.0 s)
-- PASS decisions (1.6 s)
-- PASS pilot tests (99.6 s)
-- PASS planted defects (323.2 s)
-- PASS cache untouched (0.5 s)
-- PASS ASCII (0.1 s)
GATE real-5b: PASS
4369 passed, 109 deselected in 4182.14s (1:09:42)
```

```text
$ bash scripts/clean_clone_gate.sh real-3 <repository> 7f46098b8e5453fcef900908737ddfd2c2e9e19d
gate real-3 at commit 7f46098b8e5453fcef900908737ddfd2c2e9e19d (clean)
-- PASS environment (0.7 s)
-- PASS pins (1.9 s)
-- PASS lint (0.2 s)
-- PASS registry (0.1 s)
-- PASS unit tests (3742.7 s)
-- PASS method vectors (30.2 s)
-- PASS kit (0.5 s)
-- PASS P1 determinism (69.8 s)
-- PASS P2 reproduction (0.6 s)
-- PASS trace of the grids (7.3 s)
-- PASS results (5.7 s)
-- PASS grids (5.7 s)
-- PASS recompute (17.0 s)
-- PASS review (2.6 s)
-- PASS decisions (1.2 s)
-- PASS pilot tests (83.4 s)
-- PASS planted defects (275.5 s)
-- PASS cache untouched (0.4 s)
-- PASS ASCII (0.1 s)
GATE real-3: PASS
4369 passed, 109 deselected in 3740.76s (1:02:20)
```

```text
$ bash scripts/clean_clone_gate.sh std-2a <repository> 7f46098b8e5453fcef900908737ddfd2c2e9e19d
gate std-2a at commit 7f46098b8e5453fcef900908737ddfd2c2e9e19d (clean)
-- PASS environment (0.7 s)
-- PASS pins (1.4 s)
-- PASS lint (0.2 s)
-- PASS unit tests (3712.8 s)
-- PASS kit (0.5 s)
-- PASS by result (2657.4 s)
-- PASS build (32.6 s)
-- PASS decisions (1.4 s)
-- PASS planted defects (996.8 s)
-- PASS cache untouched (0.5 s)
-- PASS ASCII (0.1 s)
GATE std-2a: PASS
4369 passed, 109 deselected in 3710.50s (1:01:50)
```

```text
$ bash scripts/clean_clone_gate.sh read-1a <repository> 7f46098b8e5453fcef900908737ddfd2c2e9e19d
gate read-1a at commit 7f46098b8e5453fcef900908737ddfd2c2e9e19d (clean)
-- PASS environment (0.6 s)
-- PASS pins (1.4 s)
-- PASS lint (0.1 s)
-- PASS unit tests (3046.0 s)
-- PASS hand-made study (2.3 s)
-- PASS separation (57.6 s)
-- PASS parser control (3.3 s)
-- PASS standard alone (4.6 s)
-- PASS planted defects (14.7 s)
-- PASS pilot (1.2 s)
-- PASS pilot tests (4.9 s)
-- PASS kits of gen-2a (1192.8 s)
-- PASS cache untouched (0.3 s)
-- PASS ASCII (0.1 s)
GATE read-1a: PASS
4369 passed, 109 deselected in 3044.52s (0:50:44)
```

```text
$ bash scripts/clean_clone_gate.sh std-3 <repository> 7f46098b8e5453fcef900908737ddfd2c2e9e19d
gate std-3 at commit 7f46098b8e5453fcef900908737ddfd2c2e9e19d (clean)
-- PASS environment (0.5 s)
-- PASS pins (1.6 s)
-- PASS lint (0.1 s)
-- PASS unit tests (2891.2 s)
-- PASS three edits (191.5 s)
-- PASS P1 of the loop (192.8 s)
-- PASS random edits (317.7 s)
-- PASS planted defects (187.3 s)
-- PASS cache untouched (0.6 s)
-- PASS ASCII (0.1 s)
GATE std-3: PASS
4369 passed, 109 deselected in 2889.72s (0:48:09)
```

**The CSR text verdicts (review pass 2, condition 1; F8).** No gate log on
main holds the lines of the texts: main has no log of the gate issue-43, and
its logs of real-5b predate the comparison of texts (`34eda90`). The last on
main are those of issue-43's report, docs/reports/issue-43.md, lines 78 to
98. real-5b prints them once (its check efficacy), issue-43 twice (efficacy
and efficacy 5b). Each copy equals main's, line for line (scratchpad,
2026-12-16):

```text
$ texts() { awk '/^grid .* texts \(titles/{p=1; print; next} p && /^  /{print; next} {p=0}' "$1"; }
$ sed -n '78,98p' docs/reports/issue-43.md > v_main.txt
$ texts docs/reports/catalog-4d.real-5b.7f46098.gate.log > v_real5b.txt
$ texts docs/reports/catalog-4d.issue-43.7f46098.gate.log > v_issue43.txt
$ head -21 v_issue43.txt > v_i43a.txt; tail -n +22 v_issue43.txt > v_i43b.txt
$ wc -l v_main.txt v_real5b.txt v_issue43.txt
  21 v_main.txt
  21 v_real5b.txt
  42 v_issue43.txt
  84 total
$ for f in v_real5b v_i43a v_i43b; do diff -q v_main.txt $f.txt >/dev/null && echo "$f: IDENTICAL" || echo "$f: DIFFERS"; done
v_real5b: IDENTICAL
v_i43a: IDENTICAL
v_i43b: IDENTICAL
```

Per output: Out14-3-01, 14-3-03 and 14-3-05, 9 texts, 5 identical and 4
accepted (footnote_reworded 3, same_analysis_set 1); Out14-3-11, 7 texts, 5
identical and 2 accepted; Out14-3-13, 8 texts, 6 identical, 1 accepted and
1 that differs (footnote 1, method, reference_error), as on main. The arm
map gives the 16 arm column labels their arm fact and moves no verdict:
the CSR names the pilot's arms as the kit does. issue-43's check texts holds
the same counts per output to the table `TEXTS` of src/specfirst/gates.py,
which part 4d1 does not change (`-- PASS texts`, its lines 430 to 437).

**The pilot's warnings (review pass 2, condition 1).** A gate log shows
the build's last line, not its manifest. The warning reads ADSL and the
input event of each result (`spec.ars`); with the code of the worktree at
`07d6a1e` (the code of `7f46098`), on the worktree's build of the pilot
(scratchpad warnprobe2.py):

```text
$ python warnprobe2.py
cc7e238ce918a8a7 gold/data/adam/adsl.parquet (build)
design arms: [('Pbo', 'Placebo'), ('Xan_Lo', 'Xanomeline Low Dose'), ('Xan_Hi', 'Xanomeline High Dose')]
90358dd60d687332 gold/spec/ars/common-safety-displays.json (build); not in the kit folder (kit)
common-safety-displays -> []
9bd4cd46fdde689a gold/events/efficacy-adas.json (build); 9bd4cd46fdde689a (kit)
efficacy-adas -> []
ebb5d5418a33a21b gold/events/efficacy-cibic.json (build); ebb5d5418a33a21b (kit)
efficacy-cibic -> []
```

No warning on any result, so the manifest has no `warnings`. The files the
warning reads are those of the gates' builds: ADSL `cc7e238ce918a8a7` is the
line `same cc7e238ce918a8a7 gold/data/adam/adsl.parquet` of real-5b's P1
list (also in the logs of real-3 and issue-43); the safety event is the
kit's pinned input (kit.yaml, `sha256: 90358dd6...`, in every gate's pins);
the two efficacy events are the kit's files in git. The worktree's build is
older than the gates' builds: its output gold/ars/efficacy-adas.json
(`e0115ad0...`) is not the gates' (`1e5a83d2...`), and the warning does not
read it. The word "warning" is in no log but std-3's, twice, in the line
`changed: ... warnings 0 gone, 1 new` of its random edit on sep01, which
std-3's logs on main have too (docs/reports/std-3.gate.log,
docs/reports/catalog-4c.std-3.ace9ca7.gate.log).

**Light checks.** On the merge `59cc1a8` before its commit (scratchpad
mergecheck.sh), and after the fix of `7f46098` (scorekit.sh, quick.sh):

```text
$ make lint
All checks passed!
$ make ascii
ASCII check: 2105 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 235 rows, numbered 1 to 235, and none of the new ones is on origin/main
$ pytest (4d1 test files and gen-f8b test files)
378 passed in 816.28s (0:13:36)
$ python -m pytest -q tests/unit/test_score_kit.py      # on 7f46098
22 passed in 775.82s (0:12:55)
$ SPECFIRST_STRICT=1 python -m pytest tests/pilot -k A5-adapted -s -q
1 passed, 5 deselected in 10.28s
```

CI (workflow `ci`, jobs pushcheck and checks): run 49615397187 on
`7f46098`, success; run 49616497092 on `07d6a1e`, success.

### The merge of main `9354d14`

`0e1fbea` merges origin/main `9354d14` (read-3b, fix-1, fix-2) into the
track. Only docs/lessons.md conflicted: main's rows 235 to 239 are kept,
the part's two rows follow as 240 and 241 (the references above say so).
Five other files changed on both sides and merged without a conflict, the
hunks of the two sides apart:

- src/specfirst/cli.py: main added the compile subcommand's option
  `--sdtm-columns`, its use in `_compile` and the print of the compile's
  warnings (fix-2); the part added `build --strict` and passes it in
  `main()`.
- src/specfirst/harness/task.py: main rewrote the task folder's `build`
  and added `manifest_problems`, `build_lock`, `_files_of`, `_place` and
  `_copy_listed` (fix-1, issue #59: `b8dd96e`, `c1e09c4`); `manifest` and
  `_copy` are unchanged (review P3-3). The part changed the line of the
  record schemas and `render`.
- src/specfirst/score/candidate.py: main changed the module's docstring
  only (fix-2); the part passes `planned_columns` and keeps the build's
  warnings.
- tests/defects/test_defects.py: main changed the `pilot` fixture (the R
  engine found by `r_engine.missing`); the part gives `Efficacy` the arm
  map.
- standard/BACKLOG.yaml: records of fix-2 and of the part.

The compile path: main brings fix-1's `compiler.relative_reference` and
fix-2's `compiler._without_what_is_gone` (the footnote of the rows taken
out) into compiler.py, a file the part does not change, beside the part's
compile/unconfirmed.py. The stamp stays the last footnote. It has two
writers (review P3-3): machine/build.py:262, for a kit of real data, whose
build never compiles, so fix-2's footnote never reaches its grids; and
edit/rebuild.py's `stamp_grids` (line 1390), which score/candidate.py calls
in `Machine.stamp` (line 569) and `with_reach` (line 196). Each takes the
grid's footnotes as they are, fix-2's among them, takes off a stamp
(`unconfirmed.without_stamp`) and puts the stamp after them. The review's
pass 3 checks the merge and holds this order with two probes, one through
the real compile of a kit without AE.AESER
(docs/reports/catalog-4d.review.md, "Pass 3").

On the merged tree before the commit (scratchpad mergecheck3.sh; the
pytest under `resources hold`):

```text
$ make lint
All checks passed!
$ make ascii
ASCII check: 2159 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 241 rows, numbered 1 to 241, and none of the new ones is on origin/main
$ pytest (the test files of the files both sides changed)
180 passed in 1779.90s (0:29:39)
```

The test files: test_records_v2_readers, test_planned_arm_warning,
test_arm_map, test_unconfirmed, test_harness, test_compile,
test_ae_column_gaps, test_sdtm_gaps and test_build.

The gates under the base session's rule of 2026-12-15 (a gate that reads a
file both sides changed runs again; base accepted this list on
2026-12-16):

- Run again on `0e1fbea`: catalog-4c (its check backlog reads
  standard/BACKLOG.yaml); read-2a (its checks kit, task and arm R build task
  folders through harness/task.py); real-3, real-5b and issue-43 (their
  check planted defects runs tests/defects, through the `pilot` fixture main
  changed).
- Kept as passed on `7f46098`, each for the same reasons: std-2b (rebuild,
  tests/rebuild), gen-2a (kits, tests/methods, tests/pilot), std-2a (by
  result, tests/byresult), read-1a (score hand, defects and pilot,
  tests/score) and std-3 (the edit loop, tests/edit). Their check "unit
  tests" runs the whole suite, which builds task folders (test_harness and
  others), reads standard/BACKLOG.yaml (test_catalog4, test_versions and
  others), runs cli.py and holds the `pilot` fixture's R engine (lesson
  241): that check the five gates above run again on `0e1fbea`, and CI
  runs on the merged tip (review P3-2). Their other checks run
  tests/rebuild, tests/methods, tests/pilot, tests/byresult, tests/score
  and tests/edit, never tests/defects; none builds a task folder or reads
  standard/BACKLOG.yaml. Of the files both sides changed they read cli.py,
  whose parser their commands build as the five gates above build it, and
  none runs `specfirst compile`, the one command whose code main changed
  there; and score/candidate.py, where main changed a docstring only.
  Main's side, compiler.py with it, was gated before it landed.

The five gates ran on clean clones of `0e1fbea`, two at a time in the mode
`code` (scratchpad chain12.sh: real-5b in one chain; catalog-4c, read-2a,
real-3 and issue-43 in the other). All five pass. The logs:
docs/reports/catalog-4d.<wp>.0e1fbea.gate.log. Per gate, its checks and the
count of its unit tests (scratchpad gateblocks2.sh):

```text
$ bash scripts/clean_clone_gate.sh catalog-4c <repository> 0e1fbeac4a4b49b02c9fe09a1b68954e86688343
gate catalog-4c at commit 0e1fbeac4a4b49b02c9fe09a1b68954e86688343 (clean)
-- PASS environment (0.9 s)
-- PASS pins (1.8 s)
-- PASS lint (0.3 s)
-- PASS unit tests (4724.0 s)
-- PASS frozen (0.4 s)
-- PASS catalog (1.9 s)
-- PASS public sources (0.1 s)
-- PASS round trip (0.8 s)
-- PASS yamaa check (30.0 s)
-- PASS yamaa run (17.9 s)
-- PASS ARS schema (1.8 s)
-- PASS house standard (1.4 s)
-- PASS migration (0.5 s)
-- PASS backlog (0.3 s)
-- PASS defaults (0.0 s)
-- PASS templates (0.3 s)
-- PASS review list (0.1 s)
-- PASS stated design (0.4 s)
-- PASS cache untouched (0.8 s)
-- PASS ASCII (0.1 s)
GATE catalog-4c: PASS
4404 passed, 109 deselected in 4721.06s (1:18:41)
```

```text
$ bash scripts/clean_clone_gate.sh read-2a <repository> 0e1fbeac4a4b49b02c9fe09a1b68954e86688343
gate read-2a at commit 0e1fbeac4a4b49b02c9fe09a1b68954e86688343 (clean)
-- PASS environment (0.8 s)
-- PASS pins (2.1 s)
-- PASS lint (0.2 s)
-- PASS unit tests (4232.2 s)
-- PASS kit (29.2 s)
-- PASS skills (8.0 s)
-- PASS task (0.3 s)
-- PASS oracle (0.2 s)
-- PASS adapter (0.0 s)
-- PASS budget (0.0 s)
-- PASS output files (1.7 s)
-- PASS canary scan (21.5 s)
-- PASS arm S (57.0 s)
-- PASS arm C (7.2 s)
-- PASS arm R, stub reader (117.5 s)
-- PASS arm R, kept dry run (8.4 s)
-- PASS scratch removed (0.1 s)
-- PASS cache untouched (0.6 s)
-- PASS ASCII (0.1 s)
GATE read-2a: PASS
4404 passed, 109 deselected in 4229.38s (1:10:29)
```

```text
$ bash scripts/clean_clone_gate.sh real-3 <repository> 0e1fbeac4a4b49b02c9fe09a1b68954e86688343
gate real-3 at commit 0e1fbeac4a4b49b02c9fe09a1b68954e86688343 (clean)
-- PASS environment (0.8 s)
-- PASS pins (1.1 s)
-- PASS lint (0.1 s)
-- PASS registry (0.2 s)
-- PASS unit tests (4586.5 s)
-- PASS method vectors (40.2 s)
-- PASS kit (0.5 s)
-- PASS P1 determinism (81.6 s)
-- PASS P2 reproduction (0.8 s)
-- PASS trace of the grids (8.6 s)
-- PASS results (6.4 s)
-- PASS grids (7.0 s)
-- PASS recompute (18.8 s)
-- PASS review (2.9 s)
-- PASS decisions (1.0 s)
-- PASS pilot tests (87.1 s)
-- PASS planted defects (321.2 s)
-- PASS cache untouched (0.5 s)
-- PASS ASCII (0.1 s)
GATE real-3: PASS
4404 passed, 109 deselected in 4583.79s (1:16:23)
```

```text
$ bash scripts/clean_clone_gate.sh real-5b <repository> 0e1fbeac4a4b49b02c9fe09a1b68954e86688343
gate real-5b at commit 0e1fbeac4a4b49b02c9fe09a1b68954e86688343 (clean)
-- PASS environment (0.8 s)
-- PASS pins (1.9 s)
-- PASS lint (0.2 s)
-- PASS registry (0.2 s)
-- PASS unit tests (4747.1 s)
-- PASS method vectors (44.0 s)
-- PASS kit (0.6 s)
-- PASS P1 determinism (90.8 s)
-- PASS P2 reproduction (1.0 s)
-- PASS trace (9.3 s)
-- PASS results (6.4 s)
-- PASS efficacy (7.1 s)
-- PASS E22 hint (6.5 s)
-- PASS CMH (0.0 s)
-- PASS decisions (1.4 s)
-- PASS pilot tests (99.6 s)
-- PASS planted defects (361.9 s)
-- PASS cache untouched (0.7 s)
-- PASS ASCII (0.3 s)
GATE real-5b: PASS
4404 passed, 109 deselected in 4744.31s (1:19:04)
```

```text
$ bash scripts/clean_clone_gate.sh issue-43 <repository> 0e1fbeac4a4b49b02c9fe09a1b68954e86688343
gate issue-43 at commit 0e1fbeac4a4b49b02c9fe09a1b68954e86688343 (clean)
-- PASS environment (0.7 s)
-- PASS pins (1.7 s)
-- PASS lint (0.2 s)
-- PASS unit tests (4287.4 s)
-- PASS frozen (0.2 s)
-- PASS catalogue (0.2 s)
-- PASS kit (0.3 s)
-- PASS P1 determinism (80.2 s)
-- PASS completeness (0.1 s)
-- PASS efficacy (7.5 s)
-- PASS efficacy 5b (6.8 s)
-- PASS texts (6.7 s)
-- PASS planted defects (325.6 s)
-- PASS cache untouched (0.6 s)
-- PASS ASCII (0.1 s)
GATE issue-43: PASS
4404 passed, 109 deselected in 4284.93s (1:11:24)
```

The builds of the pilot are those of `7f46098`: in real-3, real-5b and
issue-43, P1 holds for 72 of 72 files, and ADSL is the line `same
cc7e238ce918a8a7 cc7e238ce918a8a7 gold/data/adam/adsl.parquet`, as on
`7f46098` (section "The pilot's warnings" above). read-2a's check "arm R,
kept dry run" passes: the merge leaves the kept dry run and its binding as
they were.

The texts of the efficacy grids, read from the logs of real-5b and
issue-43 as on `7f46098` (`v_main.txt` is issue-43.md, lines 78 to 98, on
main):

```text
$ awk '/^grid .*: [0-9]+ texts \(titles/{f=1; print; next} f && /^  /{print; next} {f=0}' \
    real-5b.0e1fbea.gate.log > v_real5b_m.txt
$ awk '...' issue-43.0e1fbea.gate.log > v_i43_m.txt
$ wc -l < v_real5b_m.txt; wc -l < v_i43_m.txt
21
42
$ cmp v_real5b_m.txt v_main.txt && echo IDENTICAL
IDENTICAL
$ head -21 v_i43_m.txt | cmp - v_main.txt && echo HEAD-IDENTICAL
HEAD-IDENTICAL
$ tail -n +22 v_i43_m.txt | cmp - v_main.txt && echo TAIL-IDENTICAL
TAIL-IDENTICAL
```

The same counts per output as before the merge, and issue-43's check texts
passes.

CI (workflow `ci`, jobs pushcheck and checks; workflow `reader`) on the
track after the merge, all success: `0e1fbea` (the merge) ci 49738923564,
reader 49738923541; `e4d335f` ci 49739129340; `014d000` (review pass 3) ci
49742627358; `22b9831` ci 49742830486; `3316973` ci 49756082620, reader
49756083003.

Review pass 3's conditions (docs/reports/catalog-4d.review.md, "Signature
of pass 3"): 1, the five gates on `0e1fbea` with their logs, blocks and
text verdicts: above. 2, CI on the merged tip: above. 3, P3-1 named in
docs/state/std.md (list "For catalog-4d, from catalog-4c", and the entry
catalog-4d) with its texts corrected, for part 4d1b by the base session's
word (section "Open points"); P3-2's sentence: the kept gates' paragraph
above. 4, F12: for the base session at the merge.

### Open points (for the base session)

- Review P3-1: fixed in part 4d1b (section "Part 4d1b" below).
- F12: confirmed by the base session when it merged part 4d1 into main as
  `00e3bb2` (2026-12-16).
- The lesson numbers 240 and 241 follow main `9354d14` and came into main
  with part 4d1.
- Left for part 4d2 by name (docs/state/std.md, list "For catalog-4d, from
  catalog-4c"): review F4 to F7 and F11 of pass 1, the planted change
  `no_dose` in another form (F9), `score/kit.py` reading a kit's Design
  object.

## Part 4d1b: the rebuild's planned-arm warnings (review P3-1)

The base session's word of 2026-12-16: review P3-1 fixed as its own small
piece right after part 4d1 merges into main, the test committed before the
fix; the gates whose checks reach edit/rebuild.py, the whole unit suite
under SPECFIRST_STRICT=1 through a slot, a short fresh review and CI. Part
4d1 merged into main as `00e3bb2` (parents `9354d14` and `f4fe1d5`, its
tree that of `f4fe1d5`), which came into the track as a fast-forward.

What went wrong, on catalog@4 only, for an edit whose build has a planned
arm's warning (a planned arm with subjects in ADSL and none in an analysis
set): the rebuild's `_tables` did not pass `built.warnings` to
`resolve_groupings`, and the full build's (score.candidate) does. With
`--full`, `specfirst rebuild <study>` and `specfirst edit` refused with
"the rebuild and the full build: warnings: differ" (`problems`): loud.
Without `--full`, the rebuild is the referee, and the diff listed the
planned arm's warning as gone (`changed.warnings.before`, and "warnings 1
gone, 0 new" in the lines `rebuild.lines` prints) when the edit did not
change it: quiet and wrong. Reproduced on SEP01 over the version-4 pair on
the track's code at `22b9831`; on catalog@3, the slice's, there are no
planned columns and so no such warning.

### What changed

- `2caebc8`, the test (tests/unit/test_rebuild_warnings.py), on SEP01 over
  the version-4 pair with L4 dosed as randomized and no exposure record for
  H1 and H2, so that the planned arm High Dose has its two subjects in ADSL
  and none in the safety set: the old build has that one warning (the
  premise); an edit that leaves it (a Total column), with the full build:
  the rebuild's warnings are the full build's, no problem, none gone or
  new; the same edit without the full build: none gone; an edit that
  changes it (the grouping by planned arm), with the full build: the
  warning of Grp_TRT01A gone and that of Grp_TRT01P new.
- `3a4e709`, the fix: `Rebuilder._tables` (edit/rebuild.py) passes
  `built.warnings` to `gen.gold.resolve_groupings`, the full build's call
  (score/candidate.py, `_tables`) with the same arguments; the comments of
  `diff` and of `gen.gold.planned_values` say so instead of "until part
  4d2".
- `893384a`, the review's pass 4 and the texts of its notes P4-2 to P4-4
  (the module docstring of edit/rebuild.py, the docstring of
  `planned_values`, the test's docstring): comments and docstrings only.
  The syntax tree of each of the three files without its docstrings is
  that of `3a4e709` (a check with Python's `ast` in the session's scratch
  folder), so no gate runs again for them (the base session's rule:
  comment-only edits of src need no gate).

On the version-3 pair `planned_columns` is false and `resolve_groupings`
appends nothing: the list the rebuild passes stays the compile's, and no
kit, task, kept run or score changes. edit/ and gen/ are outside the unit
hashes, and `GENERATOR` is not touched.

### Tests first (R5)

On the worktree at the test commit `2caebc8` (the fix not applied), then
with the fix applied (the tree committed as `3a4e709`); scratchpad
t4d1b.sh:

```text
$ ruff check tests/unit/test_rebuild_warnings.py src/specfirst/edit/rebuild.py src/specfirst/gen/gold.py
All checks passed!
$ pytest -q tests/unit/test_rebuild_warnings.py          # at 2caebc8
E       assert [] == ["grouping 'G...a count of 0"]
E       assert {'before': ["..., 'after': []} == {'before': [], 'after': []}
E       AssertionError: assert ['the rebuild...ings: differ'] == []
FAILED tests/unit/test_rebuild_warnings.py::test_the_rebuild_is_the_full_build_with_the_warning
FAILED tests/unit/test_rebuild_warnings.py::test_without_the_full_build_no_warning_is_gone
FAILED tests/unit/test_rebuild_warnings.py::test_a_warning_that_changes_is_listed_gone_and_new
3 failed, 1 passed in 12.38s
$ pytest -q tests/unit/test_rebuild_warnings.py          # with the fix
4 passed in 12.71s
$ pytest -q tests/unit/test_rebuild_warnings.py          # with the texts of 893384a
4 passed in 14.98s
```

The premise, test_the_study_has_the_warning, passes on both sides. The
review's pass 4 ran three mutants of the fix: without the argument the
same three tests fail; with the warnings appended twice, two; with the
planned arms' warnings put before the compile's, none (its note P4-1).

### The checks of part 4d1b

The four gates on clean clones of `3a4e709`, two at a time in the mode
`code` (scratchpad chain13.sh: std-2d then std-2b; catalog-4c then std-3),
while read-3c held the other two slots. All four pass. The logs:
docs/reports/catalog-4d.<wp>.3a4e709.gate.log. Per gate, its checks and the
count of its unit tests (scratchpad gateblocks2.sh):

```text
$ bash scripts/clean_clone_gate.sh std-2d <repository> 3a4e7097e22ad28718d8143511962f70d193d4f1
gate std-2d at commit 3a4e7097e22ad28718d8143511962f70d193d4f1 (clean)
-- PASS environment (0.9 s)
-- PASS pins (1.5 s)
-- PASS lint (0.2 s)
-- PASS unit tests (3958.5 s)
-- PASS kit (0.5 s)
-- PASS by result (2842.6 s)
-- PASS matrix (1112.2 s)
-- PASS reproducible (3765.0 s)
-- PASS planted defects (238.0 s)
-- PASS cache untouched (0.5 s)
-- PASS ASCII (0.4 s)
GATE std-2d: PASS
4408 passed, 109 deselected in 3955.98s (1:05:55)
```

```text
$ bash scripts/clean_clone_gate.sh std-2b <repository> 3a4e7097e22ad28718d8143511962f70d193d4f1
gate std-2b at commit 3a4e7097e22ad28718d8143511962f70d193d4f1 (clean)
-- PASS environment (0.5 s)
-- PASS pins (1.4 s)
-- PASS lint (0.1 s)
-- PASS unit tests (3688.9 s)
-- PASS rebuild (273.2 s)
-- PASS P1 of the diff (271.3 s)
-- PASS planted defects (54.6 s)
-- PASS cache untouched (0.9 s)
-- PASS ASCII (0.1 s)
GATE std-2b: PASS
4408 passed, 109 deselected in 3687.04s (1:01:27)
```

```text
$ bash scripts/clean_clone_gate.sh catalog-4c <repository> 3a4e7097e22ad28718d8143511962f70d193d4f1
gate catalog-4c at commit 3a4e7097e22ad28718d8143511962f70d193d4f1 (clean)
-- PASS environment (0.8 s)
-- PASS pins (3.0 s)
-- PASS lint (0.4 s)
-- PASS unit tests (3966.3 s)
-- PASS frozen (0.3 s)
-- PASS catalog (1.7 s)
-- PASS public sources (0.0 s)
-- PASS round trip (0.7 s)
-- PASS yamaa check (27.5 s)
-- PASS yamaa run (16.4 s)
-- PASS ARS schema (1.4 s)
-- PASS house standard (1.2 s)
-- PASS migration (0.4 s)
-- PASS backlog (0.3 s)
-- PASS defaults (0.0 s)
-- PASS templates (0.3 s)
-- PASS review list (0.1 s)
-- PASS stated design (0.3 s)
-- PASS cache untouched (0.6 s)
-- PASS ASCII (0.1 s)
GATE catalog-4c: PASS
4408 passed, 109 deselected in 3963.83s (1:06:03)
```

```text
$ bash scripts/clean_clone_gate.sh std-3 <repository> 3a4e7097e22ad28718d8143511962f70d193d4f1
gate std-3 at commit 3a4e7097e22ad28718d8143511962f70d193d4f1 (clean)
-- PASS environment (0.7 s)
-- PASS pins (2.2 s)
-- PASS lint (0.2 s)
-- PASS unit tests (3873.8 s)
-- PASS three edits (214.3 s)
-- PASS P1 of the loop (233.9 s)
-- PASS random edits (377.8 s)
-- PASS planted defects (219.4 s)
-- PASS cache untouched (0.7 s)
-- PASS ASCII (0.3 s)
GATE std-3: PASS
4408 passed, 109 deselected in 3871.88s (1:04:31)
```

Why these four (review P4-6): the Rebuilder runs only in edit.rebuild's
`edit_builds`, behind `specfirst rebuild` and the edit loop (std-2b's
checks rebuild, rebuild again and tests/rebuild; std-3's three edits, P1 of
the loop, random edits and tests/edit), and in gen.separate's `Mutation`
with `rebuilt` (std-2d's matrix); catalog-4c is the version's own gate.
The builds of read-1a, read-2a, gen-2a and issue-43 go through
`Machine.build`, not the Rebuilder. All four gates run the version-3 pair,
where the fix changes nothing: they show that nothing moved. The new path
over catalog@4 is held by the new unit test alone, also after part 4d2:
neither the pilot nor SEP01's own data has such a warning.

The whole unit suite under SPECFIRST_STRICT=1, on the clean worktree at
`893384a` (`3a4e709` with the texts), under `resources hold` (scratchpad
strict4d1b.sh; the tip was `893384a` when the slot came free, so the step
of chain13.sh, which wanted `3a4e709`, did not run and this one did):

```text
$ python -m specfirst.resources hold catalog4-strict-4d1b -- \
    env SPECFIRST_STRICT=1 python -m pytest -m "not evidence" -q
heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
...
4408 passed, 109 deselected in 8728.45s (2:25:28)
```

Review pass 4 (docs/reports/catalog-4d.review.md, "Pass 4: part 4d1b (review
P3-1 fixed)"), by a fresh context, signed with conditions. 1, the four
gates: above. 2, the strict suite: above. 3, CI: below. 4, P4-5 (std.md and
this report say the fix is done, with the runs): this section, the item of
docs/state/std.md's list "For catalog-4d, from catalog-4c" and its entry
catalog-4d, and in part 4d1's sections of this report item 3 of "What
changed", the paragraph of pass 3 and the open points. Its notes: P4-2 to
P4-4, done in `893384a`; P4-1 (no case holds the order of the compile's and
the planned arms' warnings, which the fix keeps as the full build's) and
P4-6 (the new path held by the unit test alone) are named in std.md for part
4d2.

CI on the track, all success: `3a4e709` (pushed with `2caebc8`) ci
49811475015, reader 49811475335; `893384a` ci 49814510497, reader
49814510010. The run of this section's own commit follows its push and is
named in the message to the base session.
