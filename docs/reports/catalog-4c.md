# catalog-4c: the scoring of asks, population flags by meaning, the stated design (ADR-030)

Work package catalog-4 (track catalog4; issues #35, #36, #34 and #42),
its third part: ADR-030, decisions 4 to 6, and the parts of decision 8
that go with them. ADR-029 and ADR-030 were approved on 2026-12-07 by the
owner's standing answer, through the base session. The part starts from
main `e28212b` (catalog-4b merged), as the base session asked on
2026-12-12 ("4c next, as planned").

DRAFT: this report is written as the part goes; the sections marked
"to come" are not done yet.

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
house standard and `answers`).

- A value the candidate gives for such a decision without the ask is a
  value error, also when it equals gold: the rule of `study_input` that
  held already ("the gold value, but not asked: a guess").
- The reading score counts it apart: `DecisionScore.guessed`, listed by
  `Reading.guessed()`, with the note "a wording with more than one known
  reading, read without the ask: a guessed ambiguous reading". A house
  default that stands in for a record the candidate left out is no
  reading, so it guesses nothing (its value still fails, as before).
- `specfirst.score.report.reading_lines` prints one line after the asks,
  only when gold holds such a decision:

      guessed an ambiguous reading: 1 of 1 decisions stated in a wording with more than one known reading (a value without the ask): a.threshold (mod-x)

  No gold of version 3 or earlier holds one, and no kit plants one before
  part catalog-4d, so no score of today changes. The round record
  (`standard/schemas/round.schema.json`) does not take the count: a
  schema changes only through an ADR the owner approves.

The oracle's text of no answer names the three cases it answers (silence
without a default, a wording with more than one known reading, two
documents that disagree). It still begins "No answer.", which is all
`harness.binding` reads of it, and the four asks of read-2a's kept dry run
were all answered, so nothing it replays changes.

### Population flags by meaning (#42, item 6; ADR-030, decision 6)

At stage T, where the reader works on delivered ADaM (ADR-016), TASK.md
now says, after "Only the table decisions are asked here.":

    A table's analysis set is a population flag of ADSL. Match an analysis
    set to its flag by the flag's label first, then by the plan's
    definition of the set, never by the variable's name alone.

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

Nothing the kept dry run binds by bytes changed. Its TASK.md, rendered
from this checkout as `tasks.build` lists the knowledge (the core reader,
then the units in the task's order), has the SHA-256 the run recorded,
and so has every skill its task ships (`kept_taskmd.py` in the session's
scratchpad):

    $ python kept_taskmd.py
    TASK.md rendered (knowledge order core, then the units): d328664335ad, recorded d328664335ad: same
    knowledge/core-reader/SKILL.md: same
    knowledge/mod-ae-emergence/SKILL.md: same
    knowledge/mod-populations/SKILL.md: same
    knowledge/mod-treatment/SKILL.md: same
    knowledge/tfl-ae-summary/SKILL.md: same

The unit hashes of its record:

    $ specfirst unit current src/specfirst/harness/kept/R-task-65d0aae26078/run.json
    run R-task-65d0aae26078: mod-ae-emergence: current
    run R-task-65d0aae26078: mod-populations: current
    run R-task-65d0aae26078: mod-treatment: current
    run R-task-65d0aae26078: tfl-ae-summary: current
    run R-task-65d0aae26078: core: current
    run R-task-65d0aae26078: machine: not current (older code)

`machine` is the hash of src/specfirst/compile/ and src/specfirst/machine/
(`harness.units`), which this part does not touch; catalog-4a and 4b
changed compile/ (22 files differ between `f762bf2`, where the run was
made again, and `e28212b`). As ADR-031 says, "not current" is reported,
not failed.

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
  them. `specfirst.kit` refuses a record that breaks any of these, and
  keeps the rest as `Kit.design` (its features stay `Kit.features`).
- `kitdesign.check` holds a kit's SDTM to the record and warns: for a
  person it lists the subjects of a treatment of two arms (a treatment
  most of another arm's subjects take and few of their own), of exposure
  after the planned period of treatment (the elements of SE, their epoch
  from TA, compared in any case), of several dose levels in one subject,
  of an arm the design does not plan, a planned arm without subjects (a
  column with N = 0), and a dose or a unit that is not the record's. It
  changes nothing: the feature stays what the design states. The checks
  of two arms and of the period are not run for a design that states
  design.crossover.
- `separate.pilot_arms` takes the planned arms from a stated design when
  given one: the protocol's order, the record's dose, a planned arm
  without subjects kept; the texts that name an arm are the record's
  name, the ARM of its subjects and the treatment names no other arm's
  exposure has. The pilot's separation (`pilot_matrix`, `own_matrix`) and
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

To come: the pilot's record in kits/cdiscpilot01/kit.yaml, after refcheck
(#39) lands on main, which changes that file. Its citations, copied from
the public SAP (CDISCPILOT01), section 4 "Study design" and section 1.2:

    cites:
      - {doc: sap, anchor: "4", quote: "Patients with probable mild to moderate AD will be studied in a randomized, double-blind, parallel (3 arm), placebo-controlled trial of 26 weeks duration."}
      - {doc: sap, anchor: "1.2", quote: "The total doses being compared are therefore 0 (both patches placebo), 54mg (large patch active drug, small patch placebo), and 81mg (both patches active drug)."}
    arms: Pbo Placebo 0 mg; Xan_Lo Xanomeline Low Dose 54 mg; Xan_Hi Xanomeline High Dose 81 mg

The arms follow the order of section 1.2's doses, which is the order of
the CSR's columns. On the pilot's SDTM the check will list the 72
subjects of Xan_Hi with 54 mg and 81 mg: the titration the SAP's figure
shows (75 cm2 after 50 cm2), which the record states as its dose of 81
mg. (Read with `probe_pilot_sdtm.py`: 72 subjects of Xan_Hi have two dose
levels; TA's epoch is written `Treatment`.)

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

## The tests

    $ ruff check (changed files)
    All checks passed!
    $ pytest tests/unit/test_task_flags.py tests/unit/test_reading_asks.py tests/unit/test_score_reading.py tests/unit/test_answers.py tests/unit/test_records_v1_slice.py -q
    100 passed in 18.64s

    $ ruff check (changed files)
    All checks passed!
    $ pytest tests/unit/test_gates.py tests/unit/test_kit_design.py -q
    60 passed in 6.72s
    $ pytest tests/unit/test_kit_design.py tests/unit/test_kit.py tests/unit/test_separation.py -q
    107 passed in 197.30s (0:03:17)

To come: make test, make lint, the gate on a clean clone.
