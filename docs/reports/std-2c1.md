# std-2c1: version 3 as a draft (ADR-024)

Work package std-2 (PLAN.md section 13.4), track std, part std-2c, first
half. Version 3 of the standard (`catalog@3`, `open-default@3`) is built
as drafts and held by the checks of the standard, so that the owner can be
asked to freeze it. ADR-024 (accepted 2026-12-04) decides what version 3
holds. The choices within it are the executor's: per recommendation, and
pending SME review where they are domain points.

The second half, std-2c2, moves the slice to the frozen version 3: the
default pair, the generator, the natural texts, and the kept dry run with
F7. It waits for the base session's answer on the split.

`catalog@1`, `catalog@2`, `open-default@1` and `open-default@2` are not
changed (the gate's check "frozen"). No model was called.

Commits on track/std, from main `5bf0803` (std-2b merged):

| Commit | What |
| --- | --- |
| `44e076a` | the drafts, copies of version 2 |
| `fc56396` | decisions 1, 2, 5, 6 and 7 |
| `c249dc1` | decision 3 |
| `20c77c3` | the end-of-treatment alternative of decision 7 |
| `96e7a99` | SME-37 |
| `3a325c4` | decision 4 and the gate std-2c1 |

The commits of documents after them: this report, its gate log, the
review, docs/state/std.md.

## What changed

### Decisions 1, 2, 5, 6 and 7 (`fc56396`)

- **The decision record, version 1.** This is
  `standard/schemas/decision-record.v1.schema.json`, the record schema of
  `catalog@3` (standard/versions.yaml). It changes four things:
  - `class` is split into `source` and `scoring`;
  - `scope` is reserved;
  - a citation may carry a sha256;
  - a quirk or a conflict of one place carries its evidence.

  PLAN.md 4.3 and 4.5 are amended (point C).
  `specfirst.compile.records` maps a record of version 0 to 1, and checks
  a statement against the rendering of its value.
- **The gaps std-2a found:**
  - `trt.end.source/last_ex_record_end_else_disposition`;
  - the entry `ae.teae.no_start`, in place of the fixed rule of
    `ae.teae.start`;
  - `pop.efficacy.rule/post_baseline_records_of_scales`;
  - `demo.bmi.rule/derived_rounded`.
- **ADVS:**
  - the entry `bds.timepoint.handling`. `one_per_visit` is the house
    default and refuses two time points or positions of a parameter in
    one visit; `per_timepoint` carries ATPT and ATPTN;
  - ASEQ is the key;
  - DTYPE is null on a collected record;
  - the unscheduled visit without VISITDY (`i21.no-visitdy`).

### Decision 3: the ARS text from the records (`c249dc1`)

The compiled ARS stays value-pure: the scorer, bind_tables, the variant
checks, edit/rebuild and gen.separate compare it whole.

Where a compile is written as a study's reporting event,
`specfirst.compile.arstext` adds what the records say. That is the
`specfirst compile` CLI now, and the gold of a generated kit with std-2c2.
It does so for a catalog whose records are of version 1 only.

- **The reason of each analysis** comes from the record of
  `tfl.output.include` of its family:
  - a house default gives the sponsor term HOUSE DEFAULT;
  - a stated record gives SPECIFIED IN PROTOCOL when it cites the
    protocol, else SPECIFIED IN SAP when it cites the SAP, else the
    sponsor term STUDY INPUT when it cites the study's answers, whatever
    the order of its citations;
  - otherwise the template's reason stays, with a warning.
- **documentRefs** come from the citations of the records that bind an
  analysis, its analysis set, its data subset and its groupings. Each is a
  NamedDestination, one reference per document.
- **referenceDocuments** come from the cited documents, and the
  **descriptions** from the statements.

The house's ARS templates of `open-default@3` give two more things:

- the safety tables the sponsor purpose SAFETY;
- every Title section the population line from `tfl.population`.

`ars_problems` refuses a sponsor term that nobody declares, and a
document reference to a document the event does not list. The defects
suite plants both.

The pair's house defaults, compiled with the five records the house gives
no default (scratchpad script `arsshow.py`, its output cut to its lines on
the ARS file):

```
$ specfirst compile --decisions base.jsonl --defaults --catalog catalog@3 --house open-default@3 --out c
compiled 63 decisions into 35 files in /tmp/sf-c3-dej2bss8/c  exit 0
ars/reporting-event.json: 32 analyses; reason {'TermEx_Reason_HOUSE_DEFAULT': 32}; purpose {'EXPLORATORY OUTCOME MEASURE': 18, 'TermEx_Purpose_SAFETY': 14}; documentRefs 32; referenceDocuments ['house']; sponsor terms ['TermEx_Purpose_SAFETY', 'TermEx_Reason_HOUSE_DEFAULT']
   first analysis: {"id": "An_DM_N", "description": "The planned outputs include the demographics table. The analysis set of the demographics table is the randomized set.", "reason": {"sponsorTermId": "TermEx_Reason_HOUSE_DEFAULT"}, "purpose": {"controlledTerm": "EXPLORATORY OUTCOME MEASURE"}, "documentRefs": [{"pageRefs": [{"pageNames": ["pop.randomized.rule", "tfl.output.include/tfl-demographics", "tfl.population/tfl-demographics", "trt.planned.source"], "refType": "NamedDestination"}], "referenceDocumentId": "house"}]}
```

### Decision 7: the end-of-treatment record of the pilot (`20c77c3`)

`bds.eot.record/last_analysis_visit` takes the slot `after`. Its
end-of-treatment record repeats the last analysis visit after the stated
one, whatever its date.

- **Its sources:**
  - admiral's ADVS template, which takes the last record in a window of
    visits;
  - Pilot 7's advs.yaml, which takes the last visit after Week 2.
- **The template.** The eot row ranks the post-baseline analysis visits by
  `_AVISITNPB`, then the date, then VSSEQ.
- **Also in the commit:** its phrasings and reading note, the probes
  `last_visit_after_treatment_end` and `last_visit_early`, its migration
  line, and the backlog record `i17.eot-last-visit` (done).

`test_catalog3_on_tiny.py` builds it on the tiny study. S1's last SYSBP
record (Week 6) lies after its treatment end date:

| Rule | S1's SYSBP end-of-treatment record |
| --- | --- |
| the default | Week 4, the last on or before the treatment end |
| `after: 2` | Week 6 |
| `after: 9` | none |

### SME-37 in `specfirst.machine.smefacts` (`96e7a99`)

The count std-2a made by a script outside the repository (G4) is now
printed by `python -m specfirst.machine.smefacts`. It compares two sets of
vital signs grids of the reference build, cell by cell:

- the grids of the build;
- the grids of its ADVS with each record that repeats a visit after Week
  24 replaced by the last visit on or before it.

It counts the cells under the headings End of Treatment and End of
Treatment Change from Baseline, and elsewhere. On the pilot (under the
lock):

```
SME-37: End of Treatment records 2496; the build's rule (the last analysis visit after Week 2) gives the visit of 2496; 1220 repeat a visit after Week 24: under the SAP's reading 1220 take an earlier visit and 0 have none on or before Week 24
SME-37: Out14-3-3-1a: 69 of the 120 cells of the End of Treatment rows change under the SAP's reading; 0 cells of other rows change
SME-37: Out14-3-3-1b: 69 of the 120 cells of the End of Treatment rows change under the SAP's reading; 0 cells of other rows change
```

These are the 69 cells of each grid of std-2a's report, now with their
denominator: the statistic rows under the End of Treatment headings, n
included.

### Decision 4: the layout templates in layout spec v0 (`3a325c4`)

The four house layout templates of `open-default@3` are rewritten from
layout draft 0 into layout spec v0: demographics, AE summary, organ class
and term, and vital signs by visit. With them `specfirst.machine.grid`
builds the grids of a generated kit.

ADR-003's amendment of std-2c adds what draft 0 held and v0 did not. Each
key is optional, and a layout without them is built as before:

- **Columns and patterns:**
  - `columns.total`: the total column, from the twins of the analyses with
    a suffix;
  - `columns.order`, which gen.gold reads before the engines run;
  - `rounding`, the rounding rule of every pattern.
- **`zero`:** the cell of a count of zero, listing the ARD rows of the
  parts it shows.
- **Terms blocks:**
  - the sorts `descending` and `descending_in_column`;
  - `threshold`;
  - a part of another analysis split the same way, and `nested.parts`;
  - in an analyses block, a part of the same records (the events of the
    row "any event").
- **Groups blocks:** a groups block on a data-driven grouping (the
  categories of the demographics).
- **Part keys:**
  - `below`: a p-value under the smallest shown;
  - `relative`: the decimals of the data plus k.

**The compiler and the checks:**

- the compiler reads the output ID of either form;
- the compiler keeps the analyses an analyses block can still show when a
  decision leaves one out;
- the compiler makes a family wait when its header block goes;
- the template helper `statistic_part` writes a statistic's part by
  `tfl.decimals.rule`;
- `checks.layout_problems` holds a v0 layout against the compiled
  reporting event;
- the demographics template lists the row Q1, Q3 where `tfl.demog.stats`
  names the quartiles.

**Decision 4's check**, `specfirst.gen.layoutcheck`, the gate's check
"layout v0":

1. On every kit of the gate gen-2a's seed, the kit's decisions are
   migrated to `catalog@3` and compiled with the pair.
2. The AE summary is built from the v0 template with the kit's own
   reporting event and ARD.
3. It is compared, cell by cell, with the grid and the mock shell the kit
   holds from `specfirst.gen.display` (draft 0).

The AE summary is the one output a generated kit builds. The run in the
worktree (scratchpad `run_layoutcheck.py`, under the lock):

```
kit 1: 4 rows, 20 cells, 5 columns; 0 differences of the grid and the shell; migration: ae.teae.start@mod-ae-emergence: changed: ae.teae.start/by_time_when_collected means something else in catalog@3; a person decides
kit 2: 6 rows, 24 cells, 4 columns; 0 differences of the grid and the shell; migration: ae.teae.start@mod-ae-emergence: changed: ae.teae.start/at_or_after_first_dose_time means something else in catalog@3; a person decides
[kits 3 to 9 alike]
kit 10: 7 rows, 14 cells, 2 columns; 0 differences of the grid and the shell; migration: ae.teae.start@mod-ae-emergence: changed: ae.teae.start/at_or_after_first_dose_time means something else in catalog@3; a person decides
layout v0 against draft 0: 211 cells of 10 kits, 0 differences
planted: a cell of the kit's grid with another text: reported
planted: brackets about the percentages of the layout: reported
RESULT PASS
```

The migration does not carry `ae.teae.start`. In version 3, an event
without an analysis start date is the separate decision `ae.teae.no_start`
(`fc56396`), so the base vector's record stands in for it. The AE
summary's grid does not read it.

The other three templates are compiled on the variants of the unit tests
and held against their reporting events (`test_layout_std2c.py`). No
generated kit builds them yet.

**The pilot is unchanged.** The grid, layout and build code changed, so
the pilot kit was built twice under /tmp: once from main `5bf0803`, once
from `3a325c4`. The 176 files of the two builds were compared:

```
6 files differ; 3 differ beyond the tree path; grids: 20 files
grids and shells: identical bytes
```

The three are the engines' `meta.json`; they differ only in their run
times (`seconds 2.5 | 2.44`, `seconds 2.18 | 1.79`).

## The pilot by result over version 3 (scratch)

ADR-024, decision 7: six or seven of the pilot's custom records of
ADR-025 become catalog records over version 3, and std-2c holds each by
result. The pilot kit may not name a draft, so the checks below ran on
copies of `3a325c4` under /tmp. Nothing of them is committed. The steps
(the session's scripts `byresult3.sh`, `byresult3b.sh` and `pilot3.py`):

```
git archive -o sf-new.tar 3a325c4                  # Windows git
# under WSL, with the worktree's scripts/env.sh sourced:
mkdir /tmp/sf-v3 && tar -xf sf-new.tar -C /tmp/sf-v3 && cd /tmp/sf-v3
# kits/cdiscpilot01/kit.yaml: standard: {catalog: catalog@3, house: open-default@3}
# run 2 only: the edits of gold/decisions/safety.jsonl and gold/sockets.yaml below
export SPECFIRST_ROOT=/tmp/sf-v3 PYTHONPATH=/tmp/sf-v3/src
flock /run/lock/specfirst-heavy.lock taskset -c 0-3 python -m specfirst build cdiscpilot01
flock /run/lock/specfirst-heavy.lock taskset -c 0-3 python -m specfirst check cdiscpilot01 --by-result --out byresult.json
```

The check reads only the id, unit and value of a record
(`byresult.decision_of`), so the kit's records of version 0 are read as
they stand under `catalog@3`; the record schema is not checked. In run 1
the kit's `ae.teae.start` record (`on_or_after_first_dose_date`) is taken
by its id under version 3. The kit has no record of `ae.teae.no_start`:
its custom record `custom:teae-no-start-date` stays, with the TRTEMFL
socket that names it.

**1. The kit as it stands, over the pair:**

```
by result: all 12 decisions at once: every cell of every dataset unchanged
by result on cdiscpilot01 (catalog@3, open-default@3): 73 records
  adam_covered       12
  ...
  custom             30
  probes             12: 12 changed, 0 same, 0 fails
by result: PASS
```

The 22 group, probe and "all at once" lines of the run equal those of
std-2a's run over version 2 (docs/reports/std-2a.md, "The result"):

```
$ grep -E "^by result: (group|probe|all)" byresult3.log > run1.lines
$ awk 'NR>=60 && NR<=100' docs/reports/std-2a.md | grep -E "^by result: (group|probe|all)" > std2a.lines
$ wc -l run1.lines std2a.lines; diff std2a.lines run1.lines && echo "no difference"
  22 run1.lines
  22 std2a.lines
  44 total
no difference
```

**2. Three custom records rewritten as catalog records:**

| Custom record | Catalog record over version 3 |
| --- | --- |
| `custom:trt-end-last-record` | `trt.end.source` `{rule: last_ex_record_end_else_disposition}` |
| `custom:pop-efficacy-scales` | `pop.efficacy.rule` `{rule: post_baseline_records_of_scales, scales: [the QSCAT names of ADAS-Cog and CIBIC+]}` |
| `custom:demog-bmi-rounded` | `demo.bmi.rule` `{rule: derived_rounded, decimals: 1}` |

The ADSL sockets that gave `_TRTEDTC` and `_TRTEDTCM` for the custom
record were removed; the fragment computes them. The other records and
sockets are the kit's. The output:

```
by result: group 3 (trt.start.source (mod-treatment), trt.end.source (mod-treatment), trt.date.imputation (mod-treatment)): every cell of every dataset unchanged
by result: probe trt.end.source (its columns missing): 213087 cells change
by result: group 8 (pop.efficacy.rule (mod-populations)): every cell of every dataset unchanged
by result: probe pop.efficacy.rule (its columns missing): 44587 cells change
by result: group 10 (demo.bmi.rule (mod-demographics)): every cell of every dataset unchanged
by result: probe demo.bmi.rule (its columns missing): 357 cells change
by result: all 15 decisions at once: every cell of every dataset unchanged
by result on cdiscpilot01 (catalog@3, open-default@3): 73 records
  adam_covered       15
  adam_not_covered   0
  outside            2
  no_adam            1
  table              28
  custom             27
  datasets no record reaches: ADLBC, ADLBH, ADLBHY, ADQSADAS, ADQSCIBC, ADQSNPIX, ADTTE
  probes             15: 15 changed, 0 same, 0 fails
by result: PASS
```

**Not held by result:**

- **`ae.teae.no_start` `{rule: not_emergent}`.** The house's TRTEMFL is
  the house's fixed rule over the fragments' `_TESTART`, `_TEEND` and
  `_TENOSTART`. It writes Y or no value; Pilot 7 writes Y or N. Sockets
  version 0 (ADR-025) allows two bridges here, and neither works:
  - The empty text is the only form `missing` may take.
  - A derivation must name the custom record it stands for. With the
    custom record gone, it names none.

  So the bridge needs an amendment of the sockets: a derivation of the
  house's fixed rule that differs from it only in form. In scratch, the
  check refused both `missing: "'N'"` and the house's TRTEMFL brought in
  (`bring`; the reference has it already). This is work for std-2c2.
- **The ADVS records** `bds.timepoint.handling/per_timepoint`,
  `bds.baseline.rule/scheduled_baseline_visit`,
  `bds.window.table/nominal_visit` and `bds.eot.record/last_analysis_visit`
  were not tried. Their fragments read the house's BDS chain (`_SCHED`,
  `_AVISITNPB`, `_POST`, `_ELIG`), which Pilot 7's advs.yaml does not
  hold. Two differences go beyond form:
  - The pilot's analysis visits leave out the ambulatory ECG visits and
    RETRIEVAL. `nominal_visit` takes every scheduled visit, and the pilot
    names a visit in title case and numbers it by its week.
  - The pilot's end-of-treatment AVISITN is 99, where the catalog's is
    9999 in the definition of every alternative of `bds.eot.record`,
    `last_analysis_visit` included. admiral's ADVS template, the public
    source of that alternative, numbers the record 99 too (read at commit
    `1a14e9e`, now recorded in catalog@3/sources.yaml).

  admiral's template (lines 125-144 and 250-262 at `1a14e9e`) sides with
  the pilot on more than the number. Its AVISIT leaves out the SCREEN,
  UNSCHED, RETRIEVAL and AMBUL visits, and names and numbers a visit as
  the pilot does (title case, the week). Its end-of-treatment record is
  bounded above (`AVISITN <= 13`) and chosen by date first;
  `last_analysis_visit` has no upper bound and orders by visit number
  first. So neither public source backs the catalog on the visit subset,
  the visit's name and number, or the end-of-treatment number (per
  recommendation, pending SME review).

  Whether these are differences of form (a socket) or of rule (a slot or
  an alternative of the catalog) is not settled. On what is known, the
  pilot's records `custom:advs-nominal-visits`,
  `custom:advs-baseline-visit` and `custom:advs-eot-last-visit` stay
  custom over version 3. So decision 7's "six or seven" records become at
  most four: the three held above, and `ae.teae.no_start` once the sockets
  are amended.

  These alternatives are held on the tiny study (`test_catalog3_on_tiny`)
  and by the checks yamaa and run of the gate. The facts of the pilot are
  in smefacts.

