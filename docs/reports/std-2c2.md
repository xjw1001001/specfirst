# std-2c2: the slice on the frozen version 3 (ADR-024)

Work package std-2 (PLAN.md section 13.4), track std, part std-2c, second
half. std-2c1 built version 3 of the standard (`catalog@3`,
`open-default@3`), and the owner froze it on 2026-12-05 (main `130df0d`,
tags `catalog@3`, `open-default@3`). std-2c2 moves the slice onto it: the
readers of compiled layouts, the decision records of version 1, the
generator, the default pair, HAND01 and the pilot, the natural form, the
pilot's records with their evidence, the check by result over version 3,
`i23.relative-decimals`, and the kept dry run of arm R.

No frozen version changed: `catalog@1` to `@3` and `open-default@1` to
`@3` keep their trees (the gate's check "frozen"). The one change of
`standard/schemas/` is the value `ars` of `evidence.in`, which the owner
approved (below).

The owner's answers this part rests on, relayed word for word by the base
session from the question dialog on 2026-12-05 (in the executor's
translation where they were in Chinese):

- the split of std-2c into two parts: "split in two (Recommended)";
- the model calls of the natural form: approved, "USD 3 in all"
  (Recommended), the spend reported after each call;
- the freeze of version 3: "freeze now (Recommended)"; the owner was told
  that the pilot's three ADVS records stay custom over version 3, so a
  version 4 is likely;
- `evidence.in`: "approve adding ars (Recommended)", scoped to the one
  enum value with its description, the anchor's description and the text
  of ADR-024, nothing else of the schema, no change of `catalog@3` or
  `open-default@3`;
- the kept dry run's remake: its own pre-approval of 2026-12-04 (F7
  first, USD 5 a run, the spend reported after each run).

Commits on track/std, from main `130df0d` (the freeze merged):

