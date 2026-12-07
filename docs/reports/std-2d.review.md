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

## The review's second pass

- Commit reviewed: `7c9de22` ("std-2d: the review's first pass and its
  fixes"), against `dde2d12` (`git diff --stat dde2d12 7c9de22`: 10
  files, 520 insertions, 32 deletions, the first pass above among them).
  The worktree is clean at `7c9de22`.
- Reviewer: a fresh context (not the first pass's)
- Date: 2026-12-06

### What I checked and how

- Read CLAUDE.md, the first pass above, `git show 7c9de22` and `git diff
  dde2d12 7c9de22` in full, the parts of docs/reports/std-2d.md and
  docs/decisions/ADR-027.md the diff touches, and docs/state/std.md's
  Next (272-306) and "For other tracks" (307-370). The code the fixes
  touch or rest on: gen/separate.py (`Mutation.decision`, `reason`,
  `lines`, `record_fields`, `dumps`, `write`), machine/separation.py
  (`classify`, `problems`, `differences`), gates.py (`Context`,
  `_own_matrix`, `_own_matrix_full`, the gate std-2d's list, `run_gate`),
  gen/command.py (`_separate` and its parser).
- Out of bounds: `git diff --stat dde2d12 7c9de22 -- standard/ kits/
  PLAN.md src/specfirst/harness/` is empty: the schema, the pilot's
  records and the kept runs are the bytes the first pass checked.
- F1: the report (65-66) reads "136 in all (137 builds with gold)"; 4 +
  79 + 2 + 31 + 20 = 136; line 30's "137 builds" stays. Fixed.
- F2: std.md:367 names `R-task-00509c1d51c5`, the one R-task in
  src/specfirst/harness/kept/ and the one docs/state/read.md:237 names;
  the Next (280-295) carries the owner's point (F3), the vital signs
  records (a scope for the owner) and the three records separated only
  by values that cannot be built, with their follow-ups. Fixed.
- F3: named in the report ("What it does not do", 368-377), in ADR-027
  (its status, 8-13, and "What it does not do", 134-140) and in the Next
  of std.md; the schema text quoted equals
  standard/schemas/decision-record.v1.schema.json:89; schema and records
  unchanged. The condition holds in the docs; the hand-over itself
  happens outside the repository (G6 on the proposed words).
- F4: `separate.reason` (separate.py:317-336) and its one call (293-294,
  the levels of the decision's values). `classify` gives `separated` only
  when an output reads the decision and every level is `fails` or
  `outputs`, with at least one value (none gives `no_alternative`). So:
  all fail, "no value tried can be built: each stops the build"; some
  fail, "every value tried changes the outputs or cannot be built"; none
  fail, the old text; an empty list is never `separated`, and `reason`
  then gives the old text. The other classes keep their texts. Readers of
  the text, by a grep of src and tests: only `lines` (separate.py:368, the
  printed matrix) and the new unit test; `differences`, `record_fields`,
  `record_problems`, `sep01.check`, the viewer and score/ read no reason
  (gen/verify.py's `reason` is its own). No test or committed file holds
  the bytes of the pilot's matrix; the logs in docs/reports with the old
  text are records of earlier runs. A scratch script (it reads
  build/separation/cdiscpilot01-own.json, `affdfd9e...`, the in-place
  matrix before the fix, whose JSON dumped again with `indent=1,
  sort_keys=True` is the same text) applies the new rules: exactly three
  reasons change, those of trt.planned.source, bds.timepoint.handling and
  tfl.ae.socpt.counts, each to the all-fail text; no decision of another
  class has a failing value; none takes the some-fail text. With the three
  new reasons the matrix has SHA-256
  `c9de2262198d600eeafc215e7058e2b27df712765d4622732934f15d98db6b45`:
  what the clean clone's checks "matrix" and "reproducible" should print
  if nothing but the reasons changed. The report says the SHA changes
  (466-467), but not everywhere (G1).
- F5: tests/separation/test_separation_planted.py:74-92. `window(plants)`
  makes a new rebuilt Mutation for the one decision with the study text
  "sep01, the window"; `control` is the same without the plant. The
  assertion `control["decisions"] == [_item(full, sep01.WINDOW)]` is
  sound: an entry of `decision()` is made from the Mutation's records,
  data, arms, span and gold build alone (`builds`, the study text and the
  other decisions lie outside it), those are `full`'s, and C1 holds the
  rebuilt matrix to the full one byte for byte. Without the plant
  `planted` is made by the same code as `control`, so `dumps(planted) !=
  dumps(control)` now holds through the plant only. The S1 lines of the
  fix log equal the in-place ones. (G4: words.)
- F8, gates.py: `_own_matrix` puts the text it wrote into `ctx.made`
  (824), after the write; `_own_matrix_full` compares with `ctx.made`
  only and reads no file. A `SeparationError`, or any other exception in
  "matrix" before line 824 (`run_gate` catches it, 1478-1479), leaves
  nothing there, and "reproducible" fails at once with "no matrix to
  compare with". A run of some checks without "matrix" fails it the same
  way. One `Context` per `run_gate`, and the checks run in its process
  (`check.run(ctx)`), the clean clone's `specfirst gate std-2d --clean`
  included, so nothing passes from one run to the next. When "matrix"
  fails on a problem or a record problem its text is still handed on, and
  the gate fails on "matrix". A stale file is no longer compared.
  tests/unit/test_gates.py:477-512: the text made is in `ctx.made`; the
  same and other bytes pass and fail; with `ctx.made` cleared and a file
  planted at the path the check fails and its last line is the new
  message. On the old code that last line would be "every value built in
  full: ... NOT the same bytes", so the test fails there (G5).
- F8, gen/command.py:263-305: the guard (264-268) refuses `--full` or
  `--write-records` unless `cdiscpilot01 --vector own`, before anything is
  built (`--vector` defaults to `house`). `gen separate sep01`, `sep01
  --check FILE`, `cdiscpilot01 [--vector house|window] [--check FILE]`
  and `cdiscpilot01 --vector own [--check FILE]` take the same path as
  before (`own` is the old condition; `--check` runs after it as before).
  With `--write-records` and a problem the records are not written, they
  are still held to the matrix, and the exit is 1. No caller in src,
  tests, the Makefile or scripts/ passes `--full` or `--write-records` (a
  grep; the gate calls the functions): no regression found. (G3: no
  test.)
- The new unit test (tests/unit/test_separation.py:354-363): the three
  cases of `reason` (none, some, all fail); the other classes and the
  empty list are not tested (G7 on the default).
- R10: a script over the blobs of the 10 files at `7c9de22`: no byte
  above 127, no CR, each ends with LF; `git diff --check dde2d12 7c9de22`
  is clean; no line over 100 characters in the changed code and tests. R4:
  `reason` is a function of the levels; `ctx.made` holds the text the
  check made; no clock, no randomness.
- The report's section "The review and the fixes" against the session's
  scratch log std2d_fix.log and its script std2d_fix.sh (the script
  written at 18:09, every changed code and test file last changed at
  18:09:12 or before, the log ending at 19:02, the commit at 19:02:19):
  `specfirst gen separate sep01 --full` printed the quoted line and exit
  1; `SPECFIRST_STRICT=1 python -m pytest -p no:cacheprovider
  tests/separation -s -q` (under flock and taskset) "4 passed in 302.39s
  (0:05:02)"; `make test` "1807 passed, 60 deselected in 2843.50s
  (0:47:23)". All three as quoted. The outputs newly shown in the
  sections "The records" and "The owner's sentence and the kept dry run"
  equal the scratch logs of those runs (own_rebuilt2.log 258-261,
  dryrun2d.log 2-5 and 12, std2d_step2.log 2, 17, 27, 34, 41). Lint ran
  in neither; the clean-clone gate runs it.
- The clean-clone gate std-2d under way: build/gates/std-2d/clean-clone.log
  names commit `7c9de22`, install and fetch done, `specfirst gate std-2d
  --clean` started; not ended when this pass was written.

### Findings

#### G1 (should fix; docs): the gate statement still gives the matrix's SHA-256 from before F4

Where: docs/reports/std-2d.md:28-32; 398-401 with 447-449.

What: F4 changes the reason of three decisions, so the matrix of
`7c9de22` is not the bytes `affdfd9e...`. Line 31 still gives that
SHA-256 as the matrix's ("on a clean clone, below"), and the in-place
block at 447-449 is introduced (398) as "on the uncommitted tree before
the report", without saying it is before the fixes. Only 466-467 says
that the SHA changes. Scenario: after the merge a reader runs the gate,
gets `c9de2262...` and finds the report's gate statement contradicted by
it. Fix: at line 31 the clean clone's SHA-256 (expected `c9de2262...`,
above); at 398 a clause that the SHA below is the matrix's before F4. If
the clean clone prints another SHA, something besides the three reasons
changed: compare its gate log's matrix lines with the in-place
build/gates/std-2d/gate.log before the merge. The first pass's F7 asks
for `affdfd9e...` on the clean clone; F4 made that obsolete.

#### G2 (note; the handover): the Next of std.md still has the review to come

Where: docs/state/std.md:274-279.

What: "the gates on clean clones, the review and the merge are to come";
the first pass signed on conditions and the fixes are `7c9de22`. Fix
with the clean-clone results, at the merge.

#### G3 (note; R5): the two new branches of `gen separate` have no test

Where: src/specfirst/gen/command.py:264-268 and 289-290.

What: the guard is shown once in the fix log; "records not written" is
shown nowhere and no test reaches it. It is the branch that keeps the
records of a matrix with a problem out of the committed file, and the
write it prevents did happen once in place: the scratch log
std2d_step1.log shows "problems: 1" and then "records written:
kits/cdiscpilot01/gold/decisions/safety.jsonl", before the failing values
were counted as read (the records were written again later from a
matrix without problems, which the gate holds them to). The gate's
check "matrix" is a backstop, but a regression (the `if` and the `elif`
swapped) passes `make test`. Fix: a unit test of `_separate` with
`own_matrix`, `write_records` and `record_problems` monkeypatched: a
matrix with a problem and `--write-records` writes nothing and exits 1;
`sep01 --full` exits 1 before any build.

#### G4 (note): the comment of S1 says "byte for byte", the assertion compares dicts

Where: tests/separation/test_separation_planted.py:88-91.

What: `control["decisions"] == [...]` is dict equality, in which 1 ==
1.0 and True == 1, unlike the bytes. Nothing of the kind happens here,
and the next line compares bytes. Fix: compare `separate.dumps` of both,
or say "equal".

#### G5 (note; R5): the planted stale file of test_gates would also give False on the old code

Where: tests/unit/test_gates.py:505-507.

What: the file planted is `matrix()`, while `own_matrix` then returns
`matrix(klass="unseparated")` (the loop's last lambda), so the old code
returns False too ("NOT the same bytes"); only the last assertion (512)
tells the new behaviour from the old. It does, so the test fails on the
old code; planting the bytes the new matrix has (`own_matrix` patched to
`matrix()` first) would make the check's result carry the plant as well.

#### G6 (note; for the hand-over of F3): the proposed sentence drops ADR-019's "tried"

Where: docs/reports/std-2d.md:375-376; docs/decisions/ADR-027.md:138-139;
docs/state/std.md:285-286.

What: ADR-019's table of classes (line 102) and machine/separation.py:35
say "no value tried changes an element that an output reads", and the
matrix's reason says "under any value tried". The proposed text, "no
value of the decision changes an element that an output reads", still
says more than a matrix shows when a decision's values are open (a slot
scanned 30 steps, a list of cuts): a value not tried can fail, which
makes the decision read. Scenario: the owner approves the proposed text
and a later matrix marks inert a decision with an integer slot whose
interval ends at `scan_limit`; the schema then claims every value.
Fix: propose ADR-019's own words, "inert: no value tried changes an
element that an output reads."

#### G7 (note): the default of `reason`'s `levels`

Where: src/specfirst/gen/separate.py:317-318.

What: `levels: list[str] = ()` is a tuple for a list annotation, and a
caller that leaves it out gets "every value tried changes the outputs"
for a decision whose values all fail, the text F4 replaced. The one
caller passes it. Fix: make it required.

### What the placeholders must become

- docs/reports/std-2d.md:457, "`FIXES`": `7c9de22`.
- docs/reports/std-2d.md:490, "PENDING: the gates on clean clones, the
  merge.": the ends of the clean-clone gate std-2d at `7c9de22` (GATE
  PASS, 11 checks, "unit tests" included; "matrix" with `problems: 0`,
  "the pilot's records against the matrix: 0 problems" and the SHA-256,
  expected `c9de2262...`; "reproducible" the same SHA and "the same bytes
  as the rebuilt matrix"; by result 17, 0, 2, 1, 28, 26 with the second
  check the same; planted defects 4 passed), and of the gate read-2a on
  a clean clone at `7c9de22` or later, which the report promises (317):
  build/gates/read-2a/clean-clone.log is at `9732322`, before `69c8e8d`
  made the kept run again; then the merge.
- docs/reports/std-2d.md:31: G1.

### Signature

SIGNED on conditions: before the merge G1 is fixed (the report's SHA-256
of the matrix is the clean clone's, and the in-place block says it is
from before the fixes), and the placeholders are filled as listed above
from clean-clone gates that pass. The first pass's conditions are met: F1
and F2 are fixed, and F3 is named in the report, ADR-027 and the state
file for the base session to put to the owner, with standard/ and kits/
unchanged. The fixes of F4, F5 and F8 are right in every case I could
construct from the code; G2 to G7 are notes. This signature does not
cover the clean-clone gates, which had not ended when it was written.

2026-12-06, reviewer: a fresh context.

## Third pass (the owner's sentence of 2026-12-07)

- Commits reviewed: `6f390be` (the sentence in the record schema and
  ADR-027) and `46194d7` (read-2a's kept dry run made again; the report
  and the two state files), against `4c48f09`, main (`git log --oneline
  4c48f09..46194d7` gives the two). The worktree is clean at `46194d7`.
- Reviewer: a fresh context (not the first or second pass's)
- Date: 2026-12-07

### What I checked and how

- Read CLAUDE.md, the two passes above, `git show 6f390be` and `git show
  46194d7` in full, ADR-027 in full, the precedent `aee12d5` (ADR-024's
  six lines) and `69c8e8d` (its remake), the report's sections "The
  owner's sentence and the kept dry run", "The owner's second sentence",
  "What it does not do", "The gate" and "The review and the fixes", and
  the entries the diff touches in docs/state/std.md and read.md. I ran no
  test and no gate (two clean-clone gates run on the machine).
- The schema, byte level. The old blob with the one old sentence
  replaced by the new one equals the new blob ("byte-equal after
  replace: True"; 9708 and 9718 bytes; each sentence once); both parse as
  JSON and are otherwise equal; the enum of `separation` is still
  separated, unseparated, separated_at_dataset_only, inert. `git diff
  --stat 4c48f09 46194d7 -- standard/ PLAN.md kits/ tests/` names the
  schema alone, one line; `git rev-parse` of catalog@1 to @3 and
  open-default@1 to @3 is the same at both commits; versions.yaml has no
  diff. The new text equals ADR-019:102 and machine/separation.py:35
  ("no value tried changes an element that an output reads"), so ADR-027's
  "the sentence now says what ADR-019, this ADR and the code mean" holds.
  No other file holds the old sentence or the schema's old SHA-256 (git
  grep, outside docs/reports); nothing renders the schema's descriptions.
- ADR-027. The new section quotes the old and new sentences exactly,
  dates the answer 2026-12-07, says "through the base session" and gives
  the answer in translation in the words of the precedent; it claims no
  catalog, house or record change, which the diff bears out. The header
  and the bullet of "What it does not do" now say the sentence went to
  the owner and was approved: H1, H4 and H5 on the rest of their wording.
- The kept run. At `46194d7` src/specfirst/harness/kept/ holds
  R-task-aa55fc6174d0 and probe-task-50024a8d7ca2 only; the new run has
  the same eight files as R-task-00509c1d51c5 had at `4c48f09`, and the
  old folder is gone from the tree and the disk. Every SHA-256 of
  binding.json's `files` matches its file; task.json's manifest gives the
  new schema's SHA-256 (`d8e8f13e...`) and differs from the old one only
  there and in its id; binding.json's `kit` and `registry` blocks are
  unchanged. run.json: run R-task-aa55fc6174d0, task task-aa55fc6174d0
  (task.json's id too), arm R, stage C, condition notes, kit sfrrl2uh
  (train), budget `{turns 100, seconds 2700, usd 5.0}`, argv `--max-turns
  100 --max-budget-usd 5`, cost 25 turns, 80.1 s wall, 63.7 s API, tokens
  in 24 out 8683 cache write 67569 cache read 529207, usd 0.820149 (CLI
  0.8201494), passed and valid, no problems, no canary hits, 88 events.
  The transcript's result event agrees (25 turns, 63670 ms API,
  total_cost_usd 0.8201494, the same tokens, CLI 2.1.327, model
  claude-opus-5-5, apiKeySource none). run.json's SHA-256 of
  decisions.jsonl is not the kept file's, as at `4c48f09` (the precedent;
  binding.json's matches). No key, token, password, e-mail address or
  unredacted user folder (a grep for the usual patterns); the deny list
  names scratch folders, as before. No src or test file names a run id
  (the gate and the test take `gate.kept_runs()`); the old id is left
  only in docs/reports (history) and in the two state entries that say
  what the new run replaces.
- The figures. The report's quoted run and check, the commit message,
  std.md and read.md agree with run.json on every figure (the name, USD
  0.8201, 25 turns, 80.1 s, the tokens, the budget, kit and task). The
  values: the 23 decisions of the new run have the same ids, values,
  sources, statuses and statements as the old run's; only the quotes of
  `tfl.output.include` and `tfl.percent.format` differ, and the kit's keys
  are unchanged, so 22 of 23 values (`disp.status.record`, the same value
  and citation as before) and 21 of 21 cells on both studies are what the
  check must give. tests/unit/test_harness.py has 35 tests, two with
  "cap" in the name: "2 passed, 33 deselected" fits.
- ASCII and LF: the four docs, the schema and every file of the new run
  have no byte above 127, no CR, and end in a newline (unmapped.jsonl is
  empty).

### Findings

#### H1 (should fix; docs): ADR-027's header still says std-2d changed one sentence of the schema

Where: docs/decisions/ADR-027.md:3-14.

What: "Its decisions change neither PLAN.md, nor `standard/schemas/`,
...; the part std-2d changed one sentence of the schema with the owner's
approval (ADR-024, the answer of 2026-12-06)." With `6f390be` the part
has changed two, and the second is recorded in this ADR, whose status
still reads "decided ... by the executor" with no amendment.

Why: CLAUDE.md says standard/schemas/ changes only through an ADR the
owner approves; a reader of the header learns that ADR-027 does not touch
the schema and that std-2d changed one sentence, and only the last
section says otherwise.

Fix: "the part std-2d changed two sentences of the schema, each with the
owner's approval (ADR-024, the answer of 2026-12-06; below, the answer of
2026-12-07)", and in the status a clause "amended on 2026-12-07 with the
owner's answer (below)". The numbered decisions stay as they are.

#### H2 (should fix; docs): the report still says the one change of the schema is the sentence of 2026-12-06

Where: docs/reports/std-2d.md:12-13.

What: "No frozen version changed. The one change of `standard/schemas/`
is the sentence the owner approved on 2026-12-06 (below)." The section of
2026-12-07 (320-331) adds a second.

Why: the report's opening is what a reader takes as the part's scope; it
now understates what std-2d changed in standard/schemas/.

Fix: "The two changes of `standard/schemas/` are the sentences the owner
approved on 2026-12-06 and 2026-12-07 (below)."

#### H3 (should fix; the gates): the report sends the reader to a section that does not exist

Where: docs/reports/std-2d.md:359-360; 498-573.

What: "The gates on clean clones of the amendment are under "The gate",
"The amendment on clean clones"." There is no such section; the gates
are running.

Why: a placeholder that reads as a finished reference; if the commit
were merged as it is, the report would promise evidence it lacks (rule
R8). Also, "On clean clones" (560-573) quotes
docs/reports/std-2d.read-2a.gate.log for R-task-00509c1d51c5: a new log
of read-2a written to the same name would contradict that quote.

Fix: before the merge, the section "The amendment on clean clones" with
the commit, the gates and their ends from clean clones that pass; for
read-2a, "arm R, kept dry run" on R-task-aa55fc6174d0 with "the same on
every bound part (ADR-017)" and the cost line above. Give the new logs
names of their own (for example std-2d.amend.<gate>.gate.log) or say in
"On clean clones" that its logs were replaced.

#### H4 (note): "What it does not do" still says the schema says the old sentence

Where: docs/reports/std-2d.md:411-421; docs/decisions/ADR-027.md:135-142.

What: both bullets open with "The schema's description of `separation`
says "inert: no value of the decision changes any element"", and the
report's goes on "so it goes to the owner ... with a proposed text"
before "The owner approved it on 2026-12-07". The schema no longer says
it; the point is done, yet it stays under "What it does not do".

Why: a reader who stops at the first sentence takes the old text as the
schema's.

Fix: "said" and "went"; or move the bullet's history to the sections of
2026-12-07 and leave under "What it does not do" only what still holds
(none of it does).

#### H5 (note): one clause of ADR-027's new section reads both ways

Where: docs/decisions/ADR-027.md:156-158.

What: "the rest of the description, the enum and nothing else of the
schema changes" can be read as the rest of the description and the enum
changing. The report (328-329) says it plainly: "The rest of the
description, the enum and the rest of the schema did not change".

Fix: "neither the rest of the description, nor the enum, nor anything
else of the schema changes".

#### H6 (note; the handover): std.md puts the amendment under Passed before its gates and merge

Where: docs/state/std.md:208-217 and 312-319.

What: the entry sits under "Passed" and the Next says F3 "is in the
schema, Passed above", but neither says that the gates on clean clones of
the amendment and its merge into main are still to come (the std-2d entry
above it names both).

Fix: at the merge, the gates, the merge commit and its CI run in the
entry, as for std-2d; until then a clause "gates on clean clones and the
merge to come" (as G2 of the second pass).

### Signature

SIGNED on conditions: before the merge H1 and H2 are fixed in the docs,
and H3's placeholder is filled from clean-clone gates of the amendment
that pass (read-2a holding R-task-aa55fc6174d0 among them), without
losing the logs "On clean clones" quotes. The change itself is right: the
schema differs from main by exactly the approved sentence, nothing else
of standard/, kits/ or PLAN.md changes, ADR-027 records the owner's answer
of 2026-12-07 as given and claims no more, and the kept run is complete,
self-consistent, within the owner's cap of USD 5 (USD 0.8201), free of
credentials and referred to by no code or test by name. H4 to H6 are
notes. This signature does not cover the clean-clone gates, which were
running when it was written.

2026-12-07, reviewer: a fresh context.
