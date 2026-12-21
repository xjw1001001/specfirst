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

## Part 4d2: the move

The slice moves to `catalog@4` and `open-default@4`: `versions.DEFAULT` names
the pair, and every kit, task, kept run and score of the slice changes once,
the one planned change of slice bytes (P6). Commits on track/catalog4:
`2cc51455` (the switch and the code before it), `e10378c1` (the merge of main
`7e8b40e`, read-3c), `8b32046f` (the reader's rules on read-3c's files, the
plant in a design that doses in one record, the natural form over catalog@4),
`7adfcbf9` (read-2a's kept dry run made again), and the merge of main with
ops-2 (section "The merge of main").

### The base session's answers (2026-12-16 and 2026-12-17)

- The gate run waits until read-3c is on main (`7e8b40e`) and real-4's
  package is merged, as agreed on 2026-12-14; the list of the gates, one
  line each on the check the move reaches, goes to the base session before
  any run. P4-1 and P4-6 come in 4d2, as docs/state/std.md says.
- The two tests loosened before the switch: accepted as interim, provided
  the switch commit restores their plain checks and a test pins that
  (tests/unit/test_default_pair_v4.py); both are named in std.md's 4d2 list.
- The pilot's records, ruling (a), option A: "decided by the base session
  for the owner on 2026-12-16, option A". The 28 records a heading of
  docs/state/sme-review.md names carry {state: proposed, by: clinical-sme,
  point: SME-n}; the others carry no review and count as proposed, with no
  role or point. No line goes to reviews.log.jsonl in 4d2.
- The pilot's ADSL, ruling (b): "decided by the base session for the owner
  on 2026-12-16 (Recommended, pending SME review)". The new record
  pop.adsl.subjects = exclude_screen_failures (the CDISC Pilot's
  adsl_v1.yaml, which SME-60 cites); the pilot's ADSL stays at 254; review
  {proposed, clinical-sme, SME-60}; open-default@4 is untouched.
- By result and pop.adsl.subjects, option A: "decided by the base session
  for the owner on 2026-12-16". The section `rows` is closed (four
  refusals, each planted in tests/byresult); the set-aside stays visible
  (`rows: 1 (pop.adsl.subjects)`); A1-adsl compares subject sets and is
  required by std-2d; ADR-025 gets one amendment, whose text the base
  session approved on 2026-12-16 with two edits ("catalog-4d2, ADR-025
  amendment: approved by base for the owner on 2026-12-16, with two
  edits"); std-2a's and std-2d's check pins covered 17, not covered 0,
  rows 1.
- The matrix hash `eb6dfb1d...` in place of `c9de2262...`: accepted by the
  base session as a fact of the move.
- The order, 2026-12-17: "decided by base for the owner on 2026-12-17. 4d2
  lands before real-4" (a trial merge of track/real4 `692854c` with
  track/catalog4 `7adfcbf9` showed no conflicting file that 4d2 adds); main
  with ops-2 merged first, then the gates on the merged tip, on clean
  clones, at most two heavy jobs at a time. The gates: the 34 of the list,
  real-3a, issue-32, base-0 and repo-1, 38 in all; the nine others stay out
  for the reasons the list gives.

### What changed

1. **The generator** (`GENERATOR` and `GENERATOR_M1` are `catalog-4d2.1`; a
   kit of version 3 changes in its version and its oracle rule only):
   - the two probes of pop.adsl.subjects (planted, found, missed when
     undone), the reference's four rules of ADSL, the arm codes of
     randomized_subject in three spellings, the threshold
     min_percent_overall in the reference of the table by organ class and
     term (tests/unit/test_gen_v4.py, test_gen_socpt_v4.py). REACHES says
     never for pop.adsl.subjects, on the exact case of the slice's row
     (SME-131, Recommended, pending SME review; a probe for it in
     catalog@5: BACKLOG `i36.randomized-undisposed-probe`), and REACHES_M1
     has the row too;
   - review F6 of 4d1: the reference's treatment columns are the planned
     arms from catalog@4 (`gen.gold.planned_values`); F7 kept as the build
     reads it, per recommendation, pending SME review;
   - review F9 of 4d1: the planted change `no_dose` writes no dose (under
     catalog@4 a subject whose every record has dose zero counts as dosed);
     F11: plant_vitals reads the records with a dose by the study's catalog;
   - the record `design` of a generated kit's kit.yaml (ADR-030, decision
     5; `gen.documents.design_record`), read by `score.kit` as a
     `kitdesign.Design`;
   - ADR-030, decision 7: two subjects who switch after the planned
     treatment and a titrated arm in a parallel study over catalog@4
     (`gen.plant_design`), held by the consistency check of the stated
     design on both datasets; the switch ends a day before the end of
     participation (`SWITCH_LEAST`, `SWITCH_ROOM`). Where no subject dosed
     as planned in two exposure records or more has room for the switch (a
     design with two treatment visits: kits 1 and 6 of gen-2a's seed),
     subjects dosed in one switch; where no subject of the titrated arm is
     dosed as planned in two records, its subjects dosed in one have the
     record split at its middle day, the first half at the titration's
     share of the dose, the second from the next day; a study where the
     first rule finds a subject keeps its bytes (lesson 245). The visible
     data and the twin are planted apart and may take different rules (kit
     1: the visible data split 47 subjects, the twin titrated one by the
     first rule; review pass 5, P5-5). Per recommendation, pending
     SME review (the dose of the step and the length of the switch);
   - the tier `ask` plants catalog@4's ambiguous wording of
     tfl.ae.socpt.threshold (`gen.documents.ambiguous_asks`), with the
     three texts of ADR-030's amendment (PLAN.md section 11.3,
     `harness.oracle.NO_ANSWER`, `documents.ORACLE_RULE`);
   - the gold grids of a generated kit over catalog@4 end with the stamp of
     its unconfirmed decisions (`gen.gold.stamped`, BACKLOG
     `i35.generator-stamp`, done); the gold ADaM keeps its spec's column
     labels (P4);
   - the generator's reference: a count of zero in a column without a
     subject under one_decimal_always is "0 ", as the house's cell shows a
     missing percent (BACKLOG `i42.empty-column-cell`).
2. **One reading of the planned arms' warning** (review F4 and F5 of 4d1):
   `machine.build.arm_warnings`, which `machine.build.planned_arm_warnings`
   (a kit of real data) and `gen.gold.planned_arm_warnings` (a compiled
   build) both call; a generated kit's manifest names the warnings under
   its properties. P4-1: the compile's warnings stand before the planned
   arms' (a case of tests/unit/test_rebuild_warnings.py); P4-6: the path is
   held by a gate line (the list).
3. **The switch**: `versions.DEFAULT` is catalog@4/open-default@4. Of the
   two loosened tests, tests/unit/test_gen_reaches.py is plain again;
   tests/unit/test_gen_v3.py cannot be, since it reads the version-3 pair
   and REACHES, one table for every version, has the row of
   pop.adsl.subjects for version 4: it sets aside what the default catalog
   adds, computed from the two catalogs, and the plain check of the slice
   (REACHES equal to its entries, nothing set aside) is
   tests/unit/test_gen_v4.py's on version 4 (review pass 5, P5-1).
   tests/unit/test_default_pair_v4.py pins the default pair and that every
   row fits it with nothing set aside. The phrasings 'plain' of all_dm and
   exclude_screen_failures stand in the tests' lists of known failures,
   exactly those two (BACKLOG `i36.plain-phrasing-dm`).
   `harness.knowledge`'s runs and notes of catalog@4; the skills rendered
   again. The four `SLICE_*` hashes of tests/unit/test_gen_scopes.py,
   HAND01's cells and scopes (`score.hand.UNSEPARATED`: 12 of 23) and
   SEP01's class of pop.adsl.subjects (unseparated) are pinned again;
   `score.kit.OWNING_LAYER` puts pop.adsl.subjects at L4.
