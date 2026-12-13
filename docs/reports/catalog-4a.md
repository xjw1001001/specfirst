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
lessons), `38df336` (merges main: the SME review list), `b2bff06` (the
review's fixes, pass 1, and the SME points), `4519a55` (the plants of a
version nobody has; found by the gate on a clean clone, lesson 172),
`3467677` (the pilot's facts and their script), `277106f` (merges main:
std-3; the lessons of catalog-4a become 104 to 110), `abc6ec3` (the
review's second pass and its fixes), `56a054b` (merges main: read-2c;
the lessons become 107 to 113), `97612c7` (merges main: read-2b,
repo-1, site-1, read-1d, the amendment of ADR-034; the lessons become
127 to 133), `ea7a40a` (the changelog's lines of ADR-029 and ADR-030,
the gate logs so far, this report's commits and plant run; documents
only), `87c8b7c` (site-1's tests of the progress page read the newest
version, now the draft version 4; found by the gate on a clean clone,
lesson 173), `d00e0aa` (merges main: site-2, real-6, base; the lessons
become 149 to 156), `90c3301` (the gate logs so far, this report's
review section; documents only), `3603a84` (merges main: issue-32, the
survival methods; the lessons become 155 to 162), `5471ad9` (merges
main: documents only), `30c5f15` (this report's gate section, the gate
logs, the state; documents only), `8c05f2a` (the progress test holds
the unit filter of the review counts again; the last look's H1),
`10e8cd1` (the last look and its other fixes; documents only),
`7e4d373` (the last gate logs of `3603a84`, the last look's addendum 1
and H7; documents only), `8f92f98` (merges main: ops-1's four slots and
read-3a; the lessons become 166 to 173), `daf9149` (the gate log of
the merge and the state; documents only), then the last look's
addendum 2 with its H9 and H10 (documents only).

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
                               check's lines; the opening paragraph, the lines
                               Where: and State:, the reasons and the sources
                               cut here)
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
$ python adslfacts.py   (the script below, under flock of the heavy lock,
                         in the worktree's environment; run 2026-12-08)
DM columns with ARMNRS: False
DM.ARMCD values: {'Pbo': 86, 'Xan_Hi': 84, 'Xan_Lo': 84, 'Scrnfail': 52}
DS categories: {'DISPOSITION EVENT': 306, 'OTHER EVENT': 290}
DS decods (DISPOSITION EVENT): {'COMPLETED': 110, 'ADVERSE EVENT': 92, 'STUDY TERMINATED BY SPONSOR': 7, 'SCREEN FAILURE': 52, 'DEATH': 3, 'WITHDRAWAL BY SUBJECT': 27, 'PHYSICIAN DECISION': 3, 'PROTOCOL VIOLATION': 6, 'LOST TO FOLLOW-UP': 2, 'LACK OF EFFICACY': 4}
randomized by the rule of version 3: 306; of version 4: 254
DM 306; screen failure by arm code 52, by DS 52; randomized 254 (by DS record: False); with a disposition event 306; dosed 254
all_dm: 306 subjects
exclude_screen_failures: 254 subjects
disposition_or_dosed: 306 subjects
randomized_or_dosed: 254 subjects
  all_dm vs exclude_screen_failures: same set False
  all_dm vs disposition_or_dosed: same set True
  all_dm vs randomized_or_dosed: same set False
  exclude_screen_failures vs disposition_or_dosed: same set False
  exclude_screen_failures vs randomized_or_dosed: same set True
  disposition_or_dosed vs randomized_or_dosed: same set False
AE records 1191, of screen failures 0; VS records 29643, of screen failures 0 (0 subjects)
reference ADSL 254 subjects; the same set as: exclude_screen_failures, randomized_or_dosed
```

The pilot's DM has no ARMNRS and its DS no RANDOMIZED record, so the arm
code decides; every subject has a disposition event, the 52 screen
failures too. On the pilot, then, `disposition_or_dosed` holds what
`all_dm` holds (306) and `randomized_or_dosed` what
`exclude_screen_failures` holds (254): the probes separate those pairs
on the data they plant, not on the pilot. The pilot's own ADSL (its
reference ADaM) holds the 254, so the house default `all_dm` is not the
pilot's rule (SME-64; which rule the pilot's vector takes at catalog-4d
is reported with catalog-4c). The fixed rule `randomized_subject` of
version 3 counts all 306 as randomized, that of version 4 the 254 with
an arm. The SDTM's AE and VS, from which ADAE and ADVS are built, hold
no record of a screen failure, so the restriction of ADAE and ADVS to
the subjects of ADSL moves no number of the pilot (SME-65). The script:

```python
"""The pilot's subjects under the four rules of pop.adsl.subjects (catalog@4), from its SDTM."""
import shutil, tempfile
from collections import Counter
from pathlib import Path
import pyarrow.parquet as pq
from specfirst import kit as kits
from specfirst.paths import repo_root

root = repo_root()
kit = kits.load_kit(root, "cdiscpilot01")
work = Path(tempfile.mkdtemp(prefix="specfirst-adslfacts-"))
try:
    problems = kits.assemble(root, kit, work)
    assert not problems, problems[:3]
    read = lambda n: pq.read_table(work / kit.sdtm / f"{n}.parquet").to_pylist()
    dm, ds, ex = read("dm"), read("ds"), read("ex")
    print("DM columns with ARMNRS:", "ARMNRS" in dm[0])
    print("DM.ARMCD values:", dict(Counter(r["ARMCD"] for r in dm)))
    print("DS categories:", dict(Counter(r["DSCAT"] for r in ds)))
    print("DS decods (DISPOSITION EVENT):", dict(Counter(r["DSDECOD"] for r in ds if r["DSCAT"] == "DISPOSITION EVENT")))
    subjects = {r["USUBJID"] for r in dm}
    sf_arm = {r["USUBJID"] for r in dm if r["ARMCD"] in ("SCRNFAIL", "Scrnfail", "scrnfail")}
    sf_ds = {r["USUBJID"] for r in ds
             if r["DSCAT"] == "DISPOSITION EVENT" and r["DSDECOD"] == "SCREEN FAILURE"}
    rand_ds = {r["USUBJID"] for r in ds if r["DSDECOD"] == "RANDOMIZED"}
    event = {r["USUBJID"] for r in ds if r["DSCAT"] == "DISPOSITION EVENT"}
    dosed = {r["USUBJID"] for r in ex}
    # The fixed rule randomized_subject: a RANDOMIZED record, else a planned arm code;
    # version 3 reads SCRNFAIL and NOTASSGN in capitals only, version 4 in three spellings.
    not_arm3 = (None, "", "SCRNFAIL", "NOTASSGN")
    not_arm4 = not_arm3 + ("Scrnfail", "scrnfail", "Notassgn", "notassgn")
    randomized3 = rand_ds or {r["USUBJID"] for r in dm if r["ARMCD"] not in not_arm3}
    randomized = rand_ds or {r["USUBJID"] for r in dm if r["ARMCD"] not in not_arm4}
    print(f"randomized by the rule of version 3: {len(randomized3)}; of version 4: {len(randomized)}")
    rules = {
        "all_dm": subjects,
        "exclude_screen_failures": {s for s in subjects if s not in sf_arm and (s not in sf_ds or s in randomized)},
        "disposition_or_dosed": {s for s in subjects if s in event or s in dosed},
        "randomized_or_dosed": {s for s in subjects if s in randomized or s in dosed},
    }
    print(f"DM {len(subjects)}; screen failure by arm code {len(sf_arm)}, by DS {len(sf_ds)}; "
          f"randomized {len(randomized)} (by DS record: {bool(rand_ds)}); with a disposition event {len(event)}; dosed {len(dosed)}")
    for name, held in rules.items():
        print(f"{name}: {len(held)} subjects")
    names = list(rules)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            print(f"  {a} vs {b}: same set {rules[a] == rules[b]}")
    ae, vs = read("ae"), read("vs")
    outside = subjects - rules["exclude_screen_failures"]
    print(f"AE records {len(ae)}, of screen failures {sum(1 for r in ae if r['USUBJID'] in outside)}; "
          f"VS records {len(vs)}, of screen failures {sum(1 for r in vs if r['USUBJID'] in outside)} "
          f"({len({r['USUBJID'] for r in vs if r['USUBJID'] in outside})} subjects)")
    reference = {r["USUBJID"] for r in pq.read_table(work / kit.reference / "adsl.parquet").to_pylist()}
    print(f"reference ADSL {len(reference)} subjects; the same set as: "
          + ", ".join(n for n, held in rules.items() if held == reference))
finally:
    shutil.rmtree(work, ignore_errors=True)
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
  harness/task.py, harness/gate.py, and edit/loop.py's `edited_record`
  and `custom_record`, from std-3), so they would take a catalog of
  record version 2 as version 0: the reader's output check would not
  refuse a reader's `review`, and the edit loop would write records of
  version 0 that its own `folder_problems` refuses. No kit, task, run or
  edited study names version 4 before catalog-4d, which moves them
  (`records.split` tells the versions apart).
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
- `specfirst edit` (std-3, merged after ADR-030) compiles through the
  scorer's machine, as `specfirst rebuild` does, so the refusal of
  ADR-030, decision 1 reaches it; catalog-4b tests it there too (review
  G1).

