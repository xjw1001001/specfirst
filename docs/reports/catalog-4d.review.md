# catalog-4d: review (rule R7)

- Package: catalog-4 (issues #35, #42, #43, #24 and #60; ADR-029,
  ADR-030), its fourth part catalog-4d (ADR-030, decision 7), part 4d1
  (code on the version-3 slice), track catalog4
- Commits reviewed: `c3e44068d13a667df9e3adacc8759161fa730882`
  ("catalog-4d1: readers of record version 2, planned arms, arm map, one
  stamp rule"), against main `eb99e42`. `git diff --stat eb99e42
  c3e4406`: 29 files changed, 919 insertions(+), 72 deletions(-) (116 of
  them the report, 488 the seven test files).
- Reviewer: a fresh context
- Date: 2026-12-15

## What I checked and how

- Read CLAUDE.md; docs/reports/catalog-4d.md (its R5_OUTPUT and
  CHECKS_OUTPUT are placeholders the author fills after the gates, not
  counted here); ADR-030 decisions 1, 5 and 7 and ADR-029's sections on
  the freeze; catalog@4's entries tfl.columns.arms and trt.start.source
  and its design features (read only); docs/state/std.md, section
  "catalog-4 (track catalog4)"; BACKLOG i42.planned-arms, i43.arm-map,
  i35.one-stamp-rule, i24.placebo-any-name; then every changed file of
  the commit (`git diff eb99e42 c3e4406`) and the callers of what
  changed (`git grep` of `arms_of`, `pilot_arms`, `resolve_groupings`,
  `planned_columns`, `without_stamp`, `with_dose`, `dosed`,
  `record_schema`, `RECORD_SCHEMAS`, `csr_against`, `csr.compare`,
  `.warnings`). The worktree is at `c3e4406`, `git status --short` empty
  before and after; git read with Windows git only. Python ran under WSL
  from scripts in a scratch folder of my own
  (<user>/.../scratchpad/review4d1), after `. scripts/env.sh`, with
  `nice -n 19` and `PYTHONDONTWRITEBYTECODE=1`; no gate, no build, no
  file of the worktree written but this one. Plants were made in memory
  only (pytest plugins that monkeypatch a module attribute).
- The tests the brief names, at `c3e4406`:

  ```
  $ pytest -p no:cacheprovider -q tests/unit/test_records_v2_readers.py tests/unit/test_kit_design.py tests/unit/test_unconfirmed.py tests/unit/test_arm_map.py tests/unit/test_planned_arm_warning.py tests/unit/test_score_parts.py
  FAILED tests/unit/test_kit_design.py::test_the_arms_of_a_build_come_from_the_record_and_keep_an_arm_without_subjects
  FAILED tests/unit/test_kit_design.py::test_the_pilot_record_gives_the_arms_its_data_gave
  2 failed, 108 passed in 112.19s (0:01:52)
  $ pytest -p no:cacheprovider -q tests/unit/test_gen_with_dose.py
  13 passed in 14.56s
  $ pytest -p no:cacheprovider -q tests/unit/test_gen_gold.py -k "planned or nobody or set_is_a_warning or column_order"
  5 passed, 8 deselected in 11.24s
  ```

  Both failures are `separate.pilot_arms` giving each arm of a stated
  design a `label` (F2):

  ```
  At index 0 diff: {'code': 'Pbo', 'dose': 0.0, 'names': ['PLACEBO', 'Placebo'], 'label': 'Placebo'} != {'code': 'Pbo', 'dose': 0.0, 'names': ['PLACEBO', 'Placebo']}
  ```

- Tests of the callers, and lint (same setup):

  ```
  $ pytest -p no:cacheprovider -q tests/unit/test_separation.py tests/unit/test_csr_texts.py tests/unit/test_accepted.py tests/unit/test_task_flags.py tests/unit/test_harness.py tests/unit/test_two_scores.py tests/unit/test_gen_probes.py
  460 passed in 1334.23s (0:22:14)
  $ ruff check --no-cache (the 24 changed .py files)
  All checks passed!
  $ python -m specfirst.lessons
  lessons: 233 rows, numbered 1 to 233
  $ specfirst.compile.gate.backlog_check
  standard/BACKLOG.yaml: 198 records for 40 issues; 76 open, 97 done, 25 waits
  backlog: 0 problems
  (a byte scan of the 29 files of the diff at c3e4406, git show)
  files: 29, with a byte outside tab, LF and 0x20-0x7E: 0
  ```

- Claim 1, the readers of record version 2. Each of the six readers now
  calls `records.split(schema)` (V1 and V2) where it compared with V1:
  scorer.py:385, oracle.py:83, outputs.py:151, task.py:550, gate.py:245,
  loop.py:343 and 360. `git grep` of `record_schema ==`, `== ...V1` and
  the literal schema names under src/ finds no other reader that tells
  V2 from V1 by equality (standard_form.py:631 names both; checks.py,
  unconfirmed.py and outputs.py:152 read `REVIEWED`). For catalog@3
  (`decision-record.v1`) `split` is true as the equality was, for
  catalog@1 and @2 (`decision-record`) false as before: no reader
  changes on the slice. `MACHINE_FIELDS_V2` adds `review` and is chosen
  only for a schema in `REVIEWED` (V2). `task.RECORD_SCHEMAS` feeds only
  `ALLOWED` and `OWN` (prefix lists); a task copies one schema,
  `record_schema_path(catalog)` (task.py:519), and its ID hashes the
  files present (`manifest`, `task_id`), so a task of catalog@3 keeps its
  bytes. The tests of test_records_v2_readers.py each read a V2-only
  branch, so each fails on `eb99e42` by reading.
- Claim 2, the planned arms as columns. `planned_columns` is
  `int(catalog.version) >= 4` (`version` is the text "3" or "4");
  `resolve_groupings` calls `planned_values` only when `planned`, and
  every caller passes `planned_columns(<the build's catalog>)`
  (gold.py:705, the Workbench default at gold.py:471, candidate.py:614,
  rebuild.py:496 and 514). On catalog@3 that is False, and the code path
  is the old one. A spy on `gold.show` (in memory) prints what the
  tiny study's grids are with planned columns:

  ```
  SPY Out_AESUM ['Placebo', 'Low Dose', 'High Dose', 'Total']
  SPY    '' ['(N=1)', '(N=2)', '(N=0)', '(N=3)']
  SPY    'Any adverse event' ['1 (100.0)', '1 ( 50.0)', '0', '2 ( 66.7)']
  ...
  SPY Out_AESUM ['Placebo', 'Low Dose', 'Total']        (the efficacy set of WEEK 4)
  SPY    '' ['(N=0)', '(N=1)', '(N=1)']
  SPY    'Any adverse event' ['0', '1 (100.0)', '1 (100.0)']
  ```

  So a column of N = 0 prints counts of 0 and no percentage (no division
  by zero), and the total is unchanged. `label` is in `names` in both
  makers (`arms_of`: the description; `pilot_arms`: the arm's name), so
  `order_values` places the new column by the arm. Edge cases, by direct
  calls of `planned_values` (my probe1.py):

  ```
  actual grouping, PBO never treated (TRT01A empty in ADSL): (['Low Dose', 'Placebo'], [])
  actual grouping, PBO untreated as 'Not Treated': (['Low Dose', 'Placebo'], [])
  PBO in ADSL, none in the sets: (['Low Dose', 'Placebo'], ["grouping 'G': the planned arm PBO has subjects in ADSL and none in the analysis set Saf: a column with a count of 0"])
  two arms share EXTRT, HIGH nobody entered: (['DRUG X', 'PLACEBO'], [])
  label None, names given: (['Low Dose', 'PLACEBO'], [])
  order: ['Placebo', 'Low Dose', 'High Dose']
  ```

  A grouping naming no arm keeps what it found (its test). See F5 for
  the first two lines, F6 and F7 for the reference and the headers.
- Claim 3, the warning. machine/build.py: `planned_arm_warnings` returns
  [] without planned arms, so of the three real kits only the pilot
  reaches it (`grep -l "design:" kits/*/kit.yaml`: cdiscpilot01 only).
  On the pilot's last build (build/kits/cdiscpilot01, written
  2026-12-12, its ADaM untouched since), with each result set's event
  read as `result_inputs` reads it (`ars.index(ars.read(...))`; my
  probe1.py and probe3.py):

  ```
  common-safety-displays sets of the event: ['AnalysisSet_01_ITT', 'AnalysisSet_02_SAF'] used by an analysis: ['AnalysisSet_02_SAF']
    as committed -> ard.EngineError: dataset ADSL has no column ITTFL
    over the sets the analyses use -> []
  efficacy-adas sets of the event: ['AnalysisSet_EFF'] used by an analysis: ['AnalysisSet_EFF']
    as committed -> []
  efficacy-cibic sets of the event: ['AnalysisSet_EFF'] used by an analysis: ['AnalysisSet_EFF']
    as committed -> []
  every set loaded (ITTFL too) -> []
  ```

  See F1. gen.gold: `Shown.warnings` and the candidate's
  `Build.warnings` take the lines; see F4 for who reads them.
- Claim 4: probes of `kitdesign.parse`:

  ```
  crossover {'design.crossover': True, 'design.ascending_dose_cohorts': True} -> ['design: the model crossover and the feature design.ascending_dose_cohorts true disagree']
  sequential_cohorts {'design.ascending_dose_cohorts': False} -> ['design: the model sequential_cohorts and the feature design.ascending_dose_cohorts false disagree']
  parallel {'design.ascending_dose_cohorts': True} -> ['design: the model parallel and the feature design.ascending_dose_cohorts true disagree']
  None {'design.ascending_dose_cohorts': True} -> []
  ```

  Both directions have a test case. The pilot's kit.yaml states neither
  the feature nor `sequential_cohorts`, so nothing it states is refused
  now. See F9.
- Claim 5, `dosed`. Read against catalog@4's rule as the fourth pass of
  catalog-4c's review read the templates (MAX(EXDOSE) over the records
  with a dose value; zero counts when the largest is zero, or with
  PLACEBO, Placebo or placebo in EXTRT): the same, `in` being LIKE's
  substring with case. Probe:

  ```
  negative dose only v3: 0 v4: 0
  zero and None v3: 0 v4: 1
  zero Vehicle beside dose v3: 1 v4: 1
  zero placebo lower beside dose v3: 1 v4: 2
  PLACEBO dose 0 only v3: 1 v4: 1
  ```

  `versions.DEFAULT_CATALOG` is catalog@3, and every generated kit is
  made over `catalogs.default_dir(root)` (gen/kits.py:307, 731, 862;
  study.py:199), so the reference reads the default pair as its
  docstring says. Generated designs name `"specfirst-m1 3"`
  (`study.catalog_label`), which `present.catalog_version` reads as 3.
  The only constructor of `present.Data` is `present.find` (sep01.py's
  `Data` is another class). On the slice both take catalog@3's rule,
  so no finder and no reference value changes now.
  test_gen_with_dose.py compares both rules on the ten studies of the
  seed gen-2a, generated with their kits' vectors and probes
  (`study.generate(..., values=values)` plants for them), and its plant
  (Placebo) fails the comparison. See F11.
- Claim 6, the stamp:

  ```
  ['A.', 'STAMP'] -> ['A.'] True
  ['STAMP', 'A.'] -> ['STAMP', 'A.'] True
  ['A.', 'STAMP', 'STAMP'] -> ['A.', 'STAMP'] True
  ['STAMP'] -> [] True
  ```

  (True: `parts.without_stamp` gives the same.) Every writer puts the
  stamp last (build.py:256-257 `review_stamp`, rebuild.py:1388-1389
  `stamp_grids`), and no step appends a footnote after it, so the change
  of `unconfirmed.without_stamp` (anywhere to last only) changes no
  comparison of a stamped grid. `parts.without_stamp` already cut only a
  last stamp, so the scorer's parts do not change at all. A catalog of
  record version 1 stamps nothing (`unconfirmed.py:34`, `REVIEWED`).
- Claim 7, the arm map: `arm_map` reads `kit.design.arms` (code, name);
  `csr_comparison` passes it (build.py:667) and `csr_against` hands it
  to `csr.compare`. The test of the entry (Placebo against Pbo) fails
  without the map and passes with it. See F3 and F8.
- Claim 8, the version-3 slice. What I checked:
  - `label`: `git grep` of arm dicts compared, serialized or splatted
    under src/ (`arms ==`, `**arm`, `dict(arm)`, `json...arms`) finds
    nothing; the arm dicts of `arms_of` are read by key
    (`order_values`, `ordered_for`, the reference's `Arm(code, dose,
    names)` built field by field in gen/kits.py:434-435 and 479-480);
    `Workbench`'s key hashes them into an in-memory dict. No file of a
    kit carries them. But the existing tests of `pilot_arms` compare
    whole dicts: F2.
  - `Workbench.show`'s key: in memory (`self._shown`), never written;
    `planned` is False for catalog@3, so the build behind the key is
    the old one.
  - The stamp: above; nothing stamps on catalog@3.
  - The manifest's `warnings`: only when there is one, and the pilot has
    none once F1 is fixed (above); today the pilot's build fails (F1),
    which is a change of every gate that builds it.
  - `csr.compare` with the pilot's arms: arms enter more than the entry
    (F8). On our side, every one of the 16 arm column labels of the five
    efficacy grids now has an arm fact (its arm's name) and no footnote
    gains one (my probe2.py on build/kits/cdiscpilot01/gold/grid):

    ```
    Out14-3-01 columns 3 footnotes 3 texts whose facts take arms: [('column', 'Placebo', ['Placebo']), ('column', 'Xanomeline Low Dose', ['Xanomeline Low Dose']), ('column', 'Xanomeline High Dose', ['Xanomeline High Dose'])]
    (Out14-3-03, -05 and -11 the same; Out14-3-13 4 columns, 1 footnote, the same three)
    ```

    The CSR's side stands in the kit's folder `gold/` under a folder
    whose name my rules forbid me to read, so I could not compute the
    verdicts; the gates issue-43 and real-5b show them (condition 2).
  - The readers of record_schema, `RECORD_SCHEMAS`, `present.Data` and
    `reference.dosed`: above, no change on catalog@3.
  - The new refusal of `kitdesign.parse`: not reached by the pilot.
  - `--strict`: default False; `build`'s other callers pass no
    positional argument past `out`.
- R5 (tests first), by reading and one plant. Each new test file reads a
  branch that `eb99e42` lacks (a missing function, a V2 branch, a
  keyword `csr_against` did not take), so each fails there. The plant
  "every caller of `gold.planned_columns` gets False" (plugin
  plant_planned_off.py):

  ```
  $ pytest -p plant_planned_off tests/unit/test_gen_gold.py -k "planned or nobody or set_is_a_warning" tests/unit/test_records_v2_readers.py tests/unit/test_planned_arm_warning.py
  FAILED tests/unit/test_gen_gold.py::test_only_catalog_4_takes_the_planned_arms_as_columns
  1 failed, 8 passed, 19 deselected in 15.70s
  ```

  Only the test of the function itself fails: the column tests pass
  `planned=True` by hand. See F3.

## Findings

### F1 (must fix): `specfirst build cdiscpilot01` fails on `planned_arm_warnings`

Where: src/specfirst/machine/build.py:402-435, called at 360;
tests/unit/test_planned_arm_warning.py:36.

What: the function loads ADSL with the columns the analyses read
(`ars.columns`, which reads `event.analyses` only, ars.py:248-254) and
then evaluates every set of the event (`sorted(event.sets.items())`,
build.py:426). The pilot's result set common-safety-displays defines
`AnalysisSet_01_ITT` (ADSL.ITTFL), which no analysis uses, so
`engine.where` raises `ard.EngineError: dataset ADSL has no column
ITTFL` (probe above, on the pilot's own event and built ADaM). The
exception leaves `build_results`, and `build` catches `ard.EngineError`
(build.py:146-154): "build cdiscpilot01: FAIL (dataset ADSL has no
column ITTFL)". So every gate that builds the pilot fails at `c3e4406`
(real-3, issue-43, real-5b and std-2a of the part's list among them),
and so do the evidence tests that build it and assert exit 0
(tests/defects/test_defects.py:205, the planted defects of those gates;
tests/recompute/test_recompute_pilot.py:84), and `specfirst build
cdiscpilot01` for anyone. The test fixture
monkeypatches `ars.columns` to `{"ADSL": ["SAFFL"]}` and its event has
one set, which hid it.

Fix: evaluate the sets the analyses use
(`{analysis.get("analysisSetId") for analysis in event.analyses.values()}`),
which is what "none in an analysis set" of a table means, or load the
columns of every set's conditions (`ars.conditions`); either gives []
on the pilot (probe above). A test with an event of two sets, one that
no analysis uses, and the real `ars.columns`, failing first.

### F2 (must fix): two tests of test_kit_design.py fail

Where: src/specfirst/gen/separate.py:478; tests/unit/test_kit_design.py:259-267
and 304-319.

What: `pilot_arms` with a design now adds `label`; the two tests compare
whole dicts, the second against the arms read from the data (which have
no `label`). Output above. The unit suite, and with it catalog-4c's
gate, fails. The second test held catalog-4c's point that the pilot's
record gives the arms its data gave (its review, question 5), which the
callers rebuild.study, own_matrix and pilot_matrix rely on.

Fix: compare code, dose and names in the second test (or give the data
path a `label` too, the DM name of the arm, so the two are equal again),
and add `label` to the first test's expected dicts.

### F3 (should fix; R5): the wiring of the part is held by no test

What no test fails on, by reading (`git grep` under tests/) and the
plant above:

- `build(strict=True)` returning 1 on a warning, the manifest's
  `warnings` and `build_results` calling `planned_arm_warnings`
  (build.py:174-176, 359-362): no test calls `build` with `strict` or
  `build_results`; test_the_build_command_takes_strict parses the flag
  only, so `strict=args.strict` dropped in cli.py fails nothing either.
- `csr_comparison` passing `arm_map(kit)` (build.py:667): no test calls
  `csr_comparison`; test_the_comparison_with_a_csr_is_given_the_arm_map
  calls `csr_against` with `arms=` by hand.
- The callers of `planned_columns` (the Workbench default, gold.build,
  score.candidate, edit.rebuild): the plant above passes every test but
  the one of the function.
- The candidate's warnings (candidate.py:613-615): no test.

Fix: a test each, or one line in the report that says which wiring is
held by reading only. For the build, a test that calls `build_results`
(or `build`) on a fake kit with a stated design and a set without the
arm's subjects, and asserts the manifest line and the exit of `strict`.

### F4 (should fix; claims more than it shows): the warning of a compiled build is read by nothing

Where: src/specfirst/gen/gold.py:353-355 and 397-398;
src/specfirst/score/candidate.py:166 and 613-615;
src/specfirst/edit/rebuild.py:861-867; the report, item 3; the commit
message.

What: `Shown.warnings` has no reader (`git grep "\.warnings"` under
src/: gen.gold writes it, nothing reads it; `gold.build` does not put it
in the kit's manifest record). The candidate's lines go into
`Build.warnings`, "what the SDTM lacks, and what it costs", whose one
reader is the rebuild's diff, commented "the compile's warnings: they
come from the compile". `--strict` exists for `specfirst build <kit>`
only. So for a generated kit and a reader's build the warning is made
and dropped; "a warning, and a problem under --strict" holds for real
kits only. No catalog@4 build runs in 4d1, so nothing is lost yet.

Fix: say in the report and in std.md's list for 4d2 where the compiled
build's warning surfaces (the kit writer's defects or manifest, P4, the
score line) and that `--strict` is the real kit's; and keep the two
comments true (a field of its own for the planned arms, or the comments
widened).

### F5 (should fix; the base session's rule): gen.gold and machine.build warn on different things

Where: src/specfirst/gen/gold.py:244-259 and 299-310;
src/specfirst/machine/build.py:423-433.

What: machine.build reads the planned arm (ADSL.ARMCD, else ARM) and
each set apart. gen.gold reads the grouping's own variable over the
union of the sets of the analyses that use the grouping. Two cases the
answer of 2026-12-14 ("subjects in ADSL and none in an analysis set")
names and gen.gold does not warn on:

- a table by actual treatment, where the arm's subjects have an empty
  TRT01A or "Not Treated" (first_ex_treatment without EX, dm_actarm of
  an untreated subject): the arm counts as nobody entered, a column of
  0 with no warning (probe, first two lines);
- the treatment grouping shared by tables on two sets (gold.py:270-272:
  the demographics on one, the adverse events on another): an arm with
  subjects in one set and none in the other has a column of 0 in the
  second set's tables and no warning, since `found` is the union.

Fix: in gen.gold, warn per set of the grouping's analyses and by the
planned arm of ADSL (ARMCD or ARM, as machine.build does), or state the
reading in the docstring and the report, pending SME review; a test of
each case.

### F6 (should fix; std.md's list for 4d2): the generator's reference keeps catalog@3's columns

Where: src/specfirst/gen/reference.py:555-558 ("an arm without a subject
in the analysis set has no column").

What: P2 holds every generated build to `reference.columns` (and the
demographics, vitals and organ class tables that build on it). After
part 4d2 moves the pair, a build over catalog@4 gives a planned arm
without subjects in the set a column of 0 and the reference gives it
none, so P2 differs on any such kit (an efficacy set by attended visit
is enough, as the new gen.gold test shows on the tiny study). An empty
set goes the same way: `resolve_groupings` raised GoldError for a
treatment grouping whose set holds no record (gold.py:311-313); with
planned columns `planned_values` fills `found` with every arm that has
subjects, so the build goes on with columns of 0 (and warnings nobody
reads, F4), while `reference.columns` raises CannotCalculate (my
probe4.py):

```
empty set, planned: (['Low Dose', 'Placebo'], ["grouping 'G': the planned arm PBO has subjects in ADSL and none in the analysis set Eff: a column with a count of 0", "grouping 'G': the planned arm LOW has subjects in ADSL and none in the analysis set Eff: a column with a count of 0"])
```

The dose rule was compared before the move (test_gen_with_dose.py);
the columns are not, and std.md's 4d2 list does not name them.

Fix: a line in std.md's 4d2 list (the reference's columns from the
planned arms, with the headers of F7, and whether an empty set still
stops a build), or the reading in the reference now, behind the catalog
version as `dosed` is.

### F7 (note; catalog@4's notes, pending SME review): the headers of the planned columns

catalog@4's tfl.columns.arms: "Each column is headed by the protocol's
name of the treatment"; ADR-030 decision 5: "A build takes the
treatment columns, their order and their headers from `arms`". The
build heads only an arm nobody entered by the protocol's name (`label`:
the design's description, DM.ARM's text); an entered arm keeps the
grouping's value. Under trt.planned.source `dm_armcd_map` (a decoded
label) or trt.actual.source `first_ex_treatment` (EXTRT) one table then
mixes the two forms. The report says what the code does; the ADR's
"headers from arms" is not done. Name it with F6.

### F8 (should fix; the report): the arm map reaches every column label and footnote, not only one entry

Where: src/specfirst/machine/accepted.py:586-610 (`facts`, the facts
that may never differ, read `arms` for a column and a footnote) and
703; the report, item 7 ("which the entry `arm_code_vs_name` of
accepted@1 reads"); tests/defects/test_defects.py:1045 and 1996.

What: with the map, a column label's `arm` fact is the arms it names
and a footnote's `arm` fact adds them; before, both were empty for
every kit check. On our side 16 of 16 arm column labels of the pilot's
efficacy grids gain an arm fact (probe2 above). A verdict moves where
the CSR's text names an arm otherwise than ours. And D15's plants
(`efficacy_problems`, `_compared`: "as the gate compares it") call
`csr_against` without the map, so issue-43's planted defects now hold a
comparison the gate no longer makes.

Fix: the report says that the map enters the facts of every column
label and footnote, and shows (condition 2) that no verdict moved; D15
passes `build.arm_map(kits.load_kit(root, "cdiscpilot01"))`, or a line
says why not.

### F9 (note; pending SME review): sequential cohorts held to ascending dose cohorts both ways

The rule refuses two designs a protocol can state (probes above): an
ascending-dose crossover (model crossover, both features true, a phase 1
design) and sequential cohorts that do not ascend in dose (cohorts by
age, one dose). catalog-4c's review F7 left this to "the catalog's
definition" (an SME point); catalog@4 defines the feature but not the
model. Keep it one way (ascending dose cohorts are not `parallel` or
`single_group`), or mark the rule per recommendation, pending SME
review, in the report and kitdesign's docstring.

### F10 (note): std.md's list "For catalog-4d, from catalog-4c" still reads as open

docs/state/std.md:564-578: "today the columns come from the arms found
in the data", sequential_cohorts "once catalog@4 is the slice's
catalog" and i43.arm-map "if the base session agrees" are done for a
build over catalog@4 by 4d1 (std.md:639-651 says so). One word per
item (done in 4d1, or what is left) would keep the list true.

### F11 (note): what else states a rule of the version

- gen/reference.py's docstring says it "shares no code with the
  machine" and lists what it takes from elsewhere; it now imports
  `specfirst.compile.versions` for the default pair's label. One line
  in that list.
- plant_vitals.py:1546 (`treatment_ends`, "as the templates of
  catalog@3 take it") and :1637 call `present.with_dose`, catalog@3's
  rule, record by record; present.with_dose's docstring names only the
  finders of present.py. Name them for 4d2 with the plant `no_dose`.
- test_gen_with_dose.py compares the rules on the ten studies of
  gen-2a; the report's "no kit's truth changes" for the kits of other
  seeds (gen-2c's m1 kits, dev and test seeds) rests on the argument
  (the generator writes PLACEBO and gives an active subject dose zero
  only beside a dose), not on that test. Say so.

### F12 (note): one approval I cannot check

The report's "The plan and the base session's answers (2026-12-14)" and
ADR-030 decision 7's new sentences record the base session's answers
P1 to P6 for the owner. The repository has no other trace of them; the
base session should confirm the text.

## Signature

Not signed, by a fresh context, for
`c3e44068d13a667df9e3adacc8759161fa730882` against `eb99e42`.

The readers of record version 2, the one rule of the stamp, the arm map
and `dosed` do what the report says, and on the version-3 slice they
change nothing I could find: the readers' branches are the old ones for
catalog@3, nothing stamps there, `label` is never written, the
Workbench key lives in memory, and both dose rules stay catalog@3's
until the pair moves. The planned columns are right on the tiny study,
N = 0 prints without a percentage, and the cohorts rule holds both ways.
But the part breaks the slice it promises not to touch: the pilot's
build fails on the new warning (F1), and two unit tests fail (F2), so
every gate that builds the pilot, and the suite, fail at `c3e4406`.

To be signed:

1. F1 and F2 fixed, each with a test that fails first (F1: an event with
   a set no analysis uses, the real `ars.columns`), and the targeted
   tests above run again, command and output.
2. The gates of the part on the fix commit, as the report plans them,
   with their logs; for issue-43 and real-5b, the CSR text verdicts per
   output of the pilot equal to those of their last logs on main (or
   each change explained), since the map enters every column label and
   footnote (F8); the pilot's build manifest without `warnings`.
3. F3 to F6 and F8 fixed or deferred by name in the report and std.md's
   list for 4d2 (F3 may be a line on what is held by reading only).

F7 and F9 to F12 are notes; fix them where it is cheap.

## Pass 2

- Commits reviewed: `d6f194c` ("catalog-4d1: fix review pass 1 (pilot
  build, arm labels, wiring tests)", parent `c3e4406`) and the merge
  `5b03d21` of origin/main `3096574` (gen-f8). `git diff --stat c3e4406
  d6f194c`: 16 files changed, 802 insertions(+), 103 deletions(-), 503 of
  them pass 1 of this file, committed as I left it (503 lines, its
  signature last). `git show --remerge-diff 5b03d21`: docs/lessons.md
  only (main's row 233, gen-f8, kept; ours renumbered 234). `git diff
  d6f194c 5b03d21 --stat`: the 10 files of gen-f8 (plant_socpt.py,
  probes.py, test_gen_plant_socpt.py, its reports and logs, state/gen.md,
  lessons). `git diff 3096574 5b03d21 --stat`: 32 files changed, 1639
  insertions(+), 93 deletions(-), the part as main takes it.
- Reviewer: a fresh context (the one of pass 1)
- Date: 2026-12-15

### What I checked and how

- Read `git diff c3e4406 d6f194c` whole (src, tests, the report, std.md)
  and checked each claim of the fix against the code at `5b03d21`, not
  against the author's words: `planned_arm_warnings`, `strict_failure`
  and its caller (build.py:174), `build_results` (365-367),
  `csr_comparison` (678), `Workbench.show`, `pilot_arms`,
  `kitdesign.parse`, the docstrings and comments of F4 and F5, the
  constructors of test_defects' `Efficacy` (1006, 1327; 1502 copies
  `__dict__`) and its two calls of `csr_against` (1048, 2000), and
  catalog@4's definition of design.ascending_dose_cohorts
  (catalog.yaml:121, SME-71). The worktree was at `5b03d21`, `git status
  --short` empty before; while I worked the author filled the report's
  section "Tests first (R5)" in the worktree, uncommitted (R5_OUTPUT at
  catalog-4d.md:159 of `5b03d21`), so at the end docs/reports/catalog-4d.md
  shows as modified beside this file, the only one I wrote. N1 and N3
  read that worktree text. Git read with Windows git only.
  Python ran as in pass 1 (WSL, `. scripts/env.sh`, `nice -n 19`,
  `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`), from scripts in
  <user>/.../scratchpad/review4d1. No gate, build, hold, make test or
  full suite; D15 not run (it is marked evidence and builds the pilot).

```
$ pytest tests/unit/test_planned_arm_warning.py tests/unit/test_arm_map.py \
    tests/unit/test_kit_design.py tests/unit/test_unconfirmed.py \
    tests/unit/test_score_parts.py tests/unit/test_records_v2_readers.py \
    tests/unit/test_gen_with_dose.py \
    "tests/unit/test_separation.py::test_the_arms_of_a_study_come_from_dm_and_ex_in_the_order_of_the_dose"
131 passed in 133.43s (0:02:13)
$ pytest tests/unit/test_gen_gold.py tests/unit/test_gen_plant_socpt.py
33 passed in 303.51s (0:05:03)
```

test_gen_plant_socpt.py is main's test of gen-f8; it calls
`present.find` and `reference.people`, which this part changed, so it is
the test of the merge.

The fixed warning on the pilot's last build (build/kits/cdiscpilot01 of
2026-12-12, the one of pass 1's F1), and the cohorts rule (probe5.py):

```
== 1. planned_arm_warnings at HEAD on build/kits/cdiscpilot01
common-safety-displays sets: ['AnalysisSet_01_ITT', 'AnalysisSet_02_SAF'] used: ['AnalysisSet_02_SAF'] -> []
efficacy-adas sets: ['AnalysisSet_EFF'] used: ['AnalysisSet_EFF'] -> []
efficacy-cibic sets: ['AnalysisSet_EFF'] used: ['AnalysisSet_EFF'] -> []
== 2. kitdesign: the cohorts rule at HEAD
parallel {'design.ascending_dose_cohorts': True} -> ['design: the model parallel and the feature design.ascending_dose_cohorts true disagree']
single_group {'design.ascending_dose_cohorts': True} -> ['design: the model single_group and the feature design.ascending_dose_cohorts true disagree']
parallel {'design.ascending_dose_cohorts': False} -> []
sequential_cohorts {'design.ascending_dose_cohorts': False} -> []
sequential_cohorts {'design.ascending_dose_cohorts': True} -> []
crossover {'design.crossover': True, 'design.ascending_dose_cohorts': True} -> []
None {'design.ascending_dose_cohorts': True} -> []
```

R5 of the fix's tests, my own plants (plant2.py, a pytest plugin that
redefines one function in memory from its source with one text
replaced, or for f1_old with the function as `c3e4406` wrote it; the
files are not touched; one plant a run):

```
=== f1_old       (planned_arm_warnings reads every set of the event, as in c3e4406)
FAILED tests/unit/test_planned_arm_warning.py::test_a_set_no_analysis_uses_is_not_read
FAILED tests/unit/test_planned_arm_warning.py::test_an_arm_with_subjects_and_none_in_the_set_is_listed
FAILED tests/unit/test_planned_arm_warning.py::test_by_armcd_where_adsl_has_it
FAILED tests/unit/test_planned_arm_warning.py::test_an_arm_nobody_entered_and_a_kit_without_planned_arms_give_none
4 failed, 5 passed in 4.95s
=== f3_strict    (strict_failure returns False)
FAILED tests/unit/test_planned_arm_warning.py::test_strict_fails_the_build_on_a_warning_of_the_manifest[warnings2-True-True]
1 failed, 8 passed in 4.66s
=== f3_record    (build_results lists no warning in the record)
FAILED tests/unit/test_planned_arm_warning.py::test_the_results_record_each_warning_in_the_manifest
1 failed, 8 passed in 4.50s
=== f2_nolabel   (pilot_arms gives the arms read from the data no label)
FAILED tests/unit/test_kit_design.py::test_the_pilot_record_gives_the_arms_its_data_gave
FAILED tests/unit/test_separation.py::test_the_arms_of_a_study_come_from_dm_and_ex_in_the_order_of_the_dose
2 failed, 1 passed, 81 deselected in 4.98s
=== f9_both      (the cohorts rule both ways, as in c3e4406)
FAILED tests/unit/test_kit_design.py::test_a_model_and_the_features_that_agree_are_read[sequential_cohorts-features2]
FAILED tests/unit/test_kit_design.py::test_a_model_and_the_features_that_agree_are_read[crossover-features3]
2 failed, 25 passed, 21 deselected in 4.61s
=== f3_armmap    (csr_comparison passes no arm map)
FAILED tests/unit/test_arm_map.py::test_the_kit_check_passes_the_comparison_its_arm_map
1 failed, 4 passed in 2.91s
=== f3_bench     (Workbench.show builds the found arms unless told)
FAILED tests/unit/test_gen_gold.py::test_the_workbench_takes_the_planned_columns_of_its_catalog[4-True]
1 failed, 1 passed, 13 deselected in 3.03s
```

Lint, lessons, backlog, bytes:

```
$ ruff check (the 26 .py files of eb99e42..d6f194c)
All checks passed!
$ python -m specfirst.lessons
lessons: 234 rows, numbered 1 to 234
$ backlog check
standard/BACKLOG.yaml: 198 records for 40 issues; 76 open, 97 done, 25 waits
backlog: 0 problems
$ for f in $(git diff --name-only c3e4406 5b03d21); do (non-ASCII and CR bytes); done
files scanned: 26, none with a non-ASCII or CR byte
```

### The findings of pass 1, one by one

- F1, fixed. `planned_arm_warnings` takes the sets whose ID an analysis
  of the event names (`analysisSetId`) and loads ADSL's subject key and
  arm column and the columns of those sets' conditions
  (`ars.conditions`), nothing else. On the pilot's last build all three
  result sets give [] where `c3e4406` raised "dataset ADSL has no column
  ITTFL". The new test uses the real toy event with a set no analysis
  uses on a column the toy ADSL lacks, and fails on `c3e4406`'s function
  (f1_old).
- F2, fixed. The data path of `pilot_arms` gives `label` (DM.ARM), so
  the stated design and the data give the same arms again; plant
  f2_nolabel fails the test of the pilot's record and the arm test of
  test_separation. The first arm test of test_kit_design only names the
  label in its expected value (its design path gave it already).
- F3, fixed in part, as the report says. Four tests now hold the wiring
  (the manifest's `warnings` from `build_results`, `strict_failure`, the
  arm map of `csr_comparison`, the Workbench's default), each failing on
  its plant. Held by reading only, and so stated: `gen.gold.build`,
  `score.candidate` and `edit.rebuild` passing `planned_columns`, and
  the candidate's warnings. Two more lines are held by reading only and
  the report does not name them (N2).
- F4 and F5, deferred by name. `planned_values`' docstring says what it
  reads and what it does not (the grouping's own variable over the union
  of the sets; an untreated arm counts as one nobody entered; an arm
  missing from one of two sets gives no warning), as my pass-1 probes
  found; `Shown.warnings`, `Build.warnings` and the rebuild's comment say
  nothing reads them before 4d2; report item 3 and std.md's list name
  part 4d2.
- F6 and F7, deferred by name: report item 2 and std.md's list
  (`reference.columns`, the empty set, ADR-030 decision 5's headers).
- F8, fixed in the text and in D15; the verdicts stay open. Report item
  7 says the map enters `accepted.facts` of every column label and
  footnote, with the 16 labels of pass 1's probe2. test_defects'
  `Efficacy` carries `arms = build.arm_map(kit)` in both constructors,
  and `efficacy_problems` and `_compared` pass it; I read this and did
  not run D15. Whether a verdict moved is condition 2 below.
- F9, fixed one way: `ascending_dose_cohorts` true is refused under
  `parallel` or `single_group` only (probe above); sequential cohorts
  without the feature and a crossover with it are design records.
  This follows catalog@4's definition ("Several dose arms that are
  randomized together are not cohorts"); per recommendation, pending SME
  review, as the code, report and std.md say.
- F10, fixed: each item of std.md's list that 4d1 reached says what 4d1
  did and what is left for 4d2.
- F11, fixed: reference.py's docstring names `specfirst.compile.versions`;
  report item 5 names `plant_vitals.treatment_ends` and says the other
  seeds rest on the argument, not on a test.
- F12: for the base session, as before.

### New findings of pass 2

N1 (note; the report, its R5 section as filled in the worktree after
`5b03d21`): catalog-4d.md:261 says that on `c3e4406` "the
first arm test of test_kit_design" fails on the missing `label` of the
data path; the block above it shows
`test_the_pilot_record_gives_the_arms_its_data_gave` failing, and the
first arm test,
`test_the_arms_of_a_build_come_from_the_record_and_keep_an_arm_without_subjects`,
passing there. Name the test that fails.

N2 (note; F3): the list of wiring held by reading only
(catalog-4d.md:149) leaves out
cli.py:559 (`strict=args.strict`, which pass 1 named) and build.py:174
(`build` calling `strict_failure`): one line each, or one line for both.

N3 (note; condition 2): the section "The checks of part 4d1" is still
the placeholder CHECKS_OUTPUT (catalog-4d.md:163 of `5b03d21`, 278 in
the worktree), and item 3 ("shown
below") and item 7 ("below") point at it, so the pilot's clean build
and the unmoved verdicts are claims until it is filled.

### Signature of pass 2

Signed with conditions, by a fresh context, for
`d6f194c` and the merge `5b03d21` (with `c3e4406`) against main
`3096574`.

F1 and F2 are fixed, each with a test that fails first (on `c3e4406`'s
function and on my plant); the pilot's last build gives no warning and
no error; the targeted tests pass on the merge (131, and 33 with
test_gen_gold and gen-f8's test). F3 is fixed in part and stated so,
F4 to F7 and F11 are deferred to 4d2 by name, F9 holds one way as
catalog@4 defines the feature, F10 is done. The merge changes nothing
of the part but the number of its lesson.

The conditions:

1. Pass 1's condition 2: the part's gates on the fix (on `5b03d21`),
   their logs in the report in place of CHECKS_OUTPUT; for issue-43 and
   real-5b, the CSR text verdicts per output of the pilot equal to
   those of their last logs on main, or each change explained (F8); the
   pilot's build manifest without `warnings`.
2. F12: the base session confirms the text of its answers when it
   merges.

N1 to N3 are notes; N1 and N2 are a line each and best fixed with the
report's gate section.

## Pass 3: the merge of main 9354d14

- Commits reviewed: `284d4e0` (pass 2 committed), `59cc1a8` (merge of
  origin/main `5c7bef6`, gen-f8b), `7f46098` (test_score_kit names the
  arm's label; lesson 236, now 241), `07d6a1e` (documents only),
  `0e1fbea` (merge of origin/main `9354d14`: read-3b, fix-1, fix-2) and
  `e4d335f` (the report's sections "The checks of part 4d1" and "The
  merge of main `9354d14`"). The code of `e4d335f` is that of `0e1fbea`.
- Reviewer: a fresh context
- Date: 2026-12-16

### What I checked and how

- Read the whole of this file, CLAUDE.md, the report's sections from "The
  review and what changed after it" to its end, each commit above with
  `git show --stat` and its diff, `git show --remerge-diff 0e1fbea`, main's
  side (`git diff 5c7bef6 9354d14`) and the track's (`git diff 5c7bef6
  07d6a1e`) for the shared files, and at `0e1fbea`: compile/compiler.py
  (`_without_what_is_gone`, `absent_footnote`, `_add_footnotes`,
  `relative_reference`), compile/unconfirmed.py, the stamp's writers and
  every reader of `without_stamp` (`git grep`), score/candidate.py,
  edit/rebuild.py, edit/page.py, machine/build.py, machine/grid.py,
  machine/csr.py, machine/separation.py, score/parts.py, score/build.py,
  gen/gold.py, harness/task.py, cli.py, src/specfirst/gates.py, the ten
  logs `docs/reports/catalog-4d.<wp>.7f46098.gate.log`, the failing log of
  `5b03d21`, docs/reports/issue-43.md and fix-2.md (its section "Do std-2b
  and std-3 reach the changed code?"), docs/lessons.md rows 240 and 241.
  Git read with Windows git only; the worktree at `e4d335f`, `git status
  --short` empty before. Python ran under WSL from scripts in
  <user>/.../scratchpad/review4d1m (`. scripts/env.sh`, `nice -n 19`,
  `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`); no gate, build,
  hold, make test or suite; nothing read or written under build/; the
  probes write only to temporary folders under /tmp.

```
$ git show --remerge-diff 0e1fbea        (what the resolution itself changed)
docs/lessons.md: the conflict; main's rows 235 to 239 kept, the part's rows as 240 and 241
docs/reports/catalog-4d.md: "lesson 235" -> "lesson 240", "Lesson 236" -> "Lesson 241"
$ comm -12 <(git diff --name-only 5c7bef6 9354d14 | sort) <(git diff --name-only 5c7bef6 07d6a1e | sort)
docs/lessons.md
src/specfirst/cli.py
src/specfirst/harness/task.py
src/specfirst/score/candidate.py
standard/BACKLOG.yaml
tests/defects/test_defects.py
$ comm -12 (the same for 59cc1a8, merge base 3096574); git show --remerge-diff --stat 59cc1a8
docs/lessons.md
 docs/lessons.md | 5 +----
$ git diff --stat 0e1fbea e4d335f -- src tests standard scripts
(nothing)
$ git log --format='%h %s' 5c7bef6..9354d14 -- src/specfirst/harness/task.py
c1e09c4 fix-1: answer review pass 1; report, state note, review pass 1
b8dd96e fix-1: issues #59, #61, #62 and #63
```

The stamp and fix-2's footnote, in memory (probe_stamp.py: a grid with
fix-2's footnote from `compiler.absent_footnote`, through
`rebuild.stamp_grids` and through `machine.build.review_stamp` over
catalog@4 with one proposed record, `kit_cells` and `render.html`
replaced in memory; FIX2 and STAMP stand for the two texts):

```
$ python probe_stamp.py
fix-2 footnote: Not shown: Serious; Serious and related, because the SDTM AE has no AESER (Expected in SDTMIG v3.4).
is_stamp(fix-2): False | is_stamp(stamp): True
== stamp_grids 1 [Given, fix-2] reached
   footnotes: ['Given.', 'FIX2', 'STAMP']
   unconfirmed.without_stamp == parts.without_stamp: True | fix-2 kept: True | stamp last or none: True
   sep.printed equal to the unstamped grid: True | page._parts against it: []
== stamp_grids 2 [fix-2] reached
   footnotes: ['FIX2', 'STAMP']
   (the same three lines: True, True, True; True, [])
== stamp_grids 3 [Given, fix-2, stamp] reached again
   footnotes: ['Given.', 'FIX2', 'STAMP']
   (True, True, True; True, [])
== stamp_grids 4 [Given, fix-2, stamp] reached no more
   footnotes: ['Given.', 'FIX2']
   (True, True, True; True, [])
== stamp_grids 5 [Given, fix-2] not reached
   footnotes: ['Given.', 'FIX2']
   (True, True, True; True, [])
== machine.build.review_stamp over catalog@4, [Given, fix-2]
   listed: [('decision', 'tfl.ae.summary.rows')]
   footnotes: ['Given.', 'FIX2', 'STAMP']
```

The same on the real compile path (probe_e2e.py: the kit of
tests/unit/test_ae_column_gaps.py, seed unit-ae-gaps, kit 4, no R, in a
temporary folder; the scorer's machine builds the AE summary with every
row, on the visible SDTM and on it without AE.AESER; the slice's machine
is catalog@3 and stamps nothing, so `rebuild.stamp_grids` is called by
the probe with every cell of Out_AESUM reached):

```
$ python probe_e2e.py
catalog of the machine: 3 | build_reviewed: False
full ok: True | without AESER ok: True
footnotes, full: []
footnotes, without AESER: ['Not shown: Serious adverse event; Serious related adverse event, because the SDTM AE has no AESER (Expected in SDTMIG v3.4).']
warnings, without AESER: ['ADAE.AESER is left out: the SDTM AE has no AESER (Expected in SDTMIG v3.4)', 'Out_AESUM: 2 analyses are left out, the rows Serious adverse event; Serious related adverse event: the SDTM AE has no AESER (Expected in SDTMIG v3.4)']
== after rebuild.stamp_grids (every cell reached):
     Not shown: Serious adverse event; Serious related adverse event, because the SDTM AE has no AESER (Expected in SDTMIG v3.4).
    STAMP Unconfirmed decisions (1): tfl.ae.summary.rows.
unconfirmed.without_stamp == the compile's footnotes: True
parts.without_stamp == the compile's footnotes: True
score part footnotes, unstamped gold against stamped candidate: identical
sep.printed equal: True
page._parts: []
exit 0 in 113 s
```

Lint, lessons, backlog, bytes and the targeted tests, on `e4d335f`
(p3.sh; the 39 .py and 105 files of `git diff --name-only 5b03d21
e4d335f`):

```
$ ruff check --no-cache (the 39 .py files)
All checks passed!
$ python -m specfirst.lessons
lessons: 241 rows, numbered 1 to 241
$ specfirst.compile.gate.backlog_check
standard/BACKLOG.yaml: 199 records for 40 issues; 76 open, 98 done, 25 waits
backlog: 0 problems
$ (byte scan of the 105 files)
files: 105, with a byte outside tab, LF and 0x20-0x7E: 0
$ pytest tests/unit/test_unconfirmed.py tests/unit/test_records_v2_readers.py tests/unit/test_planned_arm_warning.py tests/unit/test_arm_map.py
45 passed in 135.20s (0:02:15)
```

The gate logs (Git Bash, per log: its first line, its GATE line, the
count of `-- PASS` and `-- FAIL` lines, the unit suite's count):

```
catalog-4c 7f46098b8e54... (clean)  PASS  20 PASS 0 FAIL  4369 passed, 109 deselected
gen-2a     7f46098b8e54... (clean)  PASS  13 PASS 0 FAIL  4369 passed, 109 deselected
issue-43   7f46098b8e54... (clean)  PASS  15 PASS 0 FAIL  4369 passed, 109 deselected
read-1a    7f46098b8e54... (clean)  PASS  14 PASS 0 FAIL  4369 passed, 109 deselected
read-2a    7f46098b8e54... (clean)  PASS  19 PASS 0 FAIL  4369 passed, 109 deselected
real-3     7f46098b8e54... (clean)  PASS  19 PASS 0 FAIL  4369 passed, 109 deselected
real-5b    7f46098b8e54... (clean)  PASS  19 PASS 0 FAIL  4369 passed, 109 deselected
std-2a     7f46098b8e54... (clean)  PASS  11 PASS 0 FAIL  4369 passed, 109 deselected
std-2b     7f46098b8e54... (clean)  PASS   9 PASS 0 FAIL  4369 passed, 109 deselected
std-3      7f46098b8e54... (clean)  PASS  10 PASS 0 FAIL  4369 passed, 109 deselected
$ (docs/reports/catalog-4d.catalog-4c.5b03d21.gate.log)
FAILED tests/unit/test_score_kit.py::test_a_kit_is_read_as_a_case - assert False
1 failed, 4361 passed, 109 deselected in 3924.03s (1:05:24)
-- FAIL unit tests (3925.9 s)      (19 PASS)
GATE catalog-4c: FAIL
$ grep -c -i warning docs/reports/catalog-4d.*.7f46098.gate.log
(0 in each but std-3: 2)
```

The report's commands of the CSR text verdicts, run again as written
(outputs in the scratch folder):

```
  21 v_main.txt
  21 v_real5b.txt
  42 v_issue43.txt
  84 total
v_real5b: IDENTICAL
v_i43a: IDENTICAL
v_i43b: IDENTICAL
$ git grep -l -E '^grid .* texts \(titles' 9354d14 -- docs/reports
docs/reports/issue-43.md
$ git merge-base --is-ancestor 34eda90 3603a84 || echo no   (catalog-4a's real-5b log on main)
no
```

The ties of the warning's inputs to the gates' builds:

```
real-5b log:220, real-3 log:220, issue-43 log:161: same cc7e238ce918a8a7 gold/data/adam/adsl.parquet
git show 7f46098:kits/cdiscpilot01/gold/events/efficacy-adas.json | sha256sum -> 9bd4cd46fdde689a
git show 7f46098:kits/cdiscpilot01/gold/events/efficacy-cibic.json | sha256sum -> ebb5d5418a33a21b
kits/cdiscpilot01/kit.yaml:380 (gold/spec/ars/common-safety-displays.json): sha256: 90358dd60d687332...
real-5b log:211: same 1e5a83d273e4504a gold/ars/efficacy-adas.json
```

### The compile path and the stamp

- Where fix-2's footnote is made: only in the compile,
  `_without_what_is_gone` (compiler.py:1102-1114), into the ARS output's
  Footnote section (`_add_footnotes`, after the template's footnotes) and
  into the layout's own `footnotes` when it has a list. Its text always
  begins "Not shown: " (`absent_footnote`, compiler.py:1127), so
  `unconfirmed.is_stamp` (startswith "Unconfirmed decisions (") is false
  for it, whatever the labels.
- Where the stamp is made: only on grids, after they are built, by two
  writers: machine/build.py:261-262 (`review_stamp`, a kit of real data)
  and edit/rebuild.py:1389-1390 (`stamp_grids`, called by
  `Machine.stamp`, candidate.py:569, by `with_reach`, candidate.py:196,
  and by the Rebuilder through `machine.stamp`, rebuild.py:422). Both
  write `[*without_stamp(footnotes), stamp]`. Nothing writes a grid's
  footnotes after them (`git grep` of footnote writes under src/: the
  compiler's line 1114, gen/display.py:241 when a grid is made, the
  planted footnote of score/defects.py:442, a hook on the compiled files,
  and the two writers).
- So fix-2's footnote is in the grid before any stamp, and the stamp is
  put after it. `without_stamp` takes off a last stamp only, so it never
  takes fix-2's footnote, and a stamp no longer reached goes while fix-2's
  stays (probe cases 3 and 4). machine.build never compiles (no call of
  the compiler there): a real kit's grids come from its layouts, so fix-2's
  footnote never reaches `review_stamp`; the probe shows that writer keeps
  it in front all the same.
- The comparisons: score/build.py:405-407 (`parts.without_stamp`, the
  same rule), machine/csr.py:748, machine/grid.py:801,
  separation.printed (rebuild's `cell_changes` and P4) and edit/page.py:278
  all read `unconfirmed.without_stamp`. Each reads fix-2's footnote as a
  footnote of the table and the last stamp as no footnote; the probes show
  equal printed grids, an empty page difference and a score part
  `identical` between an unstamped and a stamped grid with fix-2's
  footnote.
- On the gated builds the two never meet: the slice is catalog@3 and
  stamps nothing, and fix-2's report shows no "Not shown" footnote on the
  pilot or sep01 for any edit of std-2b or std-3.
- One thing on that path is wrong, from the part and not from the merge:
  the Rebuilder does not collect the planned-arm warnings that the full
  build collects (P3-1).

### The files both sides changed

- cli.py: both hunks are there and apart: `build --strict` (cli.py:95) and
  `strict=args.strict` in `main()` (567-568); compile's `--sdtm-columns`
  (238), its use in `_compile` (388-392) and the printed warnings (402).
- harness/task.py: the part's `RECORD_SCHEMAS` (V0, V1, V2; task.py:86-87)
  feeds `ALLOWED` and `OWN` (93-97); main's `build` (fix-1, issue #59)
  copies into a folder of its own and puts it in place under a lock
  (`_place`, `build_lock`, `_copy_listed`) and still copies the one schema
  `record_schema_path(catalog)` names (574); `render` reads
  `recordsmod.split` (619). Consistent. No test builds a task folder over
  catalog@4 (the v2 task test calls `render` only), as before the merge.
- score/candidate.py: main changed the module docstring only (fix-2's
  footnote); the part's `Build.warnings` comment and the call of
  `resolve_groupings` with `planned_columns` and `built.warnings`
  (617-619). `built.warnings` is a copy of the compile's list (530), so
  the planned-arm lines never enter the cached `Compiled`.
- tests/defects/test_defects.py: main's `import r_engine` and
  `r_engine.missing()` in the `pilot` fixture (104, 198-199), the part's
  `Efficacy.arms` and its four uses (992, 1014, 1052, 1337, 2004). Not run
  by me (evidence; it builds the pilot).
- standard/BACKLOG.yaml: fix-2's i25.sdtm-columns (done) and
  i25.gen-sdtm-columns (open), the part's i43.arm-map, i35.one-stamp-rule
  and i42.planned-arms; the check gives 0 problems (199 records, one more
  than at pass 2: fix-2's split).

### The gates run again and kept

The rule: a gate that reads a file both sides changed runs again. By
src/specfirst/gates.py at `0e1fbea`:

- Run again, reasons hold: catalog-4c has the check backlog
  (`std1.backlog_check`); read-2a's checks kit, task and arm R build task
  folders; real-3, real-5b and issue-43 have the check planted defects on
  tests/defects (`_defects_3`, `_defects_5b`, `ISSUE43_DEFECTS`).
- Kept, the checks other than "unit tests": std-2b (rebuild.main on
  cdiscpilot01 and sep01 called in Python; tests/rebuild), std-3 (the
  edit demo through `specfirst edit`, random edits, tests/edit), std-2a
  (kit assemble, by result, build, decisions, tests/byresult), read-1a
  (`score.gate` functions, tests/score) and gen-2a (registry,
  tests/methods, tests/pilot, `gen.gate2`). None runs tests/defects; no
  module they import imports harness.task (`git grep` of its importers:
  harness/*, exam/sealgate.py, score/rounds.py, roundcheck.py,
  roundgate.py, none on those paths) or reads compile/backlog.py; the
  edit loop only names BACKLOG.yaml in text. They read candidate.py
  (main: a docstring) and some cli.py (main: the compile command only).
  For these checks the reasons hold.
- The check "unit tests" of each kept gate does read the shared files:
  the whole suite builds task folders through `task.build` (test_harness,
  test_api, test_harness_pilot, test_m1_notes, test_rounds), reads
  BACKLOG.yaml through compile.backlog (test_catalog4, test_versions,
  test_m1_refusals, test_reproduce) and runs cli.py; test_defects is
  marked evidence and is among the 109 deselected. So the report's "None
  of their checks runs tests/defects, builds a task folder or reads
  standard/BACKLOG.yaml" (catalog-4d.md:677-678) does not hold for that
  check, as lesson 241 itself says of every gate. It is the same command
  on the same tree in each of the five gates run again, so the kept gates
  stand on their result (P3-2).
- "Main's side, compiler.py with it, was gated before it landed"
  (catalog-4d.md:683): fix-2 ran read-1a, read-2a, read-2b, exam-1 and
  std-2d; for std-2b and std-3 its report shows by a probe that they do
  not reach the new branch, not a gate run. That is enough for the rule,
  which asks nothing of main's side alone.

### Pass 2's conditions and notes

- Condition 1, met on `7f46098`: the ten gates pass on clean clones of
  `7f46098`, the logs committed and the report's blocks equal to them
  (above). The text verdicts of real-5b and issue-43 (both copies) equal
  issue-43.md lines 78 to 98, line for line; that is main's last record of
  them (no gate log on main holds those lines; catalog-4a's real-5b log
  on main is not after `34eda90`). issue-43's check texts holds the counts
  to `TEXTS` (gates.py:826-832), which no side changed, and passes (its
  log, lines 430 to 437). The pilot's manifest without `warnings`: shown
  by the report's probe on the worktree's older build, tied by hash to the
  gates' inputs (ADSL, the two efficacy events, the pinned safety event;
  the ties checked above); I did not run that probe (it reads build/).
  `build_results` writes `warnings` only when there is one.
- Condition 2 (F12): for the base session, as before.
- N1, fixed (catalog-4d.md:282-286 names
  test_the_pilot_record_gives_the_arms_its_data_gave and says the first
  arm test reads the stated design). N2, fixed (152-153: `specfirst build`
  passing `strict=args.strict`, and `build` calling `strict_failure`).
  N3, fixed (the section "The checks of part 4d1").
- The test fix `7f46098`: `gen.gold.arms_of` at `0e1fbea` gives exactly
  code, dose, names and label, with label the arm's description, which is
  always among its names (gold.py:129-134); score.kit's case takes its
  arms from it (score/kit.py:209). The new assertions are right; the
  second holds by construction today and guards a change. No test holds
  the old shape any more (`git grep` of `"code", "dose", "names"` under
  tests/: that one line). Lesson 241 says what happened and the grep that
  finds the gates that read a test file.

### Findings of pass 3

P3-1 (should fix; latent until the slice moves to catalog@4):
src/specfirst/edit/rebuild.py:513-514. The Rebuilder calls
`resolve_groupings` without `built.warnings`, while the scorer's build
passes them (score/candidate.py:617-619). Over catalog@4 an edited
vector whose build has a planned arm with subjects and none in a set gets
the warning in the full build and not in the rebuild; `rebuild.same`
compares the warnings (rebuild.py:777-779), so `rebuild --full` and
`edit --full` fail with "the rebuild and the full build: warnings:
differ" (rebuild.py:935), which std-2b and std-3 would show after 4d2;
without `--full` the diff lists them as gone (rebuild.py:867-868). The
comment "the rebuild makes them in full" (rebuild.py:860-862) and "nothing
reads it" (gen/gold.py:249-250, docs/state/std.md:606-607) are not true
of `Build.warnings`, which the rebuild compares and reports. Found by
reading (no catalog@4 study to build); present since `c3e4406`. Fix: pass
`built.warnings` there, with a test that fails first, or name it in
std.md's list for 4d2 and correct the three texts.

P3-2 (should fix; the report): docs/reports/catalog-4d.md:677-678. The
reason for keeping std-2b, gen-2a, std-2a, read-1a and std-3 says none of
their checks builds a task folder or reads standard/BACKLOG.yaml; their
check "unit tests" does both and runs cli.py (above). Say that this check
is the one the five gates run again on `0e1fbea` run, so the kept gates
stand when those pass.

P3-3 (note; the report): docs/reports/catalog-4d.md:626-628 and 641-643.
Main's side of harness/task.py is fix-1's (issue #59, `b8dd96e`,
`c1e09c4`), not read-3b's; it adds `manifest_problems`, `build_lock`,
`_files_of`, `_place` and `_copy_listed` and rewrites `build`, while
`manifest` and `_copy` are unchanged. Main's side of cli.py also prints
the compile's warnings. The stamp has two writers, not three:
candidate.py:561 is `Machine.stamp`, a caller of `stamp_grids` like
`with_reach` (candidate.py:196); and machine/build.py's grids never carry
fix-2's footnote, since that build does not compile.

### Signature of pass 3

Signed with conditions, by a fresh context, for the merge `0e1fbea`
(with `59cc1a8`, `7f46098`, `07d6a1e` and the report's `e4d335f`)
against main `9354d14`.

The merge's resolution changed lessons and two references of the report
only; the five files both sides changed keep both sides' hunks and agree.
On the compile path fix-2's footnote is made before any grid and the
stamp after, by writers that keep it and put the stamp last; no
comparison reads one as the other (probes, in memory and on the real
compile path). The ten gates of the part pass on `7f46098`, the text
verdicts equal main's, the test fix is right for `arms_of`, and pass 2's
notes are done. The kept gates' reasons hold for their own checks; the
check "unit tests" stands on the five gates' run of it.

The conditions:

1. The five gates on clean clones of `0e1fbea` (catalog-4c, read-2a,
   real-3, real-5b, issue-43) pass, their logs and blocks in the report;
   for real-5b and issue-43 the text verdicts again equal issue-43.md's
   (the same awk and diff). They were running when I reviewed.
2. CI (pushcheck and checks) on the merged tip passes.
3. P3-1 fixed with a test, or named in std.md's list for 4d2 with its
   three texts corrected; P3-2's sentence in the report.
4. F12: the base session confirms the text of its answers when it
   merges.

P3-3 is a note; fix it with P3-2 where it is cheap.

## Pass 4: part 4d1b (review P3-1 fixed)

- Commits reviewed: `2caebc8` (tests/unit/test_rebuild_warnings.py only,
  the test first) and `3a4e709` (the fix in edit/rebuild.py and the
  comments of rebuild.py's `diff` and gen/gold.py's `planned_values`), on
  track/catalog4 over main `00e3bb2`.
- Reviewer: a fresh context
- Date: 2026-12-16

### What I checked and how

- Read CLAUDE.md, P3-1 and the signature of pass 3 above, the report's
  P3-1 paragraph (docs/reports/catalog-4d.md:179-195) and its section
  "Open points (for the base session)", std.md's lines on 4d1b
  (docs/state/std.md:600-622 and 698-703), `git show --stat` and the diff
  of both commits, and at `3a4e709`: edit/rebuild.py (`Rebuilder`,
  `same`, `diff`, `problems`, `lines`, `edit_builds`, `old_build`,
  `study`), score/candidate.py (`Build`, `Machine.compile`, `build`,
  `_build`, `_tables`, `with_reach`), gen/gold.py (`planned_columns`,
  `planned_values`, `resolve_groupings`, `show`), gen/separate.py
  (`Mutation`, `own_matrix`), gen/sep01.py, edit/loop.py (`_catalog`),
  machine/separation.py (`changes`), score/scorer.py, harness/units.py,
  and in src/specfirst/gates.py the gates std-2b, std-3, std-2d and
  catalog-4c (`_catalog4`) with their check functions. Searched inside
  the checkout for every caller of `Rebuilder`, `resolve_groupings` and
  `planned_values`, every writer and reader of `Build.warnings`, and every
  text under src/, tests/, std.md and the report that names P3-1, 4d1b or
  part 4d2.
- Git read with Windows git only; the worktree at `3a4e709`, `git status
  --short` empty. Python ran under WSL (`. scripts/env.sh`, `nice -n 19`,
  `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`): the light test,
  then the new test file under three mutants of the fix, made by a pytest
  plugin in <user>/.../scratchpad/p4_mutant.py that replaces, in memory,
  `resolve_groupings` in edit/rebuild.py's own reference `kitgold` only
  (the full build calls the real one). `revert` drops the warnings
  argument (the code before the fix), `double` appends the planned arms'
  warnings twice, `front` puts them before the compile's. No gate, build,
  hold or suite; nothing read or written under build/.

```
$ git diff --stat 00e3bb2 3a4e709                         (bars cut)
 src/specfirst/edit/rebuild.py       | 10 +++--
 src/specfirst/gen/gold.py           | 10 ++---
 tests/unit/test_rebuild_warnings.py | 81 +++
$ git show --stat 2caebc8
 tests/unit/test_rebuild_warnings.py | 81 +++
$ pytest -q tests/unit/test_rebuild_warnings.py tests/unit/test_rebuild.py
32 passed in 14.91s                                         (at 3a4e709)
$ MUTANT=revert pytest -p p4_mutant -q tests/unit/test_rebuild_warnings.py
FAILED ...::test_the_rebuild_is_the_full_build_with_the_warning
FAILED ...::test_without_the_full_build_no_warning_is_gone
FAILED ...::test_a_warning_that_changes_is_listed_gone_and_new
3 failed, 1 passed in 18.11s
$ MUTANT=double (the same command)
FAILED ...::test_the_rebuild_is_the_full_build_with_the_warning
FAILED ...::test_a_warning_that_changes_is_listed_gone_and_new
2 failed, 2 passed in 16.93s
$ MUTANT=front (the same command)
4 passed in 14.34s
```

The author's run at `2caebc8` fails the same three tests as `revert`, at
the test's lines 63 (`[] == [W]`), 72 (`'before': [W]`) and 79 (`the
rebuild and the full build: warnings: differ`), `3 failed, 1 passed`. The
author's passing run was made on the working tree before the commit (its
header shows `2caebc8` with rebuild.py and gold.py modified); mine at
`3a4e709` stands for it.

1. The fix. rebuild.py:513-517 is the full build's call
   (candidate.py:617-619) with the same arguments: the ARS of one cached
   compile (rebuild.py:385 and candidate.py:515-516 give `Machine.compile`
   the same records and SDTM columns, candidate.py:456-465), tables made
   the same way (`_engine_tables`, rebuild.py:346-357, and
   candidate.py:607-615), the layouts, the arms of the edited vector
   (rebuild.py:1292 and 1294; separate.py:220 and 221), `planned_columns`
   of the same catalog, and a list that starts as a copy of the compile's
   warnings (rebuild.py:404, candidate.py:530). So content and order are
   the full build's whenever the ADaM the rebuild hands to `_tables` is
   the full build's, which `same` holds byte for byte under `--full`
   (rebuild.py:791-799); a prediction that misses a dataset can carry the
   warnings with it, and only `--full` sees that, as for every other part
   of the build (rebuild.py:57-58).
2. Fresh per build. `Rebuilder.rebuild` makes a new `Build` on each call
   (rebuild.py:382-383) and copies the compile's list (rebuild.py:404), so
   the cached compile is never extended; `_tables` runs once per rebuild
   (rebuild.py:419), and `resolve_groupings` extends only the list it is
   given (gold.py:320-323). The old build, cached by the machine
   (candidate.py:502-510; `old_build`, rebuild.py:1436-1440), is only
   read: `old_listed` passes no list (rebuild.py:494-496). The full build
   of `--full` (rebuild.py:1294) is its own `Build` with its own copy
   (candidate.py:514 and 530), extended once when it is made; asked again
   the machine returns the cached object without running `_tables`.
   gen.separate's `Mutation` keeps one Rebuilder for every value
   (separate.py:212 and 220), and each rebuild still has its own Build.
   The edit loop builds the old vector anew in each command
   (loop.py:813-815). Nothing appends to a list another build holds.
   (`with_reach`, candidate.py:193, shares `warnings` with the cached build
   through `replace`; nothing appends to either afterwards, and 4d1b does
   not touch it.)
3. Other paths. `Build.warnings` is written only at candidate.py:530 and
   619 and rebuild.py:404 and 517, and read only by `same`
   (rebuild.py:780-782), `diff` (rebuild.py:871-872) and `lines`
   (rebuild.py:982-984); `separation.changes` (machine/separation.py:232)
   does not read it, so std-2d's matrix cannot move with it. The other
   callers of `resolve_groupings` are `old_listed` (no list, which is
   right: the old build's warnings are its full build's), `gen.gold.show`
   (its own `Shown.warnings`, gold.py:411-412, compared with no rebuild)
   and tests. When `resolve_groupings` raises after extending the list for
   an earlier grouping, both builds fail alike with the same partial list,
   and `diff` stops before the warnings (rebuild.py:842-846). I found no
   other way for the rebuild's warnings to differ from the full build's.
4. Catalog@3. `planned_columns` is false below version 4
   (gold.py:223-228), so `planned_values` is not called and
   `warnings.extend` is not reached (gold.py:320-323): the list the rebuild
   now passes stays the compile's copy, as before. Its only readers are
   the three above, which no kit, task, kept run or score reads; the
   scorer builds with `Machine.build` (scorer.py:253, candidate.py:502),
   not the Rebuilder. gen/gold.py changes a docstring only; the unit hashes
   cover compile/ and machine/ (harness/units.py:67-69), and `GENERATOR`
   is not touched. The slice's kits, tasks, kept runs and scores do not
   move.
5. The test (R5). It holds both faces of the defect: the loud one
   (test_rebuild_warnings.py:59-66: the rebuild's warnings are the full
   build's, `made["full"]` and `problems` empty) and the quiet one (69-72:
   without the full build the referee is the rebuild and no warning is
   listed as gone); 75-81 adds an edit that changes the warning's text
   (Grp_TRT01A to Grp_TRT01P), held with `--full`. 55-56 is the premise
   (the old build has exactly that one warning) and passes on both sides.
   The test commit fails for the right reason (above). The fixture is
   sound for what it plants: with L4 dosed as randomized no subject of the
   safety set has High Dose as actual treatment, and without an EX record
   H1 and H2 have no treatment start and leave the safety set while ADSL
   keeps them; 55-56 shows the build makes exactly the one warning. DM
   still gives H1 and H2 an ACTARM and RFXSTDTC without EX, which a real
   study would not; for a unit test of the warning that is fine.
6. The texts. rebuild.py:513-514 and 863-866 are true now. gold.py:249-254
   is true in substance with one loose clause (P4-2). The others: P4-3 to
   P4-5.
7. The gates. P4-6.

### Findings of pass 4

P4-1 (note; the test's reach): tests/unit/test_rebuild_warnings.py:56.
The fixture has no compile warning (the premise asserts the old build's
list is exactly the planned arm's), so the order of the two kinds in
`Build.warnings`, which `same` compares as one list (rebuild.py:780-782),
is not held: the mutant `front`, which puts the planned arms' warnings
before the compile's, passes all four tests. On a study whose SDTM lacks a
variable the specs read and that has such an arm, that wrong fix would
fail `rebuild --full` with "warnings: differ". The fix as committed keeps
the full build's order (rebuild.py:404 then 515-517, as candidate.py:530
then 617-619). A duplicate (`double`) is caught by 59-66 and 75-81, not by
69-72 alone (`diff` reads membership, rebuild.py:871-872). Not blocking; a
case with a compile warning as well would hold the order (4d2 or later).

P4-2 (note; text): src/specfirst/gen/gold.py:250-253. "so does the
rebuild (...), which compares its own with the full build's and lists
those gone and new": the rebuild is compared with the full build only
under `--full` (`same`), and the warnings gone and new are listed against
the old build (`diff`, rebuild.py:871-872: old against the full build
when there is one, else the rebuild). "passes them here": `_tables`
passes the list to `resolve_groupings`, which extends it with what this
function returns (gold.py:320-323). Say so with the next code commit.

P4-3 (note; text, before 4d1b): src/specfirst/edit/rebuild.py:53-54. The
module docstring says the diff names "the compile's warnings"; since 4d1
it names the build's (the compile's and, over catalog@4, the planned
arms'), and from 4d1b the rebuild makes both. Lines 55-57 list what
`same` compares without pending and warnings (its own docstring,
rebuild.py:767-770, has them). With the next code commit.

P4-4 (note; text): tests/unit/test_rebuild_warnings.py:7-8. "`rebuild
--full` and `edit --full` of any edit of such a build refused": the loud
refusal needed the edited vector's build to have the warning; an edit
after which the planned arm has subjects in the set gives none in either
build, and `same` agreed. The quiet "gone" did reach every edit of such a
build. Before 4d2 neither command reaches a study over catalog@4
(docs/state/std.md:743-744; `rebuild sep01` takes the default pair); the
test drives `edit_builds` and `run_edit`, which both commands call
(rebuild.py:1275-1301, loop.py:813-815), which is the right level. The
commit message of `2caebc8` says the same and stays as it is.

P4-5 (should fix; condition 4): what still says the fix is to come, for
the update after the gates:
- docs/state/std.md:611-622: "Part 4d1b ... makes the rebuild's
  `_tables` ... pass", "Without it, over catalog@4 ..." in the future and
  conditional: say it is done in `3a4e709`, the test first in `2caebc8`,
  with the gates' results.
- docs/state/std.md:698-703: the 4d1b entry: its status (gates, this
  pass, CI).
- docs/reports/catalog-4d.md:893-914 (Open points): "fixed in part 4d1b
  ... because the rebuild's `_tables` does not pass" in the present:
  move it to a section on part 4d1b with the commands and outputs (R8) of
  the failing run at `2caebc8` and the passing one at `3a4e709`, the gate
  logs and CI.
- docs/reports/catalog-4d.md:72-74: "the reader's build's `warnings`),
  where nothing reads it yet": `Build.warnings` is read by the rebuild's
  `same` and `diff` (already in 4d1), and from 4d1b the rebuild makes the
  planned arms' too.
- docs/reports/catalog-4d.md:179-187 is pass 3's history and may stay,
  with a pointer to the 4d1b section.
No other text under src/ or tests/ says the rebuild lacks these warnings
or that the fix waits for 4d2: gold.py:367-368 is about `Shown.warnings`
of gen.gold.show, still read by nothing, and true.

P4-6 (note; the gates): the list is complete. The Rebuilder is called only
from edit.rebuild's `edit_builds` (rebuild.py:1290), behind `rebuild.main`
and the edit loop (loop.py:814): std-2b's checks "rebuild", "rebuild
again" and tests/rebuild (gates.py:1211-1248) and std-3's three edits, P1
of the loop, random edits and tests/edit (gates.py:1263-1356); and from
gen.separate's `Mutation` with `rebuilt` (separate.py:211-220): std-2d's
matrix (gates.py:1372; its check "reproducible" builds in full,
gates.py:1417). The builds of read-1a, read-2a, gen-2a and issue-43 go
through `Machine.build` (scorer.py:253, candidate.py:502-510), not the
Rebuilder, and gold.py's change is a docstring outside every unit hash.
All four gates run the version-3 pair, where the new argument changes
nothing (item 4): they show that nothing moved, and the new path over
catalog@4 is held by the new unit test alone. It stays so after 4d2:
neither the pilot (docs/reports/catalog-4d.md:87-88) nor SEP01's own data
(L4 is High Dose by actual treatment) has such a warning. Worth a line in
4d2's gate list.

### Signature of pass 4

Signed with conditions, by a fresh context, for `3a4e709` (with the test
commit `2caebc8`) against main `00e3bb2`.

The fix is the full build's call with the same inputs and a fresh list per
build, so the rebuild's warnings are the full build's in content and order
whenever its ADaM is; nothing is shared or cached that an append could
duplicate or leak. On the version-3 pair it changes nothing. The test
fails without the fix for the defect itself, loud and quiet, and passes
with it (32 passed with test_rebuild.py at `3a4e709`).

The conditions:

1. std-2b, std-3, std-2d and catalog-4c pass on clean clones of
   `3a4e709`; they were running when I reviewed.
2. The whole unit suite under SPECFIRST_STRICT=1 passes.
3. CI (pushcheck and checks) on the pushed tip passes.
4. P4-5: std.md and the report say the fix is done, with the runs and
   gates.

P4-1 to P4-4 and P4-6 are notes; P4-2 and P4-3 can go with the next code
commit (4d2), so that no gate has to run again for them.

## Pass 5: part 4d2 (the move)

- Commits reviewed: the 19 commits `7e8b40e..d4fd33fe` on track/catalog4
  (`44ebbe09` to `06487cea`, the switch `2cc51455`, the merge of main
  `e10378c1`, `8b32046f`, the kept dry run `7adfcbf9` and the report
  `d4fd33fe`), read as `git diff 7e8b40e d4fd33fe`, not the working tree.
  The merge of main `4650757e` and `516ba895` on top: one line below.
- Reviewer: a fresh context
- Date: 2026-12-17

### What I checked and how

- Read the report's section "Part 4d2: the move"
  (docs/reports/catalog-4d.md:1110-1636), std.md's item "4d2, the move"
  (docs/state/std.md:713-931), ADR-025's amendment and ADR-030's decision
  7 addition, and every changed file under src/, tests/, kits/,
  skills/, .claude/ and scripts/, with the callers of what changed
  (gen.gold `planned_arm_warnings`/`stamped`, machine.build `arm_warnings`,
  gen.documents `ambiguous_asks`/`design_record`, score.kit
  `stated_design`/`features_of`, score.scorer `control_records`,
  gen.plant_design, gen.plant_socpt/reference_socpt, gen.reference,
  machine.byresult, harness.task/oracle/knowledge/runs, gates.py).
- Git with Windows git, reads only. Python under WSL in `git archive`
  copies of my own (<user>/.../scratchpad/review4d2/tree = `d4fd33fe`,
  main = `7e8b40e`, c2cc = `2cc51455`), `SPECFIRST_ROOT` set to the copy,
  `nice -n 19`, `-p no:cacheprovider`. No slot was taken after the base
  session asked; no build, gate or pilot build ran.

```text
$ pytest test_default_pair_v4 test_gen_v3 test_gen_reaches \
    test_gen_design_plant test_core_reader test_records_v2_readers \
    test_pilot_v4 test_gates test_gen_v4 test_gen_ask_ambiguous \
    test_gen_arm_warnings test_rebuild_warnings test_gen_design_record \
    test_gen_socpt_v4                              # tree (d4fd33fe)
148 passed in 87.96s
$ pytest test_m1_notes test_versions test_records test_safety_records \
    test_review_loaders test_pending test_kit test_score_hand ...
  stopped by me at 147 of 316 after 6 minutes (over the light limit):
  the first 79 (six files) passed; test_kit 41 passed, 1 failed:
  test_the_repository_tracks_no_study_data - RuntimeError: git ls-files
  failed in .../review4d2/tree: fatal: not a git repository   (my copy
  has no .git: the place, not the commit); test_score_hand 26 of 53
  passed when stopped. Not run by me: the rest of test_score_hand,
  test_gen_scopes, test_gen_probes, test_gen_with_dose, test_gen_reference.
$ pytest tests/unit/test_gen_design_plant.py   # c2cc: 2cc51455, the
                                               # tip's test file copied in
FAILED ...::test_a_design_that_doses_in_one_record_has_the_plant_too
  - assert (0 == 2)
1 failed, 6 passed
$ pytest test_gen_gold.py test_gen_reference.py  # main, tip's files in
FAILED test_gen_gold.py::test_the_kit_writers_record_carries_the_warning
  - assert [] == ["grouping 'Grp_TRT01P': the planned arm PBO has
    subjects in ADSL and none in the analysis set AnalysisSet_EFF: a
    column with a count of 0"]
FAILED test_gen_reference.py::test_from_catalog_4_every_planned_arm_has_a_column
  - TypeError: table() takes 3 positional arguments but 4 were given
$ specfirst pushcheck commits 7e8b40e..d4fd33fe
pushcheck: 7e8b40e..d4fd33fe: 19 commits, 173 files, 6906 lines
scanned; 0 findings                                    (exit 0)
$ python - <the 134 changed text files>   # a check: non-ASCII bytes, CR
0 problems
$ git grep -n <user> d4fd33fe                          # the account name
(nothing)
```

Item by item, against the brief:

1. The base session's rulings, as applied.
   - Pilot (ruling (a)): kits/cdiscpilot01 safety.jsonl and efficacy.jsonl
     hold 75 records, 28 with `review` = {state: proposed, by:
     clinical-sme, point: SME-n}, each point's heading naming the record's
     ID in backticks (scratchpad pilotrev.py; test_pilot_v4.py:48-65); the
     other 47 carry none. No reviews.log.jsonl (test_pilot_v4.py:66 and
     `git show d4fd33fe:kits/cdiscpilot01/gold/decisions/` lists none).
     The rule that picks the 28: P5-2.
   - Ruling (b): the record pop.adsl.subjects = exclude_screen_failures,
     source none, evidence adsl_v1.yaml, review SME-60;
     tests/separation/test_pilot_adsl.py (A1-adsl) holds the chain's ADSL
     to the reference's 254 USUBJIDs, fewer than DM's 306, and its plant
     all_dm gives 306. open-default@4 untouched.
   - By result: machine/byresult.py parses the closed section `rows`
     (byresult.py:225-233, 317), `rows_problems` (:587) refuses the four
     cases, all four planted in tests/byresult `B10-rows`, which
     gates.py:1176 requires; `lines()` prints `  rows: 1
     (pop.adsl.subjects)` from kits/cdiscpilot01/gold/sockets.yaml:96.
     gates.py:1182 `BYRESULT_COUNTS = (("adam_covered", 17),
     ("adam_not_covered", 0), ("rows", 1))`, checked by `_by_result`
     (:1185-1207) in std-2a (:1965) and std-2d (:2031), which fails with
     "<name> <found>, not <want>"; tests/unit/test_gates.py has cases with
     adam_covered 18 and rows 0, and rows 0, each failing. A1-adsl is in
     `SEPARATION_DEFECTS` (:1389), required by std-2d's junit ids.
2. test_gen_reaches.py is main's check again, byte for byte at its
   assertion (`assert reaches.problems(catalog) == []`). test_gen_v3.py is
   not: P5-1. test_default_pair_v4.py pins the pair and REACHES/REACHES_M1.
3. `git diff --stat 7e8b40e d4fd33fe -- standard/` changes only
   standard/BACKLOG.yaml (i35.generator-stamp done; four i36/i42 items
   new); no frozen version folder and no schema changed. PLAN.md section
   11.3 changes in `df8cce63` with the words of ADR-030's amendment of
   2026-12-14 (already on main), with NO_ANSWER (harness/oracle.py) and
   ORACLE_RULE (gen/documents.py) in the same commit, as the amendment's
   point 4 asks. CLAUDE.md is not in the diff; the report's two
   replacement lines still match their anchors at `4650757e`.
4. gen/__init__.py: GENERATOR = GENERATOR_M1 = "catalog-4d2.1". A slice kit
   of version 3 (gen-2a's kit 4, without R, the default forced to
   catalog@3; scratchpad v3kit.py) written by main and by the tip: the
   same files; beyond the generator strings and the file hashes only
   gold/oracle.yaml's rule differs; the 26 Parquet files hold the same
   data. The plant: the ten kits of gen-2a's seed at `2cc51455` and at the
   tip (scratchpad tenplant.py): SDTM identical for kits 2-5 and 7-10;
   kits 1 and 6 (two treatment visits) change and now have two
   switchers. Dates (splitdates.py, kits 1, 4, 6, visible and twin): the
   titrated halves 1 day apart, no end before its start, each switch
   starting 2 days after the last planned dose, 4 to 6 days long, ending
   1 day or more before RFPENDTC, RFXENDTC = the switch's end. The test is
   in test_gen_design_plant.py and fails before the fix (above). Details:
   P5-5.
5. src/specfirst/gen/rewrites: calls.jsonl gains 7 lines at its end
   (c4d-*), each with request, answer and message files whose SHA-256 the
   line holds (scratchpad calls.py: 7 of 7; tokens 401,032 as the report);
   families m1, m2 and h0-test gain 5 lines each in sorted place (every
   hunk `-N,0`); filler.jsonl's 10 lines change only by one appended
   `again` read-back (c4d-r-1), as gen-3b's `c51f3b74` did. No path, user
   name, non-ASCII or CR in the store. P5-6.
6. harness/kept/R-task-6cfc8b16badb replaces R-task-8a00a4d22fc4 (gone);
   test_m1_notes.py's KEPT_TASK names the new run. The run's task ID and
   manifest hash agree across run.json and task.json, and binding.json's
   task part is task.json's (scratchpad bindchk.py: True, True, True; 98
   files with the registry); kit part generator catalog-4d2.1, catalog 4.
   The transcript (76 lines): one denied Bash (`cd standard/catalog/entries
   && for f in ...; grep ...`), then Grep, `bin/ask` twice and
   `bin/check`; result: permission_denials 1, 20 turns, USD 0.7925936, as
   the report says. That the binding holds against the task built now is
   read-2a's arm R: condition 1.
7. harness/task.py: ASK_WHEN is main's three lines byte for byte; ASK_WHEN_V2
   (task.py:124) is chosen by `catalog.record_schema in
   recordsmod.REVIEWED` (:722); test_a_task_of_version_3_keeps_its_
   sentence_on_when_to_ask holds it. skills/core-reader/SKILL.md gains the
   two table rows and sections 4 (ambiguous wording, conflict) and 5 (the
   three cases of an ask). P5-3.
8. R5: the report's block equals scratchpad r5_4d2.out but for four lines
   the report drops (the heavy lock's line and three traceback lines of
   the main-side test_gates block); the script ran 00:52-01:03, after
   `7adfcbf9`. I reran three tests it does not show (above). P5-4.
9. pushcheck, ASCII/LF and the account name: clean (above).

The merge of main: `git diff d4fd33fe 4650757e` touches two files 4d2
also changed. gates.py keeps 4d2's lines exactly (the diff of
`7e8b40e..d4fd33fe` and of `b4310fac..4650757e` on gates.py are the same
lines) and adds ops-2's nine tests to OPS_ACCEPTANCE; docs/lessons.md
gives row 244 to ops-2 and moves 4d2's row, text unchanged, to 245, which
`516ba895` names in the report. No other 4d2 code or test changes.

### Findings of pass 5

P5-1 (should fix; condition 4): tests/unit/test_gen_v3.py is not "plain
again". Main's check (test_gen_v3.py:78 at `7e8b40e`):
`assert set(probes.REACHES) == {e.id for e in
probes.slice_entries(pair[0], design)}`. At `1f21d28c` it subtracted
`{"pop.adsl.subjects"}`; at the tip (test_gen_v3.py:78-82) it subtracts
`added = set(catalogs.load(catalogs.default_dir(root)).entries) -
set(pair[0].entries)`, which is that same one ID, computed (catalog@4
adds exactly pop.adsl.subjects and removes none; scratchpad added.py:
added ['pop.adsl.subjects'], removed []). Main's form cannot pass again
while `pair` is the version-3 pair and REACHES holds catalog@4's row, so
the base session's condition (catalog-4d.md:1127-1129) is unmet as
worded. The computed form is a fair check (it stays honest if a later
default adds more), but three texts say otherwise:
docs/reports/catalog-4d.md:1210-1213 ("The two loosened tests are plain
again"), docs/state/std.md:845-846 ("both plain again"), and
tests/unit/test_default_pair_v4.py:3-8 ("restores both to their plain
checks"). Either the base session accepts the computed set-aside and the
three texts say what it does, or the test is made plain another way (for
example main's equality against the default catalog's slice, beside a
version-3 check that every slice entry of catalog@3 has a row).

P5-2 (should fix; condition 5): the rule that picks the 28 pilot records
is written nowhere and tested in one direction only. Ruling (a) as quoted
(catalog-4d.md:1130-1134): "The 28 records a heading of
docs/state/sme-review.md names carry {...}; the others carry no review".
Five records a heading names in backticks carry none:

```text
SME-72 | `tfl.columns.arms`: the columns are the planned arms
SME-74 | Provisional defaults and who decides: `pop.safety.rule`, ...
SME-66 | `tfl.ae.socpt.threshold`: three readings of a threshold ...
SME-67 | `tfl.ae.socpt.threshold`: the alternative min_percent_overall
SME-68 | `tfl.ae.socpt.threshold`: what settles the wording without ...
pop.safety.rule mod-populations None
tfl.columns.arms tfl-demographics None
tfl.columns.arms tfl-ae-summary None
tfl.columns.arms tfl-ae-soc-pt None
tfl.ae.socpt.threshold tfl-ae-soc-pt None
```

(scratchpad pilotrev2.py); and the multi-unit IDs (tfl.population,
tfl.columns.total, tfl.output.include, tfl.percent.format) get a point
only for the unit the heading's parenthesis names. The rule actually used
reads as "a heading about the pilot's own record; points about the
catalog's entry or alternative left out", which is defensible, but then
report line 1613-1614 ("the 47 no heading names") is false and
test_pilot_v4.py:48-65 checks only that a reviewed record is named, never
that a named record is reviewed. Write the rule (report and std.md) and
hold the list of 28 (or the converse) in test_pilot_v4.py, or give the
five records their points; which reading, the base session says. The
state is proposed either way, so no build or gate changes with it.

P5-3 (note; for the next change of the task text): over record version 2
the reader is told nothing of `review`. skills/core-reader/SKILL.md names
the schemas `decision-record` and `decision-record.v1` only (lines 68-69,
84, 104-105, 127), and TASK.md's machine line (harness/task.py:130, used
for version 2 at :714) lists `binds`, `identifiable`, `scoring` and
`separation`, not `review`. Nothing wrong can pass: the v2 schema says
"never by a reader" and bin/check refuses it (outputs.MACHINE_FIELDS_V2);
the kept run wrote none. A reader who writes it learns it from a refusal.
Any change of TASK.md or the skill means another kept dry run, so leave it
for the next one.

P5-4 (note): the R5 record. The report's block (catalog-4d.md:1453-1595)
drops four lines of r5_4d2.out (the lock line and three traceback lines),
harmless but not the output as run (R8). It names neither
test_gen_gold.py::test_the_kit_writers_record_carries_the_warning nor
test_gen_reference.py::test_from_catalog_4_every_planned_arm_has_a_column,
and runs the plant test nowhere before its fix (it says the file does not
import on main). My runs above: the plant test fails at `2cc51455` for the
right reason (0 switchers, not 2); the warning test fails on main for the
right reason; the column test fails on main by a signature (`table()`
takes 3 positional arguments), not by what it holds. Add these runs to the
report, or say why they are not needed.

P5-5 (note): the plant's one-record fallback, three details.
(a) The switch falls back by `eligible = room(2) or room(1)`
(gen/plant_design.py:111): when no subject of the source arm has two
records and room before the end of participation, which is broader than
the brief's "no subject has two records dosed as planned" (a study whose
two-record subjects all lack room switches one-record subjects). The ten
kits keep their bytes, so nothing in a gate moves. (b) The titration
falls back per dataset (:126-135): kit 1 splits 47 subjects in the
visible data and titrates 1 subject by the first rule in the twin; both
are planted and listed, so the check holds, but the two datasets plant in
different ways. (c) test_gen_design_plant.py:167 holds
`rows[0]["EXENDTC"][:10] < rows[1]["EXSTDTC"][:10]`, not "the next
day"; my date check found exactly one day in kits 1, 4 and 6. Say (a) and
(b) in the docstring or report; tighten (c) when the file is next touched.

P5-6 (note): the rewrites store's README. src/specfirst/gen/rewrites/
README.md:26-30 lists the corrections of the log; the redaction of
calls/c4d-r-1.message.txt (the folder named `<scratchpad>`, its
message_sha256 taken of the redacted file) is said in the report
(catalog-4d.md:1302-1305) but not in the store, which is meant to read on
its own. One line in the README.

P5-7 (note): KNOWN_FAILING_PHRASINGS_V4 (tests/unit/test_gen_families.py)
and PLAIN_WITHOUT_DM (test_gen_natural.py) accept, exactly, catalog@4's
two `plain` phrasings of pop.adsl.subjects that do not name DM, with
BACKLOG i36.plain-phrasing-dm; the tests stay exact (a third failing
phrasing fails them). Recorded so it is seen; nothing to do in 4d2.

Checked and found right, beside the items above: gen.gold's
`planned_arm_warnings` now calls machine.build's `arm_warnings` (one
reading for both, review F5), the kit writer's record keeps the warnings
only when there are any (version-3 bytes kept), and the scorer and the
rebuild pass the built ADSL; `stamped` builds the gold grids' stamp by the
rebuild's reach, only over a reviewed catalog with something unconfirmed;
the gold ADaM keeps its labels from catalog@4 only; the tier ask's
ambiguous wording is planted, cited first and checked in
documents.problems, and arm C keeps the document's sentence as the second
citation; score.kit reads the stated design and refuses a record whose
arms are not the design file's; min_percent_overall is computed at full
precision in the reference and the planters; `--allow-proposed` reaches
P1 (`check --twice`), the edit demo, the edit-decision skill and the
gates that build the pilot, each saying so in its log.

### Signature of pass 5

Signed with conditions, by a fresh context, for `d4fd33fe` against main
`7e8b40e` (and, for the merge, `4650757e` and `516ba895` as said above).

The move does what the base session ruled: the pilot and the by-result
check stand as quoted, with the counts pinned in std-2a and std-2d and a
planted defect behind each; frozen versions and schemas are untouched;
version-3 kits change only in their version and the oracle's rule; the
plant's fallback fires only in the two kits that planted nothing, with
sound dates; the store is append-only and its hashes hold; the kept run
is the one the report describes. What I found is in texts and tests, not
in what the generator, the compiler or the gates compute.

The conditions:

1. The 38 gates pass on clean clones of the merged tip (`516ba895` or
   later), among them std-2a and std-2d with the by-result pin
   (17, 0, 1) and A1-adsl, read-2a with arm R on the kept binding of
   R-task-6cfc8b16badb, and the generator gates over catalog-4d2.1; the
   logs in the report (R8). None ran during this review.
2. CI (pushcheck and checks, with "Lesson numbers against main") passes on
   the pushed tip. When I looked (read-only gh), runs 49986761093
   (`7adfcbf9`), 49988829788 (`d4fd33fe`) and 49990533342 (`516ba895`)
   were in progress; pushcheck of 49986761093 had passed.
3. The whole unit suite under SPECFIRST_STRICT=1 passes, through a slot
   (I ran 148 + 79 + 41 + 26 tests; the files listed above were not run).
4. P5-1: the base session accepts the computed set-aside of
   test_gen_v3.py and the three texts say what it is, or the test is made
   plain.
5. P5-2: the rule that picks the 28 is written and held by a test, and
   catalog-4d.md:1614 corrected, or the five records get their points, as
   the base session rules.

P5-3 to P5-7 are notes; P5-4 and P5-6 are text only and can go with the
fixes of P5-1 and P5-2.

## Pass 6: the fixes of pass 5 (7056bcbe)

- Commit reviewed: `7056bcbe` ("review pass 5 and its fixes (tests and
  texts)") on track/catalog4, over the gates' tip `516ba895`, read as
  `git diff 516ba895 7056bcbe`.
- Reviewer: the fresh context of pass 5
- Date: 2026-12-17

### What I checked and how

- The diff of all 8 files: the report (item 3, the plant's item, a
  paragraph after the R5 block, the new section "Review pass 5 and what
  changed after it", two open points), std.md (the 4d2 list),
  gen/plant_design.py, gen/rewrites/README.md, and the tests
  test_default_pair_v4.py, test_gen_design_plant.py and test_pilot_v4.py;
  the pass 5 text as committed (309 lines added, none removed; line 1409
  now shows `<user>` where my `git grep` named the account, which no
  pushed file may hold: my error, rightly corrected).
- Python under WSL in a `git archive` of `7056bcbe` of my own
  (<user>/.../scratchpad/review4d2/p6), `nice -n 19`, no slot, no build
  or gate.

```text
$ pytest test_pilot_v4 test_default_pair_v4 test_gen_design_plant \
    test_gen_v3 test_gen_reaches                       # p6 (7056bcbe)
47 passed in 16.17s
$ pytest "test_gen_v4.py::test_reaches_has_a_row_for_every_entry_of_\
    the_slice_of_version_4"   # one test ID, split here to fit
1 passed in 3.29s                       # pair: catalog@4, open-default@4
$ python - <plant_design.py at 516ba895> <at 7056bcbe>   # ast.dump of each
ast equal: True
$ specfirst pushcheck commits 516ba895..7056bcbe
pushcheck: 516ba895..7056bcbe: 1 commit, 8 files, 514 lines scanned;
0 findings                                            (exit 0)
$ python - <the 8 files at 7056bcbe>   # non-ASCII, CR, no final LF
8 files; non-ASCII, CR or no final LF: []
```

My own plants of the new pilot test (scratchpad p6_plants.py; in memory,
each replacing `_records` or `reviewlist.headings` and calling
`test_the_28_points_are_the_pilots_and_every_other_heading_names_an_entry`):

```text
as committed: PASSED
a review dropped (tfl.population, tfl-demographics): FAILED: assert
a review given to one of the five (pop.safety.rule SME-74): FAILED: assert
a point moved to another unit's heading (SME-15 -> SME-07): FAILED: assert
SME-07 record given SME-15: FAILED: assert
a new heading naming tfl.columns.arms: FAILED: assert
a new heading naming a decision with a point (trt.date.imputation): FAILED: assert
a new heading naming no pilot decision: PASSED
```

And a mutant of the split (scratchpad p6plug/p6_gap.py: `_halves`' second
half one day later):

```text
$ pytest -p p6_gap "test_gen_design_plant.py::test_a_design_that_doses_\
    in_one_record_has_the_plant_too"   # one test ID, split here to fit
E  AssertionError: assert datetime.date(2023, 1, 11) == (datetime.date(2023, 1, 9) + datetime.timedelta(days=1))
1 failed in 4.23s
$ (the same mutant, 516ba895's test file)
1 passed in 4.67s
```

Fix by fix:

- P5-1: texts only, and now true. test_gen_v3.py is unchanged (its
  computed set-aside, :78-82); test_gen_v4.py:72-73 is main's plain form
  on the version-4 pair and passes; report item 3, std.md:845-851 and
  test_default_pair_v4.py:10-14 say exactly that. Done.
- P5-2: the new test pins the 28 (id, unit) to their points (`POINTS`),
  checks each heading names its decision, and holds every other heading
  that names a pilot decision in `NAMED_OTHERWISE`, so it is closed both
  ways: a review dropped, added, moved, or a new heading naming any pilot
  decision fails it; a heading naming none does not. The five records
  are listed. No record changed (the diff touches no kit file). The rule
  is written in the report's open points, std.md and the test's comment.
  Done; two small inaccuracies in its text, P6-1.
- P5-4: the report now names the dropped lines and my three runs. One
  word is off, P6-2.
- P5-5: the test now holds "the day after" and fails on a two-day gap,
  which the old assertion let pass (above). plant_design.py changes in
  comments only (equal syntax trees), and the new comments are true:
  `room(1)` beyond `room(2)` can only add subjects with one record, since
  a subject with two records and room is already in `room(2)`; the
  second half starts at `middle + DAY` (`_halves`). The texts (report,
  std.md) say the broader fallback and kit 1's 47 against 1, as I found.
  Done.
- P5-6: README.md:30-32 names the `<scratchpad>` of c4d-r-1's message, its
  `message_sha256` that of the file kept (as I checked in pass 5). Done.
- P5-3 is an open point for the next kept dry run and P5-7 is recorded
  only, as pass 5 left them.

### Findings of pass 6

P6-1 (note): the rule of the 28 says "SME-01 to SME-20, SME-35 to SME-42,
and SME-60" (test_pilot_v4.py:29-34, the report's open point at
catalog-4d.md:1674-1685, std.md:863-870). SME-39 is in that range and
gives no point: its heading is 'The ARS terms "HOUSE DEFAULT" and
"SAFETY"', which names no decision; the points are 20 + 7 + 1 = 28.
Write "SME-35 to SME-42 but SME-39". The same open point says "the other
42 no heading names": true by the written rule (the decision and the
table in parentheses), but 7 of the 42 are records whose decision a
heading names for another table (tfl.columns.total in two tables, SME-06;
tfl.output.include in two, SME-13; tfl.percent.format in the AE summary,
SME-07 and SME-15; tfl.population in two, SME-05; scratchpad
p6_named.py). Half a sentence saying so would leave nothing to read
twice. POINTS already pins the units, so the test needs no change.

P6-2 (note): catalog-4d.md:1608-1609, "four lines of r5_4d2.out, the
traceback of test_gates.py's failure on main": three of the four are that
traceback; the first is the heavy lock's line (r5_4d2.out:1, "heavy lock
/run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)").

Neither changes a test, a computation or a gate; both can go with the
next text commit.

### Signature of pass 6

Signed with conditions, by a fresh context, for `7056bcbe` over
`516ba895`. Conditions 4 and 5 of pass 5 are met: P5-1 by the corrected
texts, P5-2 by the rule written down and a test that holds it both ways
and fails on its plants. The commit changes tests, texts and comments
only, so the gates' tip `516ba895` stays the one the gates speak for.

The conditions carried over from pass 5:

1. The 38 gates pass on clean clones of the merged tip (`516ba895`, or a
   later one that holds it), with std-2a and std-2d (the by-result pin
   17, 0, 1 and A1-adsl), read-2a with arm R on the kept binding of
   R-task-6cfc8b16badb, and the generator gates over catalog-4d2.1; the
   logs in the report (R8).
2. CI (pushcheck and checks, with "Lesson numbers against main") passes
   on the pushed tip, `7056bcbe` or later.
3. The whole unit suite under SPECFIRST_STRICT=1 passes, through a slot
   (pass 5 lists the files I did not run).

P6-1 and P6-2 are notes.

## Pass 7: the fixes of the 17 gates (97e20cbc..f2e8c8c8)

- Commits reviewed: `727e6540` and `9fbed532` (the tests first),
  `bbd81197` (the fixes A to E) and `f2e8c8c8` (ADR-030 and ADR-008
  amendments, lesson 246) on track/catalog4, read as `git diff 97e20cbc
  f2e8c8c8`; held to what base approved for the owner on 2026-12-20, as
  the base session relayed it.
- Reviewer: the fresh context of passes 5 and 6
- Date: 2026-12-20

### What I checked and how

- Every changed file: src/specfirst/gates.py, gen/gate2.py, gen/gate2c.py,
  gen/probes.py, harness/answers.py, machine/build.py, score/attribute.py,
  tests/defects, tests/edit, tests/rebuild and seven unit test files, the
  two ADR sections and lesson 246; the callers of every changed function
  (`git grep` at `f2e8c8c8`), gates.py's GATES table, the base session's
  diagnosis of the 17 failures (scratchpad diag_4d2.md) and its gate lists
  (scratchpad chain14.sh: the 38; chain15.sh: the 17).
- Python under WSL in `git archive` copies of `727e6540`, `9fbed532` and
  `f2e8c8c8` of my own (<user>/.../scratchpad/review4d2/p7_*), `nice -n
  19`, `-p no:cacheprovider`, no slot, no gate, no pilot build; every run
  under five minutes.

```text
$ pytest <the 11 new unit tests>                 # 727e6540 (tests only)
9 failed, 2 passed in 13.52s
  attribute cycle: IndexError: list index out of range (attribute.py:330)
  coverage pinned: AttributeError: ... no attribute 'READ_NEVER_SEPARATED';
    ['pop.adsl.su...separates it'] == []; 'read, never separated, pinned:
    none' in [...] (twice); ['pop.adsl.su... no kit', ...] == [];
    ['pop.adsl.su...ed in no kit'] == ['pop.adsl.su... separate it']
  grid: ['the rows of...engine lacks'] == []
  answers: assert (False)                    # review not a field there
  passed: the free-column case of attribute; gen-2a "separated in a kit
    is a hole" (the hole existed before)
$ pytest test_score_kit.py::<the 2 new cases> test_gates.py::<3 changed> \
    test_viewer.py::test_the_gate_of_issue_31           # 9fbed532
5 failed, 1 passed in 93.95s
  arm S: IndexError: list index out of range (attribute.py:330)
  test_gates x3, test_viewer: the tuples without D18-unconfirmed
  passed: gold with pop.adsl.subjects alone at all_dm (B's evidence)
$ pytest test_attribute_cycle test_gen_coverage_pinned test_grid \
    test_answers test_gates test_viewer                 # f2e8c8c8
239 passed in 21.18s
$ pytest test_score_kit.py::<the 2 new cases>           # f2e8c8c8
2 passed in 203.25s
$ pytest "tests/rebuild/test_rebuild_planted.py::test_rebuild_defects[C3-kit]"
1 passed in 75.27s                                      # f2e8c8c8
$ pytest "tests/edit/test_edit_loop.py::test_edit_loop[L1-loop]"
1 passed in 184.46s               # f2e8c8c8; runs _write, the refusal first
$ python p7_d18.py   # D18 without a build: the pin against the pilot's
                     # records screened by unconfirmed.screen and listed
pinned: 76 unique: 76 rules: ['rule adae.population-flags']
records: 75 screened unconfirmed: 75 rejected: []
pinned minus screened: ['rule adae.population-flags']
screened minus pinned: []
checker, one added one removed: ['unconfirmed decisions added, not in the
  pinned list: x.y (z)', 'unconfirmed decisions removed, in the pinned
  list and no longer listed by the build: trt.end.source (mod-treatment)']
checker, a duplicate: ['the build lists an unconfirmed decision twice:
  trt.planned.source (mod-treatment)']
$ ruff check <the 17 changed Python files>              # f2e8c8c8
All checks passed!
$ specfirst pushcheck commits 97e20cbc..f2e8c8c8
pushcheck: 97e20cbc..f2e8c8c8: 4 commits, 21 files, 612 lines scanned;
0 findings                                              (exit 0)
$ python - <the 20 files at f2e8c8c8>   # non-ASCII, CR, no final LF
20 files; non-ASCII, CR or no final LF: []
$ diff <(tail -n +2 kithash_before.out) <(tail -n +2 kithash_after.out)
(nothing)          # slice-4: 135 files, m1-1: 179; GENERATOR catalog-4d2.1
```

The counts of the commit messages are the ones I got: 9 failed and 2
passed at `727e6540`, 5 failed and 1 passed at `9fbed532`, and each
failure for the reason its fix addresses. Two of the gen-2a/gen-2c cases
("another decision read whose row says never is a hole") failed before
only on the new line "read, never separated, pinned: none", as the hole
was there already; their use is to stop a pin wider than one decision,
and after the fix they still find the hole.

Fix by fix, against what base approved:

- A: machine/build.py:657-663 compares the second engine's grid and the
  build's with `unconfirmed.without_stamp` on both sides; D7 and D8 of
  tests/defects the same (test_defects.py:698-702, 878-881); no new
  stripping function. `without_stamp` drops only a last footnote that
  starts "Unconfirmed decisions (" (compile/unconfirmed.py:117-129). The
  new grid test holds that a stamped grid passes, and that a footnote
  added at the end or before the stamp, the stamp's words moved first,
  and a changed cell each still give the second engine's problem. Holds.
- B: probes.py:232-242 `READ_NEVER_SEPARATED = {"pop.adsl.subjects":
  "SME-131"}`, its comment naming SME-131, the ADaM layer (ADR-046, with
  the test case named) and A1-adsl of std-2d. gate2.coverage pins only
  where the row of REACHES says never (gate2.py:537, 564-570) and gate2c
  only where every family's row says never (gate2c.py:364-373); a kit
  that separates it is a hole in both; any other read-and-never decision
  stays a hole; both print "read, never separated, pinned:
  pop.adsl.subjects (SME-131)". All planted (above). Holds.
- C: C3-kit and tests/edit pass allow_proposed=True after asserting the
  refusal (code 1, "FAIL (", no log written for the edit) with the refused
  set, read from the message, equal to the set computed by ADR-030
  decision 1's rule (a value whose review is missing or proposed, as
  `unconfirmed.screen` reads it); both pass (above). D18-unconfirmed holds
  the manifest's list to `PILOT_UNCONFIRMED` (76: the 75 records and
  `rule adae.population-flags`), checks that the kit's records screened as
  the build screens them give the manifest's list, and plants one added,
  one removed, and both at once, each named; its plants go through
  `unconfirmed.screen` and `listed`, the functions the build calls, not
  through a build. D18 is required by REAL3A_DEFECTS (so REAL3, REAL5A and
  REAL5B), REVIEW_DEFECTS (issue-31), ISSUE43_DEFECTS and ISSUE39_DEFECTS
  (gates.py:592, 856-859, 1153). REAL2_DEFECTS left out: that holds. Of
  the 38 (chain14.sh) the gates that run tests/defects are real-3a,
  real-3, real-5a, real-5b, issue-31, issue-43 and issue-39, all with D18
  required; real-2 is not among them, and since `_pytest` runs the whole
  folder strictly (gates.py:497-509: none may fail, be skipped or be
  missing), D18 must pass in real-2 too; only its presence is not
  required there.
- D: answers.py:78-81 and 550-551: `review` is the machine's field only
  when `catalog.record_schema in recordsmod.REVIEWED`; the test holds a
  version-1 record that carries it to the failure "the fields review are
  neither an answer's nor the machine's". Holds.
- E: attribute.py: one branch (`if not roots:`, four lines) before
  `roots[0]` and the docstring; the rest of `_other_data` is textually
  unchanged (the diff has no other line). The branch can never be empty
  when it runs: if no differing column is free, a set of differing
  columns with no differing column upstream outside it holds at least two
  that lie upstream of each other, and each of them qualifies. `other_data`
  is sorted, so the far end is deterministic. Both kit cases of
  tests/unit/test_score_kit.py, on kit 4 of gen-2a's seed (the fixture
  asserts its gold is not the house default all_dm), pass and say what
  base asked: arm S at stage C scores, pop.adsl.subjects wrong and silent,
  every wrong cell an owner, every owner confirmed, none of them
  pop.adsl.subjects; and gold with pop.adsl.subjects alone at all_dm gives
  every cell, the decision silent, the ARD all right, and the ADaM layer
  counts as wrong exactly every value of ADSL (the ADaM layer gives all
  of a dataset's values as wrong when the two tables do not hold the same
  records, score/layers.py:23-27, 157-180).
- The generator: nothing in the diff under src/specfirst/gen changes what
  a kit writes. gate2.py and gate2c.py change only `coverage`, which the
  gates' separation checks call; probes.py adds a module constant that
  only those two read; gen/__init__.py's GENERATOR is untouched. The two
  hash lists agree line for line (above).
- The gates that passed on 516ba895: no change beyond comments reaches
  them. `display_problems` is reached through `display_checks` by
  `_grids`, `_efficacy_of`, `_e22_hint`, `_texts` and `_method_class`:
  real-3a, real-3, real-5a, real-5b, issue-31, issue-43 and issue-39 (the
  CLI's `specfirst check` also calls it; no gate does). The base session's
  list leaves out issue-31, which reaches it through `_grids`; issue-31
  is one of the 17, so the conclusion holds. `gate2.coverage` and
  `gate2c.coverage`: gen-2a, gen-2b, gen-2c. `answers.conversion`: through
  harness/apigate.py, read-2c only. The new branch of `_other_data` runs
  only where the old code raised IndexError, and no handler on a passing
  gate's path swallowed one: of the two `except Exception` near scoring,
  harness/runs.py:338 wraps the canary scan, and score/kit.py:745 wraps
  arm C in `score.kit.planted`, reached through `score_set` by read-1a
  alone (one of the 17); there, with the fix, a stated decision taken out
  still leaves the control not perfect, since `Result.perfect` needs the
  reading perfect too (scorer.py:133-134). The tuples changed in gates.py
  belong to gates among the 17.
- The ADR texts. ADR-030's new section (ADR-030.md:337-359): point 1 says
  what probes, gate2 and gate2c do, and where a wrong value is scored
  instead (the test case and A1-adsl exist and pass where I ran them);
  point 2 says what D18 does (75 records and 1 rule). ADR-008's amendment
  (ADR-008.md:356-371): one word off, P7-2. Lesson 246 is true of the
  logs of 516ba895 (std-2b C3-kit and std-3 L1 to L12, refused).

### Findings of pass 7

P7-1 (should fix; condition 3): the record of the gates. ADR-030's new
section cites docs/reports/catalog-4d.md for the 17 failures and their
five causes (ADR-030.md:339-341), but at `f2e8c8c8` the report has
neither: its section "The merge of main and the gates" still says "To
follow" and nothing names 516ba895's failures, the fixes A to E or their
tests-first runs. The report should carry the failures gate by gate (the
base session's diag_4d2.md has them), the fixes, the counts of the tests
first with their commands and outputs (R8), and the logs of the rerun. The
working tree holds an uncommitted change to the report (141 lines added)
that I did not review; this is met when that change, with those parts,
is committed.

P7-2 (note): ADR-008.md:367-368 says the far end is "the first, in sorted
order, of the differing columns that lie in such a cycle with no other
differing column above it". Read word for word, "no other differing
column above it" leaves out every member of a cycle, since each has the
others above it. The code (attribute.py:333-336) takes a column whose
every differing column upstream has it upstream too: no differing column
above it outside its cycle, as the docstring and test_attribute_cycle.py's
docstring put it. "Outside the cycle" after "above it" makes the sentence
what the code does. The rest matches: sorted order of the column IDs; a
free column as before; the claim's decisions are those of every such
column, as they were of every free column (attribute.py:337-341).

P7-3 (note): gate2c.py:364-366 pins a decision of READ_NEVER_SEPARATED
when `all(...)` over the families of REACHES_M1 whose table names it; with
no such family the `all` is vacuously true. Harmless today:
pop.adsl.subjects has its rows in REACHES_M1, and a decision that no kit
reads takes the branch before. Worth a word if the pin ever names a
second decision.

### Signature of pass 7

Signed with conditions, by a fresh context, for `f2e8c8c8` over
`97e20cbc`.

Each fix does what base approved and no more: A strips only the stamp,
B pins one decision with a line and two planted holes, C passes the flag
after asserting the refusal of the computed set and adds D18 with its
plants, D counts `review` under record version 2 only, and E adds one
branch on a path that used to crash. The tests come first, with the
counts the commits give. Nothing changes what a kit writes, and nothing
beyond comments reaches a gate that passed on 516ba895, so the 21 gates
that passed need no rerun.

The conditions:

1. The 17 gates pass on clean clones of `f2e8c8c8` (running now): among
   them real-3a, real-3, real-5a, real-5b, issue-31, issue-43 and
   issue-39 with D18-unconfirmed required and passing; gen-2a, gen-2b and
   gen-2c printing the pinned line with no hole; std-2b's C3-kit and
   std-3's L1 to L12; read-2c's conversion; read-1a, read-1d, read-1e and
   read-2a scoring.
2. The strict unit suite and CI (with "Lesson numbers against main", for
   row 246) pass on the pushed tip.
3. P7-1: the report records the failures, the fixes, the tests-first runs
   and the rerun's logs.

P7-2 and P7-3 are notes; P7-2 is one phrase of an approved text, which
base may change or leave.
