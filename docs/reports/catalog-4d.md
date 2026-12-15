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
   description in `gen.gold.arms_of`, the stated design's name in
   `separate.pilot_arms`), with a count of 0. A grouping that names no arm
   (sex, an age group) is as before. The gold of a generated kit
   (`gen.gold.show`), the reader's build (`score.candidate`) and the rebuild
   (`edit.rebuild`) read it; a build over an earlier version takes the arms
   found in the data, as before.
3. **The warning of an arm with subjects and none in a set** (the base
   session's answer of 2026-12-14, with the fix of the zero-dose control: "a
   warning, and a problem under --strict when the arm has subjects in ADSL
   but none in the set"). `gen.gold.planned_values` gives it for a compiled
   build (`Shown.warnings`, the reader's build's `warnings`);
   `machine.build.planned_arm_warnings` gives it for a kit of real data from
   `Kit.design.arms` and ADSL (ARMCD, or ARM by the arm's name), one line per
   arm and analysis set; `specfirst build <kit>` prints it and lists it in
   the manifest (`warnings`, only when there is one), and `--strict` fails
   the build. The pilot has none: its three arms have subjects in every set.
4. **The stated design** (`kitdesign.parse`): the model `sequential_cohorts`
   and the feature `design.ascending_dose_cohorts` agree, both ways (review F7
   of catalog-4c). The pilot's kit.yaml states `design.crossover` and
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
   (visible SDTM and twin), so no kit's truth changes when the pair moves;
   a study whose placebo is spelt Placebo fails the comparison (its planted
   test). Taking catalog@4's rule for a study of catalog@3 was tried first
   and broke the planted change `no_dose` of the probe
   no_exposure_end_date (tests/unit/test_gen_probes.py, F9): a subject of
   an active arm whose every record has dose zero has no dose by
   catalog@3's rule and counts as dosed by catalog@4's (its second known
   gap, SME-130), so the finder no longer saw the change. That plant must
   take another form in part 4d2, when the slice's designs name catalog@4
   (EXDOSE missing rather than zero, for one).
6. **One rule of the stamp** (BACKLOG `i35.one-stamp-rule`, ADR-030,
   decision 1): the stamp is the last footnote, in `compile.unconfirmed` and
   in `score.parts`; the same words in another place are a footnote of the
   table. `score.parts.BUILD_STAMP`, which no code read, is gone.
7. **The arm map** (BACKLOG `i43.arm-map`): `build.csr_against` passes
   `csr.compare` the kit's planned arms by code and name (`build.arm_map`),
   which the entry `arm_code_vs_name` of accepted@1 reads. The pilot's
   texts: its one entry is a footnote (Out14-3-13), and its column labels
   name the arms; the gates that check the pilot hold that no verdict moved.

### Tests first (R5)

R5_OUTPUT

### The checks of part 4d1

CHECKS_OUTPUT