## The tests of the review's fixes

One run under the heavy lock, on the worktree at `277106f` (the merge of
main), 2026-12-08. First a plant: in a temporary copy of the standard the
filter of `DS_HELDSF` loses its DSCAT (the filter before review F10), and
the test of a screen failure as a disposition event runs on that copy;
then the targeted files, on the worktree. The scratch script, with its
folder cut:

```
copy="$(mktemp -d /tmp/specfirst-cat4plant-XXXXXX)"
cp -r standard "$copy/standard"
mkdir "$copy/third_party" && cp third_party/sources.yaml "$copy/third_party/"
python plant_dscat.py "$copy/standard/catalog@4/templates/pop.adsl.subjects.yaml"
SPECFIRST_ROOT="$copy" python -m pytest -q -p no:cacheprovider \
  tests/unit/test_catalog4_on_tiny.py -k disposition_event 2>&1 | tail -6
rm -rf "$copy"
python -m pytest -q -p no:cacheprovider tests/unit/test_catalog4.py \
  tests/unit/test_catalog4_on_tiny.py tests/unit/test_layout_catalog4.py \
  tests/unit/test_reviewlist.py tests/unit/test_schemas.py tests/unit/test_versions.py \
  tests/unit/test_gates.py tests/defects/test_versions_checkers.py tests/unit/test_edit.py \
  2>&1 | tail -15
```

plant_dscat.py replaces, once,
`filter: "DS.DSCAT = 'DISPOSITION EVENT' AND DS.DSDECOD = 'SCREEN FAILURE'"`
by `filter: "DS.DSDECOD = 'SCREEN FAILURE'"` and prints the new line.
Its output:

```
== lock taken 11:08:23
planted: filter: "DS.DSDECOD = 'SCREEN FAILURE'"
== planted: the filter without DSCAT (expect 1 failed)
E         Use -v to get more diff

tests/unit/test_catalog4_on_tiny.py:229: AssertionError
=========================== short test summary info ============================
FAILED tests/unit/test_catalog4_on_tiny.py::test_a_screen_failure_is_a_disposition_event
1 failed, 23 deselected in 3.63s
== the targeted files on the worktree (expect all passed)
........................................................................ [ 18%]
........................................................................ [ 37%]
........................................................................ [ 55%]
........................................................................ [ 74%]
........................................................................ [ 92%]
............................                                             [100%]
388 passed in 354.19s (0:05:54)
== done 11:14:33
```

Line 229 is the assertion that S9, whose SCREEN FAILURE record is of
another category, stays in ADSL under `exclude_screen_failures`: with the
old filter it is taken out. tests/defects/test_versions_checkers.py and
tests/unit/test_edit.py (std-3, from main) are in the run because the
gate on a clean clone of `b2bff06` failed in the first (lesson 172) and
the second reads the records this part changed.

The second pass of the review asked for one more plant (G7): each
spelling stands on its own. A second run under the heavy lock, on the
worktree at `56a054b` (the merge of read-2c), 2026-12-08, the same
script's form: in a copy of the standard, `scrnfail` out of the house
layer without ARMNRS and `Notassgn` out of RANDFL's list of
adam/adsl.yaml, then the arm-code tests on the copy
(`SPECFIRST_ROOT="$copy" python -m pytest -q -p no:cacheprovider -rf
tests/unit/test_catalog4_on_tiny.py -k arm_code`), then the files of the
second pass's fixes on the worktree (tests/unit/test_catalog4.py,
test_catalog4_on_tiny.py, test_reviewlist.py):

