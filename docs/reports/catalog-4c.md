# catalog-4c: the scoring of asks, population flags by meaning, the stated design (ADR-030)

Work package catalog-4 (track catalog4; issues #35, #36, #34 and #42),
its third part: ADR-030, decisions 4 to 6, and the parts of decision 8
that go with them. ADR-029 and ADR-030 were approved on 2026-12-07 by the
owner's standing answer, through the base session. The part starts from
main `e28212b` (catalog-4b merged), as the base session asked on
2026-12-12 ("4c next, as planned").

Commits on track/catalog4, first parent (`git log --oneline
--first-parent e28212b..HEAD`): `7d45ffa` (catalog-4b's record of its
merge into main, track only), `15f6761` (the scoring of asks, the
stage-T paragraph), `d083d6c` (the stated design, PLAN.md 8 and 9.1,
BACKLOG), `f2d0f99` (the gate catalog-4c, the callers of `pilot_arms`,
the state, lesson 221, the draft report), `63b5eb5` (the merge of main
`f4086c6`, refcheck), `7ffe0bc` (the pilot's record), `f3ea112` (the
facts of the kept dry run), `a9755e8` (the review's first pass),
`ace9ca7` (its fixes and the report's last sections, section "The
review"), `51e676b` (the merge of main `27580f6`, read-3a; the lesson is
224 from it), `cd1cde2` (the first gates' logs, documents), `5f3ae12`
(the fixes of the review's second pass), `6ebfb98` (the merge of main
`730c041`, exam-testonly; the lesson is 225 from it), `595e093` and
`e3ec52e` (the gates' logs, section "The gate"), `3dc2e48` (the
review's third pass and its fixes), `951d4ab` (docs/state/sme-review.md,
SME-61's current state, as the base session approved, right before the
merge). What the part adds over main:
`git diff --stat 730c041 951d4ab`. Merged into main as `57442fe`
(parents `730c041` and `951d4ab`), in slot 10 of the base session's
queue.

## Acceptance

Each point of ADR-030 that this part takes, where it holds, and the test
that failed on its planted defect first (section "Planted defects"):

| Point | Where | Held by |
| --- | --- | --- |
| Decision 4: gold `asked` citing a study document is an ambiguous statement | `score.reading.asks_about_a_statement` | test_reading_asks.py; plants silence-as-ambiguous, asks-any-citation |
| Decision 4: a value without the ask is a value error, also when it equals gold, counted apart | `score.reading.score`, `Reading.guessed`, `score.report.reading_lines` | test_reading_asks.py; plants guessed-never-set, ask-ignored, default-counts, report-line-dropped, guessed-without-value, guessed-unscored |
| Decision 4: the reader's rules (core-reader 4 and 5, TASK.md) | moved to catalog-4d with the kept dry run's remake | written, five planted tests held outside the checkout |
| Decision 4: a conflict tier of the generator is a BACKLOG record | `i34.conflict-tier` | `specfirst status` backlog check, 0 problems |
| Decision 5: the record `design` (model, features, cites, arms, periods; arms need model and cites) | `specfirst.kitdesign.parse`, `kit.parse_kit` | test_kit_design.py; plants arms-without-cites (first, as the base session asked) and 14 more |
| Decision 5: the check of the data warns and changes nothing | `kitdesign.check`, `kitdesign.lines` | test_kit_design.py; plants two-arms-off to more-not-said, dates-as-text |
| Decision 5: the pilot's record, cited from its SAP | kits/cdiscpilot01/kit.yaml | test_kit_design.py; the gate check "stated design"; plants pilot-* |
| Decision 5: pilot_arms reads the record | `separate.pilot_arms` and its three callers | test_kit_design.py; plants arms-from-data, *-without-record |
| Decision 6: population flags by meaning at stage T | `harness.task.render` | test_task_flags.py (failed first) |
| Decision 8: PLAN.md 8 and 9.1 | PLAN.md | the texts the owner approved through the base session |
| The gate | `gates.GATES["catalog-4c"]` | test_gates.py; section "The gate" |

## What the part makes

### The scoring of asks (#34, item 7; ADR-030, decision 4)

A decision that a document states in a wording the catalog entry lists
under `ambiguous`, with nothing else in the documents to settle the
reading, is one to ask about. Its gold is `asked`, the oracle's answer as
its value, and it cites the sentence. Gold `asked` for silence cites
nothing (the generator's tier check refuses an asked decision that cites
a document, `gen.documents`), so the citation tells the two cases apart:
`specfirst.score.reading.asks_about_a_statement` is true for a gold record
that is `asked` and cites a document of the study (any document but the
house standard and `answers`). It is counted only where gold's value is
scored: a rule choice or a reference error of gold is not (review F9).

- A value the candidate gives for such a decision without the ask is a
  value error, also when it equals gold: the rule of `study_input` that
  held already ("the gold value, but not asked: a guess").
- The reading score counts it apart: `DecisionScore.guessed`, listed by
  `Reading.guessed()`, with the note "a wording with more than one known
  reading, read without the ask: a guessed ambiguous reading". A house
  default that stands in for a record the candidate left out is no
  reading, so it guesses nothing (its value still fails, as before).
- So `guessed` counts one kind of decision only: gold `asked` that cites
  a document of the study (a wording with more than one known reading),
  scored on its value, which the candidate gave without the ask. An ask
  about silence, and a value read without the ask where a document states
  the decision plainly, are not counted there (review, second pass, S5).
- `specfirst.score.report.reading_lines` prints one line after the asks,
  only when gold holds such a decision scored on its value; the line's
  total is of those, as `guessed` is (review, second pass, S3):

      guessed an ambiguous reading: 1 of 1 decisions stated in a wording with more than one known reading (a value without the ask): a.threshold (mod-x)

  No gold of version 3 or earlier holds one, and no kit plants one before
  part catalog-4d, so no score of today changes. The round record
  (`standard/schemas/round.schema.json`) does not take the count: a
  schema changes only through an ADR the owner approves.

The oracle answers these asks as it answers silence: from gold, which is
`asked` for both. Its text of no answer stays main's ("answers only about
a decision that has no house default and that the documents do not
state"): the part first wrote one that names the three cases, but PLAN.md
section 11.3 and the rule of every generated `gold/oracle.yaml` still say
silence only, and no kit plants an ambiguous ask before catalog-4d. The
three change together there (review F4; docs/state/std.md, a point for
the base session).

### Population flags by meaning (#42, item 6; ADR-030, decision 6)

At stage T, where the reader works on delivered ADaM (ADR-016), TASK.md
now says, after "Only the table decisions are asked here.":

    A table's analysis set is a population flag of ADSL. Match an analysis
    set to its flag by the flag's label first, where the data has one (the
    column's label in the Parquet file's field metadata), then by the
    plan's definition of the set, never by the variable's name alone.

(The clause on where the label stands came with the review, F10: on the
pilot's ADSL it is the field metadata `yamaa:label`, "Safety Population
Flag" for SAFFL. "where the data has one" came with the second pass, S2:
a generated kit's ADaM is written by `canonical.write_parquet`, which
keeps no field metadata, so its flags have no label to read and the plan's
definition decides.)

A task of a real study (`render_real`, the pilot) takes the same lines; a
task of stage C, which builds its own ADaM, has none. No score changes.
read-2a's kept dry run is a task of stage C, so its bytes do not change.

### The reader's rules wait for catalog-4d

ADR-030, decision 4 also changes core-reader, sections 4 and 5: a
sentence in a listed ambiguous wording is not silence; two documents that
disagree are a conflict the reader does not settle, with one question
that quotes both; the reader asks about an ambiguous wording nothing else
settles. TASK.md's sentence on when to ask must say the same.

read-2a's kept dry run binds both files by bytes: its binding (ADR-017,
`harness.binding.task_problems`) holds every file of the task but
`standard/methods/registry.json`, and `knowledge/core-reader/SKILL.md` and
`TASK.md` are files of the task. An edit of either fails the check "arm R"
of every gate that holds the kept run, until the dry run is made again;
ADR-030, decision 7 makes it again in part catalog-4d. So the rules move
to catalog-4d, with that remake: one remake instead of two, and no time
in which main fails the check (the base session's answer of 2026-12-12).
The text and its planted tests are written (all failed on the skill of
today) and wait outside the checkout for that part; five remain, the
sixth went with the rule of the data cut (below). The record
`i34.reader-asks` of standard/BACKLOG.yaml and docs/state/std.md's list
for catalog-4d say so.

The plan of the part (item 1a) also held the reading rule of issue #38,
item 4 (a repeat of an output at another data cut); it no longer does:
BACKLOG `i38.cut-repeat-rule` keeps it for the reading notes with the
table variants, because ADR-033 scores the plan and writes no rule for
the reader, and no output has a data-cut variant to plant or score it on
(the base session's answer of 2026-12-12, option A).

Nothing the kept dry run binds by bytes changed. The run is
`R-task-6cf99148646a` since gen-3b made it again for its generator
(`a65aa76`, on main with refcheck's merge `f4086c6`). Its TASK.md,
rendered from this checkout as `tasks.build` lists the knowledge (the
core reader, then the units in the task's order), has the SHA-256 the
run recorded, and so has every skill its task ships (`kept_taskmd.py` in
the session's scratchpad; the sorted order is shown to say which order
counts):

    $ python kept_taskmd.py
    TASK.md rendered (knowledge order core, then the units): d328664335ad, recorded d328664335ad: same
    TASK.md rendered (knowledge order sorted): 0be162a757f1, recorded d328664335ad: DIFFERENT
    knowledge/core-reader/SKILL.md: same
    knowledge/mod-ae-emergence/SKILL.md: same
    knowledge/mod-populations/SKILL.md: same
    knowledge/mod-treatment/SKILL.md: same
    knowledge/tfl-ae-summary/SKILL.md: same

The unit hashes of its record:

    $ specfirst unit current src/specfirst/harness/kept/R-task-6cf99148646a/run.json
    run R-task-6cf99148646a: mod-ae-emergence: current
    run R-task-6cf99148646a: mod-populations: current
    run R-task-6cf99148646a: mod-treatment: current
    run R-task-6cf99148646a: tfl-ae-summary: current
    run R-task-6cf99148646a: core: current
    run R-task-6cf99148646a: machine: not current (older code)

`machine` is the hash of src/specfirst/compile/ and src/specfirst/machine/
(`harness.units`), which this part does not touch; since `a65aa76`,
catalog-4b and track real (issue #43) changed 21 files there. As ADR-031
says, "not current" is reported, not failed. The oracle's text is
main's (above); `binding.ask_texts` would rebuild it only for an ask that
had no answer, and both asks of the kept run were answered (asks.jsonl).

### The stated design (#42, items 1, 3 and 5; ADR-030, decision 5)

`specfirst.kitdesign` reads the record `design` of kit.yaml, in the
fields the base session approved on 2026-12-12 (ADR-030, decision 5's
record, read-1b's `features` unchanged):

- `model` (parallel, crossover, single_group, sequential_cohorts),
  `cites` (each `{doc, anchor, quote}`, `doc` a document of the kit),
  `arms` (each `{code, name, dose, unit}`, in the protocol's order, no
  code or name twice, a dose of 0 or more), `periods` (reserved for the
  periods of a crossover: empty until a kit states them). Every key is
  optional; a kit that states its arms states its model and its cites.
  Where the record states the features design.crossover and
  design.multiple_arms, the model and the number of arms must agree with
  them, and a single group plans one arm (review F7). `specfirst.kit`
  refuses a record that breaks any of these, and keeps the rest as
  `Kit.design` (its features stay `Kit.features`).
- `kitdesign.check` holds a kit's SDTM to the record and warns: for a
  person it lists the subjects of a treatment of two arms (a treatment
  most of another arm's subjects take and few of their own), of exposure
  after the planned period of treatment (the elements of SE, their epoch
  from TA, compared in any case; dates at the precision both have, so an
  end known to the month holds that month, review F8), of several dose
  levels in one subject, of an arm the design does not plan, a planned
  arm without subjects in DM, and a dose or a unit that is not the
  record's. It changes nothing: the feature stays what the design states.
  (The columns of a build still come from the arms found in the data;
  that a planned arm nobody entered is a column with a count of 0,
  catalog@4's `tfl.columns.arms`, comes with the slice's move: review F2,
  docs/state/std.md.) The checks
  of two arms and of the period are not run for a design that states
  design.crossover.
- `separate.pilot_arms` takes the planned arms from a stated design when
  given one: the protocol's order, the record's dose, a planned arm
  without subjects kept in its list; the texts that name an arm are the
  record's name, the ARM of its subjects and the treatment names no other
  arm's exposure has. The pilot's separation (`pilot_matrix`, `own_matrix`) and
  its study of `rebuild` pass the pilot's record; without arms in it they
  take the arms from the data as before.
- The gate catalog-4c adds the check "stated design" (`kitdesign.run` on
  the pilot): the record states planned arms, each citation's quote
  stands in its document as a script reads it (`machine.decisions.Quotes`,
  poppler's pdftotext for the SAP), and the findings of the check are
  printed; they warn and never fail it.
- Generated kits carry no record `design` until part catalog-4d: the
  generator writes it from its design file then, when the kits of every
  gate seed and read-2a's kept dry run are made again once (the base
  session's answer of 2026-12-12). `specfirst.gen.kits.read_manifest`
  reads no `design` key in this part.

#### The pilot's record

Written after refcheck (#39, ADR-032) landed on main as `f4086c6`, which
changed kits/cdiscpilot01/kit.yaml, and after its merge into the track
(`63b5eb5`; one conflict, docs/lessons.md, catalog-4c's lesson
renumbered 221). The features stay read-1b's; the other keys:

    design:
      model: parallel
      cites:
        - doc: sap
          anchor: "4"
          quote: >-
            Patients with probable mild to moderate AD will be studied in a randomized,
            double-blind, parallel (3 arm), placebo-controlled trial of 26 weeks duration.
        - doc: sap
          anchor: "1.2"
          quote: >-
            The total doses being compared are therefore 0 (both patches placebo), 54mg
            (large patch active drug, small patch placebo), and 81mg (both patches active
            drug).
      arms:
        - {code: Pbo, name: Placebo, dose: 0, unit: mg}
        - {code: Xan_Lo, name: Xanomeline Low Dose, dose: 54, unit: mg}
        - {code: Xan_Hi, name: Xanomeline High Dose, dose: 81, unit: mg}
      periods: []

The quotes are the public SAP's (CDISCPILOT01), section 4 "Study design"
and section 1.2, word for word. The arms follow the order of section
1.2's doses, which is that of the CSR's columns; each is named as DM's
ARM names it. The high dose is titrated (the SAP's figure of section 4:
75 cm2 after 50 cm2), and the record states its planned dose, 81 mg.

The check "stated design" on the pilot, with the arms of its separation
taken once from the record and once from the data (the path before
catalog-4c), on the pilot's own SAP and SDTM (`pilot_design_check.py`,
the session's scratchpad):

    $ python -m specfirst.resources hold catalog4c-design -- python pilot_design_check.py
    heavy lock /run/lock/specfirst-heavy.3.lock: taken (slot 3, processors 12-15)
    design cdiscpilot01: design check (warns, changes nothing): arm Xan_Hi: several dose levels within one subject's exposure (54, 81): 72 subjects: 01-701-1028, 01-701-1034, 01-701-1133, 01-701-1146, 01-701-1148, 01-701-1180, 01-701-1239, 01-701-1275, 01-701-1287, 01-701-1302 and 62 more
    design cdiscpilot01: model parallel, 3 planned arms (Pbo, Xan_Lo, Xan_Hi), 2 of 2 citations found in their documents; 1 findings of the data (they warn)
    stated design: PASS
    from the record: {'code': 'Pbo', 'dose': 0.0, 'names': ['PLACEBO', 'Placebo']}
    from the record: {'code': 'Xan_Lo', 'dose': 54.0, 'names': ['Xanomeline Low Dose']}
    from the record: {'code': 'Xan_Hi', 'dose': 81.0, 'names': ['Xanomeline High Dose']}
    arms from the record equal those from the data: True

So the pilot's separation, its identifiability matrix and its study of
`rebuild` see the same arms as before. The one finding is the titration;
no subject takes a treatment of two arms or is exposed after the planned
period, and no arm is empty.

Nothing binds the pilot's kit.yaml by its bytes: the hashes of a kit.yaml
that runs and bindings hold are those of generated kits and of the
pilot's task folders, whose manifest copies `design.features` alone
(`harness.pilot`). Version 3 stays the pilot's pair; no feature changed.

#### The arm map of the accepted text differences (BACKLOG i43.arm-map)

The entry `arm_code_vs_name` of accepted@1 reads an arm map of code and
name (`machine.accepted.Arm`); the pilot's `arms` give it as
`[accepted.Arm(arm.code, arm.name) for arm in kit.design.arms]`, which a
test holds (`test_the_pilot_record_gives_the_arm_map_of_the_accepted_texts`:
"Xan_Hi (N=84)" reads "Xanomeline High Dose (N=84)"). No check passes the
map yet: `machine.build.csr_against` calls `csr.compare` without `arms`.

Proposed: `i43.arm-map` follows in catalog-4d, not 4c. Passing the map is
a few lines in src/specfirst/machine/build.py, but it changes how the
pilot's texts are compared (a footnote's arm facts read the map too,
review of issue #43, F16), so the gates that compare the pilot's outputs
with its CSR (issue-43, issue-39, and the gates of track real that run
`specfirst check cdiscpilot01`) would run again on clean clones in this
part, outside ADR-030. The pilot's column labels already pass without it: its only
entry of `texts` is a footnote of Out14-3-13. In catalog-4d those gates
run again anyway, with the move to version 4. The base session decides;
docs/state/std.md lists it for catalog-4d on that condition.

PLAN.md, in the two texts the owner approved through the base session on
2026-12-12: section 8, the line of kit.yaml ends "identifiability
summary, and the stated design (model, features, planned arms, where the
documents state it; ADR-030)", and section 9.1, the row "questions", asks
for exactly the decisions to ask (no default and no statement, a wording
with more than one known reading, two documents that disagree), measured
by the precision and recall of asks, with a value given for such a
decision without the ask a value error counted apart. Sections 7.6 and
9.3 of decision 8 came with catalog-4b.

### Which pilot outputs read RANDFL (sent to the base session for SME-61)

The randomized flag of open-default@3 (a fixed rule of the house:
RANDOMIZED in DS, else an arm code that is neither SCRNFAIL nor NOTASSGN)
compares SCRNFAIL in capitals only, so the pilot's 52 screen failures
(ARMCD `Scrnfail`) count as randomized; catalog@4 reads the codes in any
case (BACKLOG `i36.randfl-case`). Pilot 7's own build has no RANDFL
(gold/sockets.yaml brings it), so the outputs that read it are those of
the scorer's chain: the pilot's records compiled over open-default@3
(`rebuild.study("cdiscpilot01")`). `randfl_report.py` (the session's
scratchpad) builds that chain twice under one heavy slot, once as it is
and once with DM.ARMCD `Scrnfail` written `SCRNFAIL`, which is all
catalog@4 changes for this flag; nothing is written:

    $ python -m specfirst.resources hold catalog4c-randfl -- python randfl_report.py
    heavy lock /run/lock/specfirst-heavy.2.lock: taken (slot 2, processors 8-11)
    pair: specfirst-m1@3; build ok: True; outputs: Out_AESOCPT, Out_AESUM, Out_DM
    cells that read ADSL.RANDFL by the graph (static_cells), by output:
      Out_AESOCPT: 765 of 765 cells
      Out_AESUM: 27 of 27 cells
      Out_DM: 69 of 84 cells
    ADaM columns that derive from it: adam:ADAE.ITTFL, adam:ADAE.SAFFL, adam:ADSL.EFFFL, adam:ADSL.ITTFL, adam:ADSL.RANDFL, adam:ADSL.SAFFL, adam:ADVS.ITTFL, adam:ADVS.SAFFL
    DM ARMCD: {'Pbo': 86, 'Scrnfail': 52, 'Xan_Hi': 84, 'Xan_Lo': 84}
    second build ok: True
    ADSL rows and Y flags, open-default@3 as it is: (306, {'RANDFL': 306, 'ITTFL': 306, 'SAFFL': 254, 'EFFFL': 234})
    ADSL rows and Y flags, Scrnfail read as SCRNFAIL: (306, {'RANDFL': 254, 'ITTFL': 254, 'SAFFL': 254, 'EFFFL': 234})
    ADaM columns that change (rows): {'adam:ADSL.ARMCD': 52, 'adam:ADSL.ITTFL': 52, 'adam:ADSL.RANDFL': 52}
    printed cells that change: 0; other parts: {}

So at catalog-4d the 52 screen failures leave RANDFL and ITTFL, SAFFL and
EFFFL keep their subjects (no screen failure is dosed), and no printed
cell of the three outputs moves: none prints an ITT count, and the
screen failures stand in no arm column. The graph reaches more cells
than move, as its reach is static (PLAN.md section 9.3). ARMCD changes
only because the second build was given it. Not covered: which subjects
ADSL holds (`pop.adsl.subjects`, SME-60) may take the 52 rows out at
catalog-4d; its provisional default `all_dm` keeps 306.

## Planted defects (R5)

`tests/unit/test_reading_asks.py` (six tests) against five plants, each
one line of the change undone, the file put back after each
(`plant_4c_asks.py` in the session's scratchpad):

    $ python plant_4c_asks.py
    plant guessed-never-set: caught: 3 failed, 3 passed in 3.84s
    plant silence-as-ambiguous: caught: 2 failed, 4 passed in 3.71s
    plant ask-ignored: caught: 2 failed, 4 passed in 4.30s
    plant default-counts: caught: 1 failed, 5 passed in 4.04s
    plant report-line-dropped: caught: 1 failed, 5 passed in 4.00s
    clean: 6 passed in 3.00s
    == plants caught 5 of 5

`tests/unit/test_task_flags.py` (three tests), run before the paragraph
was written:

    $ pytest tests/unit/test_task_flags.py -q
    FAILED tests/unit/test_task_flags.py::test_a_task_of_stage_t_matches_a_population_flag_by_its_meaning
    FAILED tests/unit/test_task_flags.py::test_the_real_study_s_task_says_so_too
    2 failed, 1 passed in 5.88s

The third, stage C has no such paragraph, passes on both texts: it
guards against the paragraph spreading to stage C.

`tests/unit/test_kit_design.py` (29 tests) against fifteen plants, the
first the one the base session asked for (`plant_4c_design.py`). The
first run let the plant `epoch-case` through: the late subject of the
test stood in the arm whose epoch was written in capitals; the test now
puts it in the arm written `Treatment`, as the pilot's TA is.

    $ python plant_4c_design.py
    plant arms-without-cites: caught: 1 failed, 28 passed in 5.07s
    plant arms-without-model: caught: 1 failed, 28 passed in 4.95s
    plant unknown-key: caught: 1 failed, 28 passed in 5.21s
    plant cite-of-no-document: caught: 1 failed, 28 passed in 4.45s
    plant arm-dose-unchecked: caught: 3 failed, 26 passed in 4.49s
    plant periods-taken: caught: 2 failed, 27 passed in 4.37s
    plant crossover-unchecked: caught: 1 failed, 28 passed in 4.19s
    plant two-arms-off: caught: 1 failed, 28 passed in 4.02s
    plant crossover-ignored: caught: 1 failed, 28 passed in 4.03s
    plant epoch-case: caught: 1 failed, 28 passed in 4.01s
    plant dose-levels-off: caught: 1 failed, 28 passed in 5.20s
    plant empty-arm-unnoted: caught: 1 failed, 28 passed in 4.98s
    plant dose-unchecked: caught: 1 failed, 28 passed in 4.98s
    plant more-not-said: caught: 1 failed, 28 passed in 4.77s
    plant arms-from-data: caught: 1 failed, 28 passed in 4.67s
    clean: 29 passed in 4.42s
    == plants caught 15 of 15

The gate check "stated design" (`kitdesign.run`) and the pilot's record,
seven plants (`plant_4c_record.py`). The tests of the record failed
first, before kit.yaml stated it (3 failed, 29 passed); the gate check's
four tests fake the kit's folder (a text document, two Parquet files)
and need no cache. The last plant rewords the pilot's quote and runs the
check on the pilot's own SAP and SDTM, under a heavy slot:

    $ python plant_4c_record.py
    plant run-quote-unchecked: caught: 1 failed, 35 passed in 6.52s
    plant run-arms-not-required: caught: 1 failed, 35 passed in 5.98s
    plant run-findings-fail: caught: 1 failed, 35 passed in 6.29s
    plant pilot-arms-reordered: caught: 2 failed, 34 passed in 6.44s
    plant pilot-name-not-arm: caught: 3 failed, 33 passed in 5.90s
    plant pilot-dose-planned: caught: 2 failed, 34 passed in 5.52s
    plant pilot-quote-reworded: caught: design cdiscpilot01: the quote of sap#4 is not in the document: 'Patients with probable mild to moderate AD will be studied in a randomized, double-blind, parallel (3 arm), placebo-controlled trial of
    clean: 36 passed in 10.09s
    == plants caught 7 of 7

The fixes of the review's first pass. The tests of the new rules failed
first (the message of an empty arm, the one arm of a single group, an
end known to the month, an asked quirk, the clause on the label: 7
failed, 47 passed); the tests the review asked for of conditions that
already held (F5) passed at once, so each is held to a plant
(`plant_4c_review.py`):

    $ python plant_4c_review.py
    plant asks-any-citation: caught: 1 failed, 50 passed in 9.14s
    plant guessed-without-value: caught: 1 failed, 50 passed in 8.92s
    plant guessed-unscored: caught: 1 failed, 50 passed in 8.97s
    plant pilot-matrix-without-record: caught: 1 failed, 50 passed in 7.99s
    plant own-matrix-without-record: caught: 1 failed, 50 passed in 7.50s
    plant rebuild-study-without-record: caught: 1 failed, 50 passed in 7.58s
    plant crossover-one-way: caught: 1 failed, 50 passed in 7.77s
    plant multiple-arms-one-way: caught: 1 failed, 50 passed in 7.78s
    plant single-group-unchecked: caught: 1 failed, 50 passed in 7.59s
    plant dates-as-text: caught: 1 failed, 50 passed in 8.10s
    clean: 51 passed in 6.91s
    == plants caught 10 of 10

The three callers' tests replace `pilot_arms` by one that keeps the
design it is given and stops, so they read neither the pilot's data nor
a build; on the pilot's data the arms are the same either way (section
"The pilot's record"), which is why only such a test can see a caller
that drops the record.

The fixes of the review's second pass: the tests of the report's total
(S3) and of the clause on the label (S2) failed first (3 failed, 52
passed); the test of an exposure within a later element of treatment
(S1) passed at once, the rule being right already, so it is held to a
plant, and so are the other two (`plant_4c_pass2.py`):

    $ python plant_4c_pass2.py
    plant start-after-any-end: caught: 1 failed, 54 passed in 14.58s
        FAILED tests/unit/test_kit_design.py::test_an_exposure_within_a_later_element_of_treatment_is_not_listed
    plant report-counts-unscored: caught: 1 failed, 54 passed in 14.24s
        FAILED tests/unit/test_reading_asks.py::test_an_ambiguous_quirk_whose_value_is_not_scored_is_no_guessed_reading
    plant flag-label-always-there: caught: 2 failed, 53 passed in 14.24s
        FAILED tests/unit/test_task_flags.py::test_a_task_of_stage_t_matches_a_population_flag_by_its_meaning
        FAILED tests/unit/test_task_flags.py::test_the_real_study_s_task_says_so_too
    clean: 55 passed in 12.73s
    == plants caught 3 of 3

## The tests

Each run on the worktree with the tree it names, just before that commit
was made (so a count is of the test files then; test_kit_design.py grew
after each):

On the tree of `15f6761` (the scoring of asks, the stage-T paragraph):

    $ ruff check (changed files)
    All checks passed!
    $ pytest tests/unit/test_task_flags.py tests/unit/test_reading_asks.py tests/unit/test_score_reading.py tests/unit/test_answers.py tests/unit/test_records_v1_slice.py -q
    100 passed in 18.64s

On the tree of `d083d6c` (the stated design), then of `f2d0f99` (the
gate):

    $ pytest tests/unit/test_kit_design.py tests/unit/test_kit.py tests/unit/test_separation.py -q
    107 passed in 197.30s (0:03:17)
    $ ruff check (changed files)
    All checks passed!
    $ pytest tests/unit/test_gates.py tests/unit/test_kit_design.py -q
    60 passed in 6.72s

The fixes of the review's first pass, on the tree of `ace9ca7`:

    $ ruff check (changed files)
    All checks passed!
    $ pytest tests/unit/test_kit_design.py tests/unit/test_reading_asks.py tests/unit/test_task_flags.py tests/unit/test_score_reading.py tests/unit/test_answers.py -q
    127 passed in 15.00s
    $ python -c "specfirst.compile.gate.backlog_check(root, print)"
    standard/BACKLOG.yaml: 185 records for 37 issues; 64 open, 19 accepted, 75 done, 27 waits
    backlog: 0 problems

The fixes of the review's second pass (section "The review"), on the
tree of their commit:

    $ ruff check src/specfirst/score/report.py src/specfirst/harness/task.py tests/unit/test_kit_design.py tests/unit/test_reading_asks.py tests/unit/test_task_flags.py
    All checks passed!
    $ pytest tests/unit/test_kit_design.py tests/unit/test_reading_asks.py tests/unit/test_task_flags.py tests/unit/test_score_reading.py tests/unit/test_answers.py -q
    128 passed in 19.03s

The whole unit suite and lint ran on a clean clone of `ace9ca7` (the
fixes) as the checks "lint" and "unit tests" of the gate catalog-4c,
standing in for `make test` and `make lint` as in catalog-4b (log
docs/reports/catalog-4c.catalog-4c.ace9ca7.gate.log):

    $ ruff check .
    All checks passed!
    $ pytest -m "not evidence" -q
    3715 passed, 109 deselected in 2930.42s (0:48:50)

A run of `make test` on the worktree at `7ffe0bc` counts for nothing:
the plants of the pilot's record were editing the sources under it, so
it was stopped at 31%, with no failure by then (`python -m
specfirst.resources cancel catalog4c-test --holder`).

On the merge `51e676b` (section "The merge of main 27580f6"); the gates
ran again on the later merge `6ebfb98` (section "The gate"):

    $ make lint
    All checks passed!
    $ make ascii
    ASCII check: 2000 files checked, 0 with non-ASCII bytes
    $ python -m specfirst.lessons --against origin/main
    lessons: 224 rows, numbered 1 to 224, and none of the new ones is on origin/main
    $ python -m specfirst.release check
    release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
    $ python -c "specfirst.compile.gate.backlog_check(root, print)"
    standard/BACKLOG.yaml: 191 records for 37 issues; 70 open, 19 accepted, 75 done, 27 waits
    backlog: 0 problems

On the merge `6ebfb98` (section "The merge of main 730c041"), before the
gates' reruns, the same checks and the light set of tests with main's
two changed test files:

    $ make lint
    All checks passed!
    $ make ascii
    ASCII check: 2006 files checked, 0 with non-ASCII bytes
    $ python -m specfirst.lessons --against origin/main
    lessons: 225 rows, numbered 1 to 225, and none of the new ones is on origin/main
    $ python -m specfirst.release check
    release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
    $ python -c "specfirst.compile.gate.backlog_check(root, print)"
    standard/BACKLOG.yaml: 193 records for 38 issues; 72 open, 19 accepted, 75 done, 27 waits
    backlog: 0 problems
    $ pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py -q
    243 passed in 427.98s (0:07:07)

After the gates, read-1a's check "pilot tests" on the worktree at
`e3ec52e`, whose src/, tests/, kits/ and standard/ are those of
`6ebfb98` (review, third pass, T1):

    $ SPECFIRST_STRICT=1 pytest tests/score -s -q
    4 passed in 41.66s

## What it does not do

- The reader's rules of decision 4 (core-reader sections 4 and 5,
  TASK.md's sentence on asking): catalog-4d, with read-2a's kept dry run
  made again.
- The oracle's text, the rule of every generated `gold/oracle.yaml` and
  PLAN.md section 11.3 for the ambiguous ask: catalog-4d, with the tier
  `ask` that plants it (review F4; a point for the base session, as 11.3
  is not among decision 8's sections).
- A conflict: no tier of the generator plants one and a gold `conflict` is
  not scored (BACKLOG `i34.conflict-tier`, review F3).
- Generated kits carry no record `design` until catalog-4d.
- The columns of a build from the planned arms (an arm nobody entered as
  a column with a count of 0): with the slice's move (review F2).
- The model `sequential_cohorts` against design.ascending_dose_cohorts,
  and the pilot's features design.crossover and
  design.ascending_dose_cohorts: catalog-4d, when catalog@4 is the
  slice's catalog (review F7).
- The arm map of accepted@1 (BACKLOG `i43.arm-map`): proposed for
  catalog-4d (section "The arm map of the accepted text differences").
- No script holds a design citation's anchor to the section it names;
  the quote is held to the document (review F11). Both of the pilot's
  anchors were read by hand: section 4 "Study design", section 1.2
  "Description of Clinical Study".
- Issue #38, item 4 (a repeat at another data cut): BACKLOG
  `i38.cut-repeat-rule`, option A.

## The merge of main f4086c6

`63b5eb5` merges main `f4086c6` (refcheck: issues #43 and #39, ADR-032,
75 commits). One conflict, docs/lessons.md: main's rows 201 to 220 kept,
catalog-4c's lesson renumbered 221. Git merged the rest without a
conflict; in src/specfirst/kit.py, `Kit(...)` takes refcheck's
`accepted`, `references`, `signoffs` and `reference_log` and catalog-4c's
`design`, and the pilot's kit.yaml got its record after the merge
(section "The pilot's record"). The kept dry run main brought
(`a65aa76`, gen-3b) is the one section "The reader's rules wait for
catalog-4d" checks.

## The merge of main 27580f6

`51e676b` merges main `27580f6` (read-3a's canary scan, K28 to K61 and
`i40.canary-forms`, ADR-038; exam-1 and exam-2's last commits). One
conflict, docs/lessons.md: main's rows 221 to 223 (read-3a) kept,
catalog-4c's lesson renumbered 224. Git merged the rest without a
conflict: in src/specfirst/gates.py main changed only the entry of
read-3a, and in standard/BACKLOG.yaml it added its own records (191 now,
0 problems). Main's code is in src/specfirst/harness/ (the canary scan,
the keep, the runs, the API), src/specfirst/score/rounds.py and
roundcheck.py, src/specfirst/exam/job.py and the schema of a round
record; none of it is a file of catalog-4c. Which gates were run again,
on the later merge `6ebfb98`, is in section "The gate".

## The merge of main 730c041

`6ebfb98` merges main `730c041` (exam-testonly: no exam counts a
test-only phrasing family, ADR-041's amendment of 2026-12-13). One
conflict, docs/lessons.md: main's row 224 (exam-testonly) kept,
catalog-4c's lesson renumbered 225. Git merged the rest without a
conflict (standard/BACKLOG.yaml: 193 records now, 0 problems). Main's
code is src/specfirst/exam/job.py, sealgate.py and workflow.py with
their tests (test_exam_job.py, test_exam_workflow.py); outside
src/specfirst/exam/ only the command `specfirst exam` and the checks of
the gate exam-2 reach them, and none is a file of catalog-4c.
The gate catalog-4c's unit tests run main's changed tests on the merged
tree (section "The gate").

## The review

A fresh-context reviewer (a subagent of this session, R7) read the part
on `f3ea112` and signed it on conditions (docs/reports/catalog-4c.review.md,
first pass): no finding that must be fixed; F1 to F6 fixed or deferred by
name, and the report's missing sections filled. What became of each:

| Finding | Severity | What was done |
| --- | --- | --- |
| F1: the report said "four asks" of the kept dry run; it has two | should fix | fixed (section "The scoring of asks") |
| F2: "a planned arm without subjects is a column with N = 0" is not true of a build | should fix | the claim taken out of `kitdesign` (message, docstring), `pilot_arms` and the report; the columns from the planned arms deferred to catalog-4d (docs/state/std.md) |
| F3: the conflict half of decision 4 has no BACKLOG record; a gold conflict is not scored | should fix | BACKLOG `i34.conflict-tier` (waits, after catalog-4d); deferred by name |
| F4: the oracle's new text describes version 4 while PLAN.md 11.3 and oracle.yaml say silence only | should fix | the text taken back to main's; the three change together in catalog-4d; a point for the base session |
| F5: conditions no test could fail | should fix | five tests (house and answers filter, a record without a value, the three callers, the other direction of both consistency rules) and ten plants, all caught |
| F6: BACKLOG `i42.kit-design` still waited for catalog-4c | should fix | done for catalog@4, its reason says what came and what waits |
| F7: a single group with two arms was accepted | note | refused (`kitdesign.parse`), with a test and a plant; the cohort model deferred |
| F8: the period check compared dates as text | note | dates compared at the precision both have, with a test and a plant |
| F9: an asked quirk citing a document was counted as guessed | note | counted only where gold's value is scored, with a test and a plant |
| F10: the stage-T paragraph did not say where a flag's label stands | note | the clause added (TASK.md at stage T; no kept run is bound by it) |
| F11: no script holds a citation's anchor | note | listed under "What it does not do" and in docs/state/std.md |
| F12: the report was a draft | note | the commits, acceptance, "What it does not do", the merge, this section and "The gate" |

A second fresh-context reviewer (another subagent, a new context) read
the fixes, the merge `51e676b` and the documents of `cd1cde2`, and signed
on conditions (the same file, section "Second pass"): S1 to S3 fixed with
tests or deferred by name, and this report's section "The gate" complete.
What became of each:

| Finding | Severity | What was done |
| --- | --- | --- |
| S1: no test held "the start after every end" of the period check | should fix | a test with two elements of treatment (an exposure between their ends is not listed), held to the plant `any` for `all` |
| S2: the clause on the label is true of the pilot only; a generated kit's ADaM keeps no field metadata | should fix | "where the data has one" added to the clause, with its test and a plant |
| S3: the report line's total counted an unscored ambiguous decision | should fix | the total is of the decisions scored on their value, with a test and a plant |
| S4: BACKLOG `i43.arm-map` still says it waits for the record | note | left as it is: the record is refcheck's and its part (4d, as proposed) is the base session's call; the report of "ready" says the record now stands |
| S5: the report did not say in one sentence which decisions `guessed` counts | note | the sentence added (section "The scoring of asks") |
| S6: the older test blocks named no commit; `std1.backlog_check`; `7d45ffa` missing | note | each block names the tree it ran on; the function's module named; `7d45ffa` in the list of commits |
| S7: the held texts of catalog-4d are only in the session's scratchpad | note | as below; said again to the base session in the report of "ready" |

A third fresh-context reviewer (another subagent, a new context) read
`5f3ae12`, the merge `6ebfb98`, `595e093` and `e3ec52e`, the ten logs
and this section "The gate", and signed on one condition, T1 (the same
file, section "Third pass: the gate"); it found the second pass's
conditions held but for the reason T1 names. What became of each:

| Finding | Severity | What was done |
| --- | --- | --- |
| T1: read-1a's check "pilot tests" builds the pilot's task at stage T too (read-1b and read-1c the same); its test file is marked `evidence`, so the rerun's unit suite did not hold it | should fix | both lines of "The gate" say so and what holds the text; the check passes on the tree of `6ebfb98` (section "The tests": 4 passed) |
| T2: read-1e and exam-1 did not run on the commits the sentence named | note | the sentence names who ran what, and `e868083` for those two |
| T3: exam-1's checks do not reach exam/job.py, sealgate.py or workflow.py | note | exam-1 taken out of the section "The merge of main 730c041" |
| T4: three waits rest on a clean-clone log that later runs wrote again | note | a sentence in "The gate" on where the times come from |
| T5: std.md's list for catalog-4d had no line on a generated kit's labels | note | the line added (the generator keeps no field metadata; whether it should goes with the remake) |

The held texts of catalog-4d (the reader's rules and their tests) are in
the session's scratchpad; a copy to the shared notes folder of the
sessions was refused by the session's permission check, so the session
said so to the owner and the base session.

## The gate

Ten runs on clean clones: the part's seven gates on `ace9ca7` (the fixes
of the review's first pass), and catalog-4c, read-2a and read-2b again
on the merge `6ebfb98`, which holds the fixes of the second pass
(`5f3ae12`) and both merges of main (`27580f6`, `730c041`). A script of
the session runs `scripts/clean_clone_gate.sh` for each, in two chains;
the script takes a free slot itself, and the waits were for slots that
other jobs held (of other checkouts, and of the other chain). Each of
the ten runs the full unit suite (`pytest -m "not evidence"`) and lint
(`ruff check .`), which stand in for `make test` and `make lint` on its
commit. Each log is committed as
docs/reports/catalog-4c.<wp>.<commit>.gate.log; its first line is the
line after the command below, and its last the verdict:

```
$ bash scripts/clean_clone_gate.sh catalog-4c <shared repository> ace9ca7   # 2026-12-13 18:08:05 to 19:07:35 UTC; slot taken after 4 min (slot 0, processors 0-3)
gate catalog-4c at commit ace9ca7e8e806ec2eb39e8bb16c3bc3ebabc34d4 (clean)
PASS  environment          0.9 s
PASS  pins                 1.7 s
PASS  lint                 0.1 s
PASS  unit tests        2932.6 s
PASS  frozen               0.3 s
PASS  catalog              1.4 s
PASS  public sources       0.0 s
PASS  round trip           0.6 s
PASS  yamaa check         24.0 s
PASS  yamaa run           21.2 s
PASS  ARS schema           2.0 s
PASS  house standard       1.5 s
PASS  migration            0.7 s
PASS  backlog              0.3 s
PASS  defaults             0.0 s
PASS  templates            0.4 s
PASS  review list          0.1 s
PASS  stated design        0.5 s
PASS  cache untouched      0.9 s
PASS  ASCII                0.1 s
GATE catalog-4c: PASS

$ bash scripts/clean_clone_gate.sh read-2a <shared repository> ace9ca7   # 2026-12-13 19:07:35 to 21:06:34 UTC; slot taken after 63 min (slot 0, processors 0-3)
gate read-2a at commit ace9ca7e8e806ec2eb39e8bb16c3bc3ebabc34d4 (clean)
PASS  environment          0.8 s
PASS  pins                 1.5 s
PASS  lint                 0.2 s
PASS  unit tests        2703.4 s
PASS  kit                 28.1 s
PASS  skills               5.2 s
PASS  task                 0.4 s
PASS  oracle               0.2 s
PASS  adapter              0.0 s
PASS  budget               0.0 s
PASS  output files         2.1 s
PASS  canary scan         11.0 s
PASS  arm S               61.5 s
PASS  arm C                5.0 s
PASS  arm R, stub reader     63.6 s
PASS  arm R, kept dry run      6.2 s
PASS  scratch removed      0.1 s
PASS  cache untouched      0.8 s
PASS  ASCII                0.1 s
GATE read-2a: PASS

$ bash scripts/clean_clone_gate.sh read-2b <shared repository> ace9ca7   # 2026-12-13 21:06:34 to 21:56:38 UTC; slot taken after 5 s (slot 0, processors 0-3)
gate read-2b at commit ace9ca7e8e806ec2eb39e8bb16c3bc3ebabc34d4 (clean)
PASS  environment          0.8 s
PASS  pins                 1.8 s
PASS  lint                 0.2 s
PASS  unit tests        2624.5 s
PASS  unit hashes          1.4 s
PASS  person inputs       32.2 s
PASS  input sets           0.5 s
PASS  allow list           0.0 s
PASS  scrambled gold       9.0 s
PASS  trace                2.9 s
PASS  run record           6.7 s
PASS  kept dry run         0.3 s
PASS  scratch removed      0.2 s
PASS  cache untouched      0.7 s
PASS  ASCII                0.1 s
GATE read-2b: PASS

$ bash scripts/clean_clone_gate.sh read-1a <shared repository> ace9ca7   # 2026-12-13 21:56:38 to 23:38:06 UTC; slot taken after 6 min (slot 3, processors 12-15)
gate read-1a at commit ace9ca7e8e806ec2eb39e8bb16c3bc3ebabc34d4 (clean)
PASS  environment          0.8 s
PASS  pins                 2.1 s
PASS  lint                 0.1 s
PASS  unit tests        3039.6 s
PASS  hand-made study      4.6 s
PASS  separation         109.7 s
PASS  parser control       5.7 s
PASS  standard alone       8.6 s
PASS  planted defects     27.4 s
PASS  pilot                2.5 s
PASS  pilot tests         18.9 s
PASS  kits of gen-2a    2029.3 s
PASS  cache untouched      1.0 s
PASS  ASCII                0.5 s
GATE read-1a: PASS

$ bash scripts/clean_clone_gate.sh std-2b <shared repository> ace9ca7   # 2026-12-13 23:38:06 to 2026-12-14 01:55:44 UTC; slot taken after 63 min (slot 2, processors 8-11)
gate std-2b at commit ace9ca7e8e806ec2eb39e8bb16c3bc3ebabc34d4 (clean)
PASS  environment          0.9 s
PASS  pins                 1.5 s
PASS  lint                 0.2 s
PASS  unit tests        3096.6 s
PASS  rebuild            333.8 s
PASS  P1 of the diff     332.3 s
PASS  planted defects     69.0 s
PASS  cache untouched      0.8 s
PASS  ASCII                0.1 s
GATE std-2b: PASS

$ bash scripts/clean_clone_gate.sh std-3 <shared repository> ace9ca7   # 2026-12-14 01:55:44 to 03:44:24 UTC; slot taken after 28 min (slot 1, processors 4-7)
gate std-3 at commit ace9ca7e8e806ec2eb39e8bb16c3bc3ebabc34d4 (clean)
PASS  environment          0.8 s
PASS  pins                 1.5 s
PASS  lint                 0.1 s
PASS  unit tests        2752.0 s
PASS  three edits        341.4 s
PASS  P1 of the loop     324.9 s
PASS  random edits       533.9 s
PASS  planted defects    310.5 s
PASS  cache untouched      2.1 s
PASS  ASCII                0.5 s
GATE std-3: PASS

$ bash scripts/clean_clone_gate.sh std-2d <shared repository> ace9ca7   # 2026-12-14 03:44:24 to 06:49:59 UTC; slot taken (slot 1, processors 4-7)
gate std-2d at commit ace9ca7e8e806ec2eb39e8bb16c3bc3ebabc34d4 (clean)
PASS  environment          1.4 s
PASS  pins                 3.0 s
PASS  lint                 0.2 s
PASS  unit tests        2604.8 s
PASS  kit                  0.5 s
PASS  by result         2692.4 s
PASS  matrix            1109.7 s
PASS  reproducible      3492.4 s
PASS  planted defects    221.0 s
PASS  cache untouched      0.5 s
PASS  ASCII                0.4 s
GATE std-2d: PASS

$ bash scripts/clean_clone_gate.sh catalog-4c <shared repository> 6ebfb98   # 2026-12-14 01:07:59 to 02:25:11 UTC; slot taken after 12 min (slot 1, processors 4-7)
gate catalog-4c at commit 6ebfb987edf50906b0522391cbc39ae780a231e4 (clean)
PASS  environment          0.9 s
PASS  pins                 1.2 s
PASS  lint                 0.2 s
PASS  unit tests        3422.6 s
PASS  frozen               0.3 s
PASS  catalog              1.6 s
PASS  public sources       0.0 s
PASS  round trip           0.6 s
PASS  yamaa check         26.4 s
PASS  yamaa run           17.2 s
PASS  ARS schema           1.3 s
PASS  house standard       1.0 s
PASS  migration            0.5 s
PASS  backlog              0.2 s
PASS  defaults             0.0 s
PASS  templates            0.2 s
PASS  review list          0.1 s
PASS  stated design        0.3 s
PASS  cache untouched      0.6 s
PASS  ASCII                0.1 s
GATE catalog-4c: PASS

$ bash scripts/clean_clone_gate.sh read-2a <shared repository> 6ebfb98   # 2026-12-14 02:25:11 to 04:05:24 UTC; slot taken after 25 min (slot 3, processors 12-15)
gate read-2a at commit 6ebfb987edf50906b0522391cbc39ae780a231e4 (clean)
PASS  environment          0.6 s
PASS  pins                 1.5 s
PASS  lint                 0.1 s
PASS  unit tests        3641.3 s
PASS  kit                 39.7 s
PASS  skills               6.1 s
PASS  task                 0.5 s
PASS  oracle               0.3 s
PASS  adapter              0.0 s
PASS  budget               0.0 s
PASS  output files         2.0 s
PASS  canary scan         37.4 s
PASS  arm S               75.3 s
PASS  arm C                9.1 s
PASS  arm R, stub reader    152.0 s
PASS  arm R, kept dry run     11.4 s
PASS  scratch removed      0.2 s
PASS  cache untouched      1.4 s
PASS  ASCII                0.4 s
GATE read-2a: PASS

$ bash scripts/clean_clone_gate.sh read-2b <shared repository> 6ebfb98   # 2026-12-14 04:05:24 to 05:04:01 UTC; slot taken after 11 min (slot 3, processors 12-15)
gate read-2b at commit 6ebfb987edf50906b0522391cbc39ae780a231e4 (clean)
PASS  environment          0.6 s
PASS  pins                 1.1 s
PASS  lint                 0.1 s
PASS  unit tests        2376.1 s
PASS  unit hashes          1.0 s
PASS  person inputs       21.5 s
PASS  input sets           0.4 s
PASS  allow list           0.0 s
PASS  scrambled gold      11.7 s
PASS  trace                5.7 s
PASS  run record          14.1 s
PASS  kept dry run         0.3 s
PASS  scratch removed      0.1 s
PASS  cache untouched      0.6 s
PASS  ASCII                0.1 s
GATE read-2b: PASS
```

The times and waits in the comments come from the session's chain log
and the clean-clone script's output (build/gates/<wp>/clean-clone.log,
not committed and written again by each run of the gate: for the first
three runs on `ace9ca7` the reruns on `6ebfb98` wrote it again); the
verdicts and the times of the checks are in the committed logs.

| Gate | Commit | Log | Unit tests | Verdict |
| --- | --- | --- | --- | --- |
| catalog-4c | `ace9ca7` | docs/reports/catalog-4c.catalog-4c.ace9ca7.gate.log | 3715 passed, 109 deselected in 2930.42s (0:48:50) | PASS |
| read-2a | `ace9ca7` | docs/reports/catalog-4c.read-2a.ace9ca7.gate.log | 3715 passed, 109 deselected in 2701.45s (0:45:01) | PASS |
| read-2b | `ace9ca7` | docs/reports/catalog-4c.read-2b.ace9ca7.gate.log | 3715 passed, 109 deselected in 2622.39s (0:43:42) | PASS |
| read-1a | `ace9ca7` | docs/reports/catalog-4c.read-1a.ace9ca7.gate.log | 3715 passed, 109 deselected in 3036.87s (0:50:36) | PASS |
| std-2b | `ace9ca7` | docs/reports/catalog-4c.std-2b.ace9ca7.gate.log | 3715 passed, 109 deselected in 3093.04s (0:51:33) | PASS |
| std-3 | `ace9ca7` | docs/reports/catalog-4c.std-3.ace9ca7.gate.log | 3715 passed, 109 deselected in 2748.64s (0:45:48) | PASS |
| std-2d | `ace9ca7` | docs/reports/catalog-4c.std-2d.ace9ca7.gate.log | 3715 passed, 109 deselected in 2602.68s (0:43:22) | PASS |
| catalog-4c | `6ebfb98` | docs/reports/catalog-4c.catalog-4c.6ebfb98.gate.log | 3835 passed, 109 deselected in 3420.39s (0:57:00) | PASS |
| read-2a | `6ebfb98` | docs/reports/catalog-4c.read-2a.6ebfb98.gate.log | 3835 passed, 109 deselected in 3638.62s (1:00:38) | PASS |
| read-2b | `6ebfb98` | docs/reports/catalog-4c.read-2b.6ebfb98.gate.log | 3835 passed, 109 deselected in 2374.45s (0:39:34) | PASS |

On the merge, catalog-4c's lint reads "All checks passed!" and its unit
tests "3835 passed, 109 deselected": main's 3779 at `730c041`
(exam-testonly's gate exam-2 on `c911b6f`, whose src/ and tests/ are
those of `730c041`; docs/reports/exam-testonly.md) and the part's 56 (the
55 the review counted: test_kit_design 42, test_reading_asks 9,
test_task_flags 3, test_gates 1; and S1's test in test_kit_design). The
review expected 3830 on `51e676b`; the reruns moved to `6ebfb98` (below),
which adds S1's test and main's four of `730c041` (test_exam_job.py 3,
test_exam_workflow.py 1). read-2a's "arm R, kept dry run" passes on the
merge (main changed harness/binding.py in `27580f6`). The check "stated
design" gives on the merge the one warning it gave on `ace9ca7`: the 72
subjects of Xan_Hi with two dose levels (54, 81).

Runs stopped before they started, so no log:

- catalog-4c, read-2a and read-2b on `51e676b`: queued after the merge of
  main `27580f6`; once the second pass's fixes were to change code, the
  chain was stopped by its process ID, checked first (its command, its
  folder, its parents, no lock held); the gate catalog-4c was still
  waiting for a slot, and `python -m specfirst.resources cancel
  "clean-clone catalog-4c"` found it had ended.
- The same three on `5f3ae12`: still waiting for a slot when main moved to
  `730c041`; stopped the same way and run on `6ebfb98` instead, which
  holds `5f3ae12`.

No gate failed.

Not run again, one line each:

- read-1a, std-2b, std-3 and std-2d, on `6ebfb98`: main's files of
  `27580f6` and `730c041` reach none of their checks, and since `ace9ca7`
  the part changed only the total of the report line "guessed an
  ambiguous reading" (it differs only for gold `asked` that cites a study
  document, which no kit of the repository holds, the pilot's three gold
  asks citing none, and no generator writes), the stage-T paragraph
  and tests; their unit tests ran in catalog-4c's rerun (3835 passed).
  The stage-T paragraph is rendered by read-2a and read-2b, and by the
  check "pilot tests" of read-1a, read-1b and read-1c
  (tests/score/test_score_pilot.py, marked `evidence`, so not in the
  unit suite), which builds the pilot's task at stage T and holds the
  folder's files to the allow list, not TASK.md's words; the text is
  held by test_task_flags.py and test_harness_pilot.py, which ran in the
  rerun, and the check itself passes on the tree of `6ebfb98` (4
  passed, section "The tests").
- Main's gates read-3a, read-2c, read-1d, read-1e, exam-1 and exam-2: the
  part's code reaches none of their checks: the new report line needs
  gold `asked` that cites a study document, which no generated kit has;
  the stage-T paragraph only at stage T, which none of their checks
  renders; no generated kit has a record `design`. read-3a's reruns ran
  read-3a, read-2c, read-1d and exam-2 on `aa5c4f0` (main's src/ and
  tests/ of `27580f6`), and exam-testonly ran exam-2 on `c911b6f`
  (those of `730c041`); read-1e and exam-1 last ran on clean clones of
  `e868083`, 36 commits before `730c041`.
- The gates that check the pilot's kit (issue-43, issue-39, real-1 to
  real-6, std-2a, read-1b, read-1c): kit.yaml's new key `design` is read
  only by `kitdesign.parse`, which runs wherever the kit loads, so in
  each of the seven, and by the readers of `Kit.design` (`pilot_arms` in
  gen.separate and edit.rebuild), which those gates call only through
  std-2b, std-3 and std-2d; the pilot's task folder copies the features
  alone, and nothing binds the pilot's kit.yaml by its bytes (section
  "The pilot's record"). read-1b and read-1c render the stage-T
  paragraph in "pilot tests", as read-1a does (the first line).

docs/state/std.md's line "Gates on clean clones" names these ten.

## The fix of the zero-dose control (before the freeze)

On 2026-12-14, before the freeze of version 4, the base session reported
a defect: `trt.start.source/first_ex_with_dose` and the three
alternatives of `trt.end.source` that take the records with a dose
(last_ex_end_date, last_ex_start_date, ds_date_when_ex_missing) kept a
record with EXDOSE 0 only when `EX.EXTRT LIKE '%PLACEBO%'`, and yamaa's
LIKE keeps the case. A placebo arm whose EXTRT reads Placebo, Vehicle or
a coded name got no TRTSDT, so SAFFL N, and its column left the tables,
while the build said nothing. catalog@3, frozen, has the same filter.
The owner's answer, through the base session: "Fix in v4, then freeze
(Recommended)"; the fix the base session approved for the owner: "The
three spellings, OR no exposure record with a dose above zero."
standard/BACKLOG.yaml `i24.placebo-any-name` (issue #24 and issue #60,
the defect's own issue, posted on the owner's approval of its text; the
id stays; the base session closes #60 once this fix and catalog-4d's
warning for a planned arm without subjects in a set are both on main),
SME-130, per recommendation, pending
SME review (options A, this fix; B, dosed from the design's control arm,
in catalog-4d or later; C, the upper-case PLACEBO of catalog@3).

### The rule

An exposure record has a dose when EXDOSE is above zero; when EXDOSE is
zero and EXTRT names placebo, written PLACEBO, Placebo or placebo; or
when EXDOSE is zero and no exposure record of the subject has a dose
above zero. yamaa 0.7.0 has no UPPER, LOWER or ILIKE in an expression
(its functions: ABS, CEIL, FLOOR, TRUNC, SQRT, POWER, EXP, LN, LOG10,
NORM_CDF, NORM_INV, MOD, NULLIF, STR_CONTAINS), hence three spellings.

- The templates (standard/catalog@4/templates/trt.start.source.yaml and
  trt.end.source.yaml): each of the four alternatives takes the
  subject's largest dose (`_TRTSDOSE`, `_TRTEDOSE`: MAX(EXDOSE) over the
  records with one); each candidate date (complete, and with a known
  month, which trt.date.imputation reads) is the earliest or latest of
  the records with a dose above zero or named placebo (suffix D), or,
  when the largest dose is zero, of the records with EXDOSE 0 (suffix
  Z); a case picks. A subject with no EX record, or with EXDOSE missing
  on every record, has no largest dose and takes the D candidate, which
  is missing, as before.
- The entries: the definition of first_ex_with_dose and the notes of
  trt.end.source state the rule and its two gaps; STANDARD.md of
  open-default@4 rendered again (its two "Meaning" lines).
- migration.yaml: six lines `changed`, backlog i24.placebo-any-name:
  first_ex_with_dose and the five alternatives of trt.end.source, two of
  them (last_ex_record_end, last_ex_record_end_else_disposition) through
  the entry's notes only, which the meaning hash covers. The gate check
  "migration" now counts 10 alternatives changed in meaning and 17 lines.
- The reading notes (knowledge/trt.start.source.md, trt.end.source.md)
  are unchanged: their trap "a placebo record with a dose of zero still
  has a dose" stays right.
- catalog@3 is unchanged (frozen). The BACKLOG record carries the note
  for its users: a study whose zero-dose control is not written PLACEBO
  in EXTRT gets no treatment start for that arm under first_ex_with_dose
  and the end alternatives with a dose; first_ex_record with
  last_ex_record_end, dm_rfxstdtc or a custom record avoid the drop.

Two known gaps, held by named tests and not refused:

1. A zero-dose control that EXTRT does not name placebo, in a subject
   who also has a record with a dose above zero (a crossover or a
   double-dummy design), takes no part.
2. A subject of an active arm whose every exposure record has EXDOSE 0
   counts as dosed. That is right for a placebo arm and wrong in a study
   that writes a dose not given as EXDOSE 0 in EX rather than leaving it
   out (SDTMIG v3.4 puts such a dose in EC with ECOCCUR = N; not every
   study does).

### Tests first (R5)

tests/unit/test_catalog4_zero_dose.py builds the house's ADSL of
catalog@4 on the tiny study (specfirst.compile.tiny) with EX changed: S2,
the placebo subject, under six names (PLACEBO, Placebo, placebo,
Vehicle, SALINE, CTRL-0); each end alternative with a dose; the dates
with a known month (first_day_of_month); zero-dose records of a dosed
subject before the first dose and after the last (still no dose); a
placebo record of a dosed subject in each spelling (a dose); and the two
gaps, by name (`test_known_gap_a_control_not_named_placebo_beside_a_dose_takes_no_part`,
`test_known_gap_an_active_subject_with_only_zero_doses_counts_as_dosed`).
On the templates of `2062292`, before the fix:

```text
$ pytest tests/unit/test_catalog4_zero_dose.py -q
FAILED tests/unit/test_catalog4_zero_dose.py::test_a_zero_dose_control_counts_under_any_name[Placebo]
FAILED tests/unit/test_catalog4_zero_dose.py::test_a_zero_dose_control_counts_under_any_name[placebo]
FAILED tests/unit/test_catalog4_zero_dose.py::test_a_zero_dose_control_counts_under_any_name[Vehicle]
FAILED tests/unit/test_catalog4_zero_dose.py::test_a_zero_dose_control_counts_under_any_name[SALINE]
FAILED tests/unit/test_catalog4_zero_dose.py::test_a_zero_dose_control_counts_under_any_name[CTRL-0]
FAILED tests/unit/test_catalog4_zero_dose.py::test_each_end_rule_with_a_dose_counts_it[last_ex_end_date-end0]
FAILED tests/unit/test_catalog4_zero_dose.py::test_each_end_rule_with_a_dose_counts_it[last_ex_start_date-end1]
FAILED tests/unit/test_catalog4_zero_dose.py::test_each_end_rule_with_a_dose_counts_it[ds_date_when_ex_missing-end2]
FAILED tests/unit/test_catalog4_zero_dose.py::test_the_dates_with_a_known_month_count_it_too
FAILED tests/unit/test_catalog4_zero_dose.py::test_a_placebo_record_of_a_dosed_subject_counts_in_each_spelling[Placebo]
FAILED tests/unit/test_catalog4_zero_dose.py::test_a_placebo_record_of_a_dosed_subject_counts_in_each_spelling[placebo]
FAILED tests/unit/test_catalog4_zero_dose.py::test_known_gap_an_active_subject_with_only_zero_doses_counts_as_dosed
12 failed, 5 passed in 15.19s
```

The five that passed hold what the fix keeps: the house's rules, the
upper-case PLACEBO, the zero-dose records of a dosed subject, and gap 1.
S2 under Placebo showed `(None, None, 'N')` for TRTSDT, TRTEDT and SAFFL.
After the fix:

```text
$ pytest tests/unit/test_catalog4_zero_dose.py -q
17 passed in 16.29s
```

### The pilot check

Old and new filters give the same dates for every subject of the CDISC
pilot. The script below compiles the house's vector of catalog@4 with
first_ex_with_dose, each end alternative with a dose and both rules of
trt.date.imputation, runs ADSL with yamaa on the pilot's SDTM (kit
cdiscpilot01's source p7, copied from the fetch cache to /tmp; nothing
is written into the cache), once with the standard of `2062292` (before
the fix; `git archive 2062292 standard`, extracted to a folder) and once
with the worktree's, and compares TRTSDT, TRTSDTM, TRTEDT and SAFFL
subject by subject. It ran as `python zd_pilot.py <checkout> <old
standard folder>` under `. scripts/env.sh`:

```python
import os, shutil, sys
from collections import Counter
from pathlib import Path
import pyarrow.parquet as pq
from specfirst.compile import checks
from specfirst.compile import house as house_module
from specfirst.compile.compiler import compile_decisions, relative_reference

new_root, old_root = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
work = Path("/tmp/zd_pilot")
shutil.rmtree(work, ignore_errors=True)
sdtm = work / "sdtm"
sdtm.mkdir(parents=True)
cache = Path(os.environ["SPECFIRST_CACHE"]) / "p7" / "cdiscpilot01" / "data" / "sdtm"
for path in sorted(cache.glob("*.parquet")):
    shutil.copyfile(path, sdtm / path.name)
columns = {p.stem: pq.read_schema(p).names for p in sdtm.glob("*.parquet")}
ex = pq.read_table(sdtm / "ex.parquet").to_pylist()
by_subject = {}
for row in ex:
    by_subject.setdefault(row["USUBJID"], []).append(row)
print(f"pilot EX: {len(ex)} records of {len(by_subject)} subjects")
print("EXTRT by dose:", dict(sorted(Counter(
    (row["EXTRT"], "zero" if row["EXDOSE"] == 0 else "above zero" if (row["EXDOSE"] or 0) > 0
     else "missing") for row in ex).items())))
only_zero = [s for s, rows in by_subject.items()
             if all(r["EXDOSE"] == 0 for r in rows if r["EXDOSE"] is not None)]
mixed = [s for s, rows in by_subject.items()
         if any((r["EXDOSE"] or 0) > 0 for r in rows) and any(r["EXDOSE"] == 0 for r in rows)]
print(f"subjects whose records all have EXDOSE 0: {len(only_zero)}; with EXDOSE 0 beside a "
      f"dose above zero: {len(mixed)}")

def adsl(root, tag, end, imputation):
    catalog, house = house_module.load_pair(root, "catalog@4", "open-default@4")
    values = {"trt.start.source": "first_ex_with_dose", "trt.end.source": end,
              "trt.date.imputation": imputation}
    records = [{**r, "value": {"rule": values[r["id"]]}} if r["id"] in values else r
               for r in checks.base_vector(catalog, house)]
    folder = work / f"{tag}-{end}-{imputation}"
    compiled = compile_decisions(
        catalog, house, records, relative_reference(house.directory, folder / "spec" / "adam"),
        sdtm_dir=os.path.relpath(sdtm, folder / "spec" / "adam"),
        adam_dir=os.path.relpath(folder / "adam", folder / "spec" / "adam"),
        sdtm=columns, allow_proposed=True)
    compiled.write(folder / "spec")
    (folder / "adam").mkdir()
    problems = checks.yamaa_run(folder / "spec" / "adam" / "adsl.yaml")
    if problems:
        raise SystemExit(f"{tag} {end} {imputation}: {problems[:3]}")
    return {r["USUBJID"]: r for r in pq.read_table(folder / "adam" / "adsl.parquet").to_pylist()}

WATCHED = ("TRTSDT", "TRTSDTM", "TRTEDT", "SAFFL")
failed = 0
for end in ("last_ex_end_date", "last_ex_start_date", "ds_date_when_ex_missing"):
    for imputation in ("not_completed", "first_day_of_month"):
        old, new = adsl(old_root, "old", end, imputation), adsl(new_root, "new", end, imputation)
        differ = [s for s in sorted(set(old) | set(new))
                  if s not in old or s not in new
                  or any(old[s].get(c) != new[s].get(c) for c in WATCHED)]
        dated = sum(1 for r in new.values() if r.get("TRTSDT") is not None)
        safe = sum(1 for r in new.values() if r.get("SAFFL") == "Y")
        print(f"{end}, {imputation}: {len(new)} subjects in ADSL, {dated} with TRTSDT, "
              f"{safe} with SAFFL Y; subjects whose {', '.join(WATCHED)} differ: {len(differ)}")
        failed += len(differ)
print("SAME for every subject" if failed == 0 else f"DIFFERENT: {failed}")
sys.exit(0 if failed == 0 else 1)
```

```text
$ python zd_pilot.py <checkout> <the standard of 2062292>
pilot EX: 591 records of 254 subjects
EXTRT by dose: {('PLACEBO', 'zero'): 226, ('XANOMELINE', 'above zero'): 365}
subjects whose records all have EXDOSE 0: 86; with EXDOSE 0 beside a dose above zero: 0
last_ex_end_date, not_completed: 306 subjects in ADSL, 254 with TRTSDT, 254 with SAFFL Y; subjects whose TRTSDT, TRTSDTM, TRTEDT, SAFFL differ: 0
last_ex_end_date, first_day_of_month: 306 subjects in ADSL, 254 with TRTSDT, 254 with SAFFL Y; subjects whose TRTSDT, TRTSDTM, TRTEDT, SAFFL differ: 0
last_ex_start_date, not_completed: 306 subjects in ADSL, 254 with TRTSDT, 254 with SAFFL Y; subjects whose TRTSDT, TRTSDTM, TRTEDT, SAFFL differ: 0
last_ex_start_date, first_day_of_month: 306 subjects in ADSL, 254 with TRTSDT, 254 with SAFFL Y; subjects whose TRTSDT, TRTSDTM, TRTEDT, SAFFL differ: 0
ds_date_when_ex_missing, not_completed: 306 subjects in ADSL, 254 with TRTSDT, 254 with SAFFL Y; subjects whose TRTSDT, TRTSDTM, TRTEDT, SAFFL differ: 0
ds_date_when_ex_missing, first_day_of_month: 306 subjects in ADSL, 254 with TRTSDT, 254 with SAFFL Y; subjects whose TRTSDT, TRTSDTM, TRTEDT, SAFFL differ: 0
SAME for every subject
== exit 0
```

The pilot's 86 placebo subjects have only records PLACEBO with EXDOSE 0,
and no subject has EXDOSE 0 beside a dose above zero, so the two rules
take the same records. The pilot's own build is on catalog@3 and
open-default@3 (the default pair; no kit names version 4 before
catalog-4d), so no byte of it changes either.

### Where else the rule is written

The generator's reference and its probe finders state the rule of
catalog@3 (`with_dose` in src/specfirst/gen/reference.py and
src/specfirst/gen/present.py: EXDOSE above zero, or zero with an EXTRT
that contains PLACEBO). On every generated study the two rules agree:
the generator writes PLACEBO for a placebo (`sdtm.treatment_name`), and
its probes give EXDOSE 0 to an active subject only beside records with a
dose (zero_dose_record_before_first_dose,
undosed_record_after_last_dose) or as a record PLACEBO
(first_exposure_other_treatment, whose first record is the placebo with
EXDOSE 0: a dose under both rules), and give a never-dosed subject no EX
record. When catalog-4d moves the slice to version 4 the two functions
should name the rule of catalog@4, or say why they need not; that is
left to catalog-4d and named here. No code changes in this fix.

Lesson 232 asks, before a freeze, for each text match of a template read
for case. On the tree of the fix, `grep -rn "LIKE '%[A-Z]"
standard/catalog@4/templates standard/houses/open-default@4` finds,
besides the fixed EXTRT filters, one match of a value no terminology
controls: `VISIT NOT LIKE '%UNSCHED%'`, the flag `_SCHED` of the house's
ADVS (fixed rule unscheduled_visit of bds.unscheduled.use), in
open-default@3 and open-default@4. In adam/advs.yaml it stands behind
`_VISITDY IS NOT NULL` (SDTMIG gives an unscheduled visit no planned
study day), so the text decides only in the layer for an SDTM without
VISITDY (adam/advs-without-visitdy.yaml), where a visit written
"Unscheduled" would count as scheduled. Not changed here: the base
session's answer, known, not changed in version 4, with BACKLOG
`i60.visit-unsched-case` for open-default@5. A wider search, for every
text compared in a template,
`grep -rn -E "LIKE '[^']*[A-Za-z][^']*'|= '[A-Z][A-Za-z ]+'"
standard/catalog@4/templates standard/houses/open-default@4/adam`
(leaving out the EXTRT filters and the date shapes `'____...'`), finds
besides it only comparisons with values of CDISC controlled terminology
(DSCAT, DSDECOD, ARMNRS: DISPOSITION EVENT, SCREEN FAILURE, RANDOMIZED,
COMPLETED, DISCONTINUED), written in capitals, and with working values
the specs themselves write (`_ROWKIND = 'COLLECTED'`, `'EOT'`). Lesson
232 names the wider search (review pass 4, U6).

### The checks of the fix

On the worktree of the fix, under WSL after `. scripts/env.sh` (the
heavy gate runs on the freeze commit, which contains the fix: section
"The gate on the freeze"):

```text
$ specfirst house --write --house open-default@4
house standard open-default@4: 59 defaults, 4 decisions without a default, 3 parent specs, 4 table families
house standard: 0 problems
$ make lint
All checks passed!
$ make ascii
ASCII check: 2082 files checked, 0 with non-ASCII bytes
$ python - <<'PY'   # the checks of specfirst.compile.gate, output cut to version 4's lines
from pathlib import Path
from specfirst.compile import gate as g
r, p = Path("."), ("catalog@4", "open-default@4")
g.frozen_check(r, print); g.migration_check(r, print, p, "catalog@3"); g.backlog_check(r, print)
g.defaults_check(r, print, p); g.templates_check(r, print, p)
PY
catalog@4: draft, tree bd3587a538e8f2bc2662d5c105f1621ea44beb93
open-default@4: draft, tree b0188f16a64e68aa9780b572182b993d2c400c7f
default pair: catalog@3, open-default@3; 7 labels named by the kits of the repository
frozen versions: 0 problems
catalog@3 to catalog@4: 105 and 110 alternatives; 5 added, 0 removed, 10 changed in meaning; units 1 added, 0 removed; 17 lines in migration.yaml
migration: 0 problems
standard/BACKLOG.yaml: 197 records for 39 issues; 75 open, 20 accepted, 75 done, 27 waits
backlog: 0 problems
defaults: 0 problems
templates: 0 problems
$ specfirst catalog --catalog catalog@4 --house open-default@4
structural probes separate for any data: 0 problems
phrasings and reading notes: 0 problems
parameters set and read: 0 problems
$ specfirst catalog --catalog catalog@4 --roundtrip --house open-default@4
286 statements rendered and parsed back, for 152 alternatives (entry, unit and alternative)
round trip decisions to statements to decisions: 0 problems
document round trip on 64 decisions: 0 problems
$ specfirst catalog --catalog catalog@4 --yamaa --run --house open-default@4
60 distinct sets of ADaM specs, 180 entry specs checked by yamaa (each with its house parent and one fragment per decision)
yamaa check: 0 problems
60 distinct sets of ADaM specs, 180 datasets built by yamaa on the tiny study of specfirst.compile.tiny (4 subjects; this shows that the specs run, not that their values are right)
yamaa run: 0 problems
$ specfirst status --review
review list: items from the data 5 (provisional defaults 4, provisional rules 1, records nobody confirmed 0); with a point of docs/state/sme-review.md: 5
review list: 0 problems
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q
compared 370 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 16.26s
$ pytest tests/unit/test_catalog4_zero_dose.py tests/unit/test_catalog4.py tests/unit/test_catalog4_on_tiny.py tests/unit/test_alternatives_on_tiny.py tests/unit/test_layout_catalog4.py tests/unit/test_compile.py tests/unit/test_versions.py tests/defects/test_versions_checkers.py tests/unit/test_reviewlist.py tests/unit/test_unconfirmed.py tests/unit/test_pending.py tests/unit/test_kit_design.py tests/unit/test_units.py -q
FAILED tests/unit/test_catalog4.py::test_the_migration_from_version_3_is_complete
1 failed, 331 passed in 744.78s (0:12:24)
```

The one failure was the test that pins the set of alternatives changed
in meaning from catalog@3: it now names the six of the fix. After that,
and after "issue #60" was added beside #24 (the definition, the notes of
trt.end.source, the BACKLOG record), the second run below; its trees are
those of the fix commit (the first run's are from before "issue #60"):

```text
$ specfirst house --write --house open-default@4
house standard open-default@4: 59 defaults, 4 decisions without a default, 3 parent specs, 4 table families
house standard: 0 problems
$ make lint
All checks passed!
$ make ascii
ASCII check: 2082 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 232 rows, numbered 1 to 232, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python - <<'PY'   # the checks of specfirst.compile.gate, output cut to version 4's lines
from pathlib import Path
from specfirst.compile import gate as g
r, p = Path("."), ("catalog@4", "open-default@4")
g.frozen_check(r, print); g.migration_check(r, print, p, "catalog@3"); g.backlog_check(r, print)
g.defaults_check(r, print, p); g.templates_check(r, print, p)
PY
catalog@4: draft, tree 40a51ffa6b3e3cb6749fc9368d014be3e357738f
open-default@4: draft, tree f937b64e9fa16da38b7f815062e932361dac9f94
frozen versions: 0 problems
catalog@3 to catalog@4: 105 and 110 alternatives; 5 added, 0 removed, 10 changed in meaning; units 1 added, 0 removed; 17 lines in migration.yaml
migration: 0 problems
backlog: 0 problems
open-default@4 for catalog@4: 64 questions (entry and unit), 59 defaults, 1 by design, 4 stated as none
defaults: 0 problems
catalog@4 and open-default@4: every directive of the compile and house templates read whole; directives $get, $if, $for, $dict, $pick, $concat, $fn
templates: 0 problems
$ specfirst house --house open-default@4
house standard: 0 problems
$ specfirst catalog --catalog catalog@4 --house open-default@4
structural probes separate for any data: 0 problems
phrasings and reading notes: 0 problems
parameters set and read: 0 problems
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q
compared 370 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 10.30s
$ pytest tests/unit/test_catalog4.py tests/unit/test_catalog4_zero_dose.py tests/unit/test_versions.py tests/defects/test_versions_checkers.py -q
120 passed in 187.83s (0:03:07)
```

## The freeze of version 4

ADR-029, decision 9: the parts catalog-4a to catalog-4c end with their
gates on clean clones and a signed review; then the owner is asked to
freeze version 4. All three merged into main (`a9f80b1`, `e28212b`,
`57442fe`). The catalog4 session sent the base session a readiness note
(what is frozen, the commit and its checks, the known risks, the
recommendation: freeze now), which the base session put to the owner in
full. The owner's answers (2026-12-14, in the question dialog, through
the base session): "Freeze now (Recommended)", then, for the defect of
the zero-dose control, "Fix in v4, then freeze (Recommended)". ADR-029
records both ("The fix of the zero-dose control" and "The freeze of
2026-12-14").

On track/catalog4, in one slot of the merge queue:

1. `2062292` merges main at `9c0066e`: `27b8869` (gen-1b and gen-2c:
   lessons 226 to 231, the A5 idiom of tests/pilot, gen's m1 writer,
   `count.records` in the method registry, ADR-048's amendment) and the
   base session's #37 on top (`c6bd75b`: the four dev kits of ADR-016
   marked seen in kits/seen.yaml). Its message names `27b8869` only
   (review pass 4, U2). No file changed on both
   sides, and none of the two folders: they are as catalog-4b merged
   them in `e28212b` (`git diff e28212b 2062292 --
   standard/catalog@4 standard/houses/open-default@4` is empty).
2. `d058f44`, the fix of the zero-dose control (the section before
   this one): the only change of the two folders' content since
   `e28212b` (`git diff e28212b d058f44 --stat -- standard/catalog@4
   standard/houses/open-default@4`: the two entries, the two templates,
   migration.yaml, STANDARD.md). Trees before the marks:
   `40a51ffa6b3e3cb6749fc9368d014be3e357738f` and
   `f937b64e9fa16da38b7f815062e932361dac9f94`.
3. The freeze commit.

The freeze commit changes:

- standard/versions.yaml: `catalog@4` and `open-default@4` frozen on
  2026-12-14, with the owner's answer and their trees
  (`catalog@4` `9cd2f65796657b5cb0be438b3494faf0002aaae2`, `open-default@4` `3391e89a46dc9e0c3174c4784a57de520e730f7b`); `versions.PINNED`
  holds the same two; the comment of `FOURTH` in specfirst.compile.gate
  says frozen.
- Only the marks of the two folders: the catalog's README and the comment
  of its catalog.yaml say frozen; so does the house's README; the house's
  change log in house.yaml takes the date; STANDARD.md is rendered again
  ("Status: frozen on 2026-12-14.", the change log's date). `specfirst
  house --write` refuses a frozen version (ADR-020), so the commit
  renders it with `house.standards_document` once versions.yaml says
  frozen, which is the text `house --write` writes. Two lines of the
  catalog's README changed beyond a mark: the schema of the entries is
  `catalog-entry.v2`, as catalog.yaml says (`entry_schema`), where the
  README named version 1 (copied from version 3), and the gate of its
  checks is catalog-4c, in place of catalog-4a. No entry, template,
  phrasing, reading note, probe, source, default, parent spec or layout
  changed in this commit.
- The two trees from both sides: specfirst's `versions.tree_hash` of each
  folder and git's `git write-tree --prefix=<folder>/` of the staged
  folders give the same two hashes.
- standard/BACKLOG.yaml: the 20 records accepted for `catalog@4` and
  `open-default@4` are done, the 19 of catalog-4a to catalog-4c and
  `i24.placebo-any-name` of the fix (test_versions.py holds that an
  accepted record names a draft version); the comment above the
  candidates of version 3's freeze says that version 4 took none of
  them, and the two reasons that said "a candidate for catalog@4" say "a
  candidate for a version after catalog@4".
- Tests: test_versions.py holds the trees and pins of version 4 and its
  marks (`test_version_4_says_it_is_frozen`); seven docstrings and
  comments of the tests that called version 4 a draft say version 4
  (three more, in gates.py and test_gates.py, after review pass 4, U7).
- ADR-029 records the answer; this report, the state (docs/state/std.md)
  record the freeze.

The known risks, as the readiness note gave them, and the fix's: the open
records that wait for a version after this one (`i17.eot-visit-number`,
`i17.visit-subset`, `i17.basetype-agegr1n`, `i38.cut-repeat-rule`,
`i34.per-comparison`, what the catalog lacks by real-6); the two known
gaps of the zero-dose control and the case of `VISIT NOT LIKE
'%UNSCHED%'` in the house's ADVS without VISITDY (the section before:
known, not changed in version 4; BACKLOG `i60.visit-unsched-case`, a
candidate for open-default@5, under issue #60, the same class of defect);
version 4's domain points SME-60 to SME-74 and SME-130 stay pending SME
review. The slice has never built on version 4: catalog-4d does that,
and a fault of the content it finds is fixed in code, as std-2c2 fixed
`relative_to_data` for version 3 (`i23.relative-decimals`), or waits for
a version after this one. None of catalog-4d's planned changes touches
the two folders (the readiness note; ADR-030, decision 7); the warning
for a planned arm without subjects in a set, approved with the fix, is
code of the build. The base session's words, for the owner, in its
message of 2026-12-14 that approved the fix: "The 0-subject arm warning
in catalog-4d, as you wrote it: a warning, and a problem under --strict
when the arm has subjects in ADSL but none in the set. Approved." (review
pass 4, U12: the repository had no other trace of it than ADR-029 and
docs/state/std.md). The same message approved `i24.placebo-any-name`
under #24 and the block SME-130 to SME-139; a later one named issue #60.

No tag is made here: after the merge of the freeze the base session puts
the tags `catalog@4` and `open-default@4` to the owner.

## After review pass 4 (before the merge)

Review pass 4 (docs/reports/catalog-4c.review.md, "Fourth pass") signed
the fix `d058f44` and the freeze `4237f9a` on two conditions: the gate
(its question 6) and its findings U1 to U5 fixed in a later commit that
touches neither frozen folder. This commit, on top of `4237f9a`, changes
no file in standard/catalog@4 or standard/houses/open-default@4 (the
frozen check below holds both trees).

- U1 (tests first): the fix's tests covered the spellings Placebo and
  placebo in one candidate only. Now
  `test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling`
  (18 cases: three spellings, three end rules with a dose, two rules of
  trt.date.imputation) adds two placebo records beside S1's doses, one
  before its first dose and one after its last, with complete dates
  under not_completed and dates with a known month only under
  first_day_of_month, so each of the eight candidates of suffix D
  decides one asserted date; and
  `test_the_dates_with_a_known_month_count_it_too` runs for each end
  rule with a dose, so each candidate of suffix Z with a known month
  decides one. R5 below: each of twelve candidates planted wrong, one at
  a time, fails the tests that read it and no other.
- U2: the merge `2062292` took main at `9c0066e` (`27b8869` and the base
  session's #37): the freeze section and docs/state/std.md say so.
- U3: the BACKLOG note for users of catalog@3 names, for the start,
  first_ex_record or dm_rfxstdtc and, for the end, last_ex_record_end or
  last_ex_record_end_else_disposition, and says that dm_rfxstdtc beside
  an end rule with a dose gives such an arm no TRTEDT, or the disposition
  date under ds_date_when_ex_missing, without a word (catalog@3's
  trt.end.source: `when: "_TRTSDTC IS NOT NULL"` then `_EOSDTC`).
- U4: SME-130's sources: the admiral vignette the entry cites backs
  option C; no public source states option A's extension, which is the
  recommendation itself; SDTMIG's EX and EC, named for the second gap,
  are not among the entry's sources (it cites SDTMIG for DM.RFXSTDTC
  only), and the frozen entry keeps that.
- U5: CLAUDE.md (Gotchas) still calls `catalog@4` and `open-default@4` a
  draft and catalog-4a the gate of "the draft version 4". A track session
  does not edit CLAUDE.md: sent to the base session with the merge note.
- The notes: U6, the report shows the wider search behind "the other
  matches", and lesson 232 names it; U7, three wordings that called
  version 4 a draft (src/specfirst/gates.py twice, tests/unit/test_gates.py)
  now say what catalog-4a built, and the freeze section counts seven
  docstrings and comments, not five; U8, the probe
  first_exposure_other_treatment is named; U10, i17.visit-subset waits
  for "a version after catalog@4"; U12, the base session's words that
  approved catalog-4d's warning are quoted in the freeze section; U13,
  the checks of specfirst.compile.gate are shown as a command that runs;
  U15, i42.planned-arms says that its build part waits for catalog-4d.
  Left as they are: U9 (the frozen texts say "and tagged" before the
  owner's tag, as version 3's did; frozen); U11 (SME-60 to SME-74 say
  catalog@4 is a draft: the base session keeps that list; SME-130 now
  says frozen); U14 (main is at `cbe417c` now, which changes Python
  files: the A5 test of tests/pilot belongs on the merge into main,
  lesson 231; for the base session's merge).

### R5 of the tests of U1

The tests on the worktree, then each candidate planted wrong in a copy
of standard/ under /tmp (the spellings Placebo and placebo taken out of
a candidate of suffix D; `EX.EXDOSE = 0` made `EX.EXDOSE = -1` in a
candidate of suffix Z with a known month), the test file run on each
copy with SPECFIRST_ROOT naming it (the worktree is not changed; script
`zd_plant.py`, in the session's scratch folder, below):

```text
$ pytest tests/unit/test_catalog4_zero_dose.py -q
37 passed in 41.10s
$ python zd_plant.py <checkout>
plant  1: first_ex_with_dose/_TRTSDTCD: "OR EX.EXTRT LIKE '%Placebo%' OR EX.EXTRT LIKE '%placebo%'" -> '': 8 failed, 29 passed in 12.00s
    FAILED test_a_placebo_record_of_a_dosed_subject_counts_in_each_spelling[Placebo]
    FAILED test_a_placebo_record_of_a_dosed_subject_counts_in_each_spelling[placebo]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-ds_date_when_ex_missing-not_completed]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-last_ex_end_date-not_completed]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-last_ex_start_date-not_completed]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-ds_date_when_ex_missing-not_completed]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-last_ex_end_date-not_completed]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-last_ex_start_date-not_completed]
plant  2: first_ex_with_dose/_TRTSDTCMD: "OR EX.EXTRT LIKE '%Placebo%' OR EX.EXTRT LIKE '%placebo%'" -> '': 6 failed, 31 passed in 11.84s
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-ds_date_when_ex_missing-first_day_of_month]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-last_ex_end_date-first_day_of_month]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-last_ex_start_date-first_day_of_month]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-ds_date_when_ex_missing-first_day_of_month]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-last_ex_end_date-first_day_of_month]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-last_ex_start_date-first_day_of_month]
plant  3: last_ex_end_date/_TRTEDTCD: "OR EX.EXTRT LIKE '%Placebo%' OR EX.EXTRT LIKE '%placebo%'" -> '': 2 failed, 35 passed in 10.88s
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-last_ex_end_date-not_completed]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-last_ex_end_date-not_completed]
plant  4: last_ex_end_date/_TRTEDTCMD: "OR EX.EXTRT LIKE '%Placebo%' OR EX.EXTRT LIKE '%placebo%'" -> '': 2 failed, 35 passed in 9.47s
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-last_ex_end_date-first_day_of_month]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-last_ex_end_date-first_day_of_month]
plant  5: last_ex_start_date/_TRTEDTCD: "OR EX.EXTRT LIKE '%Placebo%' OR EX.EXTRT LIKE '%placebo%'" -> '': 2 failed, 35 passed in 10.23s
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-last_ex_start_date-not_completed]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-last_ex_start_date-not_completed]
plant  6: last_ex_start_date/_TRTEDTCMD: "OR EX.EXTRT LIKE '%Placebo%' OR EX.EXTRT LIKE '%placebo%'" -> '': 2 failed, 35 passed in 11.12s
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-last_ex_start_date-first_day_of_month]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-last_ex_start_date-first_day_of_month]
plant  7: ds_date_when_ex_missing/_EXENDMAXD: "OR EX.EXTRT LIKE '%Placebo%' OR EX.EXTRT LIKE '%placebo%'" -> '': 2 failed, 35 passed in 11.71s
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-ds_date_when_ex_missing-not_completed]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-ds_date_when_ex_missing-not_completed]
plant  8: ds_date_when_ex_missing/_EXENDMAXMD: "OR EX.EXTRT LIKE '%Placebo%' OR EX.EXTRT LIKE '%placebo%'" -> '': 2 failed, 35 passed in 11.42s
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[Placebo-ds_date_when_ex_missing-first_day_of_month]
    FAILED test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling[placebo-ds_date_when_ex_missing-first_day_of_month]