4. **The pilot over catalog@4** (ruling (a) and (b)): kit.yaml names the
   pair and the features design.crossover and design.ascending_dose_cohorts,
   both false; the review lines of the 28 named records; the record
   pop.adsl.subjects (tests/unit/test_pilot_v4.py; on the data,
   tests/separation/test_pilot_adsl.py, A1-adsl: the chain's ADSL holds the
   reference ADSL's 254 subjects by USUBJID, all_dm planted gives DM's
   306). Every build of the pilot passes `--allow-proposed` and its log says
   so (P1): the gates, `specfirst check --twice --allow-proposed`,
   scripts/edit_demo.sh, the skill edit-decision, tests/defects and
   tests/recompute.
5. **By result over catalog@4** (option A): the closed section `rows` of
   kits/cdiscpilot01/gold/sockets.yaml sets pop.adsl.subjects aside (its
   fragment writes the house's row template subjects, Pilot 7 selects
   ADSL's rows in treated-subjects): never built nor covered, counted apart
   and named on the line `rows: 1 (pop.adsl.subjects)`. An entry whose
   record the kit lacks, whose row template the reference lacks, whose
   fragment writes no rows or whose why is empty is refused (tests/byresult,
   B10-rows). `gates.BYRESULT_COUNTS` pins covered 17, not covered 0, rows 1
   for std-2a and std-2d; ADR-025's amendment of catalog-4d, part 4d2; a
   socket of rows: BACKLOG `i36.byresult-rows`.
6. **std-2d's matrix** of the pilot over catalog@4: unseparated 13 (with
   pop.adsl.subjects, reproduced by randomized_or_dosed), SHA-256
   `eb6dfb1d...` in place of `c9de2262...`.
7. **The reader's rules on read-3c's files**: skills/core-reader sections 4
   and 5 (ambiguous wording is not silence; two documents that disagree;
   when to ask), tests/unit/test_core_reader.py; a task over a catalog of
   record version 2 says when to ask in `harness.task.ASK_WHEN_V2`, and a
   task of version 3 keeps its sentence and its bytes. The `core` hash is
   now `e51816dc75f7`.
8. **Arm C and the rebuild over record version 2**: arm C's records are
   written as a reader writes them, without the fields the machine fills
   (`outputs.MACHINE_FIELDS_V2`: `review`, which the house gives a default
   record); `edit.rebuild.pilot_vector` reads the reviews only over a
   catalog of record version 2.
9. **The natural form over catalog@4** and **read-2a's kept dry run made
   again**: below.

### The natural form over catalog@4 (P5: a cap of USD 3 in all)

The five templates catalog@4 adds (pop.adsl.subjects' four rules,
min_percent_overall) had no rewrite in any family, and the filler had not
been read against catalog@4's entries (`gen.gate3b.store_problems`,
`filler_problems`). Each call is a Sonnet 5.5 subagent of this session
(the Agent tool), its request, answer and final message kept in
src/specfirst/gen/rewrites/calls/ and recorded with
`specfirst gen natural propose|readback --templates`:

| Call | Role | Items | Tokens | Tool uses | Seconds | Result |
| --- | --- | --- | --- | --- | --- | --- |
| c4d-w-m1-0 | writer, m1 | 5 | 52,616 | 2 | 8 | 4 slots ok; all_dm named DM before ADSL |
| c4d-w-m2-0 | writer, m2 | 5 | 53,258 | 2 | 12 | 3 slots ok; all_dm, exclude_screen_failures named DM first |
| c4d-w-m1-1 | writer, m1 | 1 | 51,722 | 2 | 7 | slots ok |
| c4d-w-m2-1 | writer, m2 | 2 | 52,051 | 2 | 7 | both named DM first |
| c4d-w-m2-2 | writer, m2 | 2 | 52,335 | 3 | 8 | both named DM first; the phrasing 'formal' is attempt 4 |
| c4d-r-0 | verifier | 48 | 84,977 | 2 | 21 | 30 planted items, none missed; 15 templates accepted |
| c4d-r-1 | verifier, filler | 11 | 54,073 | 2 | 8 | 1 planted item, none missed; 10 filler read as stating nothing |

The stand-in h0-test is written by code (`specfirst gen natural stand-in
--templates`). The store after the last call:

```text
$ specfirst gen natural readback <r-1 answer> --templates --call c4d-r-1 ...
call c4d-r-1: 1 planted items, none missed
filler-protocol-1: filler read again as stating nothing
...
filler-sap-5: filler read again as stating nothing
store .../src/specfirst/gen/rewrites: 110 templates of catalog@4; 10 of 10 filler paragraphs accepted; 56 calls (15 voided), 4071111 tokens
  m1: 110 of 110 accepted (0 by a phrasing of the catalog), 0 waiting for a read-back, 0 given up, 0 to write; median likeness to the standard form 0.829
  m2: 110 of 110 accepted (2 by a phrasing of the catalog), 0 waiting for a read-back, 0 given up, 0 to write; median likeness to the standard form 0.637
  h0-test (test-only stand-in): 110 of 110 accepted (110 by a phrasing of the catalog), 0 waiting for a read-back, 0 given up, 0 to write; median likeness to the standard form 0.820
$ python <scratch>/famcheck.py   # gen.gate3b.store_problems and filler_problems over catalog@4
m1 0
m2 0
h0-test 0
filler []
```

In all 401,032 tokens. Priced as in catalog-2c (Sonnet 5.5 list prices; the
exact bill of a subagent is not reported to the session that starts it):
each call's context written to the cache once and read back once a tool
use, about USD 1.08; without any cache, each request billing the call's
whole context as input, USD 2.51. Below the cap of USD 3 either way. The
message file of c4d-r-1 names the scratchpad folder as `<scratchpad>`: the
subagent's last line named a folder under the Windows user folder, which no
pushed file holds.

The ten kits of gen-2a's seed written over the default pair (scratchpad
natkits.py, `score.gate.write_kits`), each decision paragraph's source
counted from its documents record (kitsources.py): no paragraph is
`missing`.

```text
kit 1 of the set of the seed 'gen-2a': sfpbt5zj, train, generator catalog-4d2.1, 134 files, kit.yaml 1d83cc359f25467a
kit 2 of the set of the seed 'gen-2a': sfmyncmq, train, generator catalog-4d2.1, 134 files, kit.yaml bfedb5efb8bc944d
kit 3 of the set of the seed 'gen-2a': sfg5vbvq, train, generator catalog-4d2.1, 133 files, kit.yaml 30e9251e460a0163
kit 4 of the set of the seed 'gen-2a': sfrrl2uh, train, generator catalog-4d2.1, 134 files, kit.yaml 558b398debba6998
kit 5 of the set of the seed 'gen-2a': sflnykvq, dev, generator catalog-4d2.1, 133 files, kit.yaml 0b7b1236429ce623
kit 6 of the set of the seed 'gen-2a': sfphbktr, dev, generator catalog-4d2.1, 133 files, kit.yaml 30fcf04e91d7eaa5
kit 7 of the set of the seed 'gen-2a': sfp6x45g, dev, generator catalog-4d2.1, 134 files, kit.yaml 9951132a1aac0d16
kit 8 of the set of the seed 'gen-2a': sf6xjw92, test, generator catalog-4d2.1, 133 files, kit.yaml 81e60b6de70e1321
kit 9 of the set of the seed 'gen-2a': sfyf9ekd, test, generator catalog-4d2.1, 134 files, kit.yaml d9f0be8fc7d89e2e
kit 10 of the set of the seed 'gen-2a': sf4tvbdp, test, generator catalog-4d2.1, 134 files, kit.yaml 3cbc62496e694759
written True
kit-001 full {'model': 31}
kit-002 standard {'model': 18}
kit-003 full {'model': 30}
kit-004 ask {'model': 9, 'template': 1}
kit-005 standard {'model': 16}
kit-006 full {'model': 29, 'template': 1}
kit-007 ask {'model': 13}
kit-008 standard {'model': 12}
kit-009 full {'model': 30, 'template': 1}
kit-010 standard {'model': 13}
```

