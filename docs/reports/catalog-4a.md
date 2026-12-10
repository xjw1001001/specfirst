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
version nobody has; found by the gate on a clean clone, lesson 155),
`3467677` (the pilot's facts and their script), `277106f` (merges main:
std-3; the lessons of catalog-4a become 104 to 110), `abc6ec3` (the
review's second pass and its fixes), `56a054b` (merges main: read-2c;
the lessons become 107 to 113), `97612c7` (merges main: read-2b,
repo-1, site-1, read-1d, the amendment of ADR-034; the lessons become
127 to 133), `ea7a40a` (the changelog's lines of ADR-029 and ADR-030,
the gate logs so far, this report's commits and plant run; documents
only), `87c8b7c` (site-1's tests of the progress page read the newest
version, now the draft version 4; found by the gate on a clean clone,
lesson 156), `d00e0aa` (merges main: site-2, real-6, base; the lessons
become 149 to 156), then commits of documents only: this report's gate
and review, the gate logs, the state, and the review's last look.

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
gate on a clean clone of `b2bff06` failed in the first (lesson 155) and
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

GATE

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
  `design.crossover` cites ICH E9, section 3.1.2 (crossover design). No
  public source describes cohorts at ascending doses enrolled one after
  another (ICH E4 describes parallel, crossover and titration designs);
  catalog.yaml says so.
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
  ("now 149 to 154", "now 155") and changed nothing else in them.

The second pass left "The gate", this section and the gate logs to a
short last look by a fresh context; it is the last part of
docs/reports/catalog-4a.review.md.