```
== lock taken 13:08:19
planted in adsl-without-armnrs.yaml: DM.ARMCD IN ('SCRNFAIL', 'Scrnfail')
planted in adsl.yaml: 'NOTASSGN', 'notassgn')
== planted: scrnfail out of the layer, Notassgn out of RANDFL (expect 2 failed)
tests/unit/test_catalog4_on_tiny.py:277: AssertionError
=========================== short test summary info ============================
FAILED tests/unit/test_catalog4_on_tiny.py::test_without_armnrs_a_screen_failure_is_known_by_its_arm_code[scrnfail]
FAILED tests/unit/test_catalog4_on_tiny.py::test_an_arm_code_that_is_no_arm_is_no_randomization[Notassgn]
2 failed, 8 passed, 14 deselected in 6.00s
== the files of the fixes on the worktree (expect all passed)
........................................................................ [ 71%]
.............................                                            [100%]
101 passed in 236.51s (0:03:56)
== done 13:12:32
```

Exactly the two tests of the two spellings fail; the other eight arm-code
tests, the other spellings, pass on the planted copy.

## The gate

`specfirst gate catalog-4a` (src/specfirst/gates.py, `_catalog4`;
ADR-029): 18 checks, those of std-1 on the draft pair (catalog@4,
open-default@4), then the migration from catalog@3, the backlog, and the
defaults and templates of open-default@4. The unit tests hold the new
fields to their plants ("Planted defects" above). The check "layout v0"
of std-2c1 is not one of them: the slice stays on version 3 until version
4 is frozen (catalog-4d). The checks of the version, from
docs/reports/catalog-4a.catalog-4a.8f92f98.gate.log (the clean clone of
`8f92f98`, the last merge of main; the log of `3603a84` holds the same
lines):

```
== [5/18] frozen: specfirst.compile.gate.frozen_check
catalog@3: frozen 2026-12-05, tree 4e3a7bd1e61b2d0646d93b49d08093b985891832 (frozen as 4e3a7bd1e61b2d0646d93b49d08093b985891832)
catalog@4: draft, tree 5917c2af7b0ea4ab5fdb0964c1628a0b0d819775
open-default@3: frozen 2026-12-05, tree c2f4f54558cf046792a3297e5f281f36360153bf (frozen as c2f4f54558cf046792a3297e5f281f36360153bf)
open-default@4: draft, tree 63b4e23ad74fd24523a08c6d331e799dee15dc6f
default pair: catalog@3, open-default@3; 0 labels named by the kits of the repository
frozen versions: 0 problems
== [6/18] catalog: specfirst catalog --catalog catalog@4 --house open-default@4
catalog specfirst-m1 4: 46 entries, 64 questions (entry and unit), 110 alternatives, 9 units, 61 probes
...
== [8/18] round trip: specfirst catalog --roundtrip --catalog catalog@4 --house open-default@4
286 statements rendered and parsed back, for 152 alternatives (entry, unit and alternative)
round trip decisions to statements to decisions: 0 problems
document round trip on 64 decisions: 0 problems
...
== [12/18] house standard: specfirst house --catalog catalog@4 --house open-default@4
house standard open-default@4: 59 defaults, 4 decisions without a default, 3 parent specs, 4 table families
house standard: 0 problems
...
== [13/18] migration: specfirst.compile.gate.migration_check: catalog@3 to catalog@4
catalog@3 to catalog@4: 105 and 110 alternatives; 5 added, 0 removed, 4 changed in meaning; units 1 added, 0 removed; 11 lines in migration.yaml
migration: 0 problems
== [14/18] backlog: specfirst.compile.gate.backlog_check
standard/BACKLOG.yaml: 128 records for 31 issues; 25 open, 17 accepted, 69 done, 17 waits
backlog: 0 problems
== [15/18] defaults: specfirst.compile.gate.defaults_check: open-default@4
open-default@4 for catalog@4: 64 questions (entry and unit), 59 defaults, 1 by design, 4 stated as none
defaults: 0 problems
```

The frozen lines of versions 1 and 2 are cut here; they are in the log,
each with its tree as frozen. The migration check holds that every
difference between catalog@3 and catalog@4 has exactly one line in
catalog@4/migration.yaml, that every line is a difference, and that every
line names a record of standard/BACKLOG.yaml accepted for catalog@4. On
`56a054b` the backlog held 105 records for 30 issues, 2 of the records open;
the 23 more, all open, are real-6's `pv.<slug>` records, merged from main
in `d00e0aa`.

### On clean clones