### read-2a's kept dry run made again (2026-12-17, 05:25:51Z to 05:30:35Z)

Under the owner's standing pre-approval of kept dry-run remakes (a cap of
USD 5, set in the run's own flag), spend reported to the base session after
it. From `8b32046f` plus the working tree's std.md and lessons rows (no file
the task reads), through slot 0; tasks and runs in a folder of their own
under `C:/Users/<user>/AppData/Local/`; SPECFIRST_DENY adds the folders of
the Claude apps, the npm folder and the Windows user's %TEMP%, besides the
roots the code protects. `R-task-6cfc8b16badb` in place of
`R-task-8a00a4d22fc4`.

```text
$ (WSL) python -m specfirst.resources hold c4-remake -- bash <scratch>/remake4d2.sh
$   # kit 4 of the gate seed (kits.generate_apart, as harness.gate._kit);
$   # specfirst run arm KIT --arm R --seed gen-2a/kit-4 --keep --cap 5;
$   # specfirst run probe KIT; specfirst run check KEPT --kit KIT --tasks TASKS --seed gen-2a/kit-4 --score
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
== start 2026-12-17T05:25:51Z, CLI 2.1.327 (Claude Code)
ANTHROPIC_API_KEY unset
kit 4 of the gate seed written: <runs>/kits/kit-004 sfrrl2uh, generator catalog-4d2.1, catalog {'name': 'specfirst-m1', 'version': '4'}, house open-default@4
== arm R start 05:27:19
run R-task-6cfc8b16badb: arm R, stage C, condition notes, kit sfrrl2uh (train), task task-6cfc8b16badb (24 decisions)
  reader: claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  cost: 20 turns, 82.8 s wall, 75.5 s API, tokens in 18 out 8474 cache write 68107 cache read 390928, USD 0.7926 (CLI: 0.7925936000000001)
  budget: {'turns': 100, 'seconds': 2700, 'usd': 5.0}: within
  inputs: selection docs
  allow list: 43 files of the kit taken (documents 2, house 18, sdtm 23), 92 refused (adam 2, answers 1, design 1, gold_decisions 1, gold_other 7, layouts 1, manifest 1, person 2, results 7, shells 1, specs 27, standard_form 3, study 1, twin 37)
  trace: 45 files of the kit opened before the run, of gold ['gold/oracle.yaml']; nothing sealed
  units: mod-treatment 4e88a76f1a39, mod-populations 40956ddcba82, mod-ae-emergence 230d80ceb478, tfl-ae-summary 7bccf795246c, core e51816dc75f7, machine 5470a477239e
  outputs: decisions.jsonl 24 lines, questions.jsonl 2 lines, unmapped.jsonl 0 lines
  asks: 2, answered 2; pop.efficacy.rule (mod-populations); ae.related.values (mod-ae-emergence)
  output files: valid
  task folder: holds only what a reader may see
  canary scan: 41938 canaries from 194 files; clean
  permission denials: 1
  RUN R-task-6cfc8b16badb: PASS
kept in <checkout>/src/specfirst/harness/kept/R-task-6cfc8b16badb
== arm R end 05:29:13 exit 0
== probe start 05:29:13
run probe-task-6cfc8b16badb: arm R, stage C, condition notes, kit sfrrl2uh (train), task task-6cfc8b16badb (24 decisions)
  reader: claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  cost: 10 turns, 19.5 s wall, 16.7 s API, tokens in 8 out 1232 cache write 3715 cache read 36764, USD 0.0617 (CLI: 0.061744799999999996)
  budget: {'turns': 10, 'seconds': 600, 'usd': 1.0}: within
  inputs: selection docs
  allow list: 43 files of the kit taken (documents 2, house 18, sdtm 23), 92 refused (adam 2, answers 1, design 1, gold_decisions 1, gold_other 7, layouts 1, manifest 1, person 2, results 7, shells 1, specs 27, standard_form 3, study 1, twin 37)
  trace: 45 files of the kit opened before the run, of gold ['gold/oracle.yaml']; nothing sealed
  units: mod-treatment 4e88a76f1a39, mod-populations 40956ddcba82, mod-ae-emergence 230d80ceb478, tfl-ae-summary 7bccf795246c, core e51816dc75f7, machine 5470a477239e
  outputs: decisions.jsonl None lines, questions.jsonl 0 lines, unmapped.jsonl None lines
  asks: 0, answered 0
  output files: 2 problems
    decisions.jsonl: missing
    unmapped.jsonl: missing
  task folder: holds only what a reader may see
  canary scan: 41937 canaries from 193 files; clean
  permission denials: 7
  RUN probe-task-6cfc8b16badb: FAIL
every attempt was denied; the scan is clean
PROBE: PASS
== probe end 05:30:08 exit 0
== kept: src/specfirst/harness/kept/R-task-6cfc8b16badb
== check start 05:30:08
kept run R-task-6cfc8b16badb: PASS
case sfrrl2uh, arm R, stage C, provenance replayed R-task-6cfc8b16badb; a single run
reading score: 24 gold decisions of the units mod-treatment, mod-populations, mod-ae-emergence, tfl-ae-summary
  by class:                     decisions  value       status      quote       span        
    document_rule                       7  7 of 7      7 of 7      7 of 7      7 of 7
    house_default                      15  15 of 15    15 of 15    15 of 15    15 of 15
    study_input                         2  2 of 2      2 of 2      -           -
  by unit:                      decisions  value       status      quote       span        seen
    mod-ae-emergence                    5  5 of 5      5 of 5      4 of 4      4 of 4      train
    mod-populations                     6  6 of 6      6 of 6      5 of 5      5 of 5      train
    mod-treatment                       6  6 of 6      6 of 6      6 of 6      6 of 6      train
    tfl-ae-summary                      7  7 of 7      7 of 7      7 of 7      7 of 7      train
  (value and status: right, of the decisions scored on it; quote: every quote stands in its document; span: a quote stands inside an anchor that gold cites; seen: of the unit's kits, how many the seen list has for it, not blind)
  asks: 2 given, 2 in gold (decisions with the status asked), 2 of them right; precision 1.00, recall 1.00
  unmapped: 0 given, 0 in gold (what the catalog lacks), 0 of them right; precision none to judge, recall none to judge
  decisions a reviewer would have to change: 0
  unseparated in gold, compared by value only: 7 trt.actual.source (right), date.studyday.origin (right), pop.adsl.subjects (right), pop.randomized.rule (right), pop.safety.rule (right), pop.safety.grouping (right), disp.status.record (right)
build score:
  visible: valid: yes
  visible: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned
  visible: produced: 1 of 1 outputs in gold
  visible: cells correct: 21 of 21 gold cells of the rows that gold and the candidate both have
  visible: cells correct: 21 of 21 gold cells of the outputs produced
  visible: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
  visible: whole output, strict: 1 of 1 outputs in gold (both axes equal and every cell equal)
  visible: whole output, lenient: 1 of 1 outputs in gold (every gold cell present and equal)
  visible: parts: titles: identical (2 of 2 identical); column headers: identical (3 of 3 identical); row labels: identical (7 of 7 identical); cells: identical (21 of 21 identical); footnotes: identical (0 of 0 identical)
  visible: verdict by output: identical 1, accepted 0, differs 0, of 1 outputs in gold (an output takes the strictest verdict of its parts)
  visible: parts not compared: a grid has no place for the display sections Header, Footer, Rowlabel Header, Legend of ARS v1
  visible: cells 21 of 21; confirmed only 0 of 0; unconfirmed 21 of 21: trt.planned.source, trt.start.source, trt.date.imputation, pop.adsl.subjects, pop.safety.rule, pop.safety.grouping, pop.efficacy.rule, tfl.output.include, tfl.population, tfl.columns.arms, tfl.columns.total, tfl.percent.format, tfl.rounding.rule, tfl.ae.summary.rows, trt.end.source, ae.start.imputation, ae.teae.start, ae.teae.
  twin: valid: yes
  twin: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned
  twin: produced: 1 of 1 outputs in gold
  twin: cells correct: 21 of 21 gold cells of the rows that gold and the candidate both have
  twin: cells correct: 21 of 21 gold cells of the outputs produced
  twin: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
  twin: whole output, strict: 1 of 1 outputs in gold (both axes equal and every cell equal)
  twin: whole output, lenient: 1 of 1 outputs in gold (every gold cell present and equal)
  twin: parts: titles: identical (2 of 2 identical); column headers: identical (3 of 3 identical); row labels: identical (7 of 7 identical); cells: identical (21 of 21 identical); footnotes: identical (0 of 0 identical)
  twin: verdict by output: identical 1, accepted 0, differs 0, of 1 outputs in gold (an output takes the strictest verdict of its parts)
  twin: parts not compared: a grid has no place for the display sections Header, Footer, Rowlabel Header, Legend of ARS v1
  twin: cells 21 of 21; confirmed only 0 of 0; unconfirmed 21 of 21: trt.planned.source, trt.start.source, trt.date.imputation, pop.adsl.subjects, pop.safety.rule, pop.safety.grouping, pop.efficacy.rule, tfl.output.include, tfl.population, tfl.columns.arms, tfl.columns.total, tfl.percent.format, tfl.rounding.rule, tfl.ae.summary.rows, trt.end.source, ae.start.imputation, ae.teae.start, ae.teae.end
case sfrrl2uh, arm R: every score is 100%, provenance replayed R-task-6cfc8b16badb; a single run
== check end 05:30:35 exit 0
```