plant  9: first_ex_with_dose/_TRTSDTCMZ: 'EX.EXDOSE = 0 AND' -> 'EX.EXDOSE = -1 AND': 3 failed, 34 passed in 10.64s
    FAILED test_the_dates_with_a_known_month_count_it_too[ds_date_when_ex_missing-end2]
    FAILED test_the_dates_with_a_known_month_count_it_too[last_ex_end_date-end0]
    FAILED test_the_dates_with_a_known_month_count_it_too[last_ex_start_date-end1]
plant 10: last_ex_end_date/_TRTEDTCMZ: 'EX.EXDOSE = 0 AND' -> 'EX.EXDOSE = -1 AND': 1 failed, 36 passed in 9.22s
    FAILED test_the_dates_with_a_known_month_count_it_too[last_ex_end_date-end0]
plant 11: last_ex_start_date/_TRTEDTCMZ: 'EX.EXDOSE = 0 AND' -> 'EX.EXDOSE = -1 AND': 1 failed, 36 passed in 8.91s
    FAILED test_the_dates_with_a_known_month_count_it_too[last_ex_start_date-end1]
plant 12: ds_date_when_ex_missing/_EXENDMAXMZ: 'EX.EXDOSE = 0 AND' -> 'EX.EXDOSE = -1 AND': 1 failed, 36 passed in 11.87s
    FAILED test_the_dates_with_a_known_month_count_it_too[ds_date_when_ex_missing-end2]
