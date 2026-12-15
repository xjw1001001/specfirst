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