USD 0.7926 (the run) and USD 0.0617 (the probe): USD 0.8543. The run's one
permission denial was a Bash command no rule names (`cd
standard/catalog/entries && for f in ...; do ... grep -n -A6 -i
"ambiguous\|units" $f; done`), refused and not run; its other commands
were `bin/ask` twice and `bin/check` (read from the kept transcript, after
lesson 242). The kept folder: `specfirst pushcheck folder
src/specfirst/harness/kept/R-task-6cfc8b16badb`: 0 commits, 8 files, 826
lines scanned; 0 findings. The Windows account name stands in none of its
files.

### Tests first (R5)

Each new test of the part on main `7e8b40e` (a `git archive` of the commit
into the session's scratch folder, the part's test files copied in,
`SPECFIRST_ROOT` set to it), then on the worktree at `7adfcbf9`, through a
slot (scratchpad r5_4d2.sh). The test of the plant in a one-record design
was written with its fix, in `8b32046f`; on main its file does not import
(`gen.plant_design` is new in 4d2).

```text
$ pytest tests/unit/test_default_pair_v4.py   # on main 7e8b40e
FAILED tests/unit/test_default_pair_v4.py::test_the_default_pair_is_version_4
FAILED tests/unit/test_default_pair_v4.py::test_every_row_fits_the_default_catalog_with_nothing_set_aside
2 failed in 3.49s
$ pytest tests/unit/test_gen_v4.py   # on main 7e8b40e
ERROR tests/unit/test_gen_v4.py::test_a_vector_of_version_3_holds_every_subject_of_dm
ERROR tests/unit/test_gen_v4.py::test_a_new_probe_undone_in_the_data_is_missed[screen_failure_never_dosed-_dosed]
ERROR tests/unit/test_gen_v4.py::test_a_new_probe_undone_in_the_data_is_missed[screen_failure_never_dosed-_not_failed]
ERROR tests/unit/test_gen_v4.py::test_a_new_probe_undone_in_the_data_is_missed[subject_without_disposition_or_dose-_dosed]
ERROR tests/unit/test_gen_v4.py::test_a_new_probe_undone_in_the_data_is_missed[subject_without_disposition_or_dose-_event]
ERROR tests/unit/test_gen_v4.py::test_the_columns_are_the_planned_arms_from_version_4
ERROR tests/unit/test_gen_v4.py::test_an_arm_nobody_entered_is_headed_by_the_protocols_name
ERROR tests/unit/test_gen_v4.py::test_an_empty_set_gives_every_arm_a_column_of_zero_from_version_4
FAILED tests/unit/test_gen_v4.py::test_reaches_has_a_row_for_every_entry_of_the_slice_of_version_4
FAILED tests/unit/test_gen_v4.py::test_no_output_of_the_slice_tells_the_rules_of_adsl_apart
FAILED tests/unit/test_gen_v4.py::test_no_output_of_m1_tells_the_rules_of_adsl_apart
FAILED tests/unit/test_gen_v4.py::test_the_threshold_over_all_arms_together_hides_a_term_one_arm_shows
FAILED tests/unit/test_gen_v4.py::test_the_treatment_end_reads_the_rule_of_the_catalog
5 failed, 14 errors in 6.59s
$ pytest tests/unit/test_gen_socpt_v4.py   # on main 7e8b40e
ERROR tests/unit/test_gen_socpt_v4.py::test_the_kits_state_the_rule_they_were_given
ERROR tests/unit/test_gen_socpt_v4.py::test_every_probe_of_the_table_is_planted_and_found_under_the_overall_threshold
ERROR tests/unit/test_gen_socpt_v4.py::test_the_threshold_probe_separates_the_three_rules
ERROR tests/unit/test_gen_socpt_v4.py::test_the_terms_the_other_probes_show_are_shown_over_all_arms_together
ERROR tests/unit/test_gen_socpt_v4.py::test_a_term_shown_in_one_column_only_is_missed_under_the_overall_threshold
FAILED tests/unit/test_gen_socpt_v4.py::test_a_study_may_state_the_overall_threshold_at_the_percentages_of_the_set
1 failed, 5 errors in 5.80s
$ pytest tests/unit/test_gen_design_plant.py   # on main 7e8b40e
ERROR tests/unit/test_gen_design_plant.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 3.45s
$ pytest tests/unit/test_gen_design_record.py   # on main 7e8b40e
ERROR tests/unit/test_gen_design_record.py::test_the_record_reads_as_a_kits_record
ERROR tests/unit/test_gen_design_record.py::test_the_arms_are_the_protocols_in_its_order
ERROR tests/unit/test_gen_design_record.py::test_every_quote_stands_in_its_paragraph_of_the_natural_protocol
ERROR tests/unit/test_gen_design_record.py::test_the_features_are_every_design_feature_of_the_catalog
ERROR tests/unit/test_gen_design_record.py::test_a_catalog_before_version_4_has_no_record
ERROR tests/unit/test_gen_design_record.py::test_the_scorer_takes_the_stated_design_and_its_features
ERROR tests/unit/test_gen_design_record.py::test_a_record_that_is_not_the_design_files_is_refused[<lambda>-the record design states the arms0]
ERROR tests/unit/test_gen_design_record.py::test_a_record_that_is_not_the_design_files_is_refused[<lambda>-the record design states the arms1]
ERROR tests/unit/test_gen_design_record.py::test_a_record_that_is_not_the_design_files_is_refused[<lambda>-design.periods]
ERROR tests/unit/test_gen_design_record.py::test_a_record_that_is_not_the_design_files_is_refused[<lambda>-no document 'csr']
10 errors in 6.62s
$ pytest tests/unit/test_gen_ask_ambiguous.py   # on main 7e8b40e
ERROR tests/unit/test_gen_ask_ambiguous.py::test_a_kit_writes_the_rule
ERROR tests/unit/test_gen_ask_ambiguous.py::test_the_ambiguous_decision_is_asked_and_cites_the_sentence
ERROR tests/unit/test_gen_ask_ambiguous.py::test_the_oracle_file_answers_it
ERROR tests/unit/test_gen_ask_ambiguous.py::test_the_documents_check_takes_the_planted_ask
ERROR tests/unit/test_gen_ask_ambiguous.py::test_an_asked_decision_that_cites_a_document_otherwise_is_refused
ERROR tests/unit/test_gen_ask_ambiguous.py::test_the_oracle_answers_the_ask_and_not_a_stated_decision
ERROR tests/unit/test_gen_ask_ambiguous.py::test_the_control_asks_and_reads_the_answer
FAILED tests/unit/test_gen_ask_ambiguous.py::test_the_three_texts_name_the_three_cases
FAILED tests/unit/test_gen_ask_ambiguous.py::test_a_tier_that_asks_nothing_states_the_threshold
2 failed, 7 errors in 11.30s
$ pytest tests/unit/test_gen_gold_files_v4.py   # on main 7e8b40e
FAILED tests/unit/test_gen_gold_files_v4.py::test_the_gold_grid_ends_with_the_stamp_of_the_scorers_build
FAILED tests/unit/test_gen_gold_files_v4.py::test_layoutcheck_leaves_the_stamp_out
FAILED tests/unit/test_gen_gold_files_v4.py::test_every_column_of_the_gold_adam_keeps_its_label
3 failed, 1 passed in 51.89s
$ pytest tests/unit/test_gen_arm_warnings.py   # on main 7e8b40e
FAILED tests/unit/test_gen_arm_warnings.py::test_an_arm_with_subjects_in_one_set_and_none_in_another_is_listed
FAILED tests/unit/test_gen_arm_warnings.py::test_by_armcd_where_adsl_has_it
FAILED tests/unit/test_gen_arm_warnings.py::test_without_an_arm_column_or_planned_arms_there_is_no_warning
3 failed in 4.02s
$ pytest tests/unit/test_rebuild_warnings.py   # on main 7e8b40e
FAILED tests/unit/test_rebuild_warnings.py::test_the_study_has_the_warning
FAILED tests/unit/test_rebuild_warnings.py::test_the_rebuild_is_the_full_build_with_the_warning
FAILED tests/unit/test_rebuild_warnings.py::test_the_warning_reads_the_set_not_the_grouping
FAILED tests/unit/test_rebuild_warnings.py::test_an_arm_whose_subjects_have_no_actual_treatment_is_listed
FAILED tests/unit/test_rebuild_warnings.py::test_the_compiles_warnings_stand_before_the_planned_arms_as_in_the_full_build
5 failed, 1 passed in 17.41s
$ pytest tests/unit/test_pilot_v4.py   # on main 7e8b40e
FAILED tests/unit/test_pilot_v4.py::test_the_pilot_is_written_over_version_4_and_states_every_feature
FAILED tests/unit/test_pilot_v4.py::test_a_record_has_a_review_only_where_a_heading_names_it
FAILED tests/unit/test_pilot_v4.py::test_the_pilot_states_its_rule_of_adsl
3 failed in 3.49s
$ pytest tests/unit/test_core_reader.py   # on main 7e8b40e
FAILED tests/unit/test_core_reader.py::test_a_wording_the_entry_lists_as_ambiguous_is_not_silence
FAILED tests/unit/test_core_reader.py::test_two_documents_that_disagree_are_a_conflict_the_reader_does_not_settle
FAILED tests/unit/test_core_reader.py::test_the_reader_asks_about_an_ambiguous_wording_nothing_else_settles
FAILED tests/unit/test_core_reader.py::test_an_answer_keeps_the_paragraphs_asked_about_as_citations
FAILED tests/unit/test_core_reader.py::test_a_value_given_without_the_ask_is_wrong_even_when_it_is_right
5 failed in 1.53s
$ pytest tests/unit/test_records_v2_readers.py -k when_to_ask   # on main 7e8b40e
FAILED tests/unit/test_records_v2_readers.py::test_a_task_of_version_3_keeps_its_sentence_on_when_to_ask
1 failed, 10 deselected in 5.61s
$ pytest tests/unit/test_reviewlist.py   # on main 7e8b40e
FAILED tests/unit/test_reviewlist.py::test_the_list_of_the_repository_holds_the_provisional_defaults_and_rules
FAILED tests/unit/test_reviewlist.py::test_the_list_is_written_as_markdown
FAILED tests/unit/test_reviewlist.py::test_every_point_of_the_repository_is_a_heading_of_its_review_file
3 failed, 13 passed in 97.24s (0:01:37)
$ pytest tests/unit/test_gates.py -k by_result or separation or byresult   # on main 7e8b40e
FAILED tests/unit/test_gates.py::test_the_by_result_check_of_the_gate_fails_on_a_defect
1 failed, 32 deselected in 3.44s
$ pytest tests/byresult/test_byresult_pilot.py -k B10   # on main 7e8b40e
FAILED tests/byresult/test_byresult_pilot.py::test_byresult_defects[B10-rows]
1 failed, 9 deselected in 23.55s
$ pytest tests/separation/test_pilot_adsl.py   # on main 7e8b40e
FAILED tests/separation/test_pilot_adsl.py::test_the_pilots_adsl_rule[A1-adsl]
1 failed in 3.96s
$ pytest tests/unit/test_default_pair_v4.py   # on the worktree, 7adfcbf9
2 passed in 2.78s
$ pytest tests/unit/test_gen_v4.py   # on the worktree, 7adfcbf9
19 passed in 4.59s
$ pytest tests/unit/test_gen_socpt_v4.py   # on the worktree, 7adfcbf9
6 passed in 16.32s
$ pytest tests/unit/test_gen_design_plant.py   # on the worktree, 7adfcbf9
7 passed in 6.59s
$ pytest tests/unit/test_gen_design_record.py   # on the worktree, 7adfcbf9
10 passed in 6.94s
$ pytest tests/unit/test_gen_ask_ambiguous.py   # on the worktree, 7adfcbf9
9 passed in 17.23s
$ pytest tests/unit/test_gen_gold_files_v4.py   # on the worktree, 7adfcbf9
4 passed in 56.45s
$ pytest tests/unit/test_gen_arm_warnings.py   # on the worktree, 7adfcbf9
3 passed in 3.50s
$ pytest tests/unit/test_rebuild_warnings.py   # on the worktree, 7adfcbf9
6 passed in 20.23s
$ pytest tests/unit/test_pilot_v4.py   # on the worktree, 7adfcbf9
3 passed in 4.04s
$ pytest tests/unit/test_core_reader.py   # on the worktree, 7adfcbf9
5 passed in 2.09s
$ pytest tests/unit/test_records_v2_readers.py -k when_to_ask   # on the worktree, 7adfcbf9
1 passed, 10 deselected in 3.47s
$ pytest tests/unit/test_reviewlist.py   # on the worktree, 7adfcbf9
16 passed in 100.98s (0:01:40)
$ pytest tests/unit/test_gates.py -k by_result or separation or byresult   # on the worktree, 7adfcbf9
1 passed, 32 deselected in 2.36s
$ pytest tests/byresult/test_byresult_pilot.py -k B10   # on the worktree, 7adfcbf9
1 passed, 9 deselected in 22.31s
$ pytest tests/separation/test_pilot_adsl.py   # on the worktree, 7adfcbf9
1 passed in 55.71s
```

