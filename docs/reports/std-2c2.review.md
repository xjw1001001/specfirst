# std-2c2: review (rule R7)

- Package: std-2 (PLAN.md section 13.4), part std-2c, second half std-2c2
  (ADR-024 and its amendment for `ars`, ADR-025's amendment, ADR-003's
  amendment of std-2c), track std
- Commits reviewed: `4293907` to `23e6db1` (17 commits of code, standard,
  kits and tests; `3e39e3a` is docs only) and `d881552` (the report, the
  eleven gate logs, docs/state/std.md, docs/lessons.md; docs only), against
  main `130df0d` (`git log --oneline 130df0d..d881552`; `git diff --stat
  130df0d d881552`: 123 files, 7710 insertions, 918 deletions)
- Reviewer: a fresh context
- Date: 2026-12-06

## What I checked and how

- Read CLAUDE.md, the report docs/reports/std-2c2.md in full, ADR-025 with
  its amendment (sockets that take the house's own rule, `missing: "'N'"`,
  a record held by an other value), ADR-024's amendment for `ars`, the plan
  and the new lines of docs/state/std.md, the new lessons, and the findings
  of docs/reports/std-2c1.review.md that were left to std-2c2.
- Frozen versions: `git rev-parse 130df0d:standard/<folder>` and
  `d881552:standard/<folder>` for the six frozen folders are equal, and
  equal to standard/versions.yaml and `versions.PINNED`: catalog@1
  `a25d42c0`, catalog@2 `1a3dcc65`, catalog@3 `4e3a7bd1`, open-default@1
  `7ac0f4fc`, open-default@2 `550cb664`, open-default@3 `c2f4f545`. The
  tags `catalog@3` and `open-default@3` point to `130df0d`.
- Schema scope: `git diff 130df0d d881552 -- standard/schemas/` has one
  hunk, in decision-record.v1.schema.json: `"ars"` added to the enum of
  the evidence item's `in`, with its description, and the anchor's
  description gains "or an output of the reporting event and what of it".
  Nothing else of the schema; `git diff --stat 130df0d d881552 --
  PLAN.md` is empty. The ADR-024 amendment names the same three changes.
  This is within the owner's approval of 2026-12-05. The record-level
  description of `evidence` still names the CSR and the reference ADaM
  only; the report says so under "What it does not do".
- Natural-form spend: src/specfirst/gen/rewrites/calls.jsonl has four new
  records (std-2c2-rewrite-1, -readback-1, -rewrite-2, -readback-2) with
  51,092 + 52,900 + 50,258 + 51,092 = 205,342 tokens, as the report says.
  The sha256 of every request, message and answer file equals its record,
  and `git diff --numstat` of the store shows additions only (append
  only). Priced as docs/reports/catalog-2c.md prices them I get USD 0.55
  with the cache and USD 1.23 without (report: 0.55 and 1.24; the higher
  figure is the conservative one). Within the cap of USD 3.
- The kept dry run: src/specfirst/harness/kept/R-task-a740d454ba4c/run.json
  gives usd 0.80104 (CLI 0.8010402), 22 turns, budget `{'seconds': 2700,
  'turns': 100, 'usd': 10.0}` and argv `--max-budget-usd 10`; the old run
  R-task-087cf121e580 is gone from the tree. The read-2a log shows the
  check of the kept run PASS, 22 of 23 values, 21 of 21 cells. See F1 for
  the cap.
- Read line by line the diffs of machine/byresult.py (`Take.house`, the
  house derivation and type, the child spec's renamed working column,
  `held_by_others` and its guard, `passed`), machine/ard.py
  (`decimals_of`, `data_decimals`), machine/grid.py (`_pattern` with
  `relative`), gen/display.py (`is_v0`, `output_id`, `rounding_of`,
  `listed_rows`, `drop_analyses`), gen/gold.py, gen/probes.py
  (`NOT_WRITTEN`), gen/gate2.py (`written_rules`), gen/gate3.py (the
  tiers), gen/reference.py (the new end-date rule, ae.teae.no_start),
  gen/sdtm.py (the AE without a start date), edit/rebuild.py (the
  whole-output prediction), compile/records.py, viewer/model.py, the
  pilot's decisions, sockets and kit.yaml, and the tests
  test_byresult.py, test_gen_v3.py, test_records_v1_slice.py,
  test_layout_std2c.py, tests/defects/test_defects.py and tests/byresult.