## Choices per recommendation, pending SME review

- **The sponsor term STUDY INPUT.** A record of `tfl.output.include`
  stated by an answer of the study (`answers`) is neither SPECIFIED IN
  PROTOCOL nor SPECIFIED IN SAP. ADR-024 names only the protocol, the SAP
  and the house default.
- **`bds.eot.record/last_analysis_visit`:**
  - its slot is the number of the analysis visit (`after: 2`), not the
    visit's name;
  - the order of the analysis visits is by number, then date, then VSSEQ.
- **The labels and cell templates of the four house layout templates:**
  - "Mean (SD)" as `{mean} ({sd})`;
  - the vital signs headings "<visit>: observed value" and
    "<visit>: change from baseline" when stacked (the by_groups block by
    parameter, then visit; the grid fills `{group}` with the visit);
  - the p-value in the first row of a characteristic.

## What it does not do

- **The readers of compiled layouts stay on version 2.** They read layout
  draft 0 and stay on the pair `catalog@2`, `open-default@2` until std-2c2
  moves the default pair to version 3. They are `specfirst.gen.gold`,
  `gen.display`, `specfirst.edit.rebuild`, `score.candidate`,
  `score.pilot`, `score.defects`, `gen.separate` and the harness's
  binding.
- **`tfl.decimals.rule` `relative_to_data`.** The layout states the rule
  (`relative`). The grid refuses such a part until it is given the
  decimals of the data (backlog `i23.relative-decimals`; it waits for
  std-2c2 and the generator). It is the house default of both units, so
  under the house defaults the demographics and vital signs templates of
  version 3 compile but do not build into a grid yet. If the decimals of
  the data are found by the grid's builder from the data, the fix is code
  only; if they have to come through the ARS (an operation per summarized
  row), the house's ARS templates change, and that is a version 4.