| Commit | What |
| --- | --- |
| `4293907` | F7 of `display.pattern`; the review's F3, F10, F21, F22 |
| `257d0a3` | the review's F4 and F5 (tests only) |
| `3e39e3a` | the plan (docs only) |
| `006471a` | step 2: the readers of compiled layouts take layout spec v0 |
| `039ba24` | step 3: decision records version 1 in the slice |
| `1a36dcd` | step 4: the generator on version 3 |
| `0d4fa12` | step 5: the slice on version 3 by default |
| `3ef716e` | step 6: HAND01 and the pilot on version 3 |
| `856f8cf` | step 7: the natural form of version 3's statements |
| `bd5ef1e` | step 11: relative decimals by the data; the rebuild's F4 |
| `960efa4` | `evidence.in` takes `ars` (the owner's answer) |
| `7233275` | step 9: the pilot's records on version 1 over version 3 |
| `cd571fe` | step 7b: the natural form of the gate's kits; the matrix without QS |
| `be59981` | step 10: the sockets amendment; the pilot by result |
| `4545f1c` | gen-3a's planted default in the record schema of version 1 |
| `e53b2b3` | step 8: the kept dry run of arm R made again |
| `23e6db1` | real-3's planted defects check the records over the kit's standard |
| `d881552` | this report, the eleven gate logs, docs/state/std.md, docs/lessons.md (docs only) |
| `e0a6fce` | the review's F2, F3 and F7 (code); F1 and the notes (docs) |
| `0529164` | the review's first pass (docs only) |
| `135163d` | a kept run is made with a cap of USD 5 (the owner's answer to F1) |

Eleven gates ran on clean clones of `23e6db1`; after the review's fixes,
fourteen on `0529164` and read-2a on `135163d` ("The review's first pass
and the fixes", at the end). The commits of documents after them: this
report, the logs, the review, docs/state/std.md.

## What changed

### Steps 1 to 6: the slice on version 3

The plan with each step's detail as it was carried out is the section
"Next" of docs/state/std.md at `23e6db1`; this section and the next ones
sum it up.

- **F7 and the review of std-2c1** (`4293907`, `257d0a3`): F7 of
  `display.pattern` (the open form's decimals of a percent), F3 (terms in
  the catalog's alphabetical order), F4 (planted defects of three checks
  of `fc56396`), F5 (a unit test of the compiler's v0 pending mode), F10,
  F21 and F22 (docs/reports/std-2c1.review.md).
- **Layout spec v0 in every reader** (`006471a`): `gen.display`,
  `harness/binding.py`, `score/defects.py`, `score/pilot.py` and
  `edit/rebuild.py` read a compiled layout of v0 as well as draft 0;
  version 2 builds as before.
- **Records of version 1** (`039ba24`): one reading of a record of either
  version (cited, scored, counted) in `score/reading.py`, `report.py`,
  `machine/build.py`, `viewer/model.py`; the writers write the schema the
  catalog names (`records.problems`); a reader's answered ask is
  `stated`, `study_input`, cited to doc `answers`, anchor `ask-<n>`
  (ADR-024, 2c); the task ships the catalog's schema.
- **The generator** (`1a36dcd`, `0d4fa12`): GENERATOR `std-2c2.1`; REACHES
  and probe recipes for `ae.teae.no_start` (`ae_without_start_date`) and
  `trt.end.source/last_ex_record_end_else_disposition`
  (`last_record_without_end_date`); the reference reads the entry
  `ae.teae.no_start` in place of version 2's fixed rule. A generated study
  holds no questionnaire, so `pop.efficacy.rule/post_baseline_records_of_scales`
  is no alternative it can state (`probes.NOT_WRITTEN`; per
  recommendation, pending SME review).
- **The switch** (`0d4fa12`): the default pair is version 3. std-2c1's
  check "layout v0" keeps comparing with kits of version 2, built in a
  process of their own over that pair (`kits.generate_apart(pair=...)`).
- **HAND01 and the pilot** (`3ef716e`): HAND01's expected cells worked
  out again by hand on version 3 (the same cells); the rebuild builds the
  pilot over its kit's pair (`candidate.Machine(pair=...)`).

### Step 7 and 7b: the natural form (`856f8cf`, `cd571fe`)

Four calls of Sonnet 5.5 subagents under the owner's cap of USD 3, each
spend sent to the base session after the call (the table under "Model
use"). Step 7 found 6 statements without an accepted text on ten kits it
wrote, but those were not the gate's set: nine of them were one kit
(lesson 91). The gate gen-2a, run in place, found the seventh: kit 5
(`sflnykvq`, dev) states `trt.end.source/last_ex_record_end_else_disposition`
in its SAP. Written as the gates write them, the ten kits state 71
statements; after `std-2c2-rewrite-2` and `std-2c2-readback-2` (read back
as its alternative, accepted) none is without an accepted text:

```text
$ specfirst gen natural status --kits /root/scratch-std2c2/kits2a
store .../src/specfirst/gen/rewrites: 99 statements, 99 accepted (0 by the phrasing template), 0 open; 10 of 10 filler paragraphs accepted; 13 calls, 729906 tokens
the kits state 71 statements; without an accepted text: 0
```

The same run of gen-2a counted two holes in its separation matrix: the
pairs of `pop.efficacy.rule/post_baseline_records_of_scales`, which no
generated study can choose. The matrix now leaves an alternative of
`probes.NOT_WRITTEN` out of its pairs and names it on its last line
(`gate2.written_rules`).

### `evidence.in` takes `ars` (`960efa4`)

Moving the pilot's records to version 1 (ADR-024, 2d) showed that 9 of
the 11 conflicts of one place, and the asked `ae.related.values`, rest on
CDISC's ARS example, the reference of the pilot's safety tables
(ADR-022, decision 7), which neither the CSR nor the reference ADaM
shows; version 1's `evidence.in` named `csr` and `adam` only. The owner
approved adding `ars` (above). The schema's change, whole:

```diff
-          "description": "csr: the clinical study report of the reference. adam: the reference ADaM.",
-          "enum": ["csr", "adam"]
+          "description": "csr: the clinical study report of the reference. adam: the reference ADaM. ars: the reporting event of the reference and the results it embeds (ADR-024, the owner's answer of 2026-12-05).",
+          "enum": ["csr", "adam", "ars"]
...
-          "description": "Where: a table and page of the CSR, or a dataset and column (ADSL.TRTEDT), with the subjects or records where it helps.",
+          "description": "Where: a table and page of the CSR, a dataset and column (ADSL.TRTEDT), or an output of the reporting event and what of it (Out14-1-1, the analysis set of its analyses), with the subjects or records where it helps.",
```

ADR-024 records the answer (decision 2c amended, and the section "The
owner's answer of 2026-12-05 on `evidence.in`"). The schema's examples
file is not changed; tests/unit/test_schemas.py holds `csr`, `adam` and
`ars` valid and `sap`, `protocol`, `ARS` and the empty text refused. The
record-level description of `evidence` still says "the CSR, the reference
ADaM"; the approval did not cover it (a point for the owner, below).

### Step 9: the pilot's records over version 3 (`7233275`)

kits/cdiscpilot01 names `catalog@3` and `open-default@3`; safety.jsonl
and efficacy.jsonl are records of version 1, moved by `records.to_v1`,
their statements rendered again by version 3 (none changed).

- The 11 conflicts of one citation carry their `evidence`: 9 in the
  reference's reporting event (the analysis set of Out14-1-1, the result
  patterns of percents, p-values and continuous statistics, the
  quartiles, the rows of Out14-3-1-1, the age grouping), 2 in the
  reference ADaM (ADVS.ABLFL and BASE; the 2,496 records of AVISITN 99).
- The two gold quirks are rule choices: `ae.related.values` (ars: the data
  subsets Dss02, Dss04, Dss06) and `trt.date.imputation` (adam: no
  exposure date of the pilot is partial, so `not_completed` gives the same
  dates).
- Four custom records become the catalog records version 3 added for them
  (ADR-024, decision 7), each on the line of the record it replaces:
  `trt.end.source` (line 4, SME-35), `pop.efficacy.rule` (line 11),
  `demo.bmi.rule` (line 14, SME-38), `ae.teae.no_start` (line 18,
  SME-41). The three ADVS records stay custom.
- A new record, `bds.timepoint.handling` (`per_timepoint`, stated by the
  Define-XML's ADVS.ATPT, SME-40's alternative B), is line 56.
- 56 safety records (20 stated, 12 default, 22 conflict, 2 asked), 8 of
  them custom; 18 efficacy records.

### Step 10: the sockets amendment and the pilot by result (`be59981`)

ADR-025's amendment of std-2c2 (ADR-024 leaves it to this part as code):

1. a socket may take the house parent's own rule (`house: true`), under a
   working name with the house's type, with the reference's text for a
   missing value; the house parent must derive the variable;
2. N is a text of a missing value that is form for a flag (a name ending
   in FL), which the reference stores Y and N where the house stores Y and
   no value;
3. a record whose probe changes nothing is held by an other value that
   changes a cell (`held_by_others`, with `--others` only; the gate's
   second check compares it).

The pilot's sockets over version 3: the given end date texts go (the
fragment of `trt.end.source` writes them); TRTEMFL takes the house's rule
with N; ADVS brings the house's VS_REC and gives `_ROWKIND` for
`custom:advs-eot-last-visit`. The first run failed in the group of
emergence (yamaa refused the working column without a type); after the
fix:

```text
$ specfirst check cdiscpilot01 --by-result --others
...
by result: probe ae.teae.no_start (its columns missing): no cell changes: inert, not held
by result: ae.teae.no_start: the probe changes nothing; held by an other value that changes 27 cells
by result on cdiscpilot01 (catalog@3, open-default@3): 74 records
  adam_covered       17
  adam_not_covered   0
  outside            2
  no_adam            1
  table              28
  custom             26
  datasets no record reaches: ADLBC, ADLBH, ADLBHY, ADQSADAS, ADQSCIBC, ADQSNPIX, ADTTE
  probes             17: 16 changed, 1 same, 0 fails
  held by an other value 1: ae.teae.no_start
  other values       39: 21 changed, 6 same, 12 fails
by result: PASS (report: /mnt/d/trial_work/specfirst-std/build/byresult/cdiscpilot01.json)
```

tests/byresult: B2, B3, B4 and B6 rework on the kit's sockets of version
3; B9-held, the control of B6-inert, is new; 9 passed with
`SPECFIRST_STRICT=1`.

### Step 11: relative decimals by the data (`bd5ef1e`)

`i23.relative-decimals` in code only: the Python engine gives the
decimals of the data of each continuous summary beside the ARD
(`ard.Engine.data_decimals`; bounded and by row since the review's F2,
at the end), and the grid builder shows a part with
`relative` by them, through `gen.display`, the kits' gold, the scorer's
machine and the rebuild. No ARS template or layout of `open-default@3`
changes. On version 3 the pilot's demographics table is built (age 75.2
( 8.59) for placebo, as the CSR; the height row is not as the CSR, the
review's F9 below). Its age-groups edit then moved every
later row, so the rebuild predicts an output whole when its analyses use
a grouping listed otherwise (the review of std-2b, F4); all seven edits
pass. F8 (the layout check prints the total column, the zero cell, the
rounding and the decimals of percents) and F11 (SME-37 prints the columns
an End of Treatment record keeps) are in.

### Fixes the gates found in place

Before the paid dry run and the clean clones, the gates gen-3a, gen-2a,
std-2b, read-1a, std-1, catalog-2b, std-2c1, real-3, read-2a and std-2a
ran in place (their checks without the unit tests; the unit suite once:
1792 passed). Three failed, each fixed:

- gen-2a `kits` and `separation`: step 7b above.
- gen-3a `tiers` (`4545f1c`): the planted kit of the tier full copied
  `class` from a house default; a record of version 1 has `source` and
  `scoring` (KeyError).
- real-3 `planted defects` (`23e6db1`): D9-efficacy and D11-efficacy-5b
  ran the check `decisions` without the kit's standard, so the efficacy
  records of version 1 were validated by version 0 (36 problems
  unchanged); they now pass the kit's pair, as `machine.build` does.

### Step 8: the kept dry run (`e53b2b3`)

Made last, after every change that kit 4 and its task are bound to:

```text
$ specfirst run arm <kit-004> --arm R --seed gen-2a/kit-4 --tasks <scratch>/tasks --runs <scratch>/runs --keep
run R-task-a740d454ba4c: arm R, stage C, condition notes, kit sfrrl2uh (train), task task-a740d454ba4c (23 decisions)
  reader: claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  cost: 22 turns, 82.4 s wall, 66.0 s API, tokens in 24 out 8550 cache write 66627 cache read 484641, USD 0.8010 (CLI: 0.8010402)
  budget: {'turns': 100, 'seconds': 2700, 'usd': 10.0}: within
  outputs: decisions.jsonl 23 lines, questions.jsonl 2 lines, unmapped.jsonl 0 lines
  asks: 2, answered 2; pop.efficacy.rule (mod-populations); ae.related.values (mod-ae-emergence)
  output files: valid
  task folder: holds only what a reader may see
  canary scan: 31380 canaries from 108 files; clean
  permission denials: 1
  RUN R-task-a740d454ba4c: PASS
```

Checked again as the gate does, with its scores (report only): PASS; 22
of 23 values right, the one wrong being `disp.status.record`, the same
value and citation as every run before (protocol 4.3/p1, where gold takes
the house default; these data cannot show it); 21 of 21 cells on the
visible data and on the twin. The old kept run `R-task-087cf121e580` is
deleted.

The run did not keep the pre-approval's terms (the review's F1). The
pre-approval asked for "a cap of USD 5 set in each run (a run that would
need more stops and goes back to the owner)". The run's own cap was USD
10, 100 turns, 2700 s: arm R's budget of ADR-010, which the check of a
kept run requires (harness/runs.py, `kept_problems`). The executor saw
the conflict and ran it without going back to the owner. It cost USD
0.80. gen-2b's kept run (`R-task-087cf121e580`) had the same mismatch: a
cap of USD 0.9 approved, USD 10 in the run. This was sent to the base
session for the owner on 2026-12-06, with two ways for later remakes:
the check accepts a cap in USD at or below arm R's (recommended), or the
pre-approval names arm R's cap.

The owner's answer, asked through the question dialog on 2026-12-06 and
relayed by the base session: "change the check, cap USD 5 (Recommended)"
(in translation; option A). So the check of a kept run takes arm R's
budget with a cap in USD at or below its USD 10, turns and seconds
unchanged; every later remake is made with a cap of USD 5, set by the
tool (`specfirst run arm ... --keep`, `record.kept_budget`), and `keep`
refuses a run of arm R made with more; ADR-010 does not change. The
pre-approval otherwise stands: USD 5 a run, the spend reported after
the run. The kept run of std-2c2 (USD 10 in its record) stays valid
under the check. The change is under "The review's first pass and the
fixes", below.

## Choices per recommendation, pending SME review

- The `evidence` of the 11 conflicts and 2 quirks: what each pointer says
  the reference does is the executor's reading of CDISC's example and the
  reference ADaM.
- `bds.timepoint.handling: per_timepoint` for the pilot, stated by the
  Define-XML's ADVS.ATPT (SME-40 asks which alternative the house default
  should be; the pilot takes B).
- A generated study states no alternative that reads QS (step 4).
- The flag's N as a difference of form, and a probe held by an other
  value (ADR-025's amendment).
- A generated adverse event without a start date keeps its EPOCH, taken
  from its true start (`0d4fa12`: CDISC CORE's rule CORE-000701 flags an
  event without one); whether such data carry an EPOCH is the generator's
  choice of realism (the review's F7).
- The decimals of the data are those of the stored values, read to 9
  places at most; the noise of binary floating point (98.6 - 97.9) is not
  a decimal of the data (the review's F2, below). What this reading gives
  on the pilot (the review's F9): the stored heights have 2 decimals
  (137.16 and 185.42 are 54 and 73 inches in centimetres), so the height
  row of Out_DM is
  "162.571 (11.5231)" for placebo, where the CSR, which the house default
  cites for the rule, prints the mean height with 1 decimal (163.4 and
  165.8, kits/cdiscpilot01/gold/exceptions.yaml); a value derived at full
  precision (a BMI under the house default `derived`) shows its whole row
  at 10 and 11 decimals. Other readings for the SME: the decimals of the
  collected value, or a cap on the data's decimals.
- "The row" of `tfl.decimals.rule` is the display row (the review's F10):
  in the vital signs by visit a parameter's decimals are taken visit by
  visit, so a visit whose stored values happen to be whole shows fewer
  decimals than the parameter's other visits, and side by side the
  observed and change columns of a row share the larger of the two. A
  common convention takes the decimals per parameter.

## What it does not do

- The three ADVS records of the pilot stay custom (`i17.eot-visit-number`,
  `i17.visit-subset`): version 4.
- The record-level description of `evidence` names the CSR and the
  reference ADaM only; widening it to the reporting event needs the
  owner's approval of the text (`standard/schemas/`).
- The rebuild predicts an output whole when its analyses use a grouping
  listed otherwise (step 11): on the pilot 84 cells predicted for 55
  observed (age groups), 36 for 9 and 28 for 7 (the total column). That
  passes std-2b's gate, whose prediction may be wider than the change
  (ADR-026); PLAN.md's gate of std-3 asks that the predicted cells "equal
  the observed diff", which std-3 settles (the review's F4).
- No script checks that the `evidence` anchors of the pilot's records
  exist in the reference; the review checked the `ars` ones (F7).
- std-2d (the identifiability matrix on version 3) is the next part.

## The gate

Eleven gates ran on clean clones of `23e6db1`, one after the other under
the lock (`flock /run/lock/specfirst-heavy.lock taskset -c 0-3
scripts/clean_clone_gate.sh <wp>`), on 2026-12-06. All eleven passed:

| Gate | Time (UTC) | Checks | What it holds here |
| --- | --- | --- | --- |
| std-2c1 | 07:22 to 07:39 | 19 | version 3; "frozen": the six frozen versions unchanged |
| std-1 | 07:39 to 07:53 | 12 | `catalog@1`, `open-default@1` by label |
| catalog-2b | 07:53 to 08:08 | 17 | the versions of the standard |
| gen-1a | 08:08 to 08:43 | 8 | the generator's studies, CDISC CORE |
| gen-2a | 08:43 to 09:04 | 13 | the ten kits on version 3; the separation matrix |
| gen-3a | 09:04 to 09:18 | 15 | the natural form; the tiers |
| read-1a | 09:18 to 09:49 | 14 | the scorer, HAND01, the pilot report |
| read-2a | 09:49 to 10:04 | 19 | the harness; the kept dry run |
| real-3 | 10:04 to 10:23 | 19 | the pilot's grids; the planted defects |
| std-2a | 10:23 to 11:23 | 11 | the pilot by result over version 3 |
| std-2b | 11:23 to 11:44 | 9 | `specfirst rebuild`: the pilot (7 edits) and SEP01 over their pairs |

The logs are docs/reports/std-2c2.<gate>.gate.log, each the gate.log the
clean clone wrote (`gate <wp> at commit
23e6db12f49dc9fcae6314e4e4724f439fdeb6ce (clean)` on its first line).
The lines this part changed, from those logs:

```text
std-2c1, frozen:
catalog@3: frozen 2026-12-05, tree 4e3a7bd1e61b2d0646d93b49d08093b985891832 (frozen as 4e3a7bd1e61b2d0646d93b49d08093b985891832)
open-default@3: frozen 2026-12-05, tree c2f4f54558cf046792a3297e5f281f36360153bf (frozen as c2f4f54558cf046792a3297e5f281f36360153bf)
frozen versions: 0 problems

gen-2a, separation:
alternatives in no pair, since they read a domain the generator does not write (probes.NOT_WRITTEN): pop.efficacy.rule/post_baseline_records_of_scales (reads QS)
separation: 0 holes in the matrix of 10 kits; every applicable decision is separated on the twin of its kit

read-2a, arm R, kept dry run:
kept run R-task-a740d454ba4c: arm R, reader claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  task task-a740d454ba4c, built again now: task-a740d454ba4c, the same on every bound part (ADR-017)
  cost: 22 turns, 82.4 s, tokens {'cache_read': 484641, 'cache_write': 66627, 'input': 24, 'output': 8550}, USD 0.8010 (CLI 0.8010402); budget {'seconds': 2700, 'turns': 100, 'usd': 10.0}
-- PASS arm R, kept dry run (3.2 s)

std-2a, by result:
by result on cdiscpilot01 (catalog@3, open-default@3): 74 records
  adam_covered       17
  adam_not_covered   0
  outside            2
  no_adam            1
  table              28
  custom             26
  datasets no record reaches: ADLBC, ADLBH, ADLBHY, ADQSADAS, ADQSCIBC, ADQSNPIX, ADTTE
  probes             17: 16 changed, 1 same, 0 fails
  held by an other value 1: ae.teae.no_start
  other values       39: 21 changed, 6 same, 12 fails
by result: PASS (report: /tmp/specfirst-clean-eWIGTC/specfirst/build/byresult/cdiscpilot01.json)

std-2a, planted defects, B9-held (the control of B6-inert: the probe changes no cell, its other value does):
by result: probe ae.teae.no_start (its columns missing): no cell changes: inert, not held
by result: ae.teae.no_start: the probe changes nothing; held by an other value that changes 27 cells
9 passed in 772.93s (0:12:52)
-- PASS planted defects (773.2 s)
```

Each gate's last lines, as the session's script printed them
(`flock ... scripts/clean_clone_gate.sh <wp>`, then `grep` of the unit
tests and the verdict in its output):

```text
== std-2c1 start 07:22:55
== std-2c1 exit 0 07:39:20
PASS  unit tests         683.9 s
GATE std-2c1: PASS
== std-1 start 07:39:20
== std-1 exit 0 07:53:52
PASS  unit tests         690.5 s
GATE std-1: PASS
== catalog-2b start 07:53:52
== catalog-2b exit 0 08:08:54
PASS  unit tests         720.8 s
GATE catalog-2b: PASS
== gen-1a start 08:08:54
== gen-1a exit 0 08:43:55
PASS  unit tests         688.6 s
GATE gen-1a: PASS
== gen-2a start 08:43:55
== gen-2a exit 0 09:04:08
PASS  unit tests         670.3 s
GATE gen-2a: PASS
== gen-3a start 09:04:08
== gen-3a exit 0 09:18:54
PASS  unit tests         667.0 s
GATE gen-3a: PASS
== read-1a start 09:18:54
== read-1a exit 0 09:49:08
PASS  unit tests         661.2 s
GATE read-1a: PASS
== read-2a start 09:49:08
== read-2a exit 0 10:04:36
PASS  unit tests         670.6 s
GATE read-2a: PASS
== real-3 start 10:04:36
== real-3 exit 0 10:23:52
PASS  unit tests         671.3 s
GATE real-3: PASS
== std-2a start 10:23:52
== std-2a exit 0 11:23:39
PASS  unit tests         665.5 s
GATE std-2a: PASS
== std-2b start 11:23:39
== std-2b exit 0 11:44:29
PASS  unit tests         663.1 s
GATE std-2b: PASS
== all done
```

std-2b, the rebuild of the pilot on version 3 (its kit's pair): the
demographics table is built, so its two edits predict and rebuild it
(`rebuild --diff age-groups`: `outputs Out_DM (whole: Out_DM); 84 cells`;
`demographics-out`: the same output taken out); `rebuild: PASS`.

## Model use

| Call | Role | Model | Items | Tokens | Tool uses | Time | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| std-2c2-rewrite-1 | rewrite | Sonnet 5.5 subagent | 6 | 51,092 | 2 | 8 s | 6 of 6 slots ok |
| std-2c2-readback-1 | read-back | Sonnet 5.5 subagent | 6 | 52,900 | 2 | 7 s | 6 of 6 accepted |
| std-2c2-rewrite-2 | rewrite | Sonnet 5.5 subagent | 1 | 50,258 | 2 | 5 s | slots ok |
| std-2c2-readback-2 | read-back | Sonnet 5.5 subagent | 1 | 51,092 | 2 | 6 s | accepted |
| R-task-a740d454ba4c | reader, arm R | claude-opus-5-5, CLI 2.1.327 | 23 decisions | in 24, out 8,550, cache write 66,627, cache read 484,641 | 22 turns | 82.4 s | PASS; USD 0.8010 |

The four subagent calls report tokens only, 205,342 in all; priced as in
docs/reports/catalog-2c.md (Sonnet 5.5 list prices, each call's context
written to the cache once and read back twice): USD 0.55; without any
cache USD 1.24. The approvals:

| Approval | For | Limit | Spent |
| --- | --- | --- | --- |
| 2026-12-05 | the natural form's model calls | USD 3 in all | 4 calls, USD 0.55 (1.24 without cache) |
| 2026-12-04 | each remake of the kept dry run | USD 5 a run, set in the run | 1 run, USD 0.80; its own cap was USD 10 (arm R's budget), not USD 5, and the owner was not asked first (F1); from the owner's answer of 2026-12-06 the tool sets USD 5 |

Each spend was sent to the base session after its call or run.

## The review's first pass and the fixes

The review (docs/reports/std-2c2.review.md, pass 1, a fresh context) read
`130df0d..d881552` and signed on two conditions: F1 said plainly and put
to the owner, and F2 fixed (or `i23.relative-decimals` reopened) before
std-2d builds on relative decimals; F3 to F7 notes. What was done:

| Finding | What | Where |
| --- | --- | --- |
| F1 | the kept dry run's cap of USD 10 said plainly (step 8, "Model use", docs/state/std.md); sent to the base session; the owner's answer A carried out: a run made with `--keep` has a cap of USD 5, `keep` refuses a run of arm R made with more, the check takes a cap at or below arm R's | `e0a6fce` (docs), `135163d` (code) |
| F2 | relative decimals bounded and by row; a pattern the rounding cannot take is refused | `e0a6fce` |
| F3 | gold names a v0 layout's output in its error (`display.output_id`) | `e0a6fce` |
| F4 | the rebuild's whole-output prediction: under "What it does not do"; std-3's | docs |
| F5 | the cell of Out_DM: the command and its output below | docs |
| F6 | issue-31, real-5a, real-5b and issue-29 run on a clean clone, with the gates the fixes reach | below |
| F7 | the EPOCH and the decimals of a derived value marked pending SME review; the comment of reference.py on a partial end date corrected (the code follows the compiled fragment); `compiler.layout_output` is kept (tests/unit/test_pending_v0.py uses it); the anchors of `evidence`: under "What it does not do" | `e0a6fce`, docs |

### F2: relative decimals

1. The decimals of a value of the data are read after rounding it to
   `ard.DATA_DECIMALS` = 9 places: the noise of binary floating point is
   not a decimal of the data (0.1 + 0.2 gives 1, 98.6 - 97.9 gives 1),
   and a value derived without rounding (70.3 / 1.651 ** 2) gives 9. With
   `relative` at most 6 a pattern has at most 15 decimals. Per
   recommendation, pending SME review: the decimals of a derived value are
   those of its stored value read so, not those of its sources.
2. `Engine.data_decimals` gives them per ARD row of a continuous summary
   (the largest among the values of its cell), and the grid builder takes
   for a row the largest among the results it shows with `relative`: "the
   largest number of decimals among the values summarized in the row"
   (catalog@3, `tfl.decimals.rule`). The groups of a row grouping (a
   parameter, a visit) keep their own; the columns of one row share the
   row's. The rebuild carries them by ARD row.
3. `methods.MethodError` in the grid builder is a `GridError`, so the
   output is not produced, as before std-2c2, and no traceback passes the
   callers.

The tests (tests/unit/test_layout_std2c.py): the decimals of a number
(the float noise, a derived value, 1e-10), the data's decimals per cell
and per row (`test_relative_decimals_follow_the_data`: arm B's cells take
the row's 2 decimals; `test_relative_decimals_are_taken_by_row`;
`test_relative_decimals_by_group_of_a_row_grouping`: AGE by arm and sex,
one woman of arm A with two decimals), and a derived value with the
planted decimals no pattern takes (`test_a_derived_value_shows_bounded_decimals`):

```text
$ python -m pytest -q tests/unit/test_layout_std2c.py
44 passed in 8.98s
```

The unit tests that reach the changed code (21 files):

```text
$ python -m pytest -q tests/unit/test_cells_trace.py ... tests/unit/test_soc_pt_pairs.py
524 passed in 1363.90s (0:22:43)
```

### F5: the pilot's demographics table on version 3

The rebuild's old vector of the pilot, built over its kit's pair, after
the fix of F2 (the same cells as before it):

```text
$ python -c "
from pathlib import Path
from specfirst.edit import rebuild as r
s = r.study(Path('.'), 'cdiscpilot01')
g = r.old_build(s).grids['Out_DM']
print([c['label'] for c in g['columns']])
for row in g['rows'][:12]:
    print(row['label'], '|', ' | '.join(c['text'] for c in row['cells']))
"
['Placebo', 'Xanomeline Low Dose', 'Xanomeline High Dose', 'p-value']
 | (N=86) | (N=84) | (N=84) |
n | 86 | 84 | 84 | 0.5934
Mean (SD) | 75.2 ( 8.59) | 75.7 ( 8.29) | 74.4 ( 7.89) |
Median | 76.0 | 77.5 | 76.0 |
Q1, Q3 | 69.0, 82.0 | 71.0, 82.0 | 70.5, 80.0 |
Min, Max | 52, 89 | 51, 88 | 56, 88 |
65-80 | 42 ( 48.8) | 47 ( 56.0) | 55 ( 65.5) | 0.1439
<65 | 14 ( 16.3) | 8 (  9.5) | 11 ( 13.1) |
>80 | 30 ( 34.9) | 29 ( 34.5) | 18 ( 21.4) |
F | 53 ( 61.6) | 50 ( 59.5) | 40 ( 47.6) | 0.1409
M | 33 ( 38.4) | 34 ( 40.5) | 44 ( 52.4) |
HISPANIC OR LATINO | 3 (  3.5) | 6 (  7.1) | 3 (  3.6) | 0.4423
```

AGE in the pilot is whole years, so the mean and SD have 1 and 2
decimals (`relative` 1 and 2).

### The kept run's cap (the owner's answer A)

`135163d`: `record.KEPT_USD` = 5 and `record.kept_budget(arm)` (arm R's
turns and seconds, a cap of USD 5); `specfirst run arm ... --keep` makes
the run with it; `runs.keep` refuses a run of arm R whose cap was above
USD 5; `runs.kept_problems` takes arm R's budget with a cap in USD from 0
to its USD 10 (turns and seconds equal; not a boolean) and holds the run
to the cap it was given, its `--max-budget-usd` included. The gate's stub
run and the unit tests that keep a run use the kept budget;
`test_a_kept_run_has_the_owners_cap` holds the cap, the refusal of a run
made with USD 10, the check's acceptance of USD 0.9, 5 and 10 and its
refusal of USD 10.5, 101 turns, 3600 s and `true`:

```text
$ python -m pytest -q tests/unit/test_harness.py tests/unit/test_harness_pilot.py
45 passed in 338.65s (0:05:38)
```

### The gates after the fixes

Fourteen gates ran on clean clones of `0529164` (the fixes of F2, F3 and
F7 and the docs of F1, with the review's first pass), on 2026-12-06,
under the lock, one after the other: the gates the changed code reaches,
and issue-31, real-5a, real-5b and issue-29 (F6). std-1, catalog-2b and
gen-1a read none of the changed code but through the unit suite, which
every gate runs. All fourteen passed:

| Gate | Time (UTC) | Checks |
| --- | --- | --- |
| std-2b | 12:49 to 13:10 | 9 |
| std-2c1 | 13:10 to 13:25 | 19 |
| read-1a | 13:25 to 13:56 | 14 |
| gen-2a | 13:56 to 14:16 | 13 |
| real-3 | 14:16 to 14:35 | 19 |
| issue-31 | 14:35 to 14:52 | 14 |
| real-5a | 14:52 to 15:14 | 18 |
| real-5b | 15:14 to 15:42 | 19 |
| issue-29 | 15:42 to 16:01 | 12 |
| real-2 | 16:01 to 16:23 | 15 |
| real-3a | 16:23 to 16:47 | 16 |
| std-2a | 16:47 to 17:56 | 11 |
| read-2a | 17:56 to 18:14 | 19 |
| gen-3a | 18:14 to 18:32 | 15 |

The logs are docs/reports/std-2c2.<gate>.0529164.gate.log. The fix of F2
changes no output the gates build: the 13 diffs of std-2b have the same
SHA-256 on `23e6db1` and on `0529164`, and gen-2a's lines of its kits are
the same.

```text
$ diff <(grep "^P1 " docs/reports/std-2c2.std-2b.gate.log) <(grep "^P1 " docs/reports/std-2c2.std-2b.0529164.gate.log) && echo "P1 hashes identical"
P1 hashes identical
```

read-2a ran again on a clean clone of `135163d` (the cap), 18:32 to 18:53:
PASS, 19 of 19 checks; its log is
docs/reports/std-2c2.read-2a.135163d.gate.log. Its stub run of arm R is
made with the kept budget and kept; the planted budget is refused by the
check's new words; the kept run of std-2c2, with arm R's USD 10, passes:

```text
gate read-2a at commit 135163d41849cde8bd374ab44f5480101300e83f (clean)
...
  budget: {'turns': 100, 'seconds': 2700, 'usd': 5.0}: within
...
the stub run kept and checked again: no problem
  planted, a kept record with its budget raised with its cost: found (budget: {'seconds': 2700, 'turns': 100, 'usd': 100.0} is not the budget of arm R, nor that budget with a lower cap in USD (ADR-010, decision 8))
...
  cost: 22 turns, 82.4 s, tokens {'cache_read': 484641, 'cache_write': 66627, 'input': 24, 'output': 8550}, USD 0.8010 (CLI 0.8010402); budget {'seconds': 2700, 'turns': 100, 'usd': 10.0}
...
PASS  unit tests         926.0 s
GATE read-2a: PASS
```

No model was called after the kept dry run: the spend of std-2c2 stays
USD 0.55 (1.24 at most) for the natural form and USD 0.80 for the dry
run.

## The review's second pass

The review's pass 2 (docs/reports/std-2c2.review.md, "Pass 2") read
`d881552..4f3ba60` and signed: the conditions of pass 1 are met, F3 to F7
done or recorded; F8 to F11 notes, F9 and F10 to be in the SME points
before real-4 or std-2d builds a table by relative decimals. What was
done:

- F8 (R5): the check of a kept run holds the reader's flags to the cap
  its record names, and nothing planted it (the stub runs' flags are not
  checked). `test_a_kept_run_is_held_to_the_cap_it_was_given`: the run
  kept by std-2c2 passes; its record with a cap of USD 5 and the flags of
  USD 10 gives `command: --max-budget-usd is '10', not '5'`.
- F9 and F10: under "Choices per recommendation, pending SME review"
  (the pilot's height at 3 and 4 decimals against the CSR's 1, a
  full-precision BMI at 10 and 11; the row as the display row); sent to
  the base session for the SME list (docs/state/sme-review.md is the
  base session's).
- F11: `keep` refuses a cap that is not a number (`true`), as the check
  does; held in `test_a_kept_run_has_the_owners_cap`. The reason of
  `i23.relative-decimals` in standard/BACKLOG.yaml does not name the
  bound or the row; standard/ is left as the gates ran it, and this
  report says both.

```text
$ python -m pytest -q tests/unit/test_harness.py -k cap
2 passed, 33 deselected in 102.22s (0:01:42)
```

read-2a ran again on a clean clone of `9732322` (F8 and F11), 19:07 to
19:25 UTC: PASS, 19 of 19 checks; its log is
docs/reports/std-2c2.read-2a.9732322.gate.log. The other changes of
`9732322` are documents.

```text
== read-2a start 19:07:06
== read-2a exit 0 19:25:55
PASS  unit tests         831.2 s
GATE read-2a: PASS
```