- The pilot's records: kits/cdiscpilot01/gold/decisions/safety.jsonl has
  56 records (20 stated, 12 default, 22 conflict, 2 asked; 8 custom) and
  efficacy.jsonl 18; both give 0 problems from `records.problems` against
  catalog@3 (a scratch script under WSL with scripts/env.sh). Lines 4, 11,
  14 and 18 now name trt.end.source, pop.efficacy.rule, demo.bmi.rule and
  ae.teae.no_start in place of custom records; line 56 is
  bds.timepoint.handling `per_timepoint`. The 11 one-citation conflicts
  carry `evidence` (9 `ars`, 2 `adam`); the 2 quirks are asked, source
  none, scoring rule_choice (ae.related.values with `ars`,
  trt.date.imputation with `adam`). Every analysis or output ID that an
  `ars` anchor names exists in the cache's "ARS v1/Common Safety
  Displays.json" (a scratch script; no script of the repository checks
  the anchors, F7).
- R5, the planted defects:
  - by result: tests/byresult plants B9-held (a probe that changes nothing
    is covered only through an other value, and only with `--others`) and
    keeps B6-inert; test_byresult.py plants each new branch (the house's
    own rule, `missing: "'N'"`, held only when the group and joint builds
    are SAME, the joint guard included). The std-2a log has "B9 9 passed".
    The amendment is sound: an `N` mapping cannot hide a Y against N
    difference, since it maps a missing flag only.
  - gen-2a: `NOT_WRITTEN` keeps `post_baseline_records_of_scales` out of
    `written_rules` (test_gen_v3.py:70) and the gate's last line names it;
    the gate's own planted matrix defect ("no kit separates ae.teae.end: 3
    holes") still runs in the gen-2a log.
  - gate3's tiers copy `source` and `scoring` as they copied `class`; the
    gen-3a log finds the planted default on records of version 1:
    "trt.planned.source (mod-treatment): default, the tier full asks
    stated".
  - real-3's D9 and D11: `decision_problems` now takes the kit's standard;
    the real-3 log gives "unchanged: 0 problems" for the controls and finds
    each plant.
  - the harness's checks of a version 1 output: test_records_v1_slice.py
    plants `scoring` and `separation` written by the reader, a wrong
    `ask-1` anchor, an anchor that is not `ask-<n>`, and an uncited answer.
  - the new probes of version 3: test_gen_v3.py:144-156 undoes each in the
    data and sees it missed.
- R4: `held_by_others` is part of what the second by-result check
  compares (std-2a log: the second check "same", held_by_others
  included); `data_decimals` iterates its keys sorted; a grep of the added
  lines of src/ and tests/ for a clock, `random` or `uuid` finds only a
  `datetime.timedelta` of a probe's window.
- Gate logs: each of the eleven docs/reports/std-2c2.*.gate.log begins
  "gate <wp> at commit 23e6db12f49dc9fcae6314e4e4724f439fdeb6ce (clean)",
  ends in PASS, and its unit run shows 1792 passed, 56 deselected. The
  lines the report quotes are in them: std-2c1 frozen; gen-2a's
  separation (the NOT_WRITTEN line, 0 holes); read-2a's kept run;
  std-2a's by result (74 records, held by ae.teae.no_start 27 cells, the
  second check the same; decisions 3 study_input, 2 gold_quirk); the
  rebuild of the pilot (std-2b). The F8 keys lines are in the std-2c1 log.