Each gate ran by `scripts/clean_clone_gate.sh <wp> <repo> <sha>` on a
fresh clone of one commit; the first line of its log names the commit
(`gate <wp> at commit <sha> (clean)`). Until the morning of 2026-12-09
the scratch script held slot 0 itself, `flock
/run/lock/specfirst-heavy.lock taskset -c 0-3`, one gate after the other.
From then on, by the base session's rule of 2026-12-09, the clean-clone
script took slot 0 or 1 itself, or a gate ran on slot 2 or 3 by hand
(`flock /run/lock/specfirst-heavy.<n>.lock taskset -c <cpus> env
SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.<n>.lock`), one gate after
the other on each slot. A script that sees the lock held by its caller
does not take it again ("held by the caller" in its clean-clone.log).
From the merge `8f92f98`, which brought main's four slots of the heavy
lock (ops-1's second amendment of ADR-034), the clean-clone script takes
a free slot itself and no slot is taken by hand. No gate here runs CDISC
CORE.

The gates are those the part reaches:

- catalog-4a, the draft version 4 itself;
- std-1 and catalog-2a: the earlier versions, compiled by the code of
  the records, the house and the standard form that this part changes;
- std-2c1: version 3 and the layout reader (machine/layout.py,
  machine/grid.py);
- std-2a, std-2b, std-2d and std-3: they compile the pilot's records and
  rebuild from them;
- read-1a, read-2a and read-2c: the scorer and the reader, which compile
  and parse decisions with that code; read-2c also shares
  src/specfirst/gates.py and CLAUDE.md with this part;
- gen-2a and gen-3a: the kits and their natural form;
- issue-29, issue-31 and real-5b: the pilot's build, its grids, the
  recomputation scripts and the review page;
- from the merge `97612c7`: read-1d and site-1, which load the schema
  `round` through the list of schema names that conflicted there (the
  merge keeps both sides' names); read-2b, whose unit hashes take in the
  compile code this part changes; repo-1, which checks the lessons, the
  changelog and its decision records (ADR-029, ADR-030);
- from the merge `d00e0aa`: site-2, whose progress page reads the newest
  catalog and house, now the draft version 4; real-6, which compiles its
  kit's decisions with the changed code and reads standard/BACKLOG.yaml;
- from the merge `3603a84` (a new method registry): again the gates that
  write kits or task folders and check them again (read-2a, read-1a,
  gen-2a, gen-3a, real-6; the paragraph on `3603a84` below says why
  these), catalog-4a for the unit tests and lint of the merge, and
  read-2b; after the restart of 2026-12-10, issue-31 and real-5b there
  too;
- from the merge `8f92f98` (main's four slots and read-3a, no conflict in
  src/ or tests/): catalog-4a, for `make test` and `make lint` on the
  merge (the base session's rule for such a merge: the other gates keep
  their logs).

Not run: base-0 and ops-1 (the environment and the hook; nothing of
theirs changed), gen-1a (the generator of the datasets and CORE; no file
of src/specfirst/gen/ changed), catalog-2b and gen-2b (the checks of
catalog-2a and gen-2a), real-1 to real-5a (the earlier gates of
real-5b's line, on the same kit), issue-32 (the survival methods, from
main; this part changes none of the files it checks), read-3a (the
spread of fresh runs, from main at `8f92f98`; by the same rule its unit
tests ran in the check "unit tests" of catalog-4a on the merge).

The runs, by commit (times UTC; from the scratch scripts' own lines, from
the slot taken to the gate's end):

| Commit | Gate | Slot | Date | Time | Checks | Result | Unit tests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `b2bff06` | catalog-4a | 0 | 12-08 | 06:46 to 07:05 | 18 | FAIL | 2 failed, 2087 passed |
| `abc6ec3` | catalog-4a | 0 | 12-08 | 11:32 to 11:50 | 18 | PASS | 2115 passed |
| `abc6ec3` | std-3 | 0 | 12-08 | 12:31 to 13:03 | 10 | PASS | 2115 passed |
| `56a054b` | std-1 | 0 | 12-08 | 13:12 to 13:31 | 12 | PASS | 2275 passed |
| `56a054b` | catalog-2a | 0 | 12-08 | 13:31 to 13:49 | 17 | PASS | 2275 passed |
| `56a054b` | catalog-4a | 0 | 12-08 | 14:46 to 15:06 | 18 | PASS | 2275 passed |
| `56a054b` | read-2c | 0 | 12-08 | 15:06 to 15:27 | 18 | PASS | 2275 passed |
| `56a054b` | std-2c1 | 0 | 12-08 | 16:05 to 16:26 | 19 | PASS | 2275 passed |
| `56a054b` | std-2a | 0 | 12-08 | 19:35 to 20:56 | 11 | PASS | 2275 passed |
| `56a054b` | std-2b | 0 | 12-09 | 00:25 to 01:09 | 9 | PASS | 2275 passed |
| `56a054b` | std-2d | 0 | 12-09 | 03:51 to 07:25 | 11 | PASS | 2275 passed |
| `ea7a40a` | catalog-4a | 1 | 12-09 | 11:35 to 12:09 | 18 | FAIL | 2 failed, 2496 passed |
| `ea7a40a` | repo-1 | 3 | 12-09 | 13:19 to 13:49 | 12 | FAIL | failed |
| `ea7a40a` | read-2b, read-1d | -, 3 | 12-09 | read-1d from 13:54 | | stopped | |
| `d00e0aa` | catalog-4a | 2 | 12-09 | 17:35 to 18:02 | 18 | PASS | 2561 passed |
| `d00e0aa` | real-6 | 2 | 12-09 | 18:02 to 18:33 | 10 | PASS | 2561 passed |
| `d00e0aa` | repo-1 | 3 | 12-09 | 18:05 to 18:31 | 12 | PASS | 2561 passed |
| `d00e0aa` | read-1d, read-2b | 3, 2 | 12-09 | from 18:31 and 18:33 | | stopped at 18:42 | |
| `d00e0aa` | read-1d | 3 | 12-10 | 02:21 to 03:05 | 10 | PASS | 2561 passed |
| `d00e0aa` | read-2b | 2 | 12-10 | 02:35 to 03:08 | 15 | FAIL | 1 failed, 2560 passed |
| `d00e0aa` | read-2a | 2 | 12-10 | 03:08 to 03:34 | 19 | PASS | 2561 passed |
| `d00e0aa` | read-1a | 2 | 12-10 | 03:34 to 04:18 | 14 | PASS | 2561 passed |
| `d00e0aa` | site-1 | 3 | 12-10 | 04:31 to 04:55 | 8 | PASS | 2561 passed |
| `d00e0aa` | site-2 | 3 | 12-10 | 04:55 to 05:18 | 11 | PASS | 2561 passed |
| `d00e0aa` | issue-29 | 3 | 12-10 | 05:41 to 06:04 | 12 | PASS | 2561 passed |
| `d00e0aa` | issue-31 | 3 | 12-10 | from 06:30 | | stopped at 06:30 | |
| `3603a84` | catalog-4a | 2 | 12-10 | 04:46 to 05:11 | 18 | PASS | 2587 passed |
| `3603a84` | read-2b | 2 | 12-10 | 05:11 to 05:33 | 15 | PASS | 2587 passed |
| `3603a84` | gen-3a | 3 | 12-10 | 05:18 to 05:41 | 15 | PASS | 2587 passed |
| `3603a84` | read-2a | 2 | 12-10 | 05:33 to 05:57 | 19 | PASS | 2587 passed |
| `3603a84` | read-1a, real-6 | 2, 3 | 12-10 | from 05:57 and 06:04 | | stopped at 06:30 | |
| `3603a84` | read-1a | 2 | 12-11 | 06:33 to 07:24 | 14 | PASS | 2587 passed |
| `3603a84` | gen-2a | 2 | 12-11 | 07:24 to 07:58 | 13 | PASS | 2587 passed |
| `3603a84` | real-6 | 2 | 12-11 | 07:58 to 08:31 | 10 | PASS | 2587 passed |
| `3603a84` | issue-31 | 2 | 12-11 | 08:31 to 09:05 | 14 | PASS | 2587 passed |
| `3603a84` | real-5b | 2 | 12-11 | 09:05 to 09:40 | 19 | PASS | 2587 passed |
| `8f92f98` | catalog-4a | 2 | 12-11 | 10:34 to 11:04 | 18 | PASS | 2667 passed |

The unit tests are the check "unit tests" of each gate, `pytest -m "not
evidence" -q` (what `make test` runs), and every gate checks lint with
`ruff check .` (`make lint`); the count of tests grows with each merge of
main. The logs are docs/reports/catalog-4a.<gate>.gate.log for the runs
on `56a054b` and catalog-4a.<gate>.<commit>.gate.log for the others, as
each clean clone wrote them. The runs on `ea7a40a` failed or were
stopped; their logs were written over by the runs on `d00e0aa`, and the
lines of the scratch script that stand above are what is left of them.

**`b2bff06`.** The gate failed in its unit tests, and only there: two
plants of tests/defects/test_versions_checkers.py copied catalog@2 to
catalog@4, a folder this part had made (lesson 172). `4519a55` gave the
plants catalog@9; the next runs passed. From
docs/reports/catalog-4a.catalog-4a.b2bff06.gate.log:

```
FAILED tests/defects/test_versions_checkers.py::test_a_planted_defect_is_named[a folder whose files are another version]
FAILED tests/defects/test_versions_checkers.py::test_a_planted_defect_is_named[a folder that versions.yaml does not list]
2 failed, 2087 passed, 60 deselected in 947.59s (0:15:47)
```

**`abc6ec3` and the merge `56a054b`.** catalog-4a and std-3 ran on
`abc6ec3`, the review's second pass, before main's read-2c (`9d41fad`)
was merged as `56a054b`. That merge brought src/specfirst/harness/ and
its tests, and the gate read-2c in src/specfirst/gates.py; its conflicts
were in CLAUDE.md and docs/lessons.md only, none in src/ or tests/. By
the base session's rule for a merge of main, a gate that ran before it
keeps its log when nothing in src/ or tests/ conflicts, and the unit
tests and lint run on the merge: every gate on `56a054b` runs both.
std-3 did not run again, as the merge changed no file that the edit loop
reads.

**The merge `97612c7` and `ea7a40a`.** `97612c7` merged main's read-2b,
repo-1, site-1, read-1d and the amendment of ADR-034. Its conflicts in
src/ and tests/ were src/specfirst/schemas.py, where both sides had
added schema names, and tests/unit/test_schemas.py, the examples of
both; the merge keeps both sides (the others were CLAUDE.md and
docs/lessons.md). By the base session's rule for a conflict in src/ or
tests/, the gates the conflict touches run again: those that load the
names either side added. So read-1d and site-1, which load the schema
`round` that main had added to that list, ran again (above), with
catalog-4a for the three schemas of version 4 that this part added.
The other gates that load schemas through the list (std-1, catalog-2a,
std-2c1, std-2a, std-2b, std-2d, std-3, read-2c) load names that the
merge left as they were, each name of both sides is in the list once,
and tests/unit/test_schemas.py runs in the unit tests of every gate
after the merge; they keep their logs. After the merge only a light
check ran (ruff on the files of the conflicts, the release check, the lesson
numbers, every schema and its examples); the full unit tests first ran
inside the gates on `ea7a40a` (the changelog's lines and the gate logs so
far, documents only), on two slots at once. Both gates failed in their
unit tests, after 27 minutes each. In catalog-4a's, the two tests that
failed are site-1's (tests/unit/test_progress.py): they named catalog@3
and open-default@3 as the newest versions, and with the draft version 4
the progress page reads @4. The other gates of that commit were stopped
by their checked pids. catalog-4a's lines, from the scratch script and
its log:

```
gate catalog-4a at commit ea7a40a9764f98ad810419d3e2e237d4a9fa405b (clean)
FAIL  unit tests        1615.0 s
GATE catalog-4a: FAIL
FAILED tests/unit/test_progress.py::test_a_unit_with_entries_only_on_a_track_branch
FAILED tests/unit/test_progress.py::test_confirmed_and_pending_come_from_a_house_that_marks_its_defaults
2 failed, 2496 passed, 77 deselected in 1613.55s (0:26:53)
```

repo-1's log went with the runs on `d00e0aa`, and with it the names
and counts of its tests. What is left are the lines the scratch script
of slot 3 printed of that run on `ea7a40a` (its first gate there):

```
== repo-1 exit 1 at 13:49:59
FAIL  unit tests        1596.5 s
GATE repo-1: FAIL
```

That it failed in the same two tests of site-1 is likely (it ran the
same unit tests on the same commit) but not shown.

`87c8b7c` makes both tests take the newest version from
standard/versions.yaml (`progress._newest`), not by its number: the
first reads the review counts of the newest house, open-default@4 (its
`tfl.ae.summary.rows` is provisional, SME-74), checks that open-default@3,
which marks no default, gives none, and confirms that row in a clone to
see the counts move by one; the second reads the newest catalog's
folder. Lesson 173: after a merge of main, `make test` runs once on the
merge commit, under a slot, before gates are queued. It ran on
`87c8b7c` in the worktree, under slot 0 by
`python -m specfirst.resources hold catalog4-make-test -- make test lint`:

```
2498 passed, 77 deselected in 6449.07s (1:47:29)
. scripts/env.sh && python -m ruff check .
All checks passed!
```

The last look found (H1) that `87c8b7c` had dropped the test's one
assertion on the unit filter of `review_counts` (a unit counts the
entries of its own only): `rows["tfl-demographics"]["review"]["pending"]
== 0`. `8c05f2a` puts it back, on the repository as it is and after the
edit of the clone: under open-default@4 tfl-demographics has 13 entries
with a default, none provisional, while mod-populations has 2 provisional
and tfl-ae-summary 1. The plant (scratch scripts plant_h1.sh and
plant_h1.py): `review_counts` is defined again in `specfirst.progress`
from its own source without the two lines `if unit not in entry.units:
continue`, and the test runs in the same process; then the test as it
is:

```
== planted: review_counts without its unit filter (expect 1 failed)
planted: review_counts without its unit filter
E       assert 3 == 0
tests/unit/test_progress.py:540: AssertionError
FAILED tests/unit/test_progress.py::test_confirmed_and_pending_come_from_a_house_that_marks_its_defaults
1 failed, 69 deselected in 13.29s
== the test as it is (expect 1 passed)
.                                                                        [100%]
1 passed, 69 deselected in 14.65s
```

The test sees the plant at its first assertion on tfl-demographics,
which counts all three provisional defaults without the filter.

The gates on `3603a84` ran before `8c05f2a`. On it, with the fixes of
the documents that follow it, the light set of a merge of documents
ran, with tests/unit/test_reviewlist.py (H5), unlocked under `nice
taskset -c 8-11` (scratch script light_h.sh, 06:16 to 06:22 UTC,
2026-12-11); CI runs the full unit tests on the merge into main:

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1695 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 162 rows, numbered 1 to 162, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q
147 passed in 334.13s (0:05:34)
```

**The merge `d00e0aa`.** By then main had moved again (site-2, real-6,
base), and `d00e0aa` merged it. Its conflicts were in CHANGELOG.md,
docs/lessons.md and standard/BACKLOG.yaml, none in src/ or tests/; both
sides are kept, and the lessons of catalog-4a became 149 to 156 (155
to 162 since `3603a84`, 166 to 173 since the merge of main at
`8facc96`). site-2
rewrites the progress page and keeps `progress._newest`,
`progress.review_counts` and `progress.Tree`, which the tests of
`87c8b7c` use. Every gate on `d00e0aa` runs the unit tests and lint of
the merge. catalog-4a ran first and alone on slot 2; the gates of slot 3
started only once its unit tests had passed (lesson 173). At 18:42 UTC
the runs of read-2b and read-1d were stopped with every other background
job of the machine; they ran again from the start (the base session's
rule after the stop: a gate without its final line is lost).

read-2b failed on `d00e0aa` in one unit test, and in nothing else: a
test of ops-1 that asks the free bytes of /tmp twice, once through a
folder not yet made, and holds them equal. Between the two calls the
free bytes moved by 4096. The log shows only the two numbers; that
other jobs wrote to /tmp then is inferred: other gates ran on the
machine at the time, among them this part's read-1d on slot 3, each
with its clone under /tmp. From
docs/reports/catalog-4a.read-2b.d00e0aa.gate.log:

```
>       assert resources.free_bytes(tmp_path / "not" / "yet" / "made") == resources.free_bytes(tmp_path)
E       AssertionError: assert 983389995008 == 983389990912
FAILED tests/unit/test_resources.py::test_free_bytes_asks_the_nearest_folder_that_exists
1 failed, 2560 passed, 91 deselected in 1261.12s (0:21:01)
```

The test is ops-1's (src/specfirst/resources.py), not this part's; it
passed in the unit tests of the nine other gates that ran to their end
on this commit. The base
session has it for ops. read-2b ran again on `3603a84` (below).

**The merge `3603a84`.** Main moved once more, to `4c86b7c`: issue-32,
the survival methods, with two new entries in the method registry and
the engine manifest. `3603a84` merged it. Its one conflict was
docs/lessons.md: issue-32's lessons 149 to 154 come first, and the
lessons of catalog-4a became 155 to 162, with the references to them.
src/specfirst/gates.py and tests/unit/test_gates.py merged by
themselves (main adds the gate issue-32 and its test, this part the
gate catalog-4a). Nothing in src/ or tests/ conflicted, so the gates of
`d00e0aa` keep their logs, and the unit tests and lint ran on the merge.
The base session added a rule for this merge: a change of the method
registry changes `registry_sha256` in every kit.yaml that `specfirst
gen` writes (and in every build record), so a gate that compares kit
bytes is checked on the merge. Two kinds of committed files name the
registry's bytes. env/engines.json, the engine manifest, holds its
SHA-256; issue-32 wrote it again on main, the release check and the
unit tests hold it to the registry, and no gate compares it with kit
bytes. On the worktree at `10e8cd1` (no file of env/ or
standard/methods/ differs from `3603a84`; scratch script
engines_check.sh, 2026-12-11):

```
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
```

read-2a's kept dry run (src/specfirst/harness/kept/)
holds it too: its task.json names the SHA-256 of
standard/methods/registry.json, and its binding.json the entries the
slice reaches (ADR-017), which issue-32 leaves as they were. No file of
kits/, docs/rounds/ or read-2c's kept replies
(src/specfirst/harness/replies/) names the registry (`git grep -l -E
'registry\.json|registry_sha256' 3603a84 -- kits docs/rounds
src/specfirst/harness/replies` finds none). So the gates that write
kits or task folders and check them again ran on the merge: read-2a
(the kept dry run, arm R), read-1a (it scores the kits of gen-2a),
gen-2a and gen-3a (they write kits and check them) and real-6
(it builds its kit twice and reproduces it), with catalog-4a first (its
unit tests and lint are those of the merge) and read-2b again. read-1d
and read-2c write kits in their gates too, but compare no kit bytes
with bytes made before: read-1d's round records hold counts, and
read-2c's kept round is keyed by requests built from the notes,
documents, house standard and entries of the task folder
(src/specfirst/harness/api.py), not from registry.json. issue-29 builds
the pilot, whose kit.yaml pins no registry. They keep their logs. The
gates on slot 2 that had not started on `d00e0aa` (gen-2a, gen-3a) were
taken out of that commit's queue by
their checked pids and run on the merge; site-1, site-2, issue-29,
issue-31 and real-5b stayed in the queue of `d00e0aa` on slot 3.

**The restart.** On 2026-12-10 at about 06:30 UTC a restart of the
machine by Windows Update stopped every job of every track. read-1a
and real-6 on `3603a84` and issue-31 on `d00e0aa` had not ended; real-6
let go of its slot at 06:30:04 with neither its last line nor the copy
of its log. By the base session's rule after the restart, a gate whose
log says PASS on the commit stands, and the others run again: on
2026-12-11 the gates that had not passed ran on `3603a84`, one after
another on slot 2, the kit gates first: read-1a, gen-2a, real-6, then
issue-31 and real-5b, which had not passed on any commit. All five
passed (the last rows of the table). So every gate above has passed on
a clean clone: of `3603a84` or `d00e0aa`, or, for the gates the merges
after `56a054b` do not reach, of `56a054b` or `abc6ec3`.

gen-2a and real-5b run tests/pilot, with its check of the lines a file
shares with the cached sources (lessons 147 and 154); their runs on
`3603a84` are the first that put this part's Python files through it
(the last look's H5). It names only the two files recorded as adapted
before this part, from docs/reports/catalog-4a.gen-2a.3603a84.gate.log
(real-5b's log has the same two lines):

```
== [7/13] pilot tests: SPECFIRST_STRICT=1 pytest tests/pilot -s -q
...
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
...
6 passed in 67.58s (0:01:07)
-- PASS pilot tests (67.9 s)
```

**The merge `5471ad9`.** Main moved by documents only, to `14c3a6d`
(the base session's SME list and review; docs/reports and docs/state),
and `5471ad9` merged it with no conflict. By the base session's rule of
2026-12-10 for such a merge (the new commits of main touch only docs/,
not docs/rounds/, CHANGELOG.md or PLAN.md, and nothing conflicts
outside docs/state/ and docs/lessons.md), no gate and no full
`make test` runs again; these run on the merge, in the worktree:

```
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1695 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 162 rows, numbered 1 to 162, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py -q
131 passed in 184.77s (0:03:04)
```

Each command exited 0 (scratch script light_m7.sh, 2026-12-11 05:46 to
05:50 UTC, the worktree's HEAD at `5471ad9`).

**The merge `8f92f98`.** Main moved by code, to `8facc96`: ops-1's
second amendment of ADR-034 (four slots of the heavy lock;
src/specfirst/resources.py) and read-3a (the spread of fresh runs,
ADR-038; src/specfirst/harness/). `8f92f98` merged it. Its conflicts
were CLAUDE.md and docs/lessons.md, none in src/ or tests/; the lessons
of catalog-4a became 166 to 173, with the references to them (in the
signed review only the "now ..." notes beside the numbers as signed).
No file of standard/methods/, env/, kits/ or the kept dry run differs
from `3603a84` (`git diff --name-only 3603a84 8f92f98 -- standard/methods
env kits src/specfirst/harness/kept` prints nothing), so no kit's bytes
move. By the base session's rule for a merge without a conflict in src/
or tests/, the gates keep their logs and `make test` and `make lint` run
on the merge: here as the gate catalog-4a on a clean clone of
`8f92f98`, whose checks "unit tests" and "lint" are those two commands
(a clean clone also holds none of the next part's files, which are not
committed). With main's code merged, the clean-clone script took a free
slot itself, with no flock or taskset by hand. It waited 49 minutes,
while the four slots were held by other tracks' jobs, and took slot 2
(scratch script chain7.sh, from 09:45 UTC; the last line of its wait
from its output):

```
heavy lock /run/lock/specfirst-heavy.2.lock: taken after 49 min (slot 2, processors 8-11)
```

The gate passed, its 18 checks with it. From
docs/reports/catalog-4a.catalog-4a.8f92f98.gate.log:

```
gate catalog-4a at commit 8f92f98719a5f0821bc812a8d68c7dff5edee243 (clean)
== [3/18] lint: ruff check .
All checks passed!
== [4/18] unit tests: pytest -m "not evidence" -q
2667 passed, 96 deselected in 1532.22s (0:25:32)
PASS  lint                 0.1 s
PASS  unit tests        1533.5 s
GATE catalog-4a: PASS
```

The clean clone's ASCII check counted 1715 files, the worktree's below
1717: the two are the next part's files, which are not committed.

The light checks on the merge, in the worktree (scratch script
light_m8.sh, 2026-12-11 09:45 to 09:52 UTC, `nice` only, no slot; the
review list's test because main changed docs/state/sme-review.md):

```
$ python -m specfirst.lessons --against origin/main
lessons: 173 rows, numbered 1 to 173, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ make ascii
ASCII check: 1717 files checked, 0 with non-ASCII bytes
$ pytest tests/unit/test_reviewlist.py -q
16 passed in 167.18s (0:02:47)
$ specfirst pushcheck commits origin/track/catalog4..HEAD
note: fa03091c1bbc changes scripts/pushcheck-allow.txt: read what it allows
pushcheck: origin/track/catalog4..HEAD: 249 commits, 988 files, 93140 lines scanned; 0 findings
```

Each command exited 0. `fa03091` is main's (read-1d); it allows the
placeholder `gate@example.invalid`, under a reserved top-level domain
that names no one.

## The review

The first pass (docs/reports/catalog-4a.review.md; a fresh context, on
`ba054f6` and `e26bf70` against `f7eb999`): signed on conditions, with
nothing that must be fixed. Its findings and what became of them, all in
`b2bff06`:

- F1, the test of equal counts held no equal counts: the tiny study has
  an eleventh subject, S11, a screen failure by its disposition event
  alone (as S9). `exclude_screen_failures` and `disposition_or_dosed`
  now hold eight subjects each, not the same eight, and the test asserts
  both; the docstrings say so.
- F2, five of the six spellings had no test: each spelling of SCRNFAIL
  is planted on its own for the layer without ARMNRS, each of the six of
  SCRNFAIL and NOTASSGN for RANDFL, and NOTASSGN in each spelling is no
  screen failure.
- F3, docs/state/std.md named a module in no commit: it now says
  catalog-4b adds `compile.unconfirmed.is_stamp`.
- F4: `i35.review-list` is accepted for catalog@4 (the list and its check
  against docs/state/sme-review.md); a new record,
  `i35.review-list-gate`, waits for catalog-4b.
- F5: "What it does not do" names the planned arms of
  `tfl.columns.arms` that no template builds yet, the six readers that
  still test record version 1, and the review checks that run on the
  house's default records only.
- F6: ADR-029's status records the approvals of 2026-12-08 through the
  base session, the restriction of ADAE and ADVS among them (SME-65).
- F7: catalog.yaml and the knowledge of `tfl.columns.arms` say "per
  recommendation, pending SME review" with their points (SME-70 to
  SME-72), and so do the headers of defaults.yaml (SME-73, SME-74);
  `design.crossover` cites ICH E9, section 3.1.2 (crossover design).
  For `design.ascending_dose_cohorts` catalog.yaml says that no public
  source is named yet (ICH E4 describes parallel, crossover and titration
  designs, not sequential cohorts).
- F8: the test that compared a rule's build with the other rules'
  expected sets is gone (the build of each rule against its own set
  holds it); the probe of the threshold names its three pairs instead of
  `all`; the comment of the planted statement says what is planted.
- F9: FIXCOMMIT is filled; the block of `status --review` says what it
  cuts; "above the threshold in one arm". FACTS, SCRIPT, TESTS and GATE
  are filled from the runs above.
- F10: the template's filter reads DSCAT (a disposition event SCREEN
  FAILURE; planted, "The tests of the review's fixes"); ADR-029, decision
  2, says the schema holds the pattern of `point`; CLAUDE.md names
  `specfirst status --review`; `backlog.ISSUES` lists #34, #35, #36 and
  #42. The file names of the review log (PLAN.md section 7.6 and the
  schema's description say decisions.log.jsonl) stay for catalog-4b's
  amendment of section 7.6 (docs/state/std.md says so); the pooled
  part's kind is under "What it does not do". The two changes that reach
  every version ("Provisional: " as a note, the all-null ARMNRS of the
  tiny DM) change no output, as the review found; nothing to fix.

With the fixes, the points of docs/state/sme-review.md (main, `bda8b88`,
merged as `38df336`) are in open-default@4: SME-64 for
`pop.adsl.subjects`, SME-74 for the other four items, and the schema's
examples name them.

The second pass (the same file, "Second pass"; a fresh context, on
`b2bff06`, `4519a55`, `3467677` and the merge `277106f`): signed on
conditions, with nothing that must be fixed; its conditions before the
merge into main were G1, G2 and G3. Its findings and what became of
them:

- G1, the readers of `record_schema` that know version 1 alone: "What it
  does not do" and docs/state/std.md name std-3's edit/loop.py
  (`edited_record`, `custom_record`) in place of machine/decisions.py,
  which moves to the bullet on the review checks; "What is left" says
  that `specfirst edit` compiles as `specfirst rebuild` does, so
  catalog-4b's refusal reaches it and catalog-4b tests it there
  (`abc6ec3`).
- G2, five targeted files in no run (test_records.py,
  test_records_v1_slice.py, test_layout_terms.py, test_layout_std2c.py,
  test_standard_form.py): the gate's check "unit tests" (`pytest -m "not
  evidence" -q`) runs them, and it passed on the clean clones of
  `abc6ec3` (2115 passed) and of `56a054b` (2275 passed); "The gate".
- G3: the reading note of `pop.adsl.subjects` says a disposition event
  SCREEN FAILURE, a disposition record of the category DISPOSITION EVENT
  (`abc6ec3`). The note on SME-61's option (c) went to the base session.
- G4: ADR-029's status says what each date covers: 2026-12-07 approved
  the change of `randomized_subject` and the file of a kit's review
  lines, 2026-12-08 the texts (`abc6ec3`).
- G5: the knowledge of `tfl.columns.arms` says that no public source is
  named yet, as catalog.yaml and SME-72 do (`abc6ec3`).
- G6: the confirmed record of `trt.start.source` in
  tests/unit/test_catalog4.py names SME-01, its point (`abc6ec3`).
- G7: the plant of the spellings is shown, not reasoned: "The tests of
  the review's fixes" takes `scrnfail` out of the layer without ARMNRS
  and `Notassgn` out of RANDFL in a copy of the standard, and exactly
  the two tests of those spellings fail.
- G8: the paragraph under the pilot's facts says the SDTM's AE and VS
  (`abc6ec3`); the note on SME-64 and SME-74 went to the base session.
  The signed passes keep the lesson numbers they were written with; at
  each merge of main the author added the current number beside them
  ("now 166 to 171", "now 172") and changed nothing else in them.

The second pass left "The gate", this section and the gate logs to a
short last look by a fresh context. The last look (2026-12-11, the
commits up to `30c5f15`; "Last look" in
docs/reports/catalog-4a.review.md) signed on the conditions H1 to H4,
must-fix none. It closed G2: the gate's check "unit tests" runs the
five files, none of them deselected, and it passed on the clean clones
of `abc6ec3`, `56a054b`, `d00e0aa` and `3603a84`. It found the
conditions of both earlier passes met. Its findings:

- H1, should fix: `87c8b7c` had dropped the progress test's one
  assertion on the unit filter of `review_counts`. `8c05f2a` puts it
  back and its plant fails ("The gate", at `87c8b7c`).
- H2, should fix: the bullet of F7 above said that no public source
  describes cohorts at ascending doses; it now says what catalog.yaml
  says, that none is named yet.
- H3, should fix: two sentences of "The gate" did not state the base
  session's rules as given. The paragraphs on `97612c7` and `3603a84`
  now state each rule, name the gates it reaches and say why the others
  keep their logs (for `3603a84`: which committed files name the
  registry's bytes, with the command).
- H4, should fix: the status in docs/state/std.md said that the gates
  pass while five had not ended. It now says which have passed where.
- H5, notes: gen-2a's and real-5b's runs on `3603a84` are the first to
  put this part's Python files through tests/pilot and its check of
  lines shared with the cached sources (lessons 147 and 154). The rule
  for a merge of documents runs no test_reviewlist.py, which reads
  docs/state/sme-review.md, a file such merges change; this branch adds
  it to the light set of its merges of documents, and the base session
  has the note.
- H6, notes: the line of `catalog-entry` in CHANGELOG.md says version 1
  from `catalog@2` (the slip was main's). "The gate" now quotes what is
  left of repo-1's run on `ea7a40a`, says that the writes to /tmp under
  read-2b's failure are inferred, and reads "the last merge of main
  that ran gates" and "2 of the records open".

Addendum 1 of the last look found H1 to H4 met by `8c05f2a` and
`10e8cd1`, and the coverage of `8c05f2a` (the light set, then CI on
the push and the merge) acceptable. It added H7, should fix:
env/engines.json, too, holds the registry's SHA-256, which the
paragraph on `3603a84` in "The gate" did not say; it now says so, with
the check of the manifest. H8, a note: the status now opens with
"every gate of catalog-4a has passed on a clean clone (the last run of
each passes)".

Addendum 2 of the last look checked the runs of 2026-12-11 on `3603a84`
(`7e4d373`), the merge `8f92f98` and its gate (`daf9149`), with main at
`8facc96`: the conditions for the merge into main still hold, must-fix
none; signed on one condition, H9.

- H9, should fix: the paragraph above quoted the status in words it
  does not hold; it now quotes the status's own words.
- H10, notes: the status in docs/state/std.md and this section now give
  the verdict of addendum 2. If main moves on from `8facc96` before the
  merge into main, the base session's rules for a merge of main apply
  again, with the lessons check and the pushcheck of the new commits.
- H11, small notes, no condition: documents quote the registry's two
  SHA-256 values too, but no check reads them; "the others run again"
  in the restart paragraph covers gen-2a, which had not started on
  `3603a84`; the last look's other numbers of lessons describe the tree
  of `30c5f15` and stay as signed.