```

```python
"""R5 for the tests of review U1: each candidate of the zero-dose fix planted wrong, one at a
time, in a copy of the worktree's standard/ under /tmp (SPECFIRST_ROOT points the tests'
root there); the tests of tests/unit/test_catalog4_zero_dose.py run on each copy, and the
script prints which tests fail. Nothing in the worktree changes."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

checkout = Path(sys.argv[1]).resolve()
work = Path("/tmp/zd_plant")
shutil.rmtree(work, ignore_errors=True)
SPELLINGS = " OR EX.EXTRT LIKE '%Placebo%' OR EX.EXTRT LIKE '%placebo%'"
START, END = "trt.start.source.yaml", "trt.end.source.yaml"
PLANTS = [  # (file, alternative, column, text, planted text)
    (START, "first_ex_with_dose", "_TRTSDTCD", SPELLINGS, ""),
    (START, "first_ex_with_dose", "_TRTSDTCMD", SPELLINGS, ""),
    (END, "last_ex_end_date", "_TRTEDTCD", SPELLINGS, ""),
    (END, "last_ex_end_date", "_TRTEDTCMD", SPELLINGS, ""),
    (END, "last_ex_start_date", "_TRTEDTCD", SPELLINGS, ""),
    (END, "last_ex_start_date", "_TRTEDTCMD", SPELLINGS, ""),
    (END, "ds_date_when_ex_missing", "_EXENDMAXD", SPELLINGS, ""),
    (END, "ds_date_when_ex_missing", "_EXENDMAXMD", SPELLINGS, ""),
    (START, "first_ex_with_dose", "_TRTSDTCMZ", "EX.EXDOSE = 0 AND", "EX.EXDOSE = -1 AND"),
    (END, "last_ex_end_date", "_TRTEDTCMZ", "EX.EXDOSE = 0 AND", "EX.EXDOSE = -1 AND"),
    (END, "last_ex_start_date", "_TRTEDTCMZ", "EX.EXDOSE = 0 AND", "EX.EXDOSE = -1 AND"),
    (END, "ds_date_when_ex_missing", "_EXENDMAXMZ", "EX.EXDOSE = 0 AND", "EX.EXDOSE = -1 AND"),
]


def plant(text: str, alternative: str, column: str, old: str, new: str) -> str:
    start = text.index(f"\n  {alternative}:\n")
    following = re.search(r"\n  [a-z_]+:\n", text[start + 1:])
    stop = start + 1 + following.start() if following else len(text)
    at = text.index(f"- name: {column}\n", start, stop)
    end = text.find("- name: ", at + 1, stop)
    end = stop if end < 0 else end
    block = text[at:end]
    assert block.count(old) == 1, (alternative, column, block)
    return text[:at] + block.replace(old, new) + text[end:]


for number, (name, alternative, column, old, new) in enumerate(PLANTS, 1):
    root = work / f"plant{number:02d}"
    shutil.copytree(checkout / "standard", root / "standard")
    path = root / "standard" / "catalog@4" / "templates" / name
    path.write_text(plant(path.read_text(encoding="ascii"), alternative, column, old, new),
                    encoding="ascii", newline="\n")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/unit/test_catalog4_zero_dose.py", "-q",
         "-p", "no:cacheprovider", "-rf", "--basetemp", str(work / f"tmp{number:02d}")],
        cwd=checkout, capture_output=True, text=True,
        env={**__import__("os").environ, "SPECFIRST_ROOT": str(root)})
    failed = sorted(line.split("::", 1)[1].split(" ")[0] for line in result.stdout.splitlines()
                    if line.startswith("FAILED "))
    summary = [line for line in result.stdout.splitlines() if " passed" in line or
               " failed" in line][-1:]
    print(f"plant {number:2d}: {alternative}/{column}: {old.strip()!r} -> {new.strip()!r}: "
          f"{summary[0] if summary else result.stdout[-300:]}")
    for test in failed:
        print(f"    FAILED {test}")
shutil.rmtree(work, ignore_errors=True)
```

### The checks of this commit

```text
$ make lint
All checks passed!
$ make ascii
ASCII check: 2082 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 232 rows, numbered 1 to 232, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -c 'from pathlib import Path; from specfirst.compile import gate as g; g.frozen_check(Path("."), print); g.backlog_check(Path("."), print)'
catalog@4: frozen 2026-12-14, tree 9cd2f65796657b5cb0be438b3494faf0002aaae2 (frozen as 9cd2f65796657b5cb0be438b3494faf0002aaae2)
open-default@4: frozen 2026-12-14, tree 3391e89a46dc9e0c3174c4784a57de520e730f7b (frozen as 3391e89a46dc9e0c3174c4784a57de520e730f7b)
frozen versions: 0 problems
standard/BACKLOG.yaml: 197 records for 39 issues; 75 open, 95 done, 27 waits
backlog: 0 problems
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q
compared 370 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 23.15s
$ pytest tests/unit/test_catalog4_zero_dose.py tests/unit/test_catalog4.py tests/unit/test_gates.py tests/unit/test_versions.py tests/defects/test_versions_checkers.py -q
174 passed in 234.88s (0:03:54)
```

## The gate on the freeze

The gate catalog-4c on a clean clone of the freeze commit `4237f9a`
(which contains the fix `d058f44`): a fresh clone, install and fetch,
the gate, the clone's build/gates/catalog-4c/ copied back and the clone
deleted (scripts/clean_clone_gate.sh, which takes its slot of the heavy
lock itself). Its log is docs/reports/catalog-4c.freeze.4237f9a.gate.log.

```text
$ bash scripts/clean_clone_gate.sh catalog-4c <repository> 4237f9addfbb21b2929b83c2d49738ee3f65761e
gate catalog-4c at commit 4237f9addfbb21b2929b83c2d49738ee3f65761e (clean)
-- PASS environment (0.8 s)
-- PASS pins (1.9 s)
-- PASS lint (0.2 s)
-- PASS unit tests (4822.6 s)
-- PASS frozen (0.3 s)
-- PASS catalog (1.8 s)
-- PASS public sources (0.1 s)
-- PASS round trip (0.7 s)
-- PASS yamaa check (28.1 s)
-- PASS yamaa run (16.7 s)
-- PASS ARS schema (1.5 s)
-- PASS house standard (1.0 s)
-- PASS migration (0.5 s)
-- PASS backlog (0.2 s)
-- PASS defaults (0.0 s)
-- PASS templates (0.3 s)
-- PASS review list (0.1 s)
-- PASS stated design (0.5 s)
-- PASS cache untouched (1.0 s)
-- PASS ASCII (0.1 s)
4212 passed, 109 deselected in 4820.44s (1:20:20)
catalog@4: frozen 2026-12-14, tree 9cd2f65796657b5cb0be438b3494faf0002aaae2 (frozen as 9cd2f65796657b5cb0be438b3494faf0002aaae2)
open-default@4: frozen 2026-12-14, tree 3391e89a46dc9e0c3174c4784a57de520e730f7b (frozen as 3391e89a46dc9e0c3174c4784a57de520e730f7b)
frozen versions: 0 problems
catalog@3 to catalog@4: 105 and 110 alternatives; 5 added, 0 removed, 10 changed in meaning; units 1 added, 0 removed; 17 lines in migration.yaml
GATE catalog-4c: PASS
```

The check "frozen" lists `catalog@4` and `open-default@4` as frozen on
2026-12-14 with the trees of standard/versions.yaml and
`versions.PINNED`; the check "migration" counts the 10 alternatives
changed in meaning and the 17 lines of the fix. The gate's unit tests
are those of the freeze commit (4212 passed); the tests of review pass 4
came after it, in `1b18016`, which changes neither frozen folder, and ran
there (section "After review pass 4": 174 passed, the planted copies).

The A5 test of tests/pilot (lesson 231: both commits change Python files
under tests/, the freeze also under src/), on the tree of the freeze
commit before it was committed, and again on `1b18016`:

```text
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q
compared 370 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 12.83s
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q   # on 1b18016
compared 370 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 23.15s
```

The same commit adds BACKLOG `i60.visit-unsched-case` (open, a
candidate for open-default@5, under issue #60) on the base session's
answer: the case of `VISIT NOT LIKE '%UNSCHED%'` is known, not changed
in version 4.

Review pass 4 signed the five commits after question 6 (its section
"Question 6 and the conditions"). Its new finding V1: lesson 232's search
found nothing when copied from the table, since the cell escaped its bar
(`\|`, a literal bar under `grep -E`). The lesson now gives two patterns
with `-e` and no bar; run on version 4 it finds 30 lines:

```text
$ grep -rn -E -e "LIKE '[^']*[A-Za-z][^']*'" -e "= '[A-Z][A-Za-z ]+'" standard/catalog@4/templates standard/houses/open-default@4/adam | wc -l
30
```