- **ADR-024, 2d.** The evidence of the 11 conflicts of one place is
  written when the pilot's records move to version 1, in std-2c2.
- **The generated kits build the AE summary only.** So decision 4's check
  holds that one template on kits. The other three are held on toy events
  and on their compiled reporting events.
- **The pilot by result.** It covers three of the new alternatives, not
  `ae.teae.no_start` or the ADVS records (see above).

## The freeze

ADR-024, decision 9: std-2c ends with its gates on clean clones and a
signed review; then the owner is asked to freeze version 3.

Recommended (A): freeze `catalog@3` and `open-default@3` as they stand
at the merge of std-2c1. Three things back it:

- **The pilot.** Its 12 catalog records reproduce over version 3 (a
  scratch run, above), and so do three of the new alternatives.
- **The layouts.** Decision 4's check passes, and the pilot's grids are
  unchanged byte for byte (and real-3 holds them on a clean clone).
- **The checks of the standard** pass on the pair.

**Known risks, not hypothetical:**

- The pilot's three ADVS custom records stay custom over version 3 on
  what is known now: its end-of-treatment AVISITN 99 against the
  catalog's 9999, and its analysis visits that leave out the ambulatory
  ECG visits and RETRIEVAL. admiral's ADVS template does as the pilot
  does on all of these, and bounds the end-of-treatment record above;
  so a version 4 for the ADVS alternatives is likely, not only possible
  (pending SME review).