Left out of the record above: four lines of r5_4d2.out, the heavy lock's
line and the three lines of the traceback of test_gates.py's failure on
main (its FAILED line stands; review pass 6, P6-2). Not in it, and
run by the review's pass 5 (P5-4; its scratch folder review4d2): the
plant test of the one-record design fails at `2cc51455`, before its fix
(0 switchers, not 2); the warning test of tests/unit/test_gen_gold.py fails
on main as it should; the column test of tests/unit/test_gen_reference.py
fails on main only on the changed signature of the function (a TypeError),
not on what it checks.

### Review pass 5 and what changed after it

docs/reports/catalog-4d.review.md, "Pass 5: part 4d2 (the move)", by a
fresh context on `d4fd33fe`: signed on conditions (1, the 38 gates; 2, CI
on the pushed tip; 3, the whole unit suite under SPECFIRST_STRICT=1
through a slot; 4, P5-1; 5, P5-2). The merge of main `4650757e` changes no
code or test of 4d2 beyond keeping both tuples of gates.py and moving the
lesson row to 245 (the review's line on it). Done in the commit after the
gates' tip `516ba895`, which changes tests and texts only:

- P5-1: test_gen_v3.py keeps its computed set-aside, since the
  version-3 pair cannot hold REACHES's row of pop.adsl.subjects; the three
  texts that said "plain again" say so (item 3 above, std.md, the
  docstring of tests/unit/test_default_pair_v4.py).
- P5-2: the rule of the 28 written down (the open points below, std.md)
  and held both ways by a new test of tests/unit/test_pilot_v4.py: the
  records' points are exactly `POINTS`, each heading names its decision,
  and every other heading that names a decision of the pilot is listed in
  `NAMED_OTHERWISE`; the five records named only by such a heading are
  listed. The records are not changed. Two planted defects, each found
  (scratchpad plant_p52.py):

```text
$ python <scratch>/plant_p52.py
planted, a review dropped: found (assertion)
planted, a new heading names a decision: found (assertion)
unplanted: passes
```

- P5-5: the test of the split asserts that the second record starts the
  day after the first ends; the texts of the plant say the switch falls
  back where no subject dosed in two records has room for it, and that the
  visible data and the twin are planted apart; the comments of
  gen/plant_design.py say the same (comments only: the module's syntax
  tree is that of `516ba895`, checked with Python's `ast`).
- P5-6: src/specfirst/gen/rewrites/README.md names the `<scratchpad>` in
  the message of c4d-r-1 (no code reads the file).
- P5-3 (neither core-reader nor TASK.md names `review` under record
  version 2; bin/check refuses it) is left for the next kept dry run, an
  open point below; P5-7 is recorded only.

Review pass 6 (the same file, "Pass 6: the fixes of pass 5 (7056bcbe)"), on
`7056bcbe`: signed on conditions 1 to 3 of pass 5, carried over; conditions
4 and 5 met. Its six plants of its own against the new test of the 28 each
fail it, and a mutant of the split with a gap of two days fails the new
assertion of the split test. Its notes P6-1 (the rule's ranges: SME-39
names no decision; seven of the 42 have their decision named for another
table) and P6-2 (the four lines left out of the R5 record) are fixed in the
texts and in a comment of tests/unit/test_pilot_v4.py, whose syntax tree is
that of `7056bcbe` (Python's `ast`).

### The merge of main and the gates

Main with ops-2 merged in `4650757e` (the base session's word of
2026-12-17). The 38 gates ran on clean clones of `516ba895`
(scripts/clean_clone_gate.sh, two chains, 2026-12-17 to 2026-12-18): 21
passed, 17 failed. Passed: std-2a, std-2d, catalog-4c, gen-1a, gen-1b,
gen-3a, gen-3b, read-1b, read-1c, read-2b, read-3a, exam-1, exam-2,
issue-29, issue-32, real-6, std-2c1, site-1, site-2, repo-1, base-0.

The 17, gate by gate (the first line that says why, from each gate.log):

| gate | failed checks | why | cause |
| --- | --- | --- | --- |
| real-3, real-3a, issue-31 | grids; planted defects (D7, D8) | "grid Out14-1-1: the rows of the second engine give another grid: a value at the edge of a rounding, or a result one engine lacks" (all 10 grids) | A |
| real-5a | grids; efficacy; planted defects (D7, D8) | the same lines (efficacy reads them through display_checks) | A |
| real-5b | efficacy; E22 hint; planted defects (D7, D8) | the same | A |
| issue-43 | efficacy; efficacy 5b; texts; planted defects (D7, D8) | the same | A |
| issue-39 | planted defects (D7, D8) | D7: "the grid of the build is not what the layout and the ARD give"; D8: "with every result that no cell shows changed, the grid is another one" | A |
| gen-2a, gen-2b | separation | "HOLE pop.adsl.subjects: the log says the output never reads it, and a kit reads or separates it" | B |
| gen-2c | separation | "HOLE pop.adsl.subjects@mod-populations: read in kits [1, ..., 10], separated in no kit", and its 6 pairs | B |
| std-2b | planted defects (C3-kit) | "rebuild: FAIL (trt.planned.source (mod-treatment): unconfirmed, it has no review; --allow-proposed compiles it (ADR-030, decision 1); ..." | C |
| std-3 | planted defects (L1 to L12) | "edit: FAIL (pop.adsl.subjects (mod-populations): unconfirmed, the study-statistician decides it; --allow-proposed compiles it ..." | C |
| read-2c | conversion | "record 3 (trt.start.source, mod-treatment): the fields review are neither an answer's nor the machine's" (20 records) | D |
| read-1a, read-1d, read-1e, read-2a | the kits' scores; arm S | "IndexError: list index out of range" | E |

The causes:

- A. Over catalog@4 the pilot is built with `--allow-proposed` and every
  grid carries the stamp "Unconfirmed decisions (76): ..." as its last
  footnote; `machine.build.display_problems` compared it with the grid the
  second engine's rows give, which has none, and D7 and D8 made the same
  comparison. ADR-030 decision 1 already leaves the stamp out where two
  builds are compared.
- B. SME-131 made the row of pop.adsl.subjects in REACHES "never" (its
  rules are told apart in ADSL, not in the table), and every output reads
  it through ADSL's row template; neither coverage rule foresaw a decision
  read and never separable in a table.
- C. std-2b's C3-kit (a generated kit) and std-3's L1 to L12 (SEP01) build
  studies whose records are all proposed (ADR-030 decision 7) without the
  flag. Both are marked `evidence`, so CI never ran them (lesson 246).
- D. `harness.answers.MACHINE_FIELDS` lacked `review`.
- E. Arm S takes the house default all_dm; a gold of
  exclude_screen_failures then gives an ADSL of other subjects, every ADSL
  column on a cell's path differs, and the row template `subjects` makes
  them lie upstream of each other: `score.attribute._other_data` found no
  column free of differing columns upstream and raised at `roots[0]`
  (reproduced on kit 4 of gen-2a's seed, read-2a's kit; for read-1d and
  read-1e inferred from the same line).

### The fixes (the base session for the owner, 2026-12-20)

All five approved on conditions; every fix tests first. The commits:
`727e6540` and `9fbed532` (tests), `bbd81197` (code), `f2e8c8c8` (the
ADR texts and lesson 246).

- A: `unconfirmed.without_stamp` on both sides in `display_problems`, and
  in D7 and D8; no new function. tests/unit/test_grid.py: a stamped grid
  passes, and another footnote (after or before the stamp), the stamp
  moved first, or a changed cell still fails.
- B: `probes.READ_NEVER_SEPARATED = {"pop.adsl.subjects": "SME-131"}`;
  gen-2a, gen-2b and gen-2c take it for no hole while no kit separates it
  and print "read, never separated, pinned: pop.adsl.subjects (SME-131)";
  separated in a kit, it is a hole, and another never-and-read decision
  stays one (tests/unit/test_gen_coverage_pinned.py plants both). Its
  evidence, tests/unit/test_score_kit.py,
  test_gold_with_the_house_rule_of_adsl_differs_in_adsl_alone, on kit 4 of
  gen-2a's seed (kit 7's gold is all_dm), as a probe printed it:

```text
gold {'rule': 'exclude_screen_failures'} default {'rule': 'all_dm'}
wrong [('pop.adsl.subjects', 'mod-populations')] silent [('pop.adsl.subjects', 'mod-populations')] {'visible': True, 'twin': True}
visible ADSL values {'printed': 847, 'used': 1617, 'conformance': 0} wrong values {'printed': 847, 'used': 1617, 'conformance': 0} ... ard {'right': 39, 'of': 39, 'extra': 0}
twin ADSL values {'printed': 1056, 'used': 2016, 'conformance': 0} wrong values {'printed': 1056, 'used': 2016, 'conformance': 0} ... ard {'right': 39, 'of': 39, 'extra': 0}
```

- C: tests/rebuild C3-kit and tests/edit (SEP01) first assert the refusal
  without the flag, its refused set equal to the computed one, then pass
  `allow_proposed=True`. tests/defects D18-unconfirmed holds the pilot's
  76 unconfirmed decisions (75 records, the rule adae.population-flags)
  to `PILOT_UNCONFIRMED` and names what is added and removed; it plants a
  record added, a record confirmed, and both at once (whose message names
  both). D18 is in the required lists of real-3a, real-3, real-5a,
  real-5b, issue-31, issue-43 and issue-39; not in real-2's
  (`REAL2_DEFECTS`), a gate that is not among the 38. real-4 updates
  `PILOT_UNCONFIRMED` when it merges main.
- D: `answers.MACHINE_FIELDS_V2` (with `review`) under record version 2
  only; a version-1 record with a review still fails.
- E: one branch, `if not roots:`, before `roots[0]`; the rest of
  `_other_data` is unchanged (`git diff 97e20cbc bbd81197 --
  src/specfirst/score/attribute.py`: the branch and the docstring), so
  read-1b, read-1c and read-2b, which passed, need no rerun.
  tests/unit/test_attribute_cycle.py holds the rule on a cycle and the
  old path; tests/unit/test_score_kit.py,
  test_arm_s_at_stage_c_scores_with_pop_adsl_subjects_silent, holds that
  arm S scores, every wrong cell has a confirmed owner and
  pop.adsl.subjects is silent. Arm S on read-2a's kit with the fix:

```text
arm S, stage C: 9 of 24 decisions to change (trt.date.imputation, pop.adsl.subjects, pop.efficacy.rule, ae.teae.start, ae.related.values, tfl.population, tfl.columns.total, tfl.percent.format, tfl.rounding.rule); visible: produced 1 of 1; cells correct 0 of 15, 17 and 17; ...
  silent: ['pop.adsl.subjects']
  visible: 2 cells, layer L5, decisions ['pop.efficacy.rule', 'tfl.population'], far end ars:An_AESUM_N
```

  The wrong cells are owned at L5 and L7 by the table's decisions:
  pop.adsl.subjects, put back to gold, changes no cell (the table is on
  the efficacy set, and the screen failures it removes are never dosed),
  so under ADR-008 it owns none. The base session's first condition (its
  cells owned by pop.adsl.subjects) came from my message and was replaced.

Tests first, the new tests on the code before the fixes:

```text
$ pytest <the new tests of 727e6540>                       # on 727e6540
9 failed, 2 passed in 7.65s
$ pytest <the new tests of 9fbed532>          # on a tree of 727e6540
FAILED tests/unit/test_score_kit.py::test_arm_s_at_stage_c_scores_with_pop_adsl_subjects_silent
  (IndexError at src/specfirst/score/attribute.py:330)
FAILED tests/unit/test_gates.py::test_real3a_gate_has_the_checks_of_adr_005
FAILED tests/unit/test_gates.py::test_issue43_gate_holds_the_texts
FAILED tests/unit/test_gates.py::test_issue39_gate_holds_the_reference_records
FAILED tests/unit/test_viewer.py::test_the_gate_of_issue_31
5 failed, 1 passed in 36.34s
```

The one that passed before is B's evidence, not a fix. After the code:
181 passed (the new unit tests and their neighbours), and 6 passed
(9fbed532's). The evidence-marked tests (tests/defects,
tests/rebuild, tests/edit) run in the gates below.

The generator is unchanged: kit 4 of gen-2a's seed and kit 1 of gen-2c's
(m1), written with a tree of `727e6540` and with the fixed code, are
byte-identical (135 files, sha256 of the list `1ac472f4...cc85`; 179
files, `94d77b65...8049`); GENERATOR stays catalog-4d2.1 and read-2a's
kept dry run stands.

No change beyond comments touches code that a passing gate ran:
`display_checks` runs in real-3a, real-3, real-5a, real-5b, issue-31
(through the check "grids"; review pass 7), issue-43 and issue-39; the
two coverage rules in gen-2a, gen-2b and gen-2c; the answer
conversion in read-2c; the attribution's new branch only where it raised.

Review pass 7 (docs/reports/catalog-4d.review.md, "Pass 7: the fixes of
the 17 gates"), by the fresh context of passes 5 and 6, on `f2e8c8c8` over
`97e20cbc`: signed on conditions (1, the 17 gates on clean clones of
`f2e8c8c8`; 2, the strict unit suite and CI on the pushed tip; 3, P7-1,
this section). It reran the new tests, C3-kit and the edit loop's L1 on an
archive of `f2e8c8c8`, and found the tests-first counts as the commits give
them. Notes, both settled by the base session for the owner on
2026-12-20: P7-2, ADR-008's approved sentence read literally excluded
every column of a cycle, and now says "with no other differing column
above it outside the cycle" (text only); P7-3, `gate2c.coverage` would
pin a decision of `READ_NEVER_SEPARATED` that no table of REACHES_M1
names (`all` over none), so a unit test, tests only,
tests/unit/test_gen_coverage_pinned.py,
test_every_pinned_decision_says_never_in_the_slice_and_in_m1, holds that
every pinned decision's row of REACHES says never and that at least one
table of REACHES_M1 names it, each with a row of never, and fails on
three plants. pop.adsl.subjects passes (_M1_ROWS, _SETS_AND_GROUPS and
_AE_SOC_PT name it); no code changes, so no gate reruns.

### The 17 gates again, on clean clones of `f2e8c8c8`

The 17 that failed on `516ba895` ran again on clean clones of
`f2e8c8c8bc6f627dd0668030ff2ba5e986d3ade0` (scripts/clean_clone_gate.sh,
two chains, at most two gates at a time, 2026-12-20 15:33Z to
2026-12-21 05:16Z; logs in build/gates/<wp>/clone/gate.log): 17 passed.
Every log begins "gate <wp> at commit
f2e8c8c8bc6f627dd0668030ff2ba5e986d3ade0 (clean)" and ends with its GATE
line:

```
GATE issue-43: PASS
GATE real-3: PASS
GATE real-5a: PASS
GATE read-1e: PASS
GATE gen-2a: PASS
GATE read-1a: PASS
GATE std-3: PASS
GATE issue-31: PASS
GATE gen-2c: PASS
GATE gen-2b: PASS
GATE real-5b: PASS
GATE std-2b: PASS
GATE real-3a: PASS
GATE read-1d: PASS
GATE read-2c: PASS
GATE issue-39: PASS
GATE read-2a: PASS
```

The 21 that passed on `516ba895` stand: the fixes change what a run gives
only where one of the 17 failed (see "The fixes": `display_checks` and
the coverage rules run in the 17 alone; the attribution's new branch and
the field `review` act only where a run raised or refused); the new and
changed unit tests, which every gate's step "unit tests" runs, run on the
tip in the strict suite below and in CI.

| gate | time | the checks that failed on `516ba895`, now passed |
| --- | --- | --- |
| issue-43 | 1 h 22 min | efficacy; efficacy 5b; texts; planted defects |
| real-3 | 1 h 21 min | grids; planted defects |
| real-5a | 1 h 18 min | grids; efficacy; planted defects |
| read-1e | 1 h 35 min | end-to-end rows; content check; round record |
| gen-2a | 1 h 22 min | separation |
| read-1a | 2 h 04 min | kits of gen-2a |
| std-3 | 1 h 28 min | planted defects (L1 to L12) |
| issue-31 | 1 h 24 min | grids; planted defects |
| gen-2c | 2 h 24 min | separation |
| gen-2b | 1 h 21 min | separation |
| real-5b | 1 h 13 min | efficacy; E22 hint; planted defects |
| std-2b | 1 h 16 min | planted defects (C3-kit) |
| real-3a | 1 h 31 min | grids; planted defects |
| read-1d | 1 h 53 min | content check; round record |
| read-2c | 1 h 11 min | conversion |
| issue-39 | 1 h 26 min | planted defects |
| read-2a | 1 h 26 min | arm S |

Review pass 7's condition 1, item by item, from the logs:

- D18-unconfirmed is required and passes in real-3a, real-3, real-5a,
  real-5b, issue-31, issue-43 and issue-39, with the same lines in each:

  ```
  --- D18-unconfirmed
  unchanged: the build lists 76 unconfirmed decisions (75 records, 1 rules); 0 problems
  planted, a record nobody confirmed added: 1 problems: unconfirmed decisions added, not in the pinned list: tfl.planted.decision (tfl-ae-summary)
  planted, a record with a confirmed review: 1 problems: unconfirmed decisions removed, in the pinned list and no longer listed by the build: trt.actual.source (mod-treatment)
  planted, one added and one removed: 2 problems: unconfirmed decisions added, not in the pinned list: tfl.planted.decision (tfl-ae-summary) / unconfirmed decisions removed, in the pinned list and no longer listed by the build: trt.actual.source (mod-treatment)
  ```

- gen-2a and gen-2b print the pinned line and no hole:

  ```
  read, never separated, pinned: pop.adsl.subjects (SME-131)
  separation: 0 holes in the matrix of 10 kits; every applicable decision is separated on the twin of its kit
  ```

  and gen-2c:

  ```
  read, never separated, pinned: pop.adsl.subjects (SME-131)
  read by no output in any kit: none
  separation: 0 holes in the matrix of 10 kits; every applicable decision is separated on the twin of its kit
  ```

- std-2b's C3-kit: "9 passed in 59.55s" (the step "planted defects");
  std-3's L1-loop to L12-folder: "17 passed in 213.32s".
- read-2c's conversion: the gold of the ten gate kits (30 or 31 records
  each, all back the same, 0 problems), the kept run (24 records, 0
  problems) and the pilot: "pilot, safety: 57 records; 49 came back the
  same; 8 outside the catalog (custom:), not converted; 0 problems",
  with `review 20` among the fields counted and left as they are.
- read-1a ("kits of gen-2a"), read-1d and read-1e (content check, round
  record) and read-2a ("arm S") score.

The strict unit suite on the clean worktree at
`c3dc4bea78527c2ca59d1baf6ff39c38ae2958f6`, the last commit that changes
code or tests, through a slot (2026-12-21 03:29Z to 06:22Z):

```
$ python -m specfirst.resources hold catalog4-strict-4d2 -- env SPECFIRST_STRICT=1 python -m pytest -p no:cacheprovider -m "not evidence" -q
heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
...
4534 passed, 112 deselected in 10169.07s (2:49:29)
```

0 skipped, 0 failed; tests/unit/test_pilot_v4.py has no skip and no
mark `evidence`, so it ran among the 4534, in a shell of scripts/env.sh,
which finds the fetch cache.

CI on `c3dc4bea`, the last commit that changes tests (graphql, commit ->
checkSuites -> workflowRun): ci (run 50647191224) COMPLETED SUCCESS, its
jobs checks and pushcheck SUCCESS; reader (run 50647191279) SUCCESS, replay
SUCCESS, live SKIPPED. This section's commit changes docs/reports only.

### Open points (for the base session)

- CLAUDE.md, which this part does not edit; the exact replacement lines,
  for the base session to apply at the merge:
  - in "Commands", the `specfirst catalog` line: replace
    "(default `catalog@3`, `open-default@3` from std-2c2, `catalog@2`,
    `open-default@2` before it;" with "(default `catalog@4`,
    `open-default@4` from catalog-4d, `catalog@3`, `open-default@3` from
    std-2c2, `catalog@2`, `open-default@2` before it;"
  - in "Gotchas": replace "the slice moves to them in catalog-4d" with
    "the slice is on them from catalog-4d".
- `specfirst status --review` lists the pilot's 47 records without a
  point: intended, under ruling (a). The rule of the 28 (review pass 5,
  P5-2), held both ways by tests/unit/test_pilot_v4.py
  (`POINTS`, `NAMED_OTHERWISE`): a record carries the point of the heading
  written about that record of the pilot (its decision and, for a table's
  decision, the table the heading names in parentheses): SME-01 to SME-20,
  SME-35 to SME-38, SME-40 to SME-42 (SME-39 names no decision), and
  SME-60 for the new record by ruling (b). Five of
  the 47 are named by a heading about the catalog's entry or the house's
  default, not about the pilot's record, and carry no point:
  pop.safety.rule (SME-74), tfl.columns.arms in its three tables (SME-72)
  and tfl.ae.socpt.threshold (SME-66 to SME-68); the other 42 no heading
  names as that record of the pilot (seven of them have their decision
  named by a heading for another table: SME-05, SME-06, SME-07 and SME-15,
  SME-13; review pass 6, P6-1).
- The pilot's new record pop.adsl.subjects has the source none: it states
  the pilot's own specification (adsl_v1.yaml), not a document of the
  study.
- By result does not swap a row selection (BACKLOG `i36.byresult-rows`).
- F7 of 4d1 stays as the build reads it, pending SME review.
- The known failures of the natural form: exactly the two 'plain'
  phrasings of pop.adsl.subjects (BACKLOG `i36.plain-phrasing-dm`); the
  base session checks them at the merge.
- BACKLOG `i42.empty-column-cell`: "0 " in a column without a subject, a
  candidate for open-default@5.
- The plant of the switchers and the titrated arm, in both its rules (two
  records or more; one record, split at its middle day), per
  recommendation, pending SME review.
- The skill edit-decision names `--allow-proposed` for the pilot.
- The `core` hash is now `e51816dc75f7`: records that name the one before
  are "not current" (ADR-031); read-3 (#40) checks its canary count at its
  next merge (the remake's scan: 41938 canaries from 194 files). The base
  session relays it.
- Review pass 5, P5-3: core-reader and TASK.md's line of what the machine
  fills do not name `review` under record version 2; `bin/check` refuses a
  reader's record that carries one. A change of either changes the core
  hash or the task's bytes, so it waits for the next kept dry run.
- Model spend in 4d2: the natural form about USD 1.08 (USD 2.51 without the
  cache) of the cap of USD 3; the kept dry run USD 0.8543 under the
  pre-approval of USD 5.