- The findings of the std-2c1 review left to std-2c2: F3 (terms sorted),
  F4 (plants), F5 (the pending mode), F8 (the layout check's keys) and F11
  (SME-37's columns) are done; F10 is half done (F7 below).
- F2 below I ran: a scratch script on the toy event of
  test_layout_std2c.py, with three values of AGE set to BMI-like quotients
  (70.3 / 1.651 ** 2 and two more), printed "data_decimals A_AGE: 15" and
  then "grid.build raised MethodError: decimals must be a whole number
  from 0 to 15, not 16".
- ASCII and LF: `file` on the new and changed docs and code gives ASCII
  text with no CR.

## Findings

### F1 (condition; money, before the merge; docs only): the kept dry run ran with a cap of USD 10, not the USD 5 the pre-approval set

Where: report.md:266-274 and its "Model use" (416-434);
docs/state/std.md:145-146; harness/kept/R-task-a740d454ba4c/run.json;
the check of a kept run, harness/runs.py:754-756.

What: the owner's pre-approval, recorded in `7cda5be`, reads "a cap of
USD 5 set in each run (a run that would need more stops and goes back to
the owner)". The run's argv has `--max-budget-usd 10` and its budget is
USD 10, 100 turns, 2700 s, because the check of a kept run requires arm
R's budget (runs.py:754-756). So the condition of the pre-approval could
not be met, and the run went ahead without going back to the owner. It
cost USD 0.80, well within either figure. The report says it once, in
passing ("the cap of USD 5 could not be set in the run itself"), but its
approvals table (Limit "USD 5 a run", Spent "1 run, USD 0.80") and
std.md ("the dry run USD 0.80 under its pre-approval of USD 5 a run")
read as if the pre-approval held. gen-2b had the same mismatch: the
owner's cap was USD 0.9 (docs/reports/gen-2b.md:254), and its run
R-task-087cf121e580 carried `--max-budget-usd 10` (`git show
130df0d:src/specfirst/harness/kept/R-task-087cf121e580/run.json`). So it
is a pattern, not a one-off.

Why it matters: money is a point the owner always decides. A run that had
gone wrong could have spent up to USD 10 under an approval of 5, and the
summary tables would not have told the owner that the cap was missing.

Fix: in the report's "Model use" and in docs/state/std.md, say plainly
that the run's own cap was USD 10 against the USD 5 the pre-approval asked
to be set, and that the owner was not asked; the base session puts it to
the owner. For later remakes, let the check of a kept run accept a budget
in USD at or below arm R's (turns and seconds equal), so that the cap can
be set, or have the owner amend the pre-approval.

### F2 (condition before std-2d; should fix): relative decimals read the float's repr, per analysis, and a crash replaces the old refusal

Where: machine/ard.py:75-80 (`decimals_of`) and 407-420
(`data_decimals`); machine/grid.py `_pattern`; machine/methods.py
`_rounded`; standard/BACKLOG.yaml:240-242 (`i23.relative-decimals`,
status done); tests/unit/test_layout_std2c.py:313.

What:
1. `decimals_of` reads the shortest repr of the float, so a derived value
   has 14 to 17 decimals: 70.3 / 1.651 ** 2 gives 15, and 0.1 + 0.2 gives
   17 (the test pins `(0.1 + 0.2, 17)` as expected). Under open-default@3
   the default of demo.bmi.rule is `derived` (WEIGHTBL /
   POWER(HEIGHTBL / 100, 2), not rounded), CHG is a float difference
   (98.6 - 97.9 is 0.6999999999999886, 16 decimals), and
   tfl.decimals.rule is `relative_to_data` for tfl-demographics and
   tfl-vitals-by-visit.
2. A pattern of more than 15 decimals makes `methods._rounded` raise
   MethodError. `display.build` catches LayoutError and GridError only;
   gold, candidate.Machine and the rebuild catch ArsError, EngineError,
   DisplayError, ResultsError, RegistryError and GoldError, not
   MethodError. Before std-2c2 a `relative` part raised GridError and the
   output was "not produced"; now it is a traceback. I ran it (above):
   "grid.build raised MethodError: decimals must be a whole number from 0
   to 15, not 16".
3. `data_decimals` keys by analysis and takes the largest over all its
   cells. The catalog (catalog@3/entries/tfl.decimals.rule.yaml:9-10)
   says "the largest number of decimals among the values summarized in
   the row". The house's vital signs analyses are grouped by treatment,
   PARAMCD and AVISIT, so every parameter's rows take the decimals of the
   parameter with the most.

No gate reaches it: the pilot's demographics rows (AGE, AGEGR1, SEX,
ETHNIC, RACEGR1, HEIGHTBL) hold no derived value, and no gate builds the
vital signs output or a derived continuous row. Yet BACKLOG calls
`i23.relative-decimals` done, and the reading of "the decimals of the
data" for a derived value (the stored float, or the source's decimals)
is a domain choice that is not marked pending SME review.

Why it matters: the house default of version 3 meets these values as soon
as BMI or vital signs are built (std-2d, real-4): the output crashes, or
shows decimals the catalog does not describe, and "done" hides it.

Fix: bound the decimals of a value (round before reading, or take the
decimals of the source columns of a derived variable), catch MethodError
beside GridError so that a part that cannot be shown is refused, key the
decimals by analysis and group (the row), and add a test with a derived
value and one with two parameters. If that waits, reopen the BACKLOG
record (status waits), state the limits in the report, and mark the
reading pending SME review.

### F3 (note; fix with F2): gold.py raises TypeError on a layout v0 in its error path

Where: src/specfirst/gen/gold.py:306.

What: `layout['output']['id']` assumes draft 0. In a layout v0 `output` is
a string, so a grid with problems raises TypeError instead of GoldError,
and the callers that catch GoldError (gen/kits.py:215,
gen/verify.py:308) do not. Line 308, beside it, already uses
`display.output_id(layout)`.

Fix: `display.output_id(layout)` in the message.

### F4 (note for std-3): the rebuild's whole-output prediction is coarse

Where: edit/rebuild.py; docs/reports/std-2c2.std-2b.gate.log:85-87,
100-102, 173-175.

What: an output whose analyses use a grouping listed otherwise is now
predicted whole: the age-groups edit predicts 84 cells for 55 observed,
the total-column edits 36 for 9 and 28 for 7. A superset passes std-2b's
gate. PLAN.md's gate of std-3 asks that "the changed cells predicted from
the graph equal the observed diff".

Fix: none now; std-3 needs a prediction by cell for a grouping change, or
an amendment of its gate.

### F5 (note; R8): the Out_DM cell the report names is shown nowhere

Where: report.md:224-225, "age 75.2 ( 8.59) for placebo, as the CSR".

What: no gate log and no test shows that cell; a grep of tests, src and
the eleven logs for "8.59" finds only a vector of display_pattern.json.

Fix: show the command and the line (the built grid's row), or a test that
pins it.

### F6 (note): gates the changes reach that did not run

Where: the report's list of gates.

What: issue-31 did not run, though viewer/model.py now reads the class
of the pilot's records of version 1 through `records.class_of` and the
review sheet shows it. real-5a, real-5b and issue-29 did not run, though
the pilot's decisions, sockets and kit.yaml changed. real-3 covers the
decisions and tests/defects, and the unit suite passes, but the gates'
own checks on the built pilot did not run. catalog-2a and gen-2b share
their checks with catalog-2b and gen-2a, so leaving them out is fine.

Fix: run issue-31 (and real-5a if cheap) before the merge, or say in the
report why they are not needed.

### F7 (note): choices not marked, and small things

1. gen/sdtm.py: an AE without a start date keeps EPOCH, filled from the
   true start (`0d4fa12` took back step 4's empty EPOCH because
   CORE-000701 flags it). Whether such data would carry an EPOCH is a
   data-realism choice of the generator; it is not in "Choices per
   recommendation, pending SME review". The same holds for F2's reading
   of the decimals of a derived value.
2. gen/reference.py:196-200: the comment says "an end date that is there
   but partial gives none", but `_usable` (reference.py:172-175)
   completes a partial date under trt.date.imputation
   `first_day_of_month`. Either the comment or the code departs from the
   compiled fragment it claims to follow; no probe plants a partial end
   date on the last exposure record.
3. compile/compiler.py:837 `layout_output` is still never called, and
   `gen.display.output_id` duplicates it (the std-2c1 review's F10, item
   2, is half done).
4. No script checks the `evidence` anchors of the pilot's records; I
   checked the `ars` ones by script (all exist), and the report marks the
   evidence pending SME review.

Signed, on the condition that the report's "Model use" and
docs/state/std.md say plainly that the kept dry run ran with its own cap
at USD 10, not the USD 5 the pre-approval asked to be set in each run,
and the base session puts that to the owner (F1); and that before std-2d
builds on relative decimals, F2 is fixed (no uncaught MethodError, the
decimals of a derived value bounded, decimals by row) or BACKLOG
`i23.relative-decimals` is reopened and the report states its limits. F3
should be fixed with F2; F4 to F7 are notes.