- `ae.teae.no_start` waits for an amendment of the sockets (ADR-025)
  before it can be held by result; the amendment is code, not a version.
- `relative_to_data`, the house default of the decimals, does not build
  into a grid yet (above); a version 4 if the fix needs the ARS.

A version 4 is a mechanical copy and a migration line (ADR-020); version 3
does not change.

**The alternative (B):** hold the freeze, and first:

- put in `last_analysis_visit` the end-of-treatment visit number (both
  its sources, admiral and the pilot, number the record 99) and an upper
  bound of the visits (admiral's `AVISITN <= 13`), and in `nominal_visit`
  a visit subset and the visit's name and number (admiral's and the
  pilot's title case and week);
- amend the sockets and bridge the house's BDS chain to Pilot 7's ADVS, to
  hold the ADVS records by result over the draft;
- settle how the decimals of the data reach the grid.

B buys a version 3 that may already carry the pilot's ADVS and the
decimals rule. It costs std-2c2-sized work before the freeze, and the slice
(std-2c2) and the matrix (std-2d) wait on the freeze meanwhile. A is
recommended because a version 4 is cheap and std-2d needs a frozen
version.

The owner's answer (2026-12-05, through the base session, in translation):
"Freeze now (Recommended)", option A. ADR-024 records it ("The owner's
answers of 2026-12-05"). Version 3 is frozen as merged in `4d539f6`: only
the marks of its two folders changed (README files, the comment of
`catalog.yaml`, the date of the house's change log, STANDARD.md rendered
again), and two README lines: the house's now names the source
`house_default` of a record of version 1 (STANDARD.md already did), and
the catalog's names the gate std-2c1 in place of catalog-2b. No entry,
template, default, parent spec or source changed. Trees: `catalog@3` `4e3a7bd1e61b2d0646d93b49d08093b985891832`,
`open-default@3` `c2f4f54558cf046792a3297e5f281f36360153bf`. The known risks
above are records of standard/BACKLOG.yaml for a version 4:
`i17.eot-visit-number`, `i17.visit-subset`, and `i23.relative-decimals`
(code, and a version 4 if its fix needs the ARS or the layouts). The gate
std-2c1 on a clean clone of the freeze commit is in "The gate on the
freeze" below.

## The gate

Three gates ran on clean clones of `3a325c4`, one after the other under
the lock, with `scripts/clean_clone_gate.sh <wp>`. All three passed:

| Gate | Time (UTC) | What it holds |
| --- | --- | --- |
| std-2c1 | 09:52 to 10:07 | version 3 |
| real-3 | 10:07 to 10:27 | the pilot's grids, against the CSR and the shells |
| std-2b | 10:27 to 10:48 | `specfirst rebuild`, which reads the compiler |

The log of std-2c1 on `3a325c4` is
`git show 9b353a6:docs/reports/std-2c1.gate.log`;
docs/reports/std-2c1.gate.log now holds the run on `ad9ee8f` (after the
review, below), the same checks with the same results. The summary on
`3a325c4`:

```
gate std-2c1 at commit 3a325c472d3012bb17036e10b651becc43431353 (clean)
...
layout v0 against draft 0: 211 cells of 10 kits, 0 differences
planted: a cell of the kit's grid with another text: reported
planted: brackets about the percentages of the layout: reported
PASS  environment          0.5 s
PASS  pins                 1.2 s
PASS  lint                 0.1 s
PASS  unit tests         632.2 s
PASS  frozen               0.1 s
PASS  catalog              0.8 s
PASS  public sources       0.0 s
PASS  round trip           0.3 s
PASS  yamaa check         13.0 s
PASS  yamaa run            9.6 s
PASS  ARS schema           1.0 s
PASS  house standard       0.3 s
PASS  migration            0.2 s
PASS  backlog              0.1 s
PASS  defaults             0.0 s
PASS  templates            0.2 s
PASS  layout v0           56.0 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE std-2c1: PASS
```

The other two, as the session's script printed them (each gate's last
lines):

```
== real-3 start 10:07:47
== real-3 exit 0 10:27:16
103 passed in 179.81s (0:02:59)
PASS  unit tests         632.1 s
GATE real-3: PASS
== std-2b start 10:27:16
== std-2b exit 0 10:48:32
9 passed in 33.33s
PASS  unit tests         632.4 s
GATE std-2b: PASS
```

The gate std-2c1 is the checks of catalog-2b on the pair
(`catalog@3`, `open-default@3`), with two additions:

- the migration from `catalog@2`;
- the check "layout v0" (decision 4).

Its check "frozen" compares the git trees of the frozen versions:
`catalog@1`, `catalog@2`, `open-default@1` and `open-default@2` are
unchanged.

## The gate on the freeze

The gate std-2c1 on a clean clone of the freeze commit `809d4f6`, with
`scripts/clean_clone_gate.sh std-2c1` under the lock: PASS, 19 of 19
checks, 16:39 to 16:57 UTC. The log is docs/reports/std-2c1.freeze.gate.log.
The commits after it change docs and standard/BACKLOG.yaml only (the
review's pass 3); the backlog check holds the changed records (`backlog: 0
problems`, run again on the fix in the worktree).

```text
$ git diff --stat 4d539f6 809d4f6 -- standard/catalog@3 standard/houses/open-default@3
 standard/catalog@3/README.md               | 11 ++++++-----
 standard/catalog@3/catalog.yaml            |  5 +++--
 standard/houses/open-default@3/README.md   | 10 ++++++----
 standard/houses/open-default@3/STANDARD.md |  4 ++--
 standard/houses/open-default@3/house.yaml  |  2 +-
 5 files changed, 18 insertions(+), 14 deletions(-)

$ scripts/clean_clone_gate.sh std-2c1    (clone of 809d4f6)
gate std-2c1 at commit 809d4f64a935d130657fc05bebcf5c360f811855 (clean)
== [5/19] frozen: specfirst.compile.gate.frozen_check
catalog@1: frozen 2026-11-17, tree a25d42c08d37352131b9320a62c7fa2ce266cb9b (frozen as a25d42c08d37352131b9320a62c7fa2ce266cb9b)
catalog@2: frozen 2026-11-21, tree 1a3dcc6575849a57f47257b8daaf5eb30d995be9 (frozen as 1a3dcc6575849a57f47257b8daaf5eb30d995be9)
catalog@3: frozen 2026-12-05, tree 4e3a7bd1e61b2d0646d93b49d08093b985891832 (frozen as 4e3a7bd1e61b2d0646d93b49d08093b985891832)
open-default@1: frozen 2026-11-17, tree 7ac0f4fc4d76333817b6e3edf21e156afec38ef4 (frozen as 7ac0f4fc4d76333817b6e3edf21e156afec38ef4)
open-default@2: frozen 2026-11-21, tree 550cb664b4d64a304f9d14bbd995379d16602601 (frozen as 550cb664b4d64a304f9d14bbd995379d16602601)
open-default@3: frozen 2026-12-05, tree c2f4f54558cf046792a3297e5f281f36360153bf (frozen as c2f4f54558cf046792a3297e5f281f36360153bf)
default pair: catalog@2, open-default@2; 0 labels named by the kits of the repository
frozen versions: 0 problems
== [14/19] backlog: specfirst.compile.gate.backlog_check
standard/BACKLOG.yaml: 82 records for 26 issues; 2 open, 68 done, 12 waits
backlog: 0 problems
PASS  environment          0.4 s
PASS  pins                 1.1 s
PASS  lint                 0.1 s
PASS  unit tests         707.4 s
PASS  frozen               0.1 s
PASS  catalog              0.9 s
PASS  public sources       0.0 s
PASS  round trip           0.3 s
PASS  yamaa check         14.7 s
PASS  yamaa run            9.6 s
PASS  ARS schema           0.9 s
PASS  house standard       0.3 s
PASS  migration            0.2 s
PASS  backlog              0.1 s
PASS  defaults             0.0 s
PASS  templates            0.2 s
PASS  layout v0           52.1 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE std-2c1: PASS
```

git's own trees agree: `git write-tree --prefix=standard/catalog@3/` and
`--prefix=standard/houses/open-default@3/` on the staged freeze gave
`4e3a7bd1...` and `c2f4f545...`. The tags `catalog@3` and `open-default@3`
are set, annotated as version 2's, on the merge of the freeze into main.

## The review's first pass

docs/reports/std-2c1.review.md, a fresh context, on `3a325c4` and the
report at `9b353a6`. It signed on a condition: that before the owner is
asked to freeze version 3, F1, F2, F6 and F7 are fixed. F3, F4 and F5 may
go to std-2c2.

| Finding | What | Done |
| --- | --- | --- |
| F1 | the freeze section understated known risks | fixed: "The freeze" states the ADVS records, 99 against 9999 (admiral numbers the record 99 too), `relative_to_data`, and what B would buy |
| F2 | the pilot by result: no commands, run 1 cut | fixed: the steps, how the records are read, run 1's 22 lines held against std-2a's by a diff |
| F3 | terms sorted by code point, not the catalog's alphabetical order (upper-cased first) | for std-2c2 (code; nothing of version 3 changes) |
| F4 | three checks of `fc56396` without a planted defect (R5) | for std-2c2 |
| F5 | `_rows_without` and the header wait condition without a unit test (the reviewer ran six cases, all right) | for std-2c2 |
| F6 | four statements of the report | fixed: the vital signs headings, the reason rule, `score.pilot` and `score.defects`, ADR-024 2d |
| F7 | admiral's read not recorded in catalog@3/sources.yaml | fixed in `ad9ee8f`: the commit `1a14e9e`, the file's SHA-256; the citation corrected (no DTYPE, order ADT, AVISITN, AVAL, AVISITN 99) |
| F8 to F11 | notes | F9: the gate gen-2a ran on a clean clone of `ad9ee8f` (below); F8, F10 and F11 for std-2c2 |

The gates after the review, on clean clones of `ad9ee8f` (F7 changes
catalog@3's sources.yaml and a citation only), under the lock:

```
== std-2c1 start 11:08:24
== std-2c1 exit 0 11:23:17
-- PASS unit tests (632.1 s)
PASS  unit tests         632.1 s
GATE std-2c1: PASS
== gen-2a start 11:08:29
== gen-2a exit 0 11:44:06
6 passed in 61.40s (0:01:01)
PASS  unit tests         675.6 s
GATE gen-2a: PASS
```

std-2c1's log of this run is docs/reports/std-2c1.gate.log (its check
"layout v0": 211 cells of 10 kits, 0 differences). gen-2a's checks:
environment, pins, lint, registry, unit tests, method vectors, pilot
tests, kits, separation, engines, splits, cache untouched and ASCII, all
PASS. The start times are the script's: gen-2a waited for the lock until
std-2c1 ended.

## The review's second pass

The same reviewer, on `ad9ee8f` and `0eb810e`: F1, F2, F6 and F7 hold, F9
is closed by gen-2a. Signed, on the condition that the report carries F12
before the owner is asked to freeze version 3.

| Finding | What | Done |
| --- | --- | --- |
| F12 | admiral sides with the pilot on the visit subset, the visit's name and number, and an upper bound of the end-of-treatment record, not only on 99 | fixed: the ADVS differences, "The freeze" (risks and option B) |
| F13 | the pointer to the clone's log of `3a325c4`, overwritten by the run on `ad9ee8f` | fixed: `git show 9b353a6:docs/reports/std-2c1.gate.log` |
| F14 | `version: main branch` in catalog@3/sources.yaml; the pin is in `confirmed` only | note; the reads of 2026-11-11 come from catalog@2 |

## The review's third pass: the freeze

Signed by a fresh-context reviewer (docs/reports/std-2c1.review.md, "Pass
3: the freeze (809d4f6)"), on three conditions: the gate std-2c1 passes on
a clean clone of `809d4f6` (it does, above; F15, this report's section "The
gate on the freeze"), docs/state/std.md lists version 3 as frozen and names
version 4 next (F16, done), and the tags are set on the merge, annotated as
version 2's, resolving to the two trees (F19, at the merge). Fixed as well:
F17 (the two version 4 candidates of standard/BACKLOG.yaml claimed more
than this report: they now say the ADVS records were not tried, that form
or rule is not settled, that admiral picks the record by date first, and
that every alternative of `bds.eot.record` numbers it 9999), F18 (the
catalog README's gate line named in ADR-024 and here), and F21's lines of
the state. Left: F20 (pass 2's F14, admiral listed as `version: main
branch` in catalog@3/sources.yaml, is frozen with it; its `confirmed` line
names the commit read; a version 4 may pin it), F21's two code comments
(compile/gate.py and gates.py, for std-2c2), F22 (a test of open-default@3's
frozen status line; optional, std-2c2).
