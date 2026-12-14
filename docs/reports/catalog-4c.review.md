# catalog-4c: review (rule R7)

- Package: catalog-4 (issues #35, #36, #34 and #42; ADR-029, ADR-030),
  its third part catalog-4c (ADR-030, decisions 4 to 6 and the parts of
  decision 8 that go with them), track catalog4
- Commits reviewed, first parent: `15f6761` (the scoring of asks, the
  oracle's text, the stage-T paragraph), `d083d6c` (the stated design of
  a kit, PLAN.md sections 8 and 9.1, BACKLOG), `f2d0f99` (the gate
  catalog-4c and its check "stated design", the callers of `pilot_arms`,
  std.md, the lesson, the draft report), `63b5eb5` (merges main
  `f4086c6`), `7ffe0bc` (the pilot's record and its tests) and `f3ea112`
  (the report's facts of the kept dry run), against main `f4086c6`.
  `git diff --stat f4086c6 f3ea112`: 21 files changed, 1381
  insertions(+), 45 deletions(-) (382 of them the report).
- Reviewer: a fresh context
- Date: 2026-12-13

## What I checked and how

- Read CLAUDE.md; ADR-030 in full; PLAN.md sections 7.6, 8, 9.1, 9.3
  and 11.3; the report docs/reports/catalog-4c.md; std.md's entries
  "catalog-4c" and "For catalog-4d, from catalog-4c"; BACKLOG
  i34.reader-asks, i42.kit-design, i43.arm-map, i38.cut-repeat-rule;
  issue #42 (`gh issue view 42`). Then every changed source and test
  file at `f3ea112` (the worktree, `git status --short` empty) and the
  callers named below. Python ran under WSL from scripts in the review's
  scratch folder (<user>/.../scratchpad/review4c), with `nice -n 19`;
  no file of the worktree but this one was written.
- Tests and lint at `f3ea112`:

  ```
  $ pytest tests/unit/test_reading_asks.py tests/unit/test_task_flags.py tests/unit/test_score_reading.py -q
  29 passed in 9.83s
  $ pytest tests/unit/test_kit_design.py tests/unit/test_gates.py -q
  69 passed in 7.18s
  $ pytest tests/unit/test_kit.py -q
  42 passed in 31.62s
  $ ruff check (the 14 changed .py files)
  All checks passed!
  (a byte scan of the 21 files of the diff) non-ASCII or CR bytes: [] files: 21
  ```

- The asks (question 1). Who writes gold `asked`: `gen.documents`
  writes an asked record with `provenance(..., "study_input", ...)` and
  no citation (documents.py:391-394), and its tier check refuses one that
  cites (documents.py:798-799, "an asked decision that cites"). The
  pilot's gold has three asked records (efficacy.jsonl 1, safety.jsonl
  2), each with `citations: []` or none; its 22 `conflict` records are
  not `asked`. HAND01's gold has no asked record; the two other real
  kits have no decision gold. `DecisionScore` is serialized nowhere
  (`git grep asdict` under score/ and harness/: only a budget), so the
  two new fields change no file of a score; the report line is printed
  only when gold holds an ambiguous decision. So no score of version 3
  changes, and no gold of today trips `asks_about_a_statement`. What the
  code does on inputs no test holds (`probes.py`, the code as it is):

  ```
  gold asked citing [] -> False
  gold asked citing ['sap'] -> True
  gold asked citing ['answers'] -> False
  gold asked citing ['house'] -> False
  a candidate record without a value, not asked: ambiguous True guessed False value False
  gold asked, a rule choice, citing the sentence: class gold_quirk ambiguous True guessed True value None
  ```

  A value without the ask is a value error also when it equals gold
  through the existing rule of `study_input` (`class_of` maps every
  scored `asked` record of version 1 and 2 to `study_input`,
  records.py:94-95), and is counted apart (`guessed`, `Reading.guessed`,
  the report line). That is ADR-030 decision 4's reading.
- The oracle and the kept runs (question 2). `binding.ASKED` takes
  `NO_ANSWER.split(".", 1)[0] + "."`, still "No answer."; `ask_texts`
  uses `NO_ANSWER` only for an ask the log marks unanswered, and both
  asks of `R-task-6cf99148646a/asks.jsonl` are `"answered": true`
  (pop.efficacy.rule, ae.related.values); the probe run has no ask log;
  `src/specfirst/harness/replies/` holds only its README, so no kept API
  answer replays the text; `runs.kit_canaries` allows both texts. Both
  kept tasks are stage C (`"stage": "C"` in each task.json), and the
  diff touches no file a task ships but harness/task.py, in its stage-T
  branch only. A copy of the session's `kept_taskmd.py` and the unit
  hashes:

  ```
  TASK.md rendered (knowledge order core, then the units): d328664335ad, recorded d328664335ad: same
  knowledge/core-reader/SKILL.md: same   (and the four unit skills: same)
  $ specfirst unit current src/specfirst/harness/kept/R-task-6cf99148646a/run.json
  ... mod-ae-emergence, mod-populations, mod-treatment, tfl-ae-summary, core: current
  run R-task-6cf99148646a: machine: not current (older code)
  ```

  `git diff --name-only a65aa76 f3ea112 -- src/specfirst/compile
  src/specfirst/machine | wc -l` prints 21, and the same from `f4086c6`
  prints 0, as the report says. The kept runs are held.
- The stage-T paragraph (question 3): `render` adds it in the branch of
  `stage != "C"`; `STAGES = ("C", "T")`; `render_real` calls `render`
  at "T". The three tests hold T, the real study and its absence at C.
  The labels it sends the reader to exist on the pilot's delivered ADSL
  as Parquet field metadata (`adam_labels.py`): `SAFFL field metadata:
  {'yamaa:label': 'Safety Population Flag'}`, ITTFL and EFFFL likewise.
- The stated design (question 4): `kitdesign.parse` read line by line
  against ADR-030 decision 5 and the relayed decisions: every key
  optional, unknown keys refused, `arms` without `model` or `cites`
  refused, `cites` and `arms` non-empty lists of exactly their keys,
  `doc` a document of the kit, codes and names unique, `periods` empty,
  the model held to `design.crossover` and the arms to
  `design.multiple_arms` both ways. The probes (`probes.py`): crossover
  with `design.crossover: false` and one arm with
  `design.multiple_arms: true` are refused; see F7 for what is accepted.
- The pilot's data (questions 4 and 5), on the assembled kit,
  build/kits/cdiscpilot01 (`pilot_facts.py`, no assemble):

  ```
  DM ARMCD/ARM: Pbo/Placebo 86, Scrnfail/Screen Failure 52, Xan_Hi/Xanomeline High Dose 84, Xan_Lo/Xanomeline Low Dose 84
  EX of arm Pbo {('PLACEBO', 0.0, 'mg'): 226}
  EX of arm Xan_Hi {('XANOMELINE', 54.0, 'mg'): 112, ('XANOMELINE', 81.0, 'mg'): 72}
  EX of arm Xan_Lo {('XANOMELINE', 54.0, 'mg'): 181}
  TA rows: Pbo SCRN Screening, Pbo PBO Treatment, Xan_Hi SCRN Screening, Xan_Hi HIS/HIM/HIE Treatment, Xan_Lo SCRN Screening, Xan_Lo LO Treatment
  SE columns: STUDYID DOMAIN USUBJID SESEQ ETCD ELEMENT SESTDTC SEENDTC SEUPDES
  subjects with a treatment end from SE/TA: 254 of 254
  EX starts against the treatment end: {'before': 590, 'same': 1}
  SEENDTC lengths: {10: 752}
  check: design check (warns, changes nothing): arm Xan_Hi: several dose levels within one subject's exposure (54, 81): 72 subjects: ...
  finding kinds: ['dose_levels']
  pilot_arms from data == pilot_arms from record: True
  ```

  So the screen failures are no arm (`Scrnfail` upper-cased into
  `NO_ARM`), TA's title-case epoch is read, SE needs no EPOCH, the check
  of the period is not empty on the pilot (every arm subject has an end,
  no exposure starts after it), and the one finding, the titration, is
  right. DM also has `ACTARMCD` Xan_Lo for 12 of the 84 Xan_Hi subjects,
  whose exposure is 54 mg only; the check reads no actual arm and no
  feature follows from it, so its silence there is right (a fact for the
  SME line, not a defect).
- `pilot_arms` and its callers (question 5): the path without a record
  is the code of `f4086c6` with the tuple `("SCRNFAIL", "NOTASSGN")`
  named `kitdesign.NO_ARM`; the callers are `rebuild.study`,
  `pilot_matrix` and `own_matrix` (`git grep pilot_arms`), each passing
  the pilot's design. Same arms on the pilot (above). See F2 for what an
  arm without subjects becomes.
- The pilot's record (question 6). `pdftotext -layout` on
  build/kits/cdiscpilot01/inputs/docs/sap.pdf (poppler 24.02.0,
  `sap_quote4.py`, `sap_lines.py`): line 301 "4. STUDY DESIGN", the
  quote at lines 302-303 (the PDF breaks "double-" / "blind", which the
  blank-free comparison joins, so the quote's "double-blind" is the
  SAP's word); line 200 "1.2. Description of Clinical Study", the second
  quote at lines 212-214, before line 231 "2. PURPOSE". Both found by
  `machine.decisions.Quotes`. Section 4's figure shows the high dose at
  50 cm2 (54 mg) and then 75 cm2 (81 mg). The arms: DM's ARMCD and ARM,
  the doses 0, 54 and 81 mg of section 1.2, in that order (the same
  paragraph also names the groups high, low, placebo; the record follows
  the doses and the CSR's columns, as its comment says). No hash binds
  the pilot's kit.yaml: `git grep` of the SHA-256 of its bytes at
  `f4086c6` finds it only in docs/reports/issue-43.review.md, and that
  at `f3ea112` nowhere;
  the kept runs' `kit_yaml_sha256` are generated kits'; the pilot task
  folder writes its own kit.yaml with `design.features` only
  (harness/pilot.py:208-210); the unit hashes cover no kits/.
- The gate (question 7): `GATES["catalog-4c"]` is catalog-4b's list with
  "stated design" after "review list" and before "cache untouched" and
  "ASCII" (gates.py:342-375; the unit tests run in it). `kitdesign.run`
  fails on no planned arms, on an assembly problem and on a quote not
  found, and passes with findings; the four tests fake the folder and
  hold all but the assembly branch.
- PLAN.md (question 9): section 8's new lines start at column 22, as
  "SHA-256 of every file" does (`awk` of the leading blanks: 22, 22,
  22); section 9.1's row says what decision 4 says; 7.6 and 9.3 came
  with catalog-4b.
- The merge `63b5eb5` (question 10): `git show --remerge-diff 63b5eb5`
  shows the one conflict, docs/lessons.md, resolved to main's rows with
  catalog-4c's lesson as 221; `diff` of the file at `f4086c6` and at
  `f3ea112` is the one added row 221. `git diff f4086c6 f3ea112` of
  kit.py, gates.py, PLAN.md, BACKLOG, test_gates.py and test_kit.py holds
  catalog-4c's lines only, and `Kit(...)` passes `accepted`,
  `references`, `signoffs`, `reference_log` and `design`.
- The report (question 11): the RANDFL output is randfl_report.out
  byte for byte but one trailing blank, and the script does what the
  text says (two builds under one slot, DM.ARMCD respelled, nothing
  written); it ran before `7ffe0bc`, when `rebuild.study` took the arms
  from the data, which give the same arms. The design check's output is
  pilot_design_check.out. The five held tests of the reader's rules are
  there (the session's hold4d/: SKILL.md.4d, core-reader.patch,
  test_core_reader.py with five tests).
- Plants (question 8): I read the three plant scripts against the code;
  each plant undoes the line it names and runs the part's tests, the
  file written back in a `finally`. I meant to run eleven more plants
  the same way (the file's SHA-256 checked after each); the session's
  permission system refused the edit of a source file, so the verdicts
  below are by reading the tests, as the brief prefers. By reading, each
  of these fails a test: the model check (case "factorial"), the
  `design.multiple_arms` check (case "3 planned arms"), names twice (case
  "name 'Placebo' twice"), the unit finding and the unplanned arm
  (`test_the_arms_and_doses_of_the_data_are_held_to_the_record`, a
  KeyError), `NO_ARM` in `check` (subject 5, SCRNFAIL, would give
  `arm_not_planned` in `test_data_that_follow_the_design_give_no_finding`),
  `_after_period` dropped (`test_a_treatment_after_the_planned_period_is_listed`)
  and the gate without `design=True` (`test_catalog4c_gate_adds_the_stated_design`,
  `names.index` raises). F5 lists what no test fails.

## Findings

### F1 (should fix; the report): "the four asks" of the kept dry run are two

Where: docs/reports/catalog-4c.md, lines 47-49: "the four asks of
read-2a's kept dry run were all answered". `R-task-6cf99148646a/asks.jsonl`
has two lines, both answered, and the report's own lines 125-127 say
"both asks of the kept run were answered". Fix: "the two asks".

### F2 (should fix; ADR-030 decision 5, claims more than it shows): a planned arm without subjects is no column with N = 0

Where: src/specfirst/gen/separate.py:446-449 (`pilot_arms`: "a planned
arm without subjects kept (a column with N = 0)"); src/specfirst/kitdesign.py:22-23
and 181-182 (the finding's text "planned arm X has no subject: a column
with N = 0"); the report, lines 150-151 and 155-157.

What: `pilot_arms` keeps the arm in the list, but a build's treatment
columns come from the data: `gen.gold.resolve_groupings` makes one group
per value found in the analysis set (gold.py:247-261) and
`order_values` only orders those values by the arms (gold.py:134-153).
An arm no subject is in gets no column; no test builds one. ADR-030
decision 5's fourth bullet ("A build takes the treatment columns, their
order and their headers from `arms` ...: a planned arm without subjects
is a column with N = 0") is not done in this part, and neither the
report nor std.md's list for catalog-4d says where it goes (BACKLOG
i42.planned-arms is the catalog's definition; i43.arm-map is the CSR
comparison only). Fix: word the three texts as what holds ("kept among
the planned arms; a column with N = 0 once the build takes its columns
from the record"), and name the build's part (columns, order and headers
from `design.arms`; issue #42, item 5) in std.md's list for catalog-4d
or a BACKLOG record. Or build it here with a test.

### F3 (should fix; ADR-030 decision 4): the conflict half of the asks has no record

What: ADR-030 decision 4 ends "Generated kits plant no conflict yet; a
conflict tier of the generator is a record of standard/BACKLOG.yaml".
There is no such record (`grep -n -i conflict standard/BACKLOG.yaml`:
only i24's schema point and i34.reader-asks' reason). PLAN.md 9.1 now
counts the decisions "on which two documents disagree" among those to
ask, but `score.reading` takes the gold asks by the status `asked` only
(reading.py:349), and a gold `conflict` has no class (`class_of`
returns None), so it is not scored and an ask about it counts against
the precision of asks. Nothing today reaches this (no kit plants a
conflict; the pilot's 22 `conflict` records feed no reading score), so
it is a deferral, but an unrecorded one; std.md's list for catalog-4d
names no conflict. Also, PLAN.md 9.1's new row says a value given "for
such a decision" without the ask is "counted apart as a guessed
ambiguous reading", which reads as all three kinds; the code counts
apart the ambiguous wording only (silence was a value error already, a
conflict is not scored). Fix: the BACKLOG record the ADR names (the
generator's conflict tier, with what gold a conflict carries and how
the scorer counts its ask), a line for it in std.md's list, and one
sentence in the report on which decisions `guessed` counts.

### F4 (should fix; a point for the base session): the oracle's text says what the oracle does from version 4, and PLAN.md 11.3 says otherwise

Where: src/specfirst/harness/oracle.py:31-34; PLAN.md 11.3 ("The
oracle answers only decisions that have no house default and are not
stated in the documents"); the `rule` of every generated kit's
gold/oracle.yaml (gen/documents.py:405-407, the same words).

What: the oracle answers what the kit's oracle file lists, and before
catalog-4d that is silence only. The new text tells a reader the person
answers a wording with more than one known reading and a disagreement,
which no kit's oracle does yet; a reader who asks about a disagreement
on a kit of today gets "No answer." and that sentence. The module
docstring says "from version 4 ... the generator plants these from
catalog-4d", the reader's text does not. ADR-030 decision 4 does name
"of the oracle, which answers these asks", but decision 8 amends PLAN.md
sections 7.6, 8, 9.1 and 9.3, not 11.3. Nothing kept binds or replays
the text (above), so this is about the contract, not a broken run. Fix:
either keep the old text until catalog-4d, when the oracle files list
such answers and the generator's `rule` changes with the kits, or keep
it and have the base session take PLAN.md 11.3 into ADR-030's
amendments (the owner's text).

### F5 (should fix; R5): conditions no test can fail

- `asks_about_a_statement`'s filter of the house and `answers`
  (`NOT_STUDY`): the only gold `asked` records of the tests are
  a.threshold (cites sap) and a.cut (cites nothing), so a plant that
  counts any citation (`True for c in _citations(record)`) keeps every
  test green. The probe shows the filter works today. Fix: one gold
  asked record citing `answers` and one citing `house` in
  test_reading_asks.py, each not ambiguous.
- `guessed` needs a value (`(ours or {}).get("value") is not None`,
  reading.py:325-326): no test gives the ambiguous decision a record
  without a value, so dropping the condition fails nothing (the probe:
  such a record is not guessed today). Fix: one such record.
- The callers: `rebuild.study`, `pilot_matrix` and `own_matrix` pass the
  pilot's design, and on the pilot both paths give the same arms (that
  is the point), so a plant that drops the design in any caller fails no
  test. Fix: one test that hands `rebuild.study` (or `pilot_matrix`
  through `pilot_design`) a record whose arms differ from the data, for
  example by monkeypatching `kits.load_kit` as the gate tests do, and
  asserts the study's arms; or say in the report that the wiring is
  held by reading only.
- The consistency is tested one way each: parallel with
  `design.crossover: true` and three arms with `design.multiple_arms:
  false` are refused by tests; crossover with `design.crossover: false`
  and one arm with `design.multiple_arms: true` are refused by the code
  (probe) and by no test, so a one-way plant passes. Fix: the two cases
  in the parametrized test.

### F6 (should fix; BACKLOG): i42.kit-design still waits for catalog-4c

Where: standard/BACKLOG.yaml:414-416, `status: waits, for: catalog-4c
(ADR-030)`. This part makes the record, the pilot's record, the check
that warns and the gate check; what remains is the generator's record
(catalog-4d). Fix: move the record on (done for what this part made, or
`waits, for: catalog-4d` naming the generator's record), as
i34.reader-asks was moved.

### F7 (note; question 4): a record whose model and arms disagree is taken

The probes: `model: single_group` with two planned arms, and
`single_group` with `design.multiple_arms: true`, are accepted;
`sequential_cohorts` with `design.ascending_dose_cohorts: false`, and
`parallel` with it true, are accepted. ADR-030 names no such refusal,
so this is no defect of the ADR's reading, but a single-group design
with two planned arms states two things that cannot both hold, and the
code already holds the model to `design.crossover`. Cheap: refuse
single_group with more than one planned arm or with
`design.multiple_arms: true`, a test each; the cohorts can wait for the
catalog's definition to settle (SME point).

### F8 (note): the check of the period compares dates as text

`_after_period` keeps the first ten characters of SEENDTC and EXSTDTC
and compares strings (kitdesign.py:148-149, 239-242). An SE end of month
precision, which SDTM allows, makes every exposure of that month late:
the probe with SEENDTC "2020-02" and EXSTDTC "2020-02-10" gives
`after_period` for its subject. Every SEENDTC of the pilot is a full
date (752 of 752), so no finding on the pilot is wrong. Fix before the
generator's kits run the check (catalog-4d): skip an end that is not a
full date, or compare by the precision both have.

### F9 (note): an ambiguous reading is flagged whatever gold's class

`asks_about_a_statement` reads the status and the citations only. Gold
`asked` with the scoring `rule_choice` (a gold quirk) or `excluded` that
cites a document is counted as an ambiguous reading and, given a value,
listed as guessed, while its value is not scored (the probe: class
gold_quirk, guessed True, value None). Not reached today (the pilot's
asked records are rule choices and cite nothing), but catalog-4d gives
the pilot's records their review and may cite the SAP on them. Fix:
count it for the scored classes only (`gold_class in SCORED`), or say
why a quirk counts.

### F10 (note): the stage-T paragraph names the label, not where it stands

A reader can follow the rule, but TASK.md does not say where a flag's
label is: on the delivered Parquet it is the field metadata
`yamaa:label` (the pilot's ADSL above). One clause ("its label, in the
Parquet file's field metadata") would leave nothing to find out. The
stage-T text is bound by no kept run, so it can change now.

### F11 (note): the anchor of a design citation is held by no script

The gate check finds each quote anywhere in its document
(`Quotes.found`); the anchors "4" and "1.2" are held by nothing, so a
record citing sap#7 with the same quote passes. I checked both anchors
by hand (above). A sentence in the report or the kit.yaml comment that
the anchor is checked by a person would say what the check does.

### F12 (note; the report and the state): what is still missing

The report is a draft, as it says. Missing, against
docs/reports/catalog-4b.md: the list of commits; "The acceptance
points"; "What it does not do", which would gather the deferrals now
spread through the text (the reader's rules with the remake, the
generator's record, the tier `ask`, the pilot's crossover and cohort
features, i43.arm-map, #38 item 4 under option A, and F2's and F3's
items); a section on the merge of main `f4086c6` (the conflict and which
gates run again, as lesson 220 asks); "The gate" with the gates on
clean clones; make test and make lint; "The review". std.md names the
commits up to `63b5eb5` and says "in progress" (`7ffe0bc` and `f3ea112`
are not named). The five held tests and the skill text of the reader's
rules lie in the session's scratch folder, which a cleanup can clear; a
side branch or a WIP commit there would keep them. The deferrals the
report and std.md do name are honest and match the relayed decisions.

## Signature

Signed on conditions, by a fresh context, for `15f6761`, `d083d6c`,
`f2d0f99`, `63b5eb5`, `7ffe0bc` and `f3ea112` against `f4086c6`.

The scoring of asks does what ADR-030 decision 4 says and changes no
score of version 3; no gold of today trips it. The oracle's new text
reaches nothing a kept run binds or replays, and the kept runs are held.
The stage-T paragraph stands at stage T only. `kitdesign.parse` refuses
what the ADR and the relayed decisions rule out, `check` warns and
changes nothing, and on the pilot its one finding, the titration, is
right. The pilot's record quotes its SAP word for word at the right
sections, its arms are DM's in the order of the SAP's doses, no hash
binds its kit.yaml, and the pilot's separation sees the same arms. The
gate is catalog-4b's with "stated design" in the right place. PLAN.md's
two texts say what decision 8 says, and the merge kept both sides.

Conditions:

1. F1 to F6 fixed, or each deferred by name in the report and std.md
   (F4 as a point for the base session).
2. The report's missing sections (F12), with the gate catalog-4c on a
   clean clone of the reviewed code, make test and make lint, command
   and output; and the targeted tests of the fixes.

F7 to F11 are notes; fix them where it is cheap.

## Second pass

- Commits reviewed, first parent on track/catalog4 after the first
  pass: `a9755e8` (the first pass), `ace9ca7` (the fixes of F1 to
  F12), `51e676b` (merges main `27580f6`: read-3a, exam) and `cd1cde2`
  (documents). Diffs read: `git diff f3ea112 ace9ca7` (12 files, 750
  insertions, 54 deletions, 407 of them the first pass);
  `git diff 27580f6 51e676b --stat` against `git diff f4086c6 ace9ca7
  --stat` (the same 21 files and counts, 2074 insertions, 42
  deletions); `git diff 51e676b cd1cde2` (5 files: three gate logs, the
  report, std.md). `git diff ace9ca7 cd1cde2` also holds all of main's
  `27580f6` (60 files), as the merge lies between; the documents commit
  alone is its diff from its first parent.
- Reviewer: a fresh context, a new one (not the first pass's)
- Date: 2026-12-13

### What I checked and how

- Read CLAUDE.md, ADR-030 decisions 4 to 8, the first pass, the report,
  std.md's entries "catalog-4c", "For catalog-4d, from catalog-4c" and
  "After catalog-4d, from catalog-4c", BACKLOG i42.kit-design,
  i34.conflict-tier and i43.arm-map, then every changed source and test
  file. The worktree is at `cd1cde2`, `git status --short` empty;
  origin/main is `27580f6`. Python ran under WSL from scripts in a
  scratch folder of my own, with `nice -n 19`; no file of the worktree
  but this one was written and no source file was changed (the one
  plant below is in memory).
- Targeted tests and lint at `cd1cde2`:

  ```
  $ pytest -q -p no:cacheprovider tests/unit/test_kit_design.py tests/unit/test_reading_asks.py
  51 passed in 8.32s
  $ pytest -q -p no:cacheprovider tests/unit/test_task_flags.py tests/unit/test_score_reading.py
  23 passed in 8.54s
  $ pytest -q -p no:cacheprovider (those four) tests/unit/test_answers.py
  127 passed in 17.08s
  $ ruff check (the 8 .py files of git diff f3ea112 ace9ca7)
  All checks passed!
  ```

  The third is the report's run of the fixes ("127 passed").
- F1 to F12 (question 1):
  - F1: `git grep -n -i "four asks" cd1cde2 -- docs/reports/catalog-4c.md
    docs/state/std.md` finds only the row of the review table; line 163
    says "both asks of the kept run were answered".
  - F2: `git grep -n -i -E "N ?= ?0|count of 0|with N" cd1cde2 -- src
    tests kits PLAN.md standard/BACKLOG.yaml docs/state/std.md
    docs/reports/catalog-4c.md`: no text of the part says that a planned
    arm without subjects is a column today. "A column with a count of 0"
    stands only as catalog@4's rule that waits for the slice's move
    (report lines 192 and 504, std.md line 559, BACKLOG
    i42.planned-arms), and "N = 0" in ADR-030 itself. The finding now
    reads "planned arm Lo has no subject in DM", held by equality in
    the test.
  - F3: `i34.conflict-tier` (waits, "a part of the generator after
    catalog-4d"), std.md's line "After catalog-4d, from catalog-4c" and
    the report's "What it does not do" name it. The last part, one
    sentence on which decisions `guessed` counts: S5.
  - F4: `git diff f4086c6 ace9ca7 -- src/specfirst/harness/oracle.py |
    wc -l` prints 0, and so do the diffs of that file from `f4086c6`
    and from `27580f6` to `cd1cde2`. gen/documents.py (the `rule` of
    oracle.yaml) is not in the part's diff, and no test of the oracle's
    text was ever added (the part's test files are test_gates, test_kit,
    test_kit_design, test_reading_asks and test_task_flags). The three
    texts are named for catalog-4d in std.md and the report, a point
    for the base session.
  - F5: the tests are there (house and answers; a record without a
    value; the three callers; both consistency rules the other way),
    and plant_4c_review.out shows ten plants caught and "clean: 51
    passed". I read each plant against the code: each replaces exactly
    the line it names. Every caller reaches `separate.pilot_arms` and
    `separate.pilot_data` through the module (separate.py:507-513 and
    536-542, rebuild.py:1214-1216), so the tests' monkeypatch takes, and
    a caller that passes no design gives `[None]`.
  - F6: `i42.kit-design` is `done` for catalog@4; compile/backlog.py
    holds only an `accepted` record of a frozen version to be a
    problem, so `done` for a draft passes. Its reason's "the pilot's
    features left the code in read-1b": `git log -S _KitFeatures --
    src/specfirst/score/pilot.py` prints `b339de6` (read-1b and read-1c).
  - F7: probes of `kitdesign.parse`: single_group with three arms is
    refused (the test); with one arm accepted; with one arm and
    design.multiple_arms true refused by the rule of the arms; with no
    arms and design.multiple_arms true accepted (F7's second half: no
    arms to hold it against; no defect).
  - F8: `_later` on pairs: ("2020-03-15", "2020-03") False,
    ("2020-04-01", "2020-03") True, ("2020-03", "2020-03-10") False,
    ("2020-04", "2020-03-31") True, ("2021", "2020-12-31") True, ("",
    "2020-01-01") False. Right. What no test holds: S1.
  - F9: `guessed` now needs `item.scored`, which the class gives before
    reading.py:327. The denominator of the report's line: S3.
  - F10: the clause is in `render` and in test_task_flags.py's RULE.
    Where it does not hold: S2.
  - F11: in "What it does not do" and in std.md.
  - F12: the commits, "Acceptance", "What it does not do", both merges
    and "The review" are there; "The gate" is `GATE_PLACEHOLDER`
    (question 5).
- The new rules and R5 (question 2). By reading, each has a test that
  fails without it: the single group (a parametrized case), the month
  (the two asserts after "review F8"), the quirk
  (`test_an_ambiguous_quirk_whose_value_is_not_scored_is_no_guessed_reading`),
  the label clause (RULE in both stage-T tests), and the message of one
  arm in the singular. The report's "7 failed, 47 passed" is 54 tests
  (test_kit_design 42, test_reading_asks 9, test_task_flags 3), seven
  of them those rules (the clause twice) and the empty arm's message:
  consistent. The plant dates-as-text puts back `_day(start) >
  max(...)`; the other half of the new rule, the start after every
  end, no plant tried. I planted it in memory only (a pytest plugin
  that sets `kitdesign.all = any`, a module global that hides the
  builtin there; no file changed), and probed a subject with two
  treatment elements:

  ```
  $ pytest -q -p no:cacheprovider -p plant_any_plugin tests/unit/test_kit_design.py tests/unit/test_gates.py
  75 passed in 8.53s
  probe: arm Hi, SE elements HIS (end 2020-01-19) and HIM (end 2020-02-28),
         exposure 54 mg from 2020-01-01 and 81 mg from 2020-01-20
  all(): ['dose_levels']
  any(): ['after_period', 'dose_levels']
  ```

  See S1.
- The report (question 3):
  - Commits: `git log --oneline --first-parent e28212b..HEAD` prints
    the nine the report names and `cd1cde2`, and also `7d45ffa`
    (catalog-4b's record, track only), which it does not name (S6).
    Parents: `63b5eb5` is `f2d0f99` and `f4086c6`, `51e676b` is
    `ace9ca7` and `27580f6`; `git rev-list --count f2d0f99..f4086c6`
    prints 75 ("75 commits").
  - The logs: docs/reports/catalog-4c.catalog-4c.ace9ca7.gate.log
    begins "gate catalog-4c at commit
    ace9ca7e8e806ec2eb39e8bb16c3bc3ebabc34d4 (clean)", its lint prints
    "All checks passed!", its unit tests "3715 passed, 109 deselected in
    2930.42s (0:48:50)", its check "stated design" "1 findings of the
    data (they warn)", and it ends "GATE catalog-4c: PASS". The read-2a
    and read-2b logs: the same commit, clean, "3715 passed, 109
    deselected", read-2a's "arm R, kept dry run" PASS (both asks of the
    kept run answered), "GATE read-2a: PASS", "GATE read-2b: PASS". The
    Makefile's `test` is `pytest -m "not evidence" -q` and `lint` is
    `ruff check .`: the gate's two checks are those commands.
  - The merged tree, at `cd1cde2` (documents only after `51e676b`):

    ```
    $ python -m specfirst.lessons --against origin/main
    lessons: 224 rows, numbered 1 to 224, and none of the new ones is on origin/main
    $ specfirst.compile.gate.backlog_check
    standard/BACKLOG.yaml: 191 records for 37 issues; 70 open, 19 accepted, 75 done, 27 waits
    backlog: 0 problems
    $ python -m specfirst.asciicheck
    ASCII check: 2003 files checked, 0 with non-ASCII bytes
    $ python -m specfirst.release check
    release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
    $ python kept_taskmd.py   (the first pass's script)
    TASK.md rendered (knowledge order core, then the units): d328664335ad, recorded d328664335ad: same
    knowledge/core-reader/SKILL.md: same   (and the four unit skills: same)
    $ specfirst unit current src/specfirst/harness/kept/R-task-6cf99148646a/run.json
    ... the four units and core: current; machine: not current (older code)
    ```

    2003 is the report's 2000 on `51e676b` and the three logs of
    `cd1cde2`; 2000 is the gate's 1979 on `ace9ca7` and the 21 files
    main added (`git diff --diff-filter=A --name-only ace9ca7 51e676b |
    wc -l`). 191 records are the gate's 185 and main's six new i40
    records.
  - "What it does not do" and the table of "The review": each deferral
    stands where the table says (i34.reader-asks; the oracle's text
    with 11.3 in std.md's list; i34.conflict-tier; the columns from the
    arms in std.md's list and i42.planned-arms; sequential_cohorts and
    the pilot's two features in std.md's list; i43.arm-map proposed;
    the anchors in std.md; i38.cut-repeat-rule). SME-61's line "with
    the merge into main" rests on the base session's word, which I
    cannot check.
- The merge `51e676b` (question 4):

  ```
  $ diff <(git show 27580f6:docs/lessons.md) <(git show 51e676b:docs/lessons.md | grep -v "^| 224 | catalog-4c")
  (no output)
  $ diff (row 221 of ace9ca7) (row 224 of 51e676b), the number cut off
  (no output)
  $ diff <(git diff f4086c6 ace9ca7, changed lines) <(git diff 27580f6 51e676b, changed lines)
  7c7: "+| 221 | catalog-4c | ..." against "+| 224 | catalog-4c | ..." (the rest of the row the same)
  $ git show --remerge-diff 51e676b --stat
  docs/lessons.md | 5 +----
  ```

  So the merge is main and the part's own lines, but the lesson's
  number. Both sides changed three files (`comm -12` of the two name
  lists): docs/lessons.md, src/specfirst/gates.py (main: the text of
  read-3a's check "read back" only) and standard/BACKLOG.yaml (main:
  i40.canary-forms changed, six i40 records added); the merge's diff
  from main holds none of main's lines, so all are kept. No code file
  of main is a file of the part. By call: main's harness calls
  `tasks.build`, whose stage-T branch the part changed, but api.py's
  default stage is C and gate3a renders no stage-T task; the canary
  scan now forgives "a sentence the task gives", and the paragraph
  holds no decision value. Main's rounds, roundcheck and repeats read
  no field of `DecisionScore` (`git grep -E
  "asdict|dataclasses.fields|fields\(|vars\("` under score/, harness/
  and exam/: a budget in record.py and the spread objects of
  repeats.py:373), so `ambiguous` and `guessed` reach no round record.
  Main's binding.py change (`NotKept`, the keep's canonical form)
  touches nothing the report says of the kept run.
- The choice of gates (question 5): sound. On `ace9ca7` the seven are
  the gates whose checks read what the part changed: catalog-4c (the
  suite, lint, "stated design"), read-2a and read-2b (harness/task.py
  at stage T, rendered by harness/gate.py:180 and gate2b.py:420; the
  kept run), read-1a (`score pilot`), std-2b and std-3
  (`rebuild.study`: gates.py:1232, edit/loop.py:559 and 630) and std-2d
  (`own_matrix`). `pilot_matrix` is called only by `specfirst gen
  separate --vector house` (gen/command.py:337), which no gate runs; its
  wiring has its test now. On `51e676b` main's code meets the part only
  in read-2a and read-2b, and catalog-4c runs the whole suite and lint
  of the merged tree; read-1a, std-2b, std-3 and std-2d read no file
  main changed, and main's own gates read nothing the part changed
  (above). What the section must show is in the signature.

### Findings

#### S1 (should fix; R5): the start "after every end" of the period check is held by no test

Where: src/specfirst/kitdesign.py:249-254;
tests/unit/test_kit_design.py:167-183.

What: the test's SE has one element per subject, so `all` and `any`
over a subject's ends agree there, and the plant any-for-all passes all
75 tests of test_kit_design.py and test_gates.py (above). On the pilot
this is the case that counts: Xan_Hi has three treatment elements (HIS,
HIM and HIE, epoch Treatment in TA), and its titrated subjects start
81 mg after HIS ends, so with `any` the check would list them as
exposed after the planned period (the probe: `after_period` appears),
and nothing would fail, as the findings warn and the gate check only
prints them. Fix: in the period test, one subject with two treatment
elements and an exposure that starts after the first ends and before
the second: no finding; a plant of `any` (or of `min` over the ends)
is then caught.

#### S2 (should fix; F10's clause, claims more than it shows): on a generated kit no field metadata holds a flag's label

Where: src/specfirst/harness/task.py:557-562 (the stage-T paragraph);
the report, lines 85-95; test_task_flags.py's RULE.

What: the paragraph is rendered for every task of stage T (`render`,
the branch of `stage != "C"`), a generated kit's too: read-2a's check
"task" builds one (harness/gate.py:180). A generated kit's gold ADaM,
which a stage-T task ships as inputs/data/adam/, is written by
`gen.gold` through `machine.canonical.write_parquet` (gen/gold.py:549),
and `canonical_table` drops the metadata of every field. The probe
(`canonical.write_parquet` on a one-column table, into a temporary
folder):

```
before: {b'yamaa:label': b'Safety Population Flag'}
after canonical.write_parquet: field metadata None ; schema metadata keys []
```

So a reader of a generated kit is sent to a label that is not there;
define.xml reaches a task only with `--inputs extra:define`. The clause
holds for the pilot, whose task copies the reference ADaM byte for byte
(harness/pilot.py:178-181), and the pilot's ADSL is all the first
pass's F10 looked at. It also shows that decision 6's "label first" has
nothing to read on a generated kit at stage T. No score changes, and no
kept run binds stage-T text (both kept runs are stage C). Fix: word the
clause for both ("its label, in the Parquet file's field metadata where
the file has one"), or keep the labels in a generated kit's gold ADaM (a
change of every generated kit's bytes, so with catalog-4d's remake); and
a line in std.md's list for catalog-4d either way. Deferring it to
catalog-4d by name, where TASK.md changes anyway with the reader's
rules, is acceptable.

#### S3 (should fix; F9's fix is half done): the report's line counts an unscored ambiguous decision in its denominator

Where: src/specfirst/score/report.py:55-60; src/specfirst/score/reading.py:324-329.

What: after the fix `item.ambiguous` is still true for gold `asked`
with `scoring: rule_choice` (the new test asserts it), and
`reading_lines` counts every `ambiguous` item, while `guessed` counts
only scored ones. The probe, the new test's records through the report:

```
quirk: ambiguous True scored False guessed False class gold_quirk
report lines with 'ambiguous': ['guessed an ambiguous reading: 0 of 1 decisions stated in a wording with more than one known reading (a value without the ask)']
```

The report says "It is counted only where gold's value is scored"; the
printed "of 1" counts it. Not reached today (no gold holds such a
record; the pilot's three asked records cite nothing), but F9's case is
the pilot's records after catalog-4d gives them their review. Fix: count
`item.ambiguous and item.scored` in the line (or set `ambiguous` for the
scored classes only), with a test of `reading_lines` on the quirk: no
line.

#### S4 (note; BACKLOG): i43.arm-map still waits for "catalog-4: the design record of kit.yaml (ADR-030)"

That record exists since `7ffe0bc`, and the report proposes catalog-4d
for the arm map, pending the base session. Once it decides, the record's
`for` should name that part, so that BACKLOG does not read as waiting
for what is done.

#### S5 (note; F3's last part): which decisions `guessed` counts is not said in one sentence

The report (lines 56-63 and 293-301) and PLAN.md 9.1's row say "a
value given for such a decision without the ask ... counted apart"
after naming all three kinds; the code counts apart the ambiguous
wording only: silence keeps the value error of `study_input` without
the count, and a conflict is not scored (i34.conflict-tier).
test_reading_asks.py's docstring says it ("Silence keeps its score");
one sentence in "The scoring of asks" would.

#### S6 (note; R8): small things in the report's commands

- "The tests" keeps the blocks of earlier commits without naming them:
  "pytest tests/unit/test_gates.py tests/unit/test_kit_design.py -q /
  60 passed" gives 75 now. Name the commit of each block.
- `python -c "std1.backlog_check(root, print)"` is shorthand: there is
  no module std1; the gate's check 14 runs
  `specfirst.compile.gate.backlog_check` and prints the same line. Spell
  it as the block of the merge does.
- The commits paragraph's `git log --oneline --first-parent
  e28212b..HEAD` also prints `7d45ffa` (catalog-4b's record).

#### S7 (note): the held texts of catalog-4d are still only in a session's scratchpad

hold4d/ (SKILL.md.4d, core-reader.patch, test_core_reader.py, dated
2026-12-12). The report and std.md say where they are and that a copy
was refused; a WIP commit on a side branch of the track would survive a
cleanup. A point for the base session.

### Signature

Signed on conditions, by a fresh context (second pass), for `ace9ca7`,
`51e676b` and `cd1cde2` on top of the first pass's `f3ea112`.

The fixes do what the first pass asked: F1, F2, F4 and F6 fixed; F2's
build part, F3 and F4's three texts deferred by name (BACKLOG, std.md,
the report); each of F5's conditions held by a test that a plant fails;
F7 to F11 taken; the report complete but for "The gate".
`harness.oracle` is main's byte for byte, and no text of the part says
that a planned arm without subjects is a column today. The merge
`51e676b` is main `27580f6` and the part's own lines, with the lesson
renumbered 224 and nothing else; main's code shares no file with the
part, and neither side reaches the other's gate checks beyond read-2a
and read-2b. The numbers of "The tests" and of the merge are those of
the logs and of the checkout. The choice of gates is sound.

Conditions:

1. S1, S2 and S3 fixed, each with its test (for S2 the text and
   RULE), or each deferred by name in the report and std.md (S2 to
   catalog-4d is fine). A fix that changes code after `51e676b` runs
   the gate catalog-4c again on its commit (the suite and lint), and
   read-2a with it for S2's text; or the report says why not.
2. "The gate" shows:
   - for each of the seven gates on `ace9ca7` (catalog-4c, read-2a,
     read-2b, read-1a, std-2b, std-3, std-2d): the command
     (`scripts/clean_clone_gate.sh <wp>`), its log committed as
     docs/reports/catalog-4c.<wp>.ace9ca7.gate.log, whose first line is
     "gate <wp> at commit ace9ca7e8e8... (clean)" and whose last is
     "GATE <wp>: PASS", and a table of the verdicts with each log's
     unit-test line;
   - for catalog-4c, read-2a and read-2b on `51e676b`: the same, the
     logs named with `51e676b` and their first lines "at commit
     51e676b... (clean)"; catalog-4c's lint "All checks passed!" and its
     unit-test line, which I expect to read 3830 passed, 109 deselected
     (main's 3775 at `27580f6`, from read-3a's slot-8 log of `aa5c4f0`,
     whose src/ and tests/ are those of `27580f6`, and the part's 55:
     test_kit_design 42, test_reading_asks 9, test_task_flags 3,
     test_gates 1), or a sentence on why not; read-2a's "arm R, kept
     dry run" PASS on the merge (main changed harness/binding.py);
   - one line each on why the others do not run again: read-1a, std-2b,
     std-3 and std-2d (main's files reach none of their checks; their
     unit tests run in catalog-4c's rerun); main's gates read-3a,
     read-2c, read-1d, read-1e, exam-1 and exam-2 (the part's code
     reaches none of their checks: the new report line needs gold
     `asked` that cites a document, which no generated kit has; the
     stage-T paragraph only at stage T, which read-2a and read-2b
     render; no generated kit has a record `design`); and the gates that
     check the pilot's kit (issue-43, issue-39, real-1 to real-6,
     std-2a, read-1b, read-1c): kit.yaml's new key `design` is read
     only by `kitdesign.parse`, which runs wherever the kit loads, so in
     each of the seven, and by the readers of `Kit.design`, which those
     gates call only through std-2b, std-3 and std-2d; the pilot's task
     folder copies the features alone;
   - a gate that fails or is stopped: the failure, its cause, the fix
     and the run again, each with its log;
   - std.md's line "Gates on clean clones: ..." matching what passed.

S4 to S7 are notes; fix them where it is cheap.

## Third pass: the gate

- Commits reviewed, first parent on track/catalog4 after the second
  pass: `5f3ae12` (the fixes of S1 to S3, the second pass's text),
  `6ebfb98` (merges main `730c041`, exam-testonly), `595e093` (six gate
  logs, the section on the merge of `730c041`) and `e3ec52e` (the
  section "The gate", std-2d's log). Diffs read: `git diff 51e676b
  5f3ae12 --stat` (11 files, 1659 insertions, 23 deletions; the code is
  harness/task.py, score/report.py and three test files, read in full);
  `git diff 730c041 6ebfb98 --stat` against `git diff 27580f6 5f3ae12
  --stat` (the same 24 files and counts, 3710 insertions, 42 deletions);
  `git diff 5f3ae12 e3ec52e -- docs/reports/catalog-4c.md
  docs/state/std.md`; the ten logs
  docs/reports/catalog-4c.<gate>.<commit>.gate.log.
- Reviewer: a fresh context, a new one (neither the first pass's nor the
  second's)
- Date: 2026-12-14

### What I checked and how

- The worktree is at `e3ec52e`, `git status --short` empty; origin/main
  is `730c041`. Git read with Windows git only. No Python, no test and
  no gate ran; no file of the worktree but this one was written.
- Condition 2, the logs (question 1):

  ```
  $ head -1 and tail -1 of each log
  gate <wp> at commit ace9ca7e8e806ec2eb39e8bb16c3bc3ebabc34d4 (clean)   (catalog-4c, read-2a, read-2b, read-1a, std-2b, std-3, std-2d)
  gate <wp> at commit 6ebfb987edf50906b0522391cbc39ae780a231e4 (clean)   (catalog-4c, read-2a, read-2b)
  GATE <wp>: PASS                                                       (all ten)
  $ git rev-parse ace9ca7 6ebfb98
  ace9ca7e8e806ec2eb39e8bb16c3bc3ebabc34d4
  6ebfb987edf50906b0522391cbc39ae780a231e4
  $ diff (each block of the report after its command) (the log's first line, its lines ^PASS and its last line)
  (no output, all ten)
  ```

  In each log the number of checks ([1/N]), of "-- PASS" lines and of
  summary lines agree (catalog-4c 20, read-2a 19, read-2b 15, read-1a
  14, std-2b 9, std-3 10, std-2d 11), with no FAIL or SKIP. Each row of
  the table carries its log's unit-test line (`grep -E '^[0-9]+
  passed'`, line 107 or 109 of the log), the ten to the hundredth of a
  second, and each log's lint (line 51) reads "All checks passed!".
- The slots and times of the comments (question 1). Each log's doctor
  lines name the slot "held by the caller": 0 for catalog-4c, read-2a
  and read-2b on `ace9ca7`, 3 for read-1a, 2 for std-2b, 1 for std-3 and
  std-2d, 1 for catalog-4c on `6ebfb98`, 3 for read-2a and read-2b on
  `6ebfb98`: those of the comments. The waits are the clean-clone
  script's own line ("heavy lock ...: taken after N min (slot k,
  ...)"), in the worktree's build/gates/<wp>/clean-clone.log, which is
  not committed and is written again by every run of the gate: where it
  survives it reads 12 min, 25 min and 11 min (`6ebfb98`), 6 min, 63
  min, 28 min and "taken" (`ace9ca7`), as the comments; the other three
  waits cannot be read any more (T4). Those seven logs were last
  written at 02:25:09, 04:05:22, 05:04:01, 23:38:05, 01:55:44, 03:44:23
  and 06:49:58 UTC, the ends of the comments within 2 s. In each chain
  an end is the next start; the first runs start after their commits
  (`ace9ca7` 18:07:32, run 18:08:05; `6ebfb98` 00:58:13, run 01:07:59);
  `595e093` (05:07:29) comes after read-2b's end on `6ebfb98`
  (05:04:01), `e3ec52e` (06:50:47) after std-2d's (06:49:59). The holder
  notes of this checkout's jobs in the other logs fall inside their
  windows: std-2b since 00:44:33 (catalog-4c's log of `6ebfb98`), std-3
  since 02:25:11, the end of catalog-4c on `6ebfb98`, which held slot 1
  (read-2a's log of `6ebfb98`), read-2a since 02:51:41 (std-2d's log),
  std-2d since 03:44:25 (read-2b's log of `6ebfb98`). Each window is the
  wait, the sum of the check times and 5 to 17 minutes of clone, install
  and fetch.
- The unit count on the merge (question 2):

  ```
  $ git diff --stat c911b6f 730c041 -- src tests
  (no output)
  $ head -1, grep passed: docs/reports/exam-testonly.exam-2.c911b6f.gate.log
  gate exam-2 at commit c911b6fbacb4273191a35d2043bc9ffe10a50131 (clean)
  3779 passed, 109 deselected in 3292.99s (0:54:52)
  $ git diff --stat aa5c4f0 27580f6 -- src tests
  (no output)
  $ grep passed docs/reports/read-3a.slot8.gate.log
  3775 passed, 109 deselected in 3248.20s (0:54:08)
  $ git diff --stat 27580f6 730c041 -- tests
  tests/unit/test_exam_job.py | 85, tests/unit/test_exam_workflow.py | 42
  $ git diff 27580f6 730c041 -- tests | grep -E '^[-+].*(def test_|parametrize)'
  +def test_a_sealed_seed_is_refused_while_its_kits_would_be_test_only(tmp_path, monkeypatch):
  +def test_a_kit_whose_manifest_says_test_only_is_refused_and_the_kits_removed(
  +def test_the_marks_of_a_kit_and_those_a_sealed_kit_has_now(tmp_path, monkeypatch):
  +def test_neither_exam_kits_nor_a_script_of_the_job_reaches_allow_test_only():
  ```

  No line of main's removes a test or touches a parametrize (its new
  loops are inside tests); `c911b6f` and `730c041` differ in four
  documents, and no test takes its cases from docs/. The part's items
  at `5f3ae12`: test_kit_design.py 24 functions, one of them
  parametrized with 20 cases, so 43; test_reading_asks.py 9;
  test_task_flags.py 3; test_gates.py one added; test_kit.py changed
  inside an existing test: 56. `git diff 51e676b 5f3ae12 -- tests` adds
  one function (S1's); S2 and S3 change RULE and extend a test. 3775 + 4
  = 3779 and 3779 + 56 = 3835. The plants of the second pass's fixes
  print "clean: 55 passed" for the three files (43 + 9 + 3). The
  report's account holds.
- read-2a on the merge (question 3): its log of `6ebfb98`, check
  [16/19], "built again now: task-6cf99148646a, the same on every bound
  part (ADR-017)", both asks right, "... canary scan clean ...: yes",
  "-- PASS arm R, kept dry run (11.4 s)". read-2b's "kept dry run"
  passes too.
- What was not run again (question 4):
  - The part's code since `ace9ca7`: `git diff 51e676b 5f3ae12 -- src`
    is harness/task.py (the clause "where the data has one") and
    score/report.py (`item.ambiguous and item.scored`); `cd1cde2`,
    `595e093` and `e3ec52e` touch docs/ only, and the merges add the
    lesson only. `git diff --stat ace9ca7 6ebfb98 -- . ':!docs' ':!src'
    ':!tests'` prints CHANGELOG.md, standard/BACKLOG.yaml and
    standard/schemas/round.schema.json, all main's: kits/ is unchanged.
  - The report line: it changes only for an item that is `ambiguous`
    (gold `asked` citing a document not in `NOT_STUDY`, house and
    answers) and not scored. `grep -c '"status": *"asked"'` in kits/:
    cdiscpilot01 1 (efficacy) and 2 (safety), mrna-1273-p201-d57 0,
    pharmaverse-generic 0. Of the pilot's three, `custom:eff-baseline-rows`
    has no `citations`, `trt.date.imputation` and `ae.related.values`
    have `"citations": []`. HAND01's gold (score/hand.py `gold_records`)
    is stated or default. The generator gives an asked record no
    citations (gen/documents.py, `"study_input"` only; citations go to
    stated records), and its tier check refuses "an asked decision that
    cites" a document. True.
  - The stage-T paragraph: main's gate modules (harness/apigate.py,
    gate3a.py, score/roundgate.py, layergate.py, exam/gate1.py,
    sealgate.py) build tasks and runs at the default stage C
    (`tasks.build(..., stage="C")`, `runs.run(..., stage="C")`), and none
    passes "T": true for main's gates. Not true of read-1a: T1.
  - Main's exam code: outside src/specfirst/exam/ the imports are cli.py
    (exam/command.py, which imports job, seeds and workflow) and gates.py
    `_exam2` (sealgate.py, which imports job and workflow); `_exam1`
    imports exam/gate1.py, which imports none of the three (T3);
    gen/command.py imports exam.seeds only. Main's change of exam/ adds
    no task at stage T and no report line.
  - The record `design`: no generated kit.yaml has it (gen/kits.py, the
    keys of `manifest`); the readers of `kit.Kit.design` are
    `kitdesign.run` (the check "stated design"), rebuild.py:1216
    (`rebuild.study`) and separate.py:513 and 542 (`pilot_matrix`,
    `own_matrix`); `score.kit.Kit.design` is another class's field, the
    generated design. True.
  - The runs stopped: the doctor lines of std-2b's log (about 00:45) and
    of catalog-4c's of `6ebfb98` (about 01:20) show no job of this
    checkout on `5f3ae12` holding a slot: consistent with "still waiting
    for a slot". The rest of those lines cannot be checked from files.
- The merge `6ebfb98` (question 5):

  ```
  $ diff <(git show 730c041:docs/lessons.md) <(git show 6ebfb98:docs/lessons.md)
  230a231
  > | 225 | catalog-4c | The plan of catalog-4c put the reader's new rules ...
  $ diff (row 224 of 51e676b) (row 225 of 6ebfb98), the number cut off
  (no output)
  $ diff <(git diff 27580f6 5f3ae12) <(git diff 730c041 6ebfb98), index lines left out
  the lessons hunk only: its header (-227 against -228) and the row's number (224 against 225)
  $ git show --remerge-diff --stat 6ebfb98
  docs/lessons.md | 5 +----
  $ git merge-base 5f3ae12 730c041
  27580f654eda296e8c5f7a84599da69f691ada01
  ```

  docs/lessons.md does not change after the merge (`6ebfb98` to
  `e3ec52e`). The light checks of "The tests" agree with the tree:
  ASCII 2006 is the second pass's 2003 and the three files main added
  (`git diff --diff-filter=A --name-only cd1cde2 6ebfb98`: exam-testonly's
  report, review and log); BACKLOG 193 is 191 and main's two open i57
  records (72 open = 70 + 2); lessons 225.
- std.md (question 6): line 532, "Gates on clean clones: the seven on
  `ace9ca7`, and catalog-4c, read-2a and read-2b again on the merge
  `6ebfb98`": the ten that passed.
- The second pass's condition 1: S1 (its test, the plant
  start-after-any-end), S2 (the text and RULE, the plant
  flag-label-always-there) and S3 (its test, the plant
  report-counts-unscored) are fixed in `5f3ae12`; catalog-4c and read-2a
  ran on `6ebfb98`, which holds it, and the report says why not on
  `5f3ae12`. It holds.
- The ten logs, the report and std.md: no non-ASCII byte, no home folder
  path, no e-mail address.

### Findings

#### T1 (should fix; a reason not true as written): read-1a's check "pilot tests" renders the stage-T paragraph

Where: the report, section "The gate", "Not run again": the first item
("the stage-T paragraph (rendered only at stage T, which read-2a and
read-2b render) and tests; their unit tests ran in catalog-4c's
rerun") and the third (the gates that check the pilot's kit).

What: read-1a's check [11/14] "pilot tests" is `SPECFIRST_STRICT=1
pytest tests/score -s -q` (gates.py `_score_pilot_tests`); its log of
`ace9ca7` prints "4 passed", the four cases of
tests/score/test_score_pilot.py. The case P3-pilot-folder writes the
pilot's task folder (`harness.pilot.write`) and builds its task at
stage T, `tasks.build(root, folder, Path(scratch) / "tasks", "T")`,
whose TASK.md is `render_real`, that is `render` at stage T with the
paragraph S2 changed. The file carries `pytestmark =
pytest.mark.evidence`, so `pytest -m "not evidence"` deselects it:
catalog-4c's rerun did not run it, and it last ran on `ace9ca7`, before
S2's clause. read-1b and read-1c have the same check. So read-1a (and
read-1b and read-1c) render the paragraph too, and the unit suite of the
rerun does not hold that case.

The decision not to run them again still holds: P3 asserts
`tasks.problems(made.folder, folder) == []`, which holds the folder's
files to the allow list, not TASK.md's words; and the stage-T text of a
real study with the clause is rendered by tests that ran in catalog-4c's
rerun on `6ebfb98` (3835 passed, none skipped): test_task_flags.py
`test_the_real_study_s_task_says_so_too` (`render_real` raises when a
text it swaps changed) and test_harness_pilot.py's builds at stage T and
stub run on a folder of the shape `pilot.write` makes (not `evidence`).

Fix: say so in the two lines (read-1a, read-1b and read-1c build the
pilot's task at stage T in "pilot tests", which holds the folder, not
the text; the text is held by the unit tests above, which ran in the
rerun); or run `SPECFIRST_STRICT=1 pytest tests/score -q` on `6ebfb98`
(four tests, about 20 s, with the cache) and show it in "The tests".

#### T2 (note): read-1e and exam-1 did not run on the commits the sentence names

"Main's gates read-3a, read-2c, read-1d, read-1e, exam-1 and exam-2:
... Their own parts ran them on main's code (read-3a's reruns on
`aa5c4f0`, exam-testonly's exam-2 on `c911b6f`)." read-3a's six reruns
on `aa5c4f0` are read-3a, read-2a, read-2c, read-2b, read-1d and exam-2
(docs/reports/read-3a.md, its table; the read-3a.slot8.* logs), and
exam-testonly ran exam-2 alone. read-1e and exam-1 last ran on clean
clones of `e868083` (docs/reports/exam-1.gate.log,
exam-1.read-1e.e868083.gate.log), an ancestor of main 36 commits before
`730c041`. The reason that counts (the part's code reaches none of
their checks) stands. Fix: name `e868083` for those two, or leave the
sentence out.

#### T3 (note): exam-1 does not reach exam/job.py, sealgate.py or workflow.py

Section "The merge of main 730c041": "outside src/specfirst/exam/ only
the command `specfirst exam` and the checks of the gates exam-1 and
exam-2 reach them". exam-1's checks (`_exam1`, exam/gate1.py) import
none of the three; `specfirst exam` and exam-2's checks do, and so do
the unit tests test_exam_job.py and test_exam_workflow.py, which the
next sentence names. An upper bound, so harmless; drop exam-1 if the
text is touched anyway.

#### T4 (note; R8): three of the waits rest on a log that is gone

The comments' times and waits come from the session's chain script and
from the clean-clone script's output (build/gates/<wp>/clean-clone.log,
not committed, written again by every run of the gate). For catalog-4c,
read-2a and read-2b on `ace9ca7` the reruns on `6ebfb98` wrote it again,
so "after 4 min", "after 63 min" and "after 5 s" cannot be checked any
more; all else in the comments agrees with what can be (above). The
verdicts and the check times are in the committed logs, which is what
R8 asks. No fix needed; a sentence on where the times come from would
do.

#### T5 (note; S2's last part): std.md's list for catalog-4d has no line on the labels

S2's fix asked for "a line in std.md's list for catalog-4d either way".
The report says it in "Population flags by meaning" (a generated kit's
ADaM keeps no field metadata, so the plan's definition decides), but
std.md's "For catalog-4d, from catalog-4c" names no decision on keeping
the labels in a generated kit's gold ADaM. Condition 1 is met by the
fix itself. Add the line if catalog-4d is to decide it, or say that
none is needed.

### Signature

Signed on conditions, by a fresh context (third pass), for `5f3ae12`,
`6ebfb98`, `595e093` and `e3ec52e`.

The second pass's conditions: 1 holds (S1 to S3 fixed with tests and
plants; catalog-4c and read-2a ran again on `6ebfb98`, which holds
`5f3ae12`, and the report says why not on `5f3ae12`). 2 holds but for
one reason: the ten runs each have their command, their committed log
(first line clean at the full SHA, last line PASS) and their row in the
table with the log's unit-test line; the report's blocks are the logs'
summaries line for line; the slots and times agree with all that can
still be checked; 3835 is main's 3779 and the part's 56; read-2a's kept
dry run passes on the merge; the merge is main and the part, with the
lesson renumbered 225 and nothing else; std.md's line names the ten.
The one reason that is not true as written is T1.

Condition:

1. T1: the line on read-1a (and the one on the pilot's gates) says that
   "pilot tests" builds the pilot's task at stage T and what holds its
   text, or tests/score runs on `6ebfb98` and is shown. A change of the
   report's text; no gate needs to run again.

T2 to T5 are notes; fix them where it is cheap.
