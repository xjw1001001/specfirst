# std-2d: review (rule R7)

- Package: std-2 (PLAN.md section 13.4), its last part std-2d (ADR-025,
  decision 1; ADR-027; the owner's answer of 2026-12-06 in ADR-024),
  track std
- Commits reviewed: `aee12d5` (the owner's sentence in the record schema
  and ADR-024), `69c8e8d` (read-2a's kept dry run made again), `06df926`
  (code, tests, the pilot's records, docs), against `7af4ffd`, the track
  before std-2d (`git log --oneline 7af4ffd..06df926`; `git diff --stat
  7af4ffd 06df926`: 26 files, 1290 insertions, 209 deletions). `dde2d12`
  merges main; `git diff --stat 06df926 dde2d12` names only
  docs/state/sme-review.md and docs/reports/sme-review.review.md, not
  reviewed here.
- Reviewer: a fresh context
- Date: 2026-12-06

## What I checked and how

- Read CLAUDE.md, the report docs/reports/std-2d.md in full, ADR-027,
  ADR-019 decisions 1 to 4, ADR-024 decision 2g and its section "The
  owner's answer of 2026-12-05 on `evidence.in`", PLAN.md sections 4.7,
  6.5 and 13.4 (std-2), and the Next section of docs/state/std.md.
- The owner's sentence (`aee12d5`). A scratch script loads
  standard/schemas/decision-record.v1.schema.json at `7af4ffd` and at
  `06df926`: the record-level `evidence` description is, character for
  character, the approved sentence ("new desc equal: True"), and the old
  schema with that one description put in equals the new one ("rest
  equal: True"). `git diff --stat 7af4ffd 06df926 -- standard/ PLAN.md`
  names the schema alone, one line. ADR-024 gains six lines at the end of
  the section "The owner's answer of 2026-12-05 on `evidence.in`": the
  answer of 2026-12-06, the sentence, nothing else of the schema, and
  `catalog@3` and `open-default@3` unchanged. Frozen versions: `git
  rev-parse 7af4ffd:standard/<folder>` equals `06df926:standard/<folder>`
  for catalog@1 `a25d42c0`, catalog@2 `1a3dcc65`, catalog@3 `4e3a7bd1`,
  open-default@1 `7ac0f4fc`, open-default@2 `550cb664`, open-default@3
  `c2f4f545`; `git diff 7af4ffd 06df926 -- standard/versions.yaml` is
  empty; the tags `catalog@3` and `open-default@3` point to `130df0d`.
- The kept dry run (`69c8e8d`). run.json of R-task-00509c1d51c5: budget
  `{turns 100, seconds 2700, usd 5.0}`, argv `--max-budget-usd 5`, cost
  usd 0.835333 (CLI 0.8353326), 20 turns, 82.4 s wall, `passed` true,
  `problems` []. A script recomputes the SHA-256 of the seven files that
  binding.json names: all equal. task.json's manifest binds
  `standard/schemas/decision-record.v1.schema.json` to `85a03fd6...`,
  the SHA-256 of the schema at `06df926` (at `7af4ffd`: `070b9230...`).
  R-task-a740d454ba4c is gone from src/specfirst/harness/kept/. The
  run's own scratch folder (`dry2d/runs`) holds one run, so one paid run.
  The test change in tests/unit/test_harness.py takes the one kept run
  from `gate.kept_runs()`, holds its budget to `record.KEPT_USD == 5.0`,
  its flags to it, and a record of USD 4 or 10 against the flags of 5
  fails: right, within the pre-approval (USD 5 set in the run, spend
  reported).
- Read line by line: machine/separation.py (`adam_columns`,
  `adam_changes`, `changed_cells`, `changes`, `compare`), gen/separate.py
  (`Mutation` with `rebuilt`, `_build`, `tried`; `own_matrix`,
  `record_fields`, `_filled`, `record_problems`, `write_records`,
  `dumps`), gen/command.py, gates.py (`_own_matrix`, `_own_matrix_full`,
  the gate std-2d, `run_gate`), and what they call in edit/rebuild.py
  (`Rebuilder.rebuild`, `_adam`, `unpath`, `pilot_vector`) and
  score/candidate.py (`Machine.build`, `Machine.compile`).
- The other callers of `adam_changes` and `compare`: a grep in src finds
  them only in gen/separate.py and separation.py itself; edit/rebuild.py
  uses `sep._canonical` and `sep.printed`, both unchanged; gen/gate2.py,
  score/ and harness/ do not import machine.separation. `adam_changes`
  is now the sum of `adam_columns`, which counts each branch as before (a
  dataset on one side: rows times columns, nothing when it has no row; a
  column on one side: the rows; else the positional differences and the
  difference of lengths); the new `first is second` branch skips an
  identical object, which compares equal anyway. `compare` is
  `changes()[0]`, with the same level rules.
- Recount from build/separation/cdiscpilot01-own.json (`sha256sum`: it
  and cdiscpilot01-own-full.json are both `affdfd9e...fc2`, the report's
  SHA-256) and the records, by a scratch script: 56 decisions; 56 safety
  records, 48 of the catalog and 8 custom; 18 efficacy records, all
  custom. The 48 by class: separated 28, unseparated 12,
  separated_at_dataset_only 2, inert 6; `identifiable` 28 separated, 20
  unseparated. The vector: 29, 12, 3, 12. The 8 house defaults: 1
  separated (tfl.decimals.rule), 1 dataset only (demo.baseline.record),
  6 inert. Values by level: fails 4, outputs 79, results 2, adam 31, none
  20, that is 136 values (`summary.builds` 137). Separated by failing
  values only: trt.planned.source, tfl.ae.socpt.counts,
  bds.timepoint.handling. `problems` []. Every catalog record carries the
  class and `identifiable` of its decision; no custom or efficacy record
  carries either. Per record, the values, levels, values that reproduce,
  dataset-only values and intervals match the report's three tables, the
  list of house defaults and the paragraph on integer slots.
- The records file. A script compares the 57 lines of safety.jsonl at
  `7af4ffd` and `06df926`: 48 lines changed, each the old line with its
  closing brace replaced by `, "identifiable": ..., "separation": ...}`
  (the old bytes kept as a prefix); the 8 custom lines and efficacy.jsonl
  are the same bytes; LF, ASCII. Every value is in the schema's enums,
  and `identifiable` is `separated` exactly when `separation` is.
- Worked examples. In the matrix, demo.age.groups has four values at
  level outputs with counts 264/19/56, 306/19/11, 306/19/56 and
  306/19/55, each naming ADSL.AGEGR1, `Out_DM/rows` and 55, 10, 55 and 54
  cells; ae.teae.end has `last_dose_plus_days(days=30)` at none (0/0/0)
  and `days=7` at outputs (11/24/419: the four ADAE columns,
  `Out_AESOCPT/rows` and 418 cells, among them `cell:Out_AESUM/r2/c3`).
  The scratch diffs: ex_age/edit.json has the ten cells of the report's
  table, rows before and after and texts equal; ex_teae7/edit.json has
  `cell:Out_AESUM/r2/c3` (An_AESUM_ANY), as the report says;
  std2d_examples.log has the three runs, each `rebuild: PASS`, exit 0.
- Reproducibility across machines: the failure texts of the matrix hold
  no absolute path (a script: the one of bds.timepoint.handling has
  `<work>`, the three others name no path), so a clean clone should give
  the same SHA-256.
- The in-place gate log build/gates/std-2d/gate.log: "at commit 69c8e8d
  (with uncommitted changes)", 10 checks (the check "unit tests" left
  out), all PASS; the lines of "matrix", "reproducible" and "planted
  defects" are those the report quotes. build/gates/std-2d/clean-clone.log
  shows the clean-clone gate under way at `dde2d12` (install and fetch
  done, `specfirst gate std-2d --clean` started).
- R5: read tests/separation/test_separation_planted.py, the new tests of
  tests/unit/test_separation.py (`changes` by name; a value that cannot
  be built is read by every output of gold, its failure unpathed) and of
  tests/unit/test_gates.py (the checks "matrix" and "reproducible" fail on
  a problem, on a record problem, on other bytes, on a missing file).
- R4: no clock in the new code; `reads`, `outputs`, `changed.adam`,
  `changed.cells`, the values (by label) and the summary lists are
  sorted, the JSON has sorted keys, the decisions are in vector order.
- R10: a script over the 26 files changed at `06df926`: no byte above
  127, no CR, each ends with LF; `git diff --check 7af4ffd 06df926` is
  clean.
- Other readers of the new fields: compile/records.py and
  score/reading.py carry `identifiable`, score/report.py lists the
  `unseparated` decisions apart; tests/unit/test_safety_records.py (the
  lines are `json.dumps` of the record, which is what `write_records`
  writes) and tests/unit/test_records.py (the schema check; both fields
  are properties of the schema) read the rewritten file. They ran in
  neither the in-place gate nor the subsets the report names (F7).

## Findings

### F1 (should fix; docs): "The values tried, 137 in all"

Where: docs/reports/std-2d.md:65.

What: the levels that follow add up to 136 (4 + 79 + 2 + 31 + 20), and
the matrix holds 136 values; 137 is the number of builds, gold included
(`summary.builds`, and line 30 of the report says "137 builds",
rightly). Fix: "136 in all (137 builds with gold)".

### F2 (should fix; docs, the handover): docs/state/std.md names the removed kept run and does not carry std-2d's follow-ups

Where: docs/state/std.md:351 (section "For other tracks": "the kept dry
run is `R-task-a740d454ba4c`"); its Next (272-290); the report's "What
it does not do" (301-322).

What: `69c8e8d` removed R-task-a740d454ba4c, and docs/state/read.md names
R-task-00509c1d51c5, but std.md still sends other tracks to the old run.
The follow-ups the report names (records for the vital signs tables, a
scope for the owner; a value of `trt.planned.source` with the pilot's own
ARMCD codes; `Mth_EventCount_n` bound in the method registry) are in
neither the Next of std.md nor standard/BACKLOG.yaml (a grep finds none).
Failure scenario: after the merge std-3 starts from the state file, takes
the 28 separated records as settled and never sees that 2 of them rest
on a value the machine could not build; a session of another track looks
for a kept run that is not there. Fix: one line in "For other tracks",
the three follow-ups in Next (or as BACKLOG records).

### F3 (should fix; the owner's text): the schema's description of `inert` does not hold for the records std-2d writes

Where: standard/schemas/decision-record.v1.schema.json:89; the six records
of kits/cdiscpilot01/gold/decisions/safety.jsonl with `separation:
inert`; docs/decisions/ADR-027.md:9 ("No point needs the owner").

What: the schema says "inert: no value of the decision changes any
element." ADR-019 decision 3 (and the docstring of machine/separation.py)
says "no value tried changes an element that an output reads". Five of
the six inert records have values at level adam: trt.end.source (4
values; ADSL.TRTEDT, ADAE.TRTEDT and ADVS columns), pop.randomized.rule
(2), pop.efficacy.rule (7), disp.status.record (2; ADSL.DCSREAS, EOSDT,
EOSSTT) and demo.bmi.rule (6; ADSL.BMIBL); the report itself says so
(126-129). The code follows ADR-019 and is right. The sentence predates
std-2d, but std-2d is the first to write the field, and the repository
is public: a reader who takes the schema at its word reads
`trt.end.source: inert` as "no alternative changes anything", which the
matrix shows is false. Fix: name it in the report ("What it does not
do") and have the base session put a sentence to the owner, as with the
`evidence` sentence (for example "inert: no value of the decision changes
an element that an output reads"); until then the schema stays as it is.
ADR-027's "No point needs the owner" then changes.

### F4 (note): three records are `identifiable: separated` only by values the machine cannot build, and their reason says otherwise

Where: safety.jsonl (trt.planned.source, tfl.ae.socpt.counts,
bds.timepoint.handling); src/specfirst/gen/separate.py:321-322
(`reason`); `separation.credited`.

What: the report is honest about them (the count without them is 25,
the follow-ups are named). The record field is still what a scorer reads
(ADR-019 decision 4, `credited`; today score/report.py lists only
`unseparated` decisions apart, so these three are reported as provable).
For bds.timepoint.handling the failure is a fact of the data (the
fragment's own range check refuses the pilot's ADVS), a fair separation.
For tfl.ae.socpt.counts it is a gap of the registry, and for
trt.planned.source the catalog's example maps (codes A and B; PBO, LOW,
HIGH): neither is something the pilot's data show. Scenario: a reader of
the pilot writes `dm_armcd_map` with the pilot's own codes; if that
reproduces gold, a scorer that trusts `identifiable: separated` confirms
by results a value that is not gold's. Separately, `reason()` gives
"every value tried changes the outputs" for a separated decision whose
values all fail (the gate log's lines for these three, with "fails" on
the value line under it). Suggest: a reason that says "or cannot be
built"; the follow-ups of F2; whether a separation by `fails` alone is
credited is a question for the scorer (std-3, read), not for this part.

### F5 (note; R5): the byte assertion of S1 holds without the plant

Where: tests/separation/test_separation_planted.py:80 and 84.

What: `planted` is a matrix of one decision with the study "sep01,
planted rebuild"; `full` has every decision and the study "sep01". So
`separate.dumps(planted) != separate.dumps(full)` is true with or without
the plant. The plant is carried by `sep.differences` (line 80), which
compares the class, `identifiable`, `read`, `reproduce`, `outputs`, the
intervals and the levels, not the counts or `changed`. The gate's check
"reproducible" is a byte comparison (gates.py:828-858); test_gates.py
plants it with a changed class through a monkeypatch. No plant shows the
check failing on a difference only the bytes see (a count, a name in
`changed`), though the byte comparison would catch it. Fix: compare like
with like (the full matrix of the window with the same study text), or
plant a rebuild that keeps one changed column.

### F6 (note): including the vital signs table "reproduces" gold

Where: the matrix's decision `tfl.output.include` (tfl-vitals-by-visit);
src/specfirst/edit/rebuild.py:1025-1028; src/specfirst/score/candidate.py
:405-406.

What: its value `included` is at level none (0/0/0) with `reproduce:
["included"]`; the decision is inert (`read` false), so it is not in the
review. `pilot_vector` keeps no other decision of a family without
records, and the compile runs in the pending mode, so with `included` the
table is left out and nothing changes. The matrix therefore says that
including the vital signs table gives gold's outputs, a property of the
vector, not of the data; it is one of the 12 inert decisions of the
vector. Fix: one sentence in "What it does not do" (and ADR-027), or
leave that value out for a family the vector does not fill.

### F7 (note; R8, and what the clean-clone gates must show)

Where: docs/reports/std-2d.md:241-248, 262-269, 330-334.

What: in place the check "unit tests" did not run. The report names two
subsets with counts (38 passed, 64 passed) and shows neither the commands
nor the output; the full suite (`pytest -m "not evidence"`), with
test_harness.py (changed by `69c8e8d`), test_safety_records.py and
test_records.py (which read the rewritten records), runs first on the
clean clone. The check of the kept run (22 of 23 values, 21 of 21 cells)
and the `--write-records` run are told, not shown.

What the clean-clone gates must show. std-2d at `dde2d12` (or the
merge): GATE PASS with all 11 checks, "unit tests" included; the check
"matrix" with `sha256 affdfd9ea328f0e698a4d77c81d2c76ff2374af5d6b123b4677590b0bec35fc2`
(the matrix names no absolute path, so the bytes should be the same),
`problems: 0` and "the pilot's records against the matrix: 0 problems";
"reproducible" the same bytes and SHA-256; by result 17, 0, 2, 1, 28,
26 with the second check the same; planted defects 4 passed. And
read-2a's gate on a clean clone, whose check "arm R" binds
R-task-00509c1d51c5 to the new schema's bytes: the schema and the kept
run both changed. The report should say which gates it runs on clean
clones and quote their ends.

### F8 (note): small things

1. `rebuild.unpath` (edit/rebuild.py:721): `\S*` takes the quote before
   the path, so the failure of bds.timepoint.handling reads `'file':
   <work>/spec/adam/fragments/advs/bds.timepoint.handling.yaml'`. The
   same in every run; cosmetic.
2. gates.py:838-848: "reproducible" compares with whatever lies at
   build/separation/cdiscpilot01-own.json. When "matrix" crashes before
   it writes (an exception other than SeparationError) or is left out of
   a run of some checks (`run_gate(..., checks=...)`, as the in-place run
   was made), the matrix of an earlier run is compared and the log may
   say "the same bytes as the rebuilt matrix" of a stale file. Remove the
   file at the start of "matrix", or keep its text in the context.
3. gen/command.py:282-291: `--write-records` writes the records also
   when the matrix has problems (then exits 1); `--full` and
   `--write-records` are accepted and ignored with `sep01` or `--vector
   house`.
4. docs/decisions/ADR-027.md:8-9: "`standard/schemas/` ... are not
   changed" is true of ADR-027's decisions; the part std-2d did change
   it (`aee12d5`, ADR-024). One clause.
5. `changed.adam` is positional, as the count is: a value that adds or
   drops rows names every column of the dataset (trt.end.source =
   `last_ex_start_date` names ADVS.USUBJID, STUDYID, PARAM, ...). Right
   for what the count counts; ADR-027 decision 3 could say that a shift
   of rows names the keys too.

## Signature

SIGNED on conditions: before the merge F1 and F2 are fixed in the docs,
and F3 is named in the report and handed to the base session for the
owner (the schema's sentence changes only with the owner's approval; the
records stay as they are). F4 to F8 are notes. The gate statement of
PLAN.md is met on the evidence in place: every catalog record that
writes ADaM leaves it unchanged (17, all at once and twice), the matrix
rebuilt and the matrix built in full are the same bytes, and the report
gives 28 separated and 20 not (12 unseparated), with the 3 separated by
failing values named, and one worked example of each. The clean-clone
gates are pending; this signature does not cover them, and F7 says what
they must show.
