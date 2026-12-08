# catalog-4a: version 4 of the standard as a draft (ADR-029, ADR-030)

Work package catalog-4 (track catalog4; issues #35, #36, #34 and #42),
its first part. ADR-029 and ADR-030 were approved on 2026-12-07 by the
owner's standing answer, through the base session, every point on its
recommended option. catalog-4a builds version 4 as a draft: the content
of `catalog@4` and `open-default@4`, the three new schema files, and the
checks that hold them. The later parts read the new fields: catalog-4b
(the compile refuses what nobody reviewed, the stamp, the two scores),
catalog-4c (the reader's skill, the scoring of asks, the stated design of
a kit) and catalog-4d (the slice on version 4, after the freeze).

No frozen version changed (the check "frozen" of the gate). Three files
are added to `standard/schemas/` with their examples, and none is changed:
`decision-record.v2.schema.json`, `catalog-entry.v2.schema.json`,
`house-defaults.v1.schema.json`. PLAN.md sections 4.3, 4.4, 5.1 and 5.2
are amended as ADR-029, decision 8 says. The default pair stays version 3,
so no kit, task, kept run or score changes.

Commits: `ba054f6` (the part), `ab9c58a` (merges main: ops-1, ADR-034),
`e26bf70` (the review list's counts; this report, the state, the
lessons).

## What the part makes

### A review state as data (#35; ADR-029, decisions 2 and 3)

- **The record, version 2.** Version 1 with one optional field, `review`:
  `state` (proposed, confirmed or rejected), `by` (a role) and `point` (a
  point of docs/state/sme-review.md, `SME-<n>`). A record without `review`
  counts as proposed (`records.review_state`). A default record takes its
  review from the default: confirmed by `house` when the default is not
  provisional, proposed by the role that decides it when it is. Only a
  default record may be confirmed by `house`. `standard/versions.yaml`
  names the record schema of `catalog@4` (`decision-record.v2`); the
  records of versions 0 and 1 are unchanged and carry no review.
- **The roles.** `catalog.yaml` of `catalog@4` lists them, each with one
  line on who it is: study-team, study-statistician, safety-physician,
  clinical-sme, house. The schema holds the pattern of a role's name; the
  check holds every `by` and `decides` to the list. No person's name.
- **Provisional house defaults** (`house-defaults.v1`): `provisional`,
  `decides`, `reason`, `point`. Provisional in `open-default@4`:
  `pop.adsl.subjects` (all_dm), both cases of `pop.safety.rule`, and
  `tfl.ae.summary.rows` (the fatal row by AESDTH); and the rule of the
  parent specs `adae.population-flags` (ADAE carries SAFFL and ITTFL),
  under `provisional_rules` in house.yaml. STANDARD.md prints
  "provisional, decided by ..." beside each.
- **One list** (ADR-030, decision 3; the gate check that holds it comes
  with catalog-4b): `specfirst status --review` writes the list from the
  data. On this commit:

```
$ specfirst status --review   (the headings, the statements and roles, and the
                               check's lines; the reasons and sources cut here)
# Review list
Items: 5; provisional defaults: 4; provisional rules of the parent specs: 1; decision records nobody confirmed: 0.
## Provisional defaults
### SME-64: `pop.adsl.subjects` (mod-populations)
- Stated: ADSL holds every subject in DM.
- Decides: study statistician
### SME-74: `pop.safety.rule` (mod-populations)
- Stated: when design.randomized: The safety set holds every randomized subject who received at least one dose of study treatment.
- Decides: study statistician
### SME-74: `pop.safety.rule` (mod-populations)
- Stated: The safety set holds every subject who received at least one dose of study treatment.
- Decides: study statistician
### SME-74: `tfl.ae.summary.rows` (tfl-ae-summary)
- Stated: The rows of the adverse event summary table are any event, related events, serious events, serious related events, fatal events, and events leading to discontinuation of study treatment.
- Decides: safety physician
## Provisional rules of the parent specs
### SME-74: `adae.population-flags`
- Stated: ADAE carries the safety flag (SAFFL) and the randomized flag (ITTFL) of ADSL on every record.
- Decides: study statistician
review list: items from the data 5 (provisional defaults 4, provisional rules 1, records nobody confirmed 0); with a point of docs/state/sme-review.md: 5
review list: 0 problems
```

  Each of the five names its point of docs/state/sme-review.md (SME-64,
  and SME-74 for the other four), written after the base session merged
  the list into main (`bda8b88`, merged here as `38df336`); a default
  record of a provisional default carries the point in its `review`.

### Which subjects ADSL holds (#36; ADR-029, decision 5)

- **The entry `pop.adsl.subjects`** (mod-populations), four alternatives,
  each with a public source: `all_dm`, `exclude_screen_failures`,
  `disposition_or_dosed`, `randomized_or_dosed`. The house default is
  `all_dm`, the rule of the parent spec until now and admiral's template,
  provisional, decided by the study statistician.
- **The template** writes the working value `_ADSLHELD` (Y for a subject
  the rule holds); the parent spec of ADSL keeps those subjects in its row
  template `subjects`. A flag cannot read the field of an intermediate,
  so a working column copies the sequence number of the intermediate's
  record and the flag reads it (the form of `pop.randomized.rule`).
- **A screen failure in data.** DM.ARMNRS is SCREEN FAILURE, or a
  disposition event SCREEN FAILURE (a record of the category DISPOSITION
  EVENT) without a randomization. For an SDTM
  without ARMNRS the house has a layer, `adam/adsl-without-armnrs.yaml`:
  the planned arm code SCRNFAIL, Scrnfail or scrnfail (the pilot writes
  `Scrnfail`; yamaa has no function that changes the case).
- **ADAE and ADVS keep the subjects of ADSL** (the fourth addition of
  catalog-4a to ADR-029, decision 5; approved 2026-12-08 by the owner's
  standing answer, through the base session; SME-65, per recommendation,
  pending SME review): a record of a subject that ADSL does not hold is
  not an analysis record. With the default `all_dm` nothing changes.
- **The fixed rule `randomized_subject`** of `pop.randomized.rule` reads
  the arm codes SCRNFAIL and NOTASSGN also as Scrnfail, scrnfail,
  Notassgn and notassgn: version 3 counts the 52 screen failures of the
  CDISC pilot as randomized (approved 2026-12-07 through the base
  session; BACKLOG `i36.randfl-case`; a change of meaning, with its three
  lines in migration.yaml). Version 3 stays as it is, frozen.
- **Two probes, read as subjects, never as counts.**
  `screen_failure_never_dosed` and `subject_without_disposition_or_dose`
  separate four pairs each and every one of the six pairs together; the
  check of the probes fails when a pair has no probe (planted below).

On the tiny study with seven more subjects
(tests/unit/test_catalog4_on_tiny.py), each rule holds the subjects its
statement names, one record each:

| Rule | ADSL holds | N |
| --- | --- | --- |
| `all_dm` | S1 to S11 | 11 |
| `exclude_screen_failures` | all but S5, S9, S11 | 8 |
| `disposition_or_dosed` | all but S3, S6, S10 | 8 |
| `randomized_or_dosed` | all but S3, S5, S6, S9, S11 | 6 |

Two rules hold eight subjects each, and not the same eight: the probes
are read as subjects. S5 is a screen failure by DM.ARMNRS and its
disposition event, S9 and S11 by the disposition event alone, S8 failed
screening once and was then randomized (no screen failure), S6 has
nothing yet, S10 is randomized and nothing else, S3 has an adverse event
only. The tests also hold: the later datasets keep only subjects of
ADSL; a SCREEN FAILURE record of another category is no screen failure
and no disposition event; without ARMNRS a screen failure is known by
its arm code in each of its three spellings, and NOTASSGN is no screen
failure; an arm code SCRNFAIL or NOTASSGN in any of its six spellings is
no randomization (RANDFL of S5 is N, of S10 Y).

**The CDISC pilot** (its SDTM, read by a scratch script, below, through
`specfirst kit assemble`'s copy of the pinned files; nothing written to
the cache or the repository):

```
FACTS
```

The pilot's DM has no ARMNRS and no RANDOMIZED record, so the arm code
decides. The script:

```python
SCRIPT
```

### Known ambiguous wording (#34; ADR-029, decisions 4 and 6)

- **The entry, version 2** (`catalog-entry.v2`): an optional list
  `ambiguous`. Each item names a wording known to have more than one
  reading, each reading with an alternative (or none) and a public
  source, and the sentence of the standard form that asks.
- **The threshold of common adverse events.**
  `tfl.ae.socpt.threshold` lists the wording "in at least X percent of
  subjects" that names no arm, or names any treatment group
  (`threshold_without_arm`), with three readings: any arm
  (`min_percent_any_arm`, FDA Table 15 as this catalog read it), all arms
  together (`min_percent_overall`, new: cardinal's template of FDA
  Table 15), and per comparison (a reading without an alternative until a
  table family has one part per comparison; ADR-029, point C). The reading
  note names the wording under "Known ambiguous wording".
- **One probe separates every pair** of the three thresholded readings the
  M1 table shows (none, any arm, all arms together):
  `term_at_display_threshold` now also plants one term above the
  threshold in one arm and below it in all arms together (6, 4 and 3
  subjects of three arms of 100 at 5 percent), and names the three pairs
  it separates. tests/unit/test_layout_catalog4.py shows the two readings
  differ on the same counts.
- **Layout v0 takes the columns together** (the amendment of catalog-4 to
  ADR-003): the threshold of a terms block may carry `pooled: {analysis,
  operation}`; the row is shown when 100 times the sum of the counts over
  the columns of the groups, divided by the sum of their subjects, is at
  least the threshold, compared exactly. The house layout
  `layout/ae-soc-pt.yaml` of `open-default@4` writes it for
  `min_percent_overall`.
- **The standard form asks.** A document that meets the wording has the
  sentence that asks; `StandardForm.parse_asked` reads it, and
  `parse_full` refuses the document.

### The design is stated (#42; ADR-029, decision 7)

- `catalog.yaml` defines `design.crossover` ("the protocol assigns each
  subject a sequence of two or more treatments in planned periods; a
  titration within one arm, a rescue treatment and a switch after the
  planned treatment period are not periods") and
  `design.ascending_dose_cohorts`; a design feature is what the protocol
  states, never derived from records (PLAN.md 5.2, rule 6).
- `tfl.columns.arms`: both alternatives get a definition: the columns are
  the planned arms of the stated design, headed by the protocol's names; a
  planned arm that no subject entered is still a column, with N = 0.
- The definitions are per recommendation, pending SME review (SME-69 to
  SME-72). `design.crossover` follows ICH E9, section 3.1.2 ("each subject
  is randomised to a sequence of two or more treatments"); no public
  source is named yet for `design.ascending_dose_cohorts` (ICH E4
  describes parallel, crossover and titration designs, not cohorts one
  after another) nor for an arm with N = 0.

## The acceptance points of the issues, by part

| Issue | Acceptance point | Where |
| --- | --- | --- |
| #34 | The entry has three thresholded readings, one probe separates every pair | catalog-4a, here (for none, any arm, all arms together; ADR-029, point C) |
| #34 | A kit whose natural SAP uses the phrase; arm C still scores 100% | catalog-4d (the generator and the natural form on version 4) |
| #34 | A stub reader that asks scores right; one that picks a reading scores wrong | catalog-4c (scoring of asks) |
| #35 | Records and defaults carry a review state; one list from the data | catalog-4a, here |
| #35 | The compile refuses what nobody reviewed; `--allow-proposed`; the stamp; two scores | catalog-4b |
| #36 | The entry, its template, the house default (provisional), the probes | catalog-4a, here |
| #36 | The generator plants the probes; the pilot's check by result shows the rule of its ADSL | catalog-4d |
| #42 | Strict definitions in catalog.yaml | catalog-4a, here |
| #42 | The stated design in kit.yaml, PILOT_FEATURES moved, the warning check, the probes | catalog-4c and catalog-4d |

## Planted defects (rule R5)

Each check of the part was first run on a planted defect and failed on it:

- **Roles** (`test_a_planted_role_fails`): a role named in capitals, a
  role without its line, `roles` not a mapping.
- **Reviews** (`test_a_planted_review_of_a_stated_record_fails`): a
  person's name as `by`, a point that is not `SME-<n>`, an unknown field,
  a role the catalog does not list, a stated record confirmed by `house`.
  `test_a_review_belongs_to_version_2_only` plants a review in a record of
  version 1.
- **Provisional defaults** (`test_a_planted_provisional_default_fails`):
  a role the catalog does not list (twice, one in a case of
  `pop.safety.rule`), a provisional default decided by `house`, no
  reason, no `provisional`, a reason that is no sentence, a point that is
  no point, a provisional entry without a default;
  `provisional` in the defaults of version 0 (`open-default@3`) fails the
  schema (`test_the_defaults_of_version_0_mark_nothing_provisional`).
- **Provisional rules** (`test_a_planted_provisional_rule_fails`): a role
  the catalog does not list, a rule decided by `house`, the same ID twice,
  an ID an entry of the catalog has, a reason or a text that is no
  sentence, a point that is no point, an unknown field.
- **Ambiguous wording** (`test_a_planted_ambiguous_wording_fails`): a
  reading that names no alternative of the entry, two readings with the
  same alternative, an example with a slot, a statement that is the
  statement of an alternative, an ID used twice, the same sentence twice;
  one reading only, a reading without sources, a sentence with a slot, no
  sentence (the schema); the reading note without its heading or without
  the wording (`test_a_reading_note_names_each_ambiguous_wording`).
- **A document that asks**
  (`test_planted_defects_of_a_document_that_asks_are_refused`): the
  sentence without its anchor, the decision asked and stated, the sentence
  under a unit that is not the entry's, an anchor that names another
  entry.
- **The probes of ADSL** (`test_a_planted_gap_between_the_probes_of_adsl_fails`):
  one pair taken out of a probe, and the check names the pair.
- **The subjects of ADSL on data**: the planted RANDFL case (before the
  fix of `randomized_subject` the test of the arm codes failed: RANDFL of
  S5 was Y); each spelling of SCRNFAIL and NOTASSGN planted on its own
  (`test_an_arm_code_that_is_no_arm_is_no_randomization`,
  `test_without_armnrs_a_screen_failure_is_known_by_its_arm_code`), so a
  spelling left out of the rule or the layer fails; NOTASSGN planted where
  the layer reads screen failures; a SCREEN FAILURE record planted in
  another category (`test_a_screen_failure_is_a_disposition_event`: it
  failed before the template's filter read DSCAT).
- **The pooled threshold** (tests/unit/test_layout_catalog4.py): keys
  of `pooled` that are not `analysis` and `operation`; an analysis or an
  operation that the reporting event does not hold; the comparison at
  the threshold is exact (1.1 percent of 3000 subjects is 33, and
  `1.1 * 3000` is 3300.0000000000005 in floating point: 33 subjects show
  the term at 1.1, none at 1.11).
- **The migration** (`test_the_migration_from_version_3_is_complete`): a
  change without its line fails.
- **The review list** (`test_a_planted_point_fails_the_check`): a point
  whose heading names another decision.

## What it does not do

- The compile does not refuse yet, no output is stamped, and the scores
  are not split: catalog-4b. Its first piece,
  `src/specfirst/compile/unconfirmed.py`, is not in this part; the gate
  check "review list" comes with it (BACKLOG `i35.review-list-gate`).
- The planned arms are a definition only: the house ARS templates still
  group the treatment columns by the data (ADR-007, decision 1), so an arm
  without subjects has no column yet. The stated design of a kit (arms in
  the protocol's order, N = 0) is catalog-4c and catalog-4d (BACKLOG
  `i42.kit-design`).
- Six readers of `record_schema` compare it with version 1 alone
  (score/scorer.py, harness/oracle.py, harness/outputs.py,
  harness/task.py, harness/gate.py, machine/decisions.py), so they would
  take a catalog of record version 2 as version 0, and the reader's
  output check would not refuse a reader's `review`. No kit, task or run
  names version 4 before catalog-4d, which moves them (`records.split`
  tells the versions apart).
- The checks of a review beyond the schema (`records.review_problems`:
  the role is listed, the house confirms only its own default) run on the
  house's default records and in the tests; the records of a kit are held
  to the schema, and meet these checks when a kit names version 4
  (catalog-4d).
- With `pooled`, the layout check holds the subjects' analysis and
  operation; it does not check that the part of the threshold is a count
  (the house layout's part `n` is).
- A compile without the known SDTM columns takes every variable as
  present; `exclude_screen_failures` compiled so for an SDTM without
  ARMNRS fails when run. The generator writes ARMNRS and the scorer passes
  the SDTM's columns, so no kit meets it; the layer is chosen by the known
  columns.
- The pilot stays on version 3 until catalog-4d. There its RANDFL counts
  the 52 screen failures as randomized. Which outputs of the pilot read
  RANDFL and which numbers move when the slice goes to version 4 is
  reported with catalog-4c.

## What is left

- catalog-4b, catalog-4c, then the freeze (the owner's act), then
  catalog-4d.

## The tests of the review's fixes

TESTS

## The gate

GATE

## The review

REVIEW
