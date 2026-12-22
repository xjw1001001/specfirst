# Track gen

Result: generated studies for the parallel-group design PG-FIX (PLAN.md
section 13.5), first for the slice "adverse event summary first" (ADR-005).

## Passed

- gen-1a (2026-11-17): CDISC CORE in the environment (ADR-006); the design
  model and the sampler for PG-FIX; the subject process; SDTM for eleven
  domains with Define-XML; 28 probes for the 22 decisions of the slice; the
  gate `gen-1a`; `specfirst gen design|study|check`. Report:
  docs/reports/gen-1a.md. Review: docs/reports/gen-1a.review.md (signed).
- gen-2a (2026-11-17): the decisions of a kit sampled within
  `open-default@1` at `catalog@1`; compile; gold on the visible data and on
  the twin with both result engines; P1 to P4; the manifest; the splits;
  the gate `gen-2a`; `specfirst gen kit|kits|verify`. Its first commits
  settle the eight findings of pass 2 of the gen-1a review. Report:
  docs/reports/gen-2a.md (the gate, its numbers, the limits). Review:
  docs/reports/gen-2a.review.md (signed in its second pass, for the slice).
  Choices: docs/decisions/ADR-007.md; the owner approved the gate's
  reading of "applicable" for the slice only, and a rework is owed before
  the gate of the full gen-2 (see "Next").
- gen-3a (2026-11-18), gate passed, review signed, merged into `main`
  after the owner approved the two choices the review left to the owner,
  for the slice only (ADR-009, "The owner's answers on items 4 and 5").
  The protocol and the SAP of each kit in standard form and in natural
  form; the tiers full, standard and the ask demo with the oracle; a
  one-page summary; the visible probes in `kit.yaml`; the store of model
  text and the loop of section 6.6 (`specfirst gen natural`); the gate
  `gen-3a`. Gates on clean clones of `901be3d`: gen-3a 15 of 15, gen-2a 13
  of 13, read-1a 14 of 14. Report: docs/reports/gen-3a.md. Review:
  docs/reports/gen-3a.review.md (signed in pass 2). Choices:
  docs/decisions/ADR-009.md.

- Issue #30 (2026-11-21), gates passed, review signed, merged into `main`:
  P4 on a reference study, one class per decision instead of a failure
  (ADR-019, the executor's; PLAN.md and the schemas unchanged):
  `separated`, `unseparated` (with the values that reproduce and, for an
  integer slot, the interval), `inert`, `separated_at_dataset_only`. The
  test study SEP01 and one planted defect per class; the classes on
  cdiscpilot01, report only (house standard: 9 unseparated, 7 separated, 6
  inert; with a window of 30 days, every window from 13 to 36 days gives
  the same table). Gates on clean clones: gen-2a and gen-3a of `8154075`,
  gen-2a of `5356478` (the review's test) and of `db68baf` (with `main`
  `876938f` merged). Report:
  docs/reports/issue-30.md. Review: docs/reports/issue-30.review.md
  (signed, six findings, none blocking). Generated kits do not change.
  See "P4 on a reference study".
- gen-2b (2026-11-27), gates passed, review signed, merged into `main`:
  the probes follow the decisions of a kit (the rework that the owner's
  answer of 2026-11-17 on finding G1 of the gen-2a review booked; ADR-023,
  the executor's choices; PLAN.md and the schemas unchanged; ADR-007
  points to it). The decision vector is drawn first and the data are
  generated for it; the calibrated counts follow the kit's analysis set
  and grouping; the planted subjects stand in its analysis set;
  `probes.REACHES` keeps only conditions under which another decision
  makes two alternatives equal on any data of the design that follow
  SDTMIG v3.4 and the premise its row names; a kit that leaves unseparated
  a read decision that data could separate is not written, and the gate
  gen-2b fails on one (three plants). The owner lifted the three
  exclusions of gen-2a (2026-11-23); (c) per recommendation, pending SME
  review (SME-32 in docs/state/sme-review.md, from the base track); the
  premise of the row of `pop.safety.rule` likewise (SME-34). Generator `gen-2b.2`. Gates on clean clones of `4de3db2`:
  gen-2b 13 of 13, gen-1a 8 of 8 (CORE on 20 datasets, no unexplained
  finding), gen-2a 13 of 13, gen-3a 15 of 15, read-1a 14 of 14, issue-29
  12 of 12; gen-2b again on `95ac45a`; read-2a on `77c33a4`, with the kept
  dry run of arm R made again (`R-task-087cf121e580`, kit 4 of the gate
  seed, USD 0.7395). Report: docs/reports/gen-2b.md. Review:
  docs/reports/gen-2b.review.md (pass 1 not signed, pass 2 signed; H8 not
  blocking: two texts in the bytes of every kit wait for the next
  GENERATOR, see "Open").
- gen-3b (2026-12-12; merged 2026-12-13), gates passed, review signed,
  merged into `main` (slot 5 of the merge queue):
  the rest of gen-3 for every M1 family (ADR-049, accepted by the base
  session for the owner; PLAN.md and the schemas unchanged). The natural
  documents of every M1 unit of catalog@3 come from a store of rewrites of
  its 105 statement templates. There are two open phrasing families, `m1`
  and `m2`, and `h0-test`, a test-only stand-in of the family held out for
  the exam (PLAN.md 6.7). Every M1 decision has a home in the SAP. New:
  the gate `gen-3b`. Generator `gen-1b.1`, the one bump shared with gen-1b.
  Gates:
  - gen-3b on a clean clone of `3cf7a5e`, 20 of 20;
  - gen-3a on `bb67d83`;
  - gen-2a and gen-2b on `a65aa76`;
  - read-2a and read-1a on `e79aa35`;
  - read-2b and read-2c on `d2c2b15`;
  - read-2a and read-2b again on clean clones of `722f484`, the merge of
    `main` `7d59929` after review pass 3, with `make test`;
  - gen-3b, read-1a, read-2a, read-2b and read-2c again on clean clones of
    `b4c0576`, the merge of `main` `e28212b` for gen-3b's slot in the queue.

  `d2c2b15` fixes read-2b's check "person inputs", in read's file: it holds
  a kit to the generator of the checkout, not to a name that starts with
  `read-2b`. read-2a's kept dry run was made again (`R-task-6cf99148646a`,
  kit 4 of the gate seed, USD 0.7380). Report: docs/reports/gen-3b.md.
  Review: docs/reports/gen-3b.review.md (signed in pass 3). See "gen-3b:
  what it holds". H8 of the gen-2b review is still open (see "Open"):
  gen-3b's bump did not change those two texts.
- gen-1b and gen-2c (2026-12-14), gates passed, review signed; merged into
  `main` in `27b8869` (2026-12-14 UTC) after base's check, by `git
  commit-tree` from the tree of the tip `e013056`, right after `git
  merge-base --is-ancestor origin/main` held (lesson 72); 0 lines of diff
  against the tip. Runs on `27b8869`, all success: ci (49354649282), reader
  (49354649805), pages (49354649507). Every M1 table family of `catalog@3` /
  `open-default@3` (demographics, the summary of adverse events, adverse
  events by organ class and term, vital signs by visit) in a kit of the
  scope `m1` (ADR-048 and its amendments of gen-1b and of gen-2c, the
  latter: the twin of an m1 kit carries the probes its decisions list,
  `kits.twin_coverage`). GENERATOR stays "gen-1b.1", GENERATOR_M1 is
  "gen-2c.1"; no slice kit changes. Gates on clean clones:
  - gen-1a and gen-1b on `9c34807`, 8 of 8 each;
  - gen-2c, gen-3a, gen-3b, read-1a, read-1e, read-2a, read-2b, read-2c,
    read-3a, exam-1, exam-2, issue-29, issue-32, repo-1, std-2b, std-2c1
    and std-3 on `8d21650`, the merge of `main` `57442fe`;
  - gen-2a and gen-2b on `ce837e9`, A5's idiom for main's `67cfc6c`
    (lesson 231).

  Report: docs/reports/gen-1b.md and docs/reports/gen-2c.md (the gates
  table, the logs beside it). Reviews: docs/reports/gen-1b.review.md
  (signed in pass 4) and docs/reports/gen-2c.review.md (signed in pass 7,
  at `91aea51`). H8 of the gen-2b review is still open.
- gen-f8 (2026-12-15), base's finding F8, gates passed, review signed; on
  `main` (`3096574`). A kit of m1
  whose table of organ classes and terms is on the safety set by actual
  treatment from the first exposure record stopped with a KeyError on the
  arm of the highest dose when the subject of first_exposure_other_treatment
  was drawn from that arm (it stands in the placebo column, so the arm's own
  subjects stand in two). Fix on the plant side (974bab8, tests 4e0c4ee):
  `probes.spared_column(..., named=)` and `plant_socpt.counts_of` give that
  arm the column `decisions.column_label` names. On 199 studies (the 30 of
  the gates, `kit_seed("gen-1b", 1..8)`, `kit_seed("f8-sweep", 1..160)`,
  base's seed) none written before changes a byte; GENERATOR and
  GENERATOR_M1 are unchanged. Gates on clean clones of `4e0c4ee`: gen-2c 12
  of 12, gen-1b 8 of 8, gen-1a 8 of 8. Report: docs/reports/gen-f8.md (the
  sweep table: the KeyError in 5 of 160 seeds before, 0 after; three older
  limits of the plants in 16 of 160 after). Review:
  docs/reports/gen-f8.review.md (signed in pass 2 on conditions, confirmed
  in pass 3 at `5217324`). The gates ran on `4e0c4ee`, before the merge of
  `main` `eb99e42` (`5217324`; catalog@4 frozen, no file of
  src/specfirst/gen), and were not run again on the merge (review pass 3).
- gen-f8b (2026-12-15), base's three follow-ups of gen-f8, gates passed,
  review signed; on `track/gen` from `main` `3096574`, to be merged into
  `main` after base's check. The change is `7c532b6`: the three limits of
  the plants of m1 raise `PlantLimit`, a KitError
  (src/specfirst/gen/errors.py; `kits.KitError` is the same class), with
  their texts unchanged; `plant_demog.table` gives an arm whose subjects
  stand in more than one column the column `decisions.column_label` names
  when the arm stands in it, and raises PlantLimit naming the arm, its
  columns with counts and the named label otherwise; the limits are in
  "Known limits of the plants" below. On gen-f8's 199 studies the 183
  written before have the same bytes and the 16 others fail at the same
  limit with the same reason. Gates on clean clones of `7c532b6`: gen-2c 12
  of 12, gen-1b 8 of 8, gen-2a 13 of 13. Report: docs/reports/gen-f8b.md.
  Review: docs/reports/gen-f8b.review.md (signed in pass 3).

## A kit: what the folder holds

`specfirst gen kit --seed S --out DIR` writes one kit; `specfirst gen kits
--seed S --count N --out DIR` the kits 1 to N of the set of a seed, in
`kit-001`, `kit-002`, ... A kit is never in the repository.

```text
kit.yaml                    id, tier A, archetype, slice, split, generator, catalog, house,
                            pins, the properties, the SHA-256 of every file
study.json                  the manifest of the data (gen-1a); `decisions`: the vector the
                            probes were planted for (gen-2b)
inputs/data/sdtm/           visible SDTM: <domain>.parquet, <domain>.json, define.xml
inputs/house/               the house standard, as in standard/houses/open-default@1
inputs/docs/                protocol.md and sap.md in natural form (gen-3a, below)
gold/design.yaml  probes.jsonl  truth/subjects.jsonl
gold/decisions.jsonl        one record per decision: value, status, class, statement,
                            citations, binds, identifiable
gold/docs/                  protocol.md and sap.md in standard form, natural.json
gold/oracle.yaml  gold/summary.md     the oracle's answers; one page about the kit
gold/spec/                  adam/*.yaml with fragments/ and project.yaml,
                            ars/reporting-event.json, layout/tfl-ae-summary.json, compile.json
gold/resolved/  data/adam/  ars/  ard/  grid/  out/  graph/      built on the visible data
gold/reference/tfl-ae-summary.json    the table calculated by hand (P2)
gold/identifiability.json   the matrix of the twin (P4)
twin/data/sdtm/  twin/truth/
twin/gold/                  data/adam/, ars/, ard/, grid/, out/, graph/, reference/
```

- `gold/ard/reporting-event.jsonl` is the ARD of the Python engine,
  `.r.jsonl` that of the R engine. `gold/ars/reporting-event.json` is the
  ARS file with the groups of the treatment grouping listed and the results
  embedded; `gold/spec/ars/reporting-event.json` is the compiled file, with
  the grouping still data-driven.
- `gold/grid/Out_AESUM.json` is the grid, `Out_AESUM.shell.json` its mock
  shell. Row 1 has the section `@header` and holds the counts under the
  column headers. Every cell names the ARD rows behind it (`ard`), also a
  cell with a count of zero: the groups are listed, so the engines give a
  row for an arm without records.
- A kit of the slice builds ADSL and ADAE. The other three outputs of the
  house are stated as not included; the decisions of `mod-demographics`
  are at the house default; `mod-bds-visits` is not in the vector.

## How to load a kit and build a decision vector on it

```python
from specfirst.gen import decisions, gold, kits, study, verify
from specfirst.gen import design as designs

manifest = kits.read_manifest(kit_dir)             # kit.yaml
records = kits.read_decisions(kit_dir)             # gold/decisions.jsonl
values = decisions.as_values(records)              # entry -> value (the output of the slice)
design = designs.load(kit_dir / "gold" / "design.yaml")
rows = study.read_tables(kit_dir, "twin")          # SDTM as rows; or "visible"
made = verify.grid_of(kit_dir, "twin")             # the gold grid

bench = gold.Workbench(root, catalog, house, kit_dir, "twin", scratch_folder)
shown = bench.show(candidate_records, gold.arms_of(design, decisions.as_values(candidate_records)))
shown.grids["Out_AESUM"], shown.rows, shown.plans  # grid, ARD (Python), ADaM tables
```

- `candidate_records` are `{id, unit, value}`. They must hold the records
  the kit holds beyond the slice (the three outputs not included, the
  demographics defaults): take the gold records and replace values.
  `decisions.vector` builds the full list from slice values.
- `Workbench.show` raises `gold.GoldError` when a vector cannot be compiled
  or built (an analysis set without a subject, the efficacy-evaluable set in
  a design without one). That is the "validity" of section 9.2.
- `verify.table_view(grid)` gives the column labels and, per row, the label
  and the cell texts; `verify.differences` and `verify.changed_cells`
  compare two of them. `specfirst.gen.reference.table` is the hand
  calculation of any vector on any SDTM rows.
- `kits.check(root, kit_dir, print)` decides P2 to P4 of a written kit
  again; `specfirst gen verify DIR` is the command.

## What a scorer must know (read-1a)

- `gold/identifiability.json` is the matrix of the twin. Per decision:
  `read` (the output reads an element the decision sets), `applicable`
  (read, and no other decision of the kit makes its alternatives give the
  same output on any data of the design that follow SDTMIG v3.4:
  `probes.REACHES` holds for every pair of the gold value with another
  value of the matrix; for `ae.related.values`, which has one alternative,
  with another stated list, from `gen-2b.2`), `identifiable` (`separated`,
  `unseparated`, or `no_alternative`), `reason`, and `pairs` with `gold`,
  `claimed`, `separated` and the number of changed `cells`. The decision
  records repeat `identifiable`.
- A decision that is `unseparated` on the twin cannot be scored by the
  table: compare decision values and report it apart (section 9.3). From
  the generator `gen-2b.2` (ADR-023) two kinds occur, and no other. Not
  read: the output does not read it under the decisions of the kit
  (`pop.randomized.rule` in a kit on the safety set; `date.studyday.origin`
  in every kit of this slice). Read, and equal by another decision on any
  data of the design that follow SDTMIG v3.4: `pop.safety.rule` in a table
  by planned treatment, `pop.safety.grouping` when actual treatment is the
  same as planned; the matrix gives the reason `verify.NO_PROBE` with the
  note of the row of `probes.REACHES`. The row of `pop.safety.rule` rests on
  a premise: a subject who is not randomized has no planned arm (DM.ARMCD
  empty, ARMNRS NOT ASSIGNED: in a randomized design the arm is assigned at
  randomization, SDTMIG v3.4 DM). Data that break it (a dosed subject with
  a planned arm and no disposition record RANDOMIZED) separate the two
  rules in a table by planned treatment; the generator writes no such
  subject (a unit test checks it). SDTMIG itself does not ask for a
  disposition record RANDOMIZED, so the premise is that the study records
  one for every subject with an arm, as every generated study does; the
  short form "on any data that follow SDTMIG v3.4" means that. Per
  recommendation, pending SME review (SME-34; ADR-023, finding H2 of the
  gen-2b review). The reason in the matrix quotes the note of the row, which says
  "only a table on the safety set reads the rule": a table on the
  efficacy-evaluable set reads it too (that set is a part of the safety
  set). Both texts stand in the bytes of every kit; gen-1b corrects them,
  with its `GENERATOR` (finding H8 of the gen-2b review; ADR-048, decision
  8). A decision that the output
  reads and that data could separate is separated in every kit: a kit in
  which one is not is not written, and the gates gen-2a and gen-2b fail on
  it. (Kits of `gen-2a.*` and `catalog-2c.*` could leave such a decision
  unseparated, the rounding rule outside the safety set by actual treatment
  among them: ADR-007, "The owner's answer on decision 6"; kits of
  `gen-2b.1` could leave `ae.related.values` unseparated.)
- The matrix changes one decision at a time, from the gold vector. Two
  wrong decisions can cancel in the table, and so can two planted subjects
  in one arm; a kit is written only when every claimed pair is separated,
  not when every pair of pairs is.
- Slot values. A slot of an alternative is mutated to one value only, the
  one the probes are built around (`decisions.variants`). A wrong value of
  a slot of the gold alternative is not in the matrix, except for
  `ae.related.values`, which has one alternative: its pairs are claimed
  where the table shows a row of related events (from `gen-2b.2`). The
  review of gen-1a counted how often two values of a slot give the same
  table (F23).
- `disp.status.record`: from `gen-2b.1` a gold vector may name the record
  with the subcategory STUDY TREATMENT or STUDY PARTICIPATION where the
  output reads the decision (the owner lifted gen-2a's limits, ADR-023
  decision 6). Kits of `gen-2a.*` never named the first, and the second
  only where the output did not read the decision: see "For the std
  track".
- The visible data carry a part of the probes. There is no matrix for
  them; `verify.mutate(..., "visible", ...)` computes one.
- The order of the treatment columns needs the arms of the protocol
  (`gold.arms_of(design, values)`). A reader cannot state the order of the
  arms: the alternative `protocol_order` has no slot for it.

## The documents of a kit (gen-3a; for read-2a)

Choices: docs/decisions/ADR-009.md. Code: `specfirst.gen.documents` (stage
S6, the checks of a written kit), `specfirst.gen.natural` (the store, the
slot check, the read-back, the loop), `specfirst.gen.gate3` (the gate).

```text
inputs/docs/protocol.md     natural form, document ID protocol: what a reader gets
inputs/docs/sap.md          natural form, document ID sap
gold/docs/protocol.md       standard form, document ID protocol-standard
gold/docs/sap.md            standard form, document ID sap-standard
gold/docs/natural.json      every paragraph of the natural form: anchor, kind (design,
                            decision, filler), the decision, where its text came from
                            (model, template, missing), the SHA-256 of its text
gold/oracle.yaml            the answers of the oracle (empty outside the ask demo)
gold/summary.md             one page about the kit, for people
```

- Every decision a kit's documents state is stated once, in the document of
  its entry (`documents.home_of`): the protocol states `pop.randomized.rule`,
  `pop.safety.rule`, `pop.efficacy.rule` and `ae.related.values`; the SAP the
  rest. The natural protocol also describes the design: the arms in the
  order of the protocol (code, label, description, treatment name, dose),
  the visits with their planned days, the vital signs with their codes, the
  causality scale, the disposition subcategories. A reader needs it: the
  order of the arms is in no decision (ADR-007, decision 2).
- Anchors. The standard form: `[<section>/s<n>]` (ADR-004). The natural
  form: every paragraph of the body, design and filler included, starts
  with `[<section>/p<n>]`, where `<section>` is the number of its heading
  (`4.1`). A decision paragraph is one line. `Documents.span` of the scorer
  reads both.
- Citations. A stated decision cites first its standard-form statement
  (`sap-standard`, `3/s2`, the statement), then its natural paragraph
  (`sap`, `4.1/p2`, the whole paragraph). A reader cites the natural form;
  the reading score accepts either (a citation that names an anchor gold
  cites, with a quote inside its span).
- Tiers (`documents.TIER_PLAN`, by the number of a kit in a set): full in
  kits 1, 3, 6, 9; standard in 2, 5, 8, 10; the ask demo in 4 (train) and 7
  (dev). In a full kit every decision is `stated` (`document_rule`), house
  defaults included. In the ask demo every decision of the slice without a
  house default (`ae.related.values`; `pop.efficacy.rule` where the design
  has the efficacy-evaluable set) is in no document: status `asked`, class
  `study_input`, the gold value, no citation; `gold/oracle.yaml` holds its
  value and the answer the oracle gives (the standard-form statement).
- `specfirst ask` (section 11.3) is read-2a's: answer from
  `gold/oracle.yaml`, only for a decision that it lists.
- The parser control asks the oracle for what neither the standard-form
  documents nor the house standard decide (`scorer.control_records`). A
  candidate record with the status `asked` counts as asked when the run
  gives no list of questions; `specfirst score kit --decisions` always
  gives one (empty without `--questions`).
- `kit.yaml` has `documents` (the tier, the files, how many decisions are
  stated and which are asked, the paragraphs by source) and `probes`
  (`visible` and `twin`: the probes of the log by dataset).

How to load them:

```python
from specfirst.gen import documents
texts = documents.read_texts(kit_dir)        # {protocol, sap, protocol-standard, sap-standard}
oracle = documents.read_oracle(kit_dir)      # {"answers": [{decision, unit, value, answer}]}
paragraphs = documents.paragraphs(texts["sap"])   # anchor -> text
kit = specfirst.score.kit.load(kit_dir)      # kit.documents has the four and house;
                                             # kit.oracle (entry, unit) -> value
```

How the natural form is made (ADR-009): a model rewrites each statement
once; the text, the slot check and the verifier's read-back are frozen in
`src/specfirst/gen/rewrites/` (append only; README there), and a kit takes
the accepted text of each statement. The store holds the 61 statements of
the ten kits of the gate seed. A kit of another seed states statements the
store may not have: its paragraph is the phrasing template, marked
`missing`, and the kit fails the gate gen-3a until the loop has run for it
(`specfirst gen natural`, with `SPECFIRST_REWRITES` naming a store outside
every checkout for dev, test and sealed kits). The model is reached through
subagents of a Claude Code session; the CLI on this machine is not logged
in (ADR-009, decision 1).

- Change `GENERATOR` with any change that gives other bytes. Kits are
  generated again, never patched. It is `gen-2b.2` now (gen-2b; ADR-023).
- `specfirst gate` refuses to run while `SPECFIRST_REWRITES` is set, and
  `specfirst gen natural requests|propose` refuses dev, test and sealed
  kits (but those of the gate seed) while the store lies inside a
  checkout.

For read-2a, from the review of gen-3a:

- A run of the reader must give `scorer.run` the questions it asked
  (`asked=`); with `asked=None` a record with the status `asked` counts as
  asked (finding D8). `specfirst score kit --decisions` always gives the
  questions file (empty without `--questions`).
- Kits 5 to 10 of the gate seed carry the splits dev and test, but their
  seed is in the repository and their statements are in the store: never
  score on them as dev or test kits (finding D7).
- The store maps every natural paragraph back to its statement: keep it
  out of a task folder and under the canary scan (section 11.2).

## P4 on a reference study (issue #30, ADR-019)

Code: `specfirst.machine.separation` (the levels, the classes, the
interval, the review, two matrices compared; no builds),
`specfirst.gen.separate` (the builds by the scorer's chain, what an output
reads, the scan, the matrix, the pilot's data and arms),
`specfirst.gen.sep01` (the test study). Command: `specfirst gen separate
sep01|cdiscpilot01 [--vector house|window] [--span N] [--out FILE]
[--check FILE]`; the matrix goes to build/separation/sep01.json or
build/separation/cdiscpilot01-<vector>.json.

```python
from specfirst.gen import separate
from specfirst.score.candidate import Machine
machine = Machine(root)                       # the full house: ADSL, ADAE, ADVS
records = separate.house_vector(machine.catalog, machine.house, {key: value})
matrix = separate.Mutation(machine, data, arms, records).matrix(study="name")
# data: score.candidate.Data(name, sdtm={stem: Arrow table}); arms as gold.arms_of gives them
```

- Per decision: `class`, `identifiable` (for the decision record:
  `separated` only for the class `separated`), `read`, `outputs` (that
  read it), `values` (every value tried: `label`, `value`, `level` of
  fails/outputs/results/adam/none, the counts `adam`, `results`, `cells`,
  `reads`), `reproduce` (level none), `dataset_only` (results or adam),
  `intervals` (integer slots of gold: `low`, `high`, what ends each side:
  separated, slot_minimum, slot_maximum, scan_limit), `reason`. Then
  `summary`, `review` (unseparated first) and `problems` (an inert
  decision that changes an output; must be empty).
- A generated kit keeps its own matrix (gen-2a). Its `unseparated` with
  the reason "the output does not read what the decision sets" is `inert`
  here; its other `unseparated` is `unseparated` or
  `separated_at_dataset_only` here (the kit's matrix compares grids only).
- The values tried are the catalog's examples: an example that names
  nothing in the study can reproduce gold for that reason alone
  (`tfl.columns.total`, control "Active Control"). Read the value that
  reproduces before asking about it.
- The pilot: 22 decisions of the slice, under the house standard alone
  (`--vector house`) and with a window of 30 days (`--vector window`);
  about 40 builds of 2 s each. Neither vector is the pilot's own rule set
  (std-2). The custom decisions of the efficacy tables have no listed
  alternative and are not in the matrix.

For the read track (the scorer is not changed by issue #30):

- The rule of the issue: an exam never credits an `unseparated` decision
  as learned, and reports it apart. The machine's part is done: the
  matrix marks every decision that is not `separated` `unseparated` in
  `identifiable` (`separation.identifiable`), and `separation.credited`
  says whether results can confirm a record. What is left for the scorer:
  `score.reading` scores the value of an `unseparated` decision like any
  other and `score.report` lists it apart; when the exam of section 11.4
  is built, its "learned" must leave those out, and the report should
  list the classes of a reference matrix apart, in the order of its
  `review` (unseparated first, with the values that reproduce; dataset
  only, with the outputs named).
- `specfirst score pilot` (stage T, table decisions on the reference ADaM)
  reads no matrix. Built from the pilot's SDTM by the chain under the house
  standard, three table decisions are `unseparated` (`tfl.columns.arms`,
  `tfl.columns.total`, `tfl.rounding.rule`; build/separation/
  cdiscpilot01-house.json from `specfirst gen separate cdiscpilot01`). At
  stage T the ADaM is the reference's, not the chain's: a matrix of stage T
  would be made the same way, on `Data(adam=...)`, and is not made here.

## From catalog-2c (std track, 2026-11-21)

The slice moved to version 2 of the standard (ADR-020, decision 8 as
amended); the std track made the change in the files of gen, which this
track left alone meanwhile. Report: docs/reports/catalog-2c.md.

- The default pair is (`catalog@2`, `open-default@2`): every kit is
  generated at version 2, with the generator `catalog-2c.2`, and the kits of
  every seed have new bytes. `catalog@1` stays loadable by label.
- Probes: `undosed_record_after_last_dose` (#24,
  `trt.end.source/last_ex_record_end`) and
  `ae_timed_before_timed_first_dose` (#5,
  `ae.teae.start/by_time_when_collected`) are new, each with its recipe,
  its check in `present.FINDERS` and its plant in the tests; the probes of
  `ae.teae.end/end_of_study`, which catalog@2 removed (#3), are gone. In
  `REACHES` the end-of-study record is read only by the disposition date
  that stands in for a missing exposure end date.
- Sampling: a stated value is any alternative with any of its slot values
  but the default's (`decisions.stated`): an alternative first, then its slot
  values; `tfl.percent.format` with 0, 1 or 2 decimals; `stated_rows` has two
  more lists with the new rows; the held-out combination is the total over
  all arms with the protocol order (the house has no total column now; this
  changes ADR-007, decision 10).
- The probes of the window are built around the house's default window
  (`probes.house_window()`, 30 days); `Parameters.follow_up_days` is the
  follow-up length, which a study may state as its window instead. The
  rounding claim of `REACHES` holds at one decimal only.
- The reference (`reference.py`) reads catalog@2: the six standard rows in
  the order of the ARS example, the decimals slot (a whole number is not
  padded), emergence by time where both times were collected, the latest
  end of any exposure record, the randomized subject by the disposition
  record RANDOMIZED first.
- A default of the house may depend on the design (`pop.safety.rule`):
  `documents.statuses` and `without_default` take the design's features.
- SEP01: the expected table has the six rows, no total column and a count
  of zero with its percentage; mutation moves `tfl.columns.total` to
  separated (counts 7, 9, 5, 1); the three invariants and the plants hold.
  The pilot vector `window` is gone: under open-default@2 it was `house`.
- The store holds 26 more accepted statements, in four calls, each accepted
  on the first attempt (`catalog-2c-rewrite-1` and `-readback-1`: 21;
  `catalog-2c-rewrite-2` and `-readback-2`: 5).
- core_findings.yaml: the event after the end of the study is explained by
  `no_exposure_end_date` alone.
- Left open by the review of catalog-2c (pass 2, notes):
  - G6: the store has texts of the window for 14 and 30 days only. A kit of
    another seed that states 7 or 28 days fails gen-3a until a call of the
    natural form adds the text.
  - G2: `Parameters.of` reads the house window through the cached
    `probes.house_window()`, from `repo_root()`, not from the root and house
    the generator is given.
  - G3: the probe tests run on a design whose follow-up is 30 days, the
    house window; a design with another follow-up is held only by the
    reach test. G4: no unit test fails when `decisions.stated` is reverted.
  - G5: for `by_time_when_collected` the reference counts an hour-only dose
    time as collected, the template does not; no generated record has one.

## Open

From the review of gen-3a, to settle before the loop of the natural form
runs for another seed (docs/reports/gen-3a.review.md, pass 2):

- D14: a pick `(none)` (the paragraph states none of the alternatives)
  counts neither as agreement nor as failure, so the loop never falls back
  to the phrasing template for it. Drop a pick equal to the abstention only
  when an alternative of the entry has that ID; count it as a failure
  otherwise; plant three abstentions in the loop test.
- D13: the answer template of the read-back request writes `none`; it
  should write `(none)`.
- D15: plant a natural document with one filler section and a summary line
  of 101 characters (rule R5).
- D5, the known limit of the slot check: an ordinary word added to a value
  or a rule passes both checks; the verifier should also read back the slot
  values before rewrites that move further from the standard form.

- The sampler refuses no combination for the probes (ADR-023, decision 6;
  the owner lifted gen-2a's three limits on 2026-11-23). Three recipes
  plant data of a shape of their own for them: a first dose without a
  time (emergence by the time of the first dose, a partial start completed
  to a day); a treatment and a study disposition record for the subject
  without an exposure end date (the treatment record as the end-of-study
  record); a second such subject with no study-level disposition record
  (the study participation record; per recommendation, pending SME review,
  SME-32).
- The count probe adds subjects of the placebo arm until the counted
  column has a size with a rounding half (a multiple of 8, 16 or 32 at 0, 1
  or 2 decimals): up to 31 more subjects than the arm planned (ADR-023,
  decision 3).
- Finding H8 of the gen-2b review (not blocking) is corrected in gen-1b,
  with its `GENERATOR` (ADR-048, decision 8): the note of the row of
  `pop.safety.rule` in `probes.REACHES` now says "only a table on the
  safety set or on a part of it (the efficacy-evaluable set) reads the
  rule", and `verify.NO_PROBE` says "on any data of this design that follow
  SDTMIG v3.4 and keep the premise its row names". Both stand in the bytes
  of every kit (the log of probes, the matrix).
- The row of `pop.safety.rule` rests on that premise, per recommendation,
  pending SME review (SME-34; ADR-023, decision 4). The other way: plant a dosed
  subject with a planned arm and no record RANDOMIZED and claim the rule
  wherever the table reads the safety set (beyond the recipe of the
  frozen `catalog@2`).
- The scenarios of a set (`decisions.SCENARIOS`) are what makes every
  decision read and claimed in some kit of ten. A set of other size keeps
  the rotation.
- The seed of a set with dev and test kits must be a file outside every
  checkout. No such file exists yet. The kits of the gate are development
  kits and are removed after the gate.
- Not done, and not part of gen-2a: the other three table families and
  their probes; documents (gen-3a); strata, endpoints and analysis timing
  in the design model; TI.

For the std track:

- The recipe of the probe `two_disposition_events` gives a subject whose
  last disposition event is the study participation record, so
  `disposition_event` and `disposition_event_by_subcategory` pick the same
  record unless the subcategory is that of the treatment record. And with
  that subcategory nearly no subject has an end-of-study date. Since gen-2b
  the table separates the decision through the subject without an exposure
  end date, whose disposition records follow the kit's value (ADR-023,
  decision 6): a treatment and a study record; or, for the value "STUDY
  PARTICIPATION", a second subject with a treatment record only.
- `tfl.population` has the alternative `efficacy` in every design; in a
  design without that set it cannot be built. The catalog has no
  applicability per alternative.
- `tfl.columns.arms`: the alternative `protocol_order` carries no order. A
  build needs the arms of the protocol from elsewhere (ADR-007, decision 2).
- The house layout templates are layout draft 0. Four entries decide what
  layout spec v0 cannot carry: a total column, a column rule, a rounding
  rule, a rule for a count of zero (ADR-007, decision 3).
- The house ARS templates give the treatment grouping as data-driven; the
  engines then give no result for an arm without records (ADR-007,
  decision 1).
- The probe `dosed_but_not_randomized` is a DM record that four rules of
  CORE for SDTMIG v3.4 do not allow. `core_findings.yaml` says so now.
- `ae.start.imputation`, first alternative: yamaa's `not_before` moves a
  partial start up to the treatment start only when the treatment start is
  in the month of the partial date, as the statement reads. Settled by
  experiment (docs/reports/gen-2a.md).

For the real track:

- `specfirst.machine.lineage` has two more words (`part`, DATE).
  `display.pattern` has the option `rounding`; `display.round.half_even`
  is a new registry entry (ADR-007, decision 4).
- `graph.check_cells` is content with one `reads` edge per analysis
  (lesson 45).

## Known limits of the plants

Base's follow-up of gen-f8, item 3 (2026-12-15): the three limits of the
plants of m1 that gen-f8's sweep met, recorded here and not fixed; they are
neither a change of the standard nor a public gap, so standard/BACKLOG.yaml
does not hold them. Base's word: if a limit later needs a real fix, it gets
its own issue then, with the text put to the owner. Refusals of the same kind
elsewhere stay RuntimeError, as base scoped item 1 to these three (for
example `plant_vitals._rounding_half`, no cell of the vital signs table can
carry a mean at a rounding half, and `plant_socpt._rounding_half`, no term can
reach a rounding half).

Each raises `errors.PlantLimit`, a KitError that keeps the plant's reason (and
still a RuntimeError), so a caller that catches KitError can skip the kit;
each caller today reports the failure. `kits.generate` leaves no folder
(tests/unit/test_gen_plant_limits.py). Functions and lines at `7c532b6`:

| limit | where | seeds of `kit_seed("f8-sweep", n)` |
| --- | --- | --- |
| no column of the demographics table can carry a mean age at a rounding half (probe `statistic_at_rounding_half`) | `plant_demog._rounding_half`, plant_demog.py:1677 | 3, 10, 20, 85, 90, 113, 130, 159 |
| no weight up to the cap and height give a body mass index in the interval | `plant_demog._fit`, plant_demog.py:571 | 17, 66, 82, 92, 96, 141, 143 |
| no term can be shown with a column of zero (probe `category_with_zero_count`) | `plant_socpt._zero_count`, plant_socpt.py:624 | 100 |

Rates, from gen-f8's sweep of `kit_seed("f8-sweep", 1..160)` after the fix
of F8 (docs/reports/gen-f8.md, "The sweep"): 16 of 160 seeds (10.0%), 8, 7
and 1; before the fix 15 (9.4%), seed 3's limit then hidden behind the
KeyError. No seed of a gate meets one (the 30 studies of the gates gen-1a,
gen-1b and gen-2c and `kit_seed("gen-1b", 1..8)` are all written).

`plant_demog.table` raises PlantLimit too where an arm's own subjects stand
in more than one column and none of them is the column the table names it by
(`decisions.column_label`; item 2). Where they stand in more than one, the
named column is taken; only first_exposure_other_treatment splits an arm,
under the view safety, by actual treatment, from the first exposure record.
No study of gen-f8's corpus of 199 meets this refusal: at `7c532b6` the 183
written are the same bytes and the 16 others fail at the same limit with the
same reason (docs/reports/gen-f8b.md, "The byte compare").

## Next

gen-1b and gen-2c, the rest of gen-1 and gen-2 (PLAN.md section 13.5)
beyond the slice of ADR-005, are on `main` (`27b8869`, see "Passed").
Left of this track: exam's scope item (`scope=entry.get("scope")` in the
`genkits.generate` call of exam/job.py `write_kits`, with the scope in
the seed's entry of kits/seeds/seeds.yaml, `exam encrypt --scope`,
checked by `exam check`; agreed with gen-docs, see "Where gen-1b and
gen-2c stand"), and H8 of the gen-2b review (see "Open"). Base's three
follow-ups of gen-f8 are gen-f8b (see "Passed"), on `track/gen` until base
merges it: (1) the three limits of the plants (no mean age at a rounding
half, `plant_demog._rounding_half`; no body mass index in the interval,
`plant_demog._fit`; no term with a column of zero, `plant_socpt._zero_count`)
raise PlantLimit, a KitError, with their reason instead of RuntimeError; (2)
`plant_demog.table`'s map of an arm to the column of its first own subject
(plant_demog.py:161-162 at `3096574`) takes the column the table names the
arm by, or refuses loudly (PlantLimit naming the arm and its columns); (3)
the limits themselves are recorded, not fixed: in "Known limits of the
plants" above, not in standard/BACKLOG.yaml (base's word of 2026-12-15). A
limit that later needs a real fix gets its own issue then, with the text put
to the owner.
The sections below are the record of the work.
The rest of gen-3 (the natural documents of the other families, more
rewrites per statement, the held-out phrasing family) is gen-3b, in the
sister session gen-docs, which owns src/specfirst/gen/natural*,
documents.py and gate3.py; gen-1b and gen-2c do not touch them, except
the summary limit of a kit of several families (base's D1, 2026-12-12).
gen-3b is on `main` (`2327578`, merged into track/gen with `main` at that
commit); gen-3c is next there: the gate on gen-rest's kits and the real
held-out family (section 6.7).

### Where gen-1b and gen-2c stand (2026-12-10)

ADR-048 is accepted (afc89ad: base approved the text at 1f688b8 and its
corrections for the owner, 2026-12-09). On the branch, the commit 74f90a8
(scopes, the m1 slots and scenarios); the rest is in the working tree until
the family modules are in. Base's notes of 2026-12-09, done in the tree:
`scope` keeps the default slice in `kits.generate`, `kits.sample_design`
and `pgfix.sample` (pinned by a test, so the exam's sealed kits stay slice
kits until exam and base name m1); a slice design draws no new field
(pinned paths, a planted sampler); a pair separated by a refusal names the
verification (`refused`, the summary's `refusals` and
`separated_by_refusal`, counted apart in the report); FEXACT's 6 to 10
percent is a note in tests/unit/test_gen_exact.py, no backlog item.

- done, unit-tested: the vector by (entry, unit) and its views
  (`scopes`); the m1 design and subject process (two time points in two
  positions, BMI at screening, times on the first dose date) and the SDTM
  writers; `reaches.REACHES_M1`; `gold.reach_by_output`;
  `verify.mutate_outputs` (P4 over every output, refusals, `fit_slots`);
  the SOC/PT recipes and finders (`plant_socpt`, with the SOC/PT parts of
  the two count probes, keyed `<probe>@tfl-ae-soc-pt`); the SOC/PT
  reference (`reference_socpt`, which reproduced an earlier machine grid
  cell for cell); the exact Fisher test (`exact`); P3 with no unused ADaM
  column (`conformance`, 35 columns with their sources); `kits.check` of
  an m1 kit.
- done, unit-tested: the demographics reference (`reference_demog`, in
  `verify.reference_of`): exact statistics (a standard deviation rounded
  by its square), its tests against scipy and numpy; it reproduced the
  machine's demographics grid of an earlier m1 build cell for cell
  (31 rows, BMI at full precision included).
- done, in review: the vital signs recipes (`plant_vitals`, 11 probes);
  the rows of `REACHES_M1` for the vital signs table (`bds.eot.record`
  only where the table shows End of Treatment; `bds.unscheduled.use` not
  under a scheduled baseline visit with nominal visits and no last value
  on treatment shown), held by `reaches.problems` and a planted row; the
  condition `has` of `probes.holds`; per-record decimals of a vital sign
  (`subjects.Vital.decimals`, for `data_decimals_differ_from_stated` on a
  whole-unit parameter).
- planting checked on 80 m1 twins (the gate seeds of gen-1b and gen-2c,
  the set gen-1b and five sets of the subagents' tests; script in the
  session's scratchpad, no build): three recipes of `plant_socpt` failed
  and are fixed. `decisions.fit_slots` kept a sort by the column "Total"
  in a table without a total column (gen-1b-vitals kit 3); it now sorts by
  the highest dose's column there. `_changeable` lets the subjects of the
  demographics and vital signs probes take events (`_ae_blind`: their
  tables read none; `pvalue_below_display_limit` adds 60 subjects to a
  column, gen-1b-v3 kit 4). `terms_with_equal_frequency` evens the two
  terms in the column of the count probes too, through subjects the
  summary counts already (gen-2c kit 10). All 80 plant on the fixed code.
- done, unit-tested: the vital signs reference (`reference_vitals`, in
  `verify.reference_of`; imports `reference` and `reference_demog` only):
  the analysis records read from the words of the six bds entries, its
  own protocol and midpoint windows (held equal to `plant_vitals.windows`
  on the 10 gen-1b designs, every day), stacked and side by side, P2
  failing on a changed cell and on two rows swapped. It reproduced the
  machine's vital signs grid of an earlier m1 build cell for cell (71 rows),
  but that build held no vital signs probe: windows, tiebreaks, side by
  side, stated decimals, a total column and empty cells are held by unit
  tests only until the first m1 kit. `data_decimals_differ_from_stated`
  now plants one decimal more than its test (`Vital.decimals`), so a
  whole-unit scope separates too. Its ten readings and those of
  `reference_demog` are marked READING, per recommendation, pending SME
  review.
- found by the vital signs reference, for std (nothing under standard/
  changed): bds.window.table does not say what AVISITN is under protocol
  or midpoint windows, yet `last_analysis_visit` compares `after` with it;
  under `scheduled_baseline_visit` a value at the scheduled visit dated
  after the first dose is baseline and post-baseline by the words
  (standard/BACKLOG.yaml, `i17.baseline-in-window`; SME-135);
  `last_on_treatment_value` does not say whether unscheduled values may be
  repeated under `excluded`; "the values summarized in the row" of
  `tfl.decimals.rule` is ambiguous side by side (value and change in one
  row); the layout's cell templates print " ()" for an SD that cannot be
  calculated and ", " for an empty minimum and maximum.
- done, unit-tested: the demographics recipes (`plant_demog`, 9 probes);
  `probes.PENDING` is gone (every probe of M1 has a recipe). Recipes whose
  property rests on whole columns (p-value below the display limit, the
  sparse row, the quartiles) keep it while later recipes add subjects,
  through `probes.Planter.on_fresh`: they change the age, sex, race or
  ethnicity of later subjects, which no other recipe reads. ETHNIC "NOT
  REPORTED" (C43234, in CORE's sdtmct-2025-09-26) is a term of
  `terms.CT`. The structural probes `end_of_treatment_visit_shown` and
  `pvalue_column_shown` have a finder that finds nothing to find, as
  `output_shape` (P4 holds what they separate).
- The slice kits keep their bytes (base, 2026-12-11): the compare of the
  kits gen-2a 1 to 10, main 40d4b1d against a4e8a09, found 34 of 1326
  files changed, all text from f6dc328 (`scope` in the slice manifests,
  the note of `pop.safety.rule` in `probes.REACHES`, `verify.NO_PROBE`).
  Fixed in 1bc14a5 (base's choice A): no scope for the slice, the texts of
  gen-2a for the slice, `NO_PROBE_M1` and REACHES_M1's own row of
  `pop.safety.rule` for m1, a unit test that pins them. The second compare
  (main 40d4b1d against 1bc14a5) gives `differ: 0`, the third (main
  a9f80b1 against 62c81e6, after its merge) too; it runs once more after
  gen-3b is on main;
  outputs in docs/reports/gen-2c.md. Heavy jobs only through `python -m
  specfirst.resources hold` from the merge of 40d4b1d (ops-1, four slots).
- P3 on the layers of SME-85 (ADR-048, amendment of gen-2c, 2026-12-10,
  approved by base for the owner): a column is used when SME-85's rule
  (ADR-046 decision 1, track rounds) puts it in the layer printed or used;
  an orphan is a column of the layer conformance that `conformance.COLUMNS`
  does not name. On the earlier m1 build the first rule needed 35 names,
  23 of them used under SME-85; the list keeps the other 12, all
  pharmaverseadam v1.4.0, none judged (`python -m
  specfirst.gen.conformance KIT [visible|twin]` prints it). SME-93 asks
  whether the 12 are there for conformance alone, taken with SME-85.
  P3 calls rounds' `specfirst.score.layers.mark` (read-1e, on main as
  b9ff762, merged here as dc581f9): `conformance.printed_or_used`
  (3a185c5, tests f167ef1) marks one dataset of a kit from its ADaM column
  names, ARS file, graph edges and working columns
  (`score.candidate.passes_through` on the kit's specs); the stand-in
  `used_by_layers` is gone (base, 2026-12-10: the switch inside gen-2c if
  rounds lands first). The report of gen-2c checks the list on the new m1 kits
  (`listed_but_used`, orphans). SME block of this track: SME-93 to SME-99
  (base, 2026-12-10; SME-98 taken with SME-34); SME-100 on is real4's.
- the gate gen-1b's probe coverage (`gate.probes_check` on
  `gate.M1_SEEDS`, run by hand without CORE, 2026-12-10): all four planted
  defects seen; every one of the 10 seeds 0 problems (76 or 79 pairs of
  alternatives, 55 or 57 probes needed, all logged and found in the twin;
  27 to 44 found in the visible data). Two fixes on the way: in m1 the
  part of `statistic_at_rounding_half` for the SOC/PT table separates the
  rounding pairs too, so the planted defect names the probe;
  `terms_with_equal_frequency` puts its terms in one subject at least of
  the highest dose's column when the kit has no threshold (gen-1b-2).
- written, not yet run: the gate gen-1b (the checks of gen-1a on the seeds
  `gate.M1_SEEDS`, `gates.GATES["gen-1b"]`) and the gate gen-2c
  (`gate2c`, `gates.GATES["gen-2c"]`; its coverage is unit-tested on
  matrices made by hand; the planted build `without:<family>` in
  `kits.main`). A slice study generated with this tree equals main's but
  for the H8 note and the field `scope` (SDTM, design and truth identical
  for gen-2a kit 4; pinned by
  `test_a_slice_study_keeps_its_sdtm_design_and_truth`).
- agreed with gen-docs (gen-3b, track/gen3, 2026-12-09), for whichever
  merge comes second: `kits._attempt_m1` passes `split=split` to
  `documents.write`, and `kits._check_m1` gets gen-3b's held-out-family
  lines after its `held_out` check; m1 kits use `documents.home_of(entry,
  unit)` of track/gen3; one `GENERATOR` bump, "gen-1b.1", by the first
  merge, and "gen-3b.1" by the second if they land more than a day apart
  (each remake of read-2a's dry run told to base first). gen-docs adds the
  design paragraphs of the m1 fields (`scope`, BMI, `collection.vitalSigns`)
  after this merge.
- base, 2026-12-12: the check "person inputs" of the gate read-2b
  (src/specfirst/harness/gate2b.py) wanted `generator` to start with
  "read-2b", so every bump of `GENERATOR` failed it; gen-docs changes it to
  `== genkits.GENERATOR`, with a unit test, on track/gen3 and lands first.
  Take it from main; do not make the change here. Merging before gen-docs:
  tell base first.
- base, 2026-12-12, the merge queue: exam has the next code merge into
  main; no code merge into main until exam-1 and exam-2 land or base lifts
  the hold (8 hours at most). Work, test, push track/gen and ask for review
  as usual; when ready to merge, tell base and take the slot base gives (in
  the order tracks report ready); merge main once more after exam lands.
  Docs-only merges into main are not held.
- the first m1 kit (kit 1 of the set gen-1b, both engines, written by a
  scratch script through `kits._attempt_m1` under `resources hold`, kept in
  /root/gen-rest/m1/k1; the script patches in track/gen3's
  `documents.home_of` for mod-bds-visits until gen-3b is on main): on
  a4e8a09 six defects, the column order of the two AE tables (one order of
  the shared grouping `Grp_TRT01P` served every layout) and the mock shell
  of SOC/PT (placeholder rows against the rows of the data). Fixed in
  116dd74 (`gold.ordered_for`; `verify.shell_problems` holds placeholders
  to the rows of their level), each planted first; the second build has 0
  defects, every cell equal to the hand calculation on both datasets, the
  engines agree. make test on 116dd74: 2727 passed; pushed 2026-12-11.
- P4 covers every decision of a kit (base, 2026-12-11, after the second
  build's P4 checked no decision: the scratch script's `only` was empty):
  `verify.p4_coverage` in `kits._attempt_m1` and `_check_m1`, the plant
  `gate2c.planted_coverage`; the probe check of gen-1a and gen-1b fails a
  study with nothing to check (`gate.nothing_to_check`, planted with no
  unit). 44f40f8. The report of gen-2c gives per kit the decisions P4
  checked. P4 on six decisions of the m1 kit (kept in
  /root/gen-rest/m1/k1p4): the five applicable ones separated, every pair,
  the two of the first build's defects among them; `pop.safety.rule` read
  and not applicable (probes.REACHES); the coverage check reports the 56
  others; 133 s, 15 builds.
- main c3ecbfc (read-1b, read-1c) merged as 21fe30e; make test 4 on
  b2fe3b0 cancelled after a minute so that one run (make test 5) covers
  the merge. make test 5 on a9290a7: 1 failed, 2961 passed; the failure
  was `test_the_gate_checks_see_their_planted_defects`, which still counted
  three plants of the probe check after 44f40f8 added a fourth (no unit);
  the test now counts four and names the new one (lesson 226: 225 before
  the merge of main 57442fe, 224 before that of 730c041, 221 before that
  of 27580f6, 204 before that of 65f7022, 196 before that of 2327578).
  The unit
  suite on a clean clone of c0eca9d (`scripts/clean_clone_gate.sh ops-1`,
  base's choice instead of make test in place): 2962 passed, gate ops-1
  passed; pushed 2026-12-11. main cf80a27 (ops-1 K2) merged as efb93c6.
- `specfirst rebuild` and `specfirst edit` refuse a kit of m1
  (`rebuild.m1_refusal`; base, 2026-12-11: m1 kits come with this part):
  `Rebuilder._tables`, and `score.candidate.Machine._tables` that a
  rebuild is held to, build every grid from one event, so a table could
  take another table's column order. The fix (`gold.ordered_for` per
  layout in both) is the record `i45.per-output-events` of
  standard/BACKLOG.yaml; it waits, as it may move the scorer's S9 plants
  on the pilot. `gen/layoutcheck.py` refuses a kit of m1 in its folder
  (`layoutcheck.m1_refusal`). tests/unit/test_m1_refusals.py, planted.
- the checks of the gate gen-1b run by hand on c0eca9d (identical hashes,
  CDISC CORE, controlled terms, probes on `gate.M1_SEEDS`; a scratch
  script under `resources hold`, 2026-12-11, CORE reports kept in
  /root/gen-rest/g1b/core): all four pass. CORE on 20 datasets (11 domains
  with VS), 86 to 94 findings each, none unexplained, every entry of
  `core_findings.yaml` needed: the file needs no new entry for m1. VS has
  no finding about its records; CORE cannot execute four of its rules
  (CORE-002061, -002101, -002120, -002121, entries `engine-*`), a limit
  for the report. Controlled terms: 1074721 values, 0 problems. Probes:
  44 or 45 decisions apply, 76 or 79 pairs, every probe logged and found.
- the SME numbers (ADR-048, decision 10): `python -m specfirst.gen.smefacts
  [--gen-1b DIR] [FOLDER...]` counts SME-94 to SME-97 on studies or m1
  kits (time points and positions, unscheduled visits, the body mass index
  against weight and height, subjects without a race) and prints SME-98
  (the rows of REACHES_M1 that limit a claim) and SME-99 (the readings
  marked READING) from the code. Numbers of the ten gen-1b studies in the
  new draft docs/reports/gen-1b.md; SME-93, SME-98, SME-99 and the R check
  of the twelve conformance columns in pharmaverseadam (all present at
  c7d3881) in docs/reports/gen-2c.md. Run again on the gate's studies and
  kits. The body mass index spreads from 7.8 to 60.5 kg/m2 (weight and
  height drawn apart, the slice's draws): a limit in the gen-1b report.
- found while listing SME-98, fixed in 2970530: the table by organ class and
  term had lost the row of `tfl.columns.arms` (REACHES_M1), so a kit drawing
  it by actual treatment from the first exposure record, placebo first,
  would not be written; no kit 1 to 10 of gen-2c or gen-1b draws it.
  The probe check's line counted the two SOC/PT parts as probes ("57 of
  55"); `gate.probes_line` gives them apart (84ed8d8).
- the R7 review of gen-1b, pass 1 (docs/reports/gen-1b.review.md, on
  005aad5): not signed, J1 to J3 block, J4 to J10 do not. Answered in
  bdd2965 and 017b45f (the report's section "The findings of the first
  review"): the parts of decision 4 for the demographics and vital signs
  tables (`statistic_at_rounding_half`, `category_with_zero_count`,
  `data_decimals_differ_from_stated` at `@tfl-demographics`, the first at
  `@tfl-vitals-by-visit` too; `probes.PER_TABLE`), the means at a half
  planted last (`plant_demog.LATE`, `plant_vitals.LATE`) and given a column
  or cell of a fitting size where none has one (`plant_demog._resize`:
  subjects who withdraw before day 2, or no longer evaluable;
  `plant_vitals._drop_values`: a test not done at a visit), kept only when
  every line planted before is still found (`probes.lines_hold`); the
  probe check by (entry, table) (`present.keys`, `present.serves`) and its
  plant in `gate.planted_probe_defects`; the m1 rows of REACHES in the m1
  log (J3); the amendment of ADR-048 for base's choice A (J4, proposed);
  `_find_after_end` checks the window (J6); plants of J7;
  `smefacts --pilot` (J9); Limits for J5, J8, J10.
  `sparse_categorical_row` passes over a row whose Fisher walk is above a
  quarter of `exact.MAX_TABLES` (kit 2 of the set gen-1b grew from 1.6 to
  2.5 million partial tables after planting). Unit tests of the touched
  files: 366 passed. The slice kits gen-2a 1 to 10: `differ: 0` against
  main cf80a27 (bdd2965).
- the R7 review of gen-1b, pass 2 (on ff13ecf): not signed; J1, J3 to J10
  settled in the code; J11 (a crash of the vital signs part after a
  refused resize) and J12 (two pilot numbers) block, with J2's totals
  still to recompute; J13 to J16 do not. Answered in 379d35d (the report's
  section "The findings of the second review"): J11's loop variable, J14
  the part's own cell (`plant_vitals.mean_texts`), J15 `lines_hold` after
  the age moves, J16 the lever test; J13 a line of the Limits (the hand
  calculation stops on a Fisher walk above `exact.MAX_TABLES`; gen-1b-7's
  race table needs 31 million). 370 unit tests of the gen files pass; the
  numbers are in the report: the robustness run (50 designs: every part
  planted, no problem of the probe check, 4 tables refused by the Fisher
  bound), the gate's four checks by hand on 379d35d (pass), `smefacts`
  (SME totals recomputed, the pilot's lines from `--pilot`), the slice
  compare (differ 0).
- the R7 review of gen-1b, pass 3 (on 67d9f0d): not signed, J17 blocks
  (the vital signs part took a cell the planned table does not show
  before it gave a shown cell a size; kit 2 of gen-1b, whose table then
  printed alike); J18, J19 slips of the report. Answered in 3e4ec01 (the
  order of the cells and `plant_vitals.table_apart`, three tests that fail
  on plant_vitals of 379d35d), e1ba922 and a3b28cf (the robustness run on
  3e4ec01, all 70 designs: every part in every twin, no problem, 6
  demographics tables refused by the Fisher bound; the ten gate studies'
  probe logs byte for byte those of the gate run of 379d35d). 372 unit
  tests of the gen files pass.
- the R7 review of gen-1b, pass 4 (on a3b28cf): SIGNED; J20 (a docstring)
  and J21 (the order of a block) do not block, answered in the next commit.
  Left for gen-1b: the gate on a clean clone after gen-3b's merge, and
  base's approval of the ADR-048 amendment of gen-1b (choice A).
- gen-2c, the bound of the exact Fisher test: the robustness run (70 m1
  designs on 3e4ec01) finds 6 demographics tables above `exact.MAX_TABLES`,
  among them kit 2 of the seed gen-2c, which P2 would refuse, failing the
  gate gen-2c. Base chose A (2026-12-12, for the owner): such a design is
  drawn again, with conditions; base approved the amendment of gen-2c of
  ADR-048 (55db6a6, replacing 82df2f4's proposed text) and the BACKLOG
  record `pv.fisher-large-tables`. The code (8e9cbef): both bounds, each
  with its own count (`kits.fisher_refusal`: `exact.walk_size` against
  `exact.MAX_TABLES`, the engines' `methods.fisher_exact_p` against
  `FISHER_MAX_TABLES`), `kits.fisher_walk`, `kits.m1_design`,
  `reference_demog.fisher_tables`; kit.yaml `designs_redrawn` (reason
  `fisher_walk`) only when a design was passed over; a refusal when the
  draws run out. Six tests, five plants that fail them. Slice compare on
  8e9cbef: differ 0 (kit 4 of gen-2a, read-2a's kept kit, among them).
  docs/reports/gen-2c.md, "A design over a bound ... is drawn again".
- gen-2c, the m1 kits of the gate (2026-12-12): no kit of gen-2c 1 to 10
  can be written yet, before the redraw or with it (both trees with the
  stand-in for gen-3b's home_of; the redraw changes kit 2 only). Fixed in
  a3105d6, each test failing under its plant: a treatment grouping of two
  analysis sets (`gold.resolve_groupings`), one treatment visit listed
  twice (tfl.vs.scope), ADAE.AEACN and AESER in `conformance.COLUMNS`
  (SME-93). Left, none in this track's files, sent to base with a
  recommendation each (one question, 2026-12-12; no answer yet): no
  `count.records` in the method registry (P4 builds every alternative, so
  every kit with the SOC/PT table fails); the engines' Fisher refusal of a
  P4 variant stops the kit (`mutate_outputs` catches GoldError only);
  statistics at an exact half rounded wrongly in doubles (kits 5 and 8).
  55db6a6 and a3105d6 not pushed until kits are written and compared.
  docs/reports/gen-2c.md, "The m1 kits of gen-2c: the first writing".
- base's approvals of 2026-12-12 (for the owner), each planted first:
  the method `count.records` (a9e858f, ac6da2a; Python and R, vectors,
  recompute template; registry.json and env/engines.json written again;
  SME-120); decision 7 as amended, a variant the engines refuse is not
  computed (7fae3e8, 5487a6a; counted apart, never separates; a claimed
  decision no computed variant separates is unfit); P2 at an exact half
  (6cd429a, 2fb295f; exact arithmetic, the printed other neighbour only,
  proof `half_in_floating_error`, counted per kit); (3), a change of the
  registry's rounding, dropped (SME-26 answer A stands). GENERATOR_M1
  `gen-2c.1` (4768f94); the slice's GENERATOR stays `read-2b.1`.
  ADR-048's amendment "what stopped the m1 kits of gen-2c".
- the third writing (2026-12-12) and its fixes: the shell check under
  subjects_and_events (f53a7e8, ce7fa8a); five ADVS columns for
  conformance and three rows of REACHES_M1 for the vital signs table
  (91ab717; SME-93 now 19 columns, 18 pharmaverseadam, ADVS.AVALU
  judged); the parts of three probes for the vital signs table
  (`plant_vitals`, 964a0de and 91ab717); `plant_demog._Lighter` keeps a
  later fresh subject under the weight probe (ee10cbb).
- kit 2: a decision whose every other value is refused (base's narrowed
  rule (a)): `kits.fisher_variants`, reason `fisher_walk_variant` in
  `designs_redrawn` (e223830 plants, d6c34d3 code, ADR paragraph to base
  with "ready"). main 449dcaf (exam-1, exam-2) merged as b8fc151; lesson
  renumbered 191 (196 after main b9ff762); `make install` run (pyrage).
- kit 10: P4 reads a variant's build where the gold build does not read
  the decision (bds.eot.record none sets nothing; 23a6d04, 181d2a8), and
  the matrix keeps the gold readers in `outputs` for the check, the
  others in `read_through_variants` (87c6704, bbcce1a; C1 of the first
  review). From 18bd37f a value's build is asked for every pair,
  separated or not (27fc9a8 plants; D2 of the second review: a claimed
  pair read only through a variant that the twin does not separate is
  unfit). ADR-048's paragraph on decision 3 proposed, for base.
- writings of the ten m1 kits of gen-2c (scratch, /root/gen-rest/k10 to
  k12, each with a stand-in for gen-3b's `documents.home_of`): on b8fc151
  kits 1 to 9 (kit 10 refused by P4); on 181d2a8 all ten, kits 1 to 9 the
  same bytes, B0 (no `fisher_variants`) the same but kit 2 (refused), the
  slice kits unchanged; on 3a185c5 all ten, kits 1 to 9 the same bytes
  again (P3 through `layers.mark` changes none), kit 10 differs in its
  matrix by C1's fix alone. `kits.check` of kits 10 and 2: P2 to P4 hold,
  the matrix decided again equals the kit's; every problem is one of the
  documents (no accepted text for the statements m1 adds, the summary
  over 60 lines, a slot check of the template of `demo.age.groups`),
  which gen-3b's store and summary rule are for: the gate gen-2c passes
  only on the merge of gen-3b.
- the robustness count of the two reasons (scratch `k9/robust4.py`, on
  922b470): of the 70 first designs, fisher_walk 11 (hand walk 7, the six
  of robust3 and the twin of gate seed 10; the engines' bound 4),
  fisher_walk_variant 1 (gen-rob 2), kept 58; in the report and
  pv.fisher-large-tables. The gate gen-1b calculates no table, so its two
  studies over a bound (seeds 7, 10) move no gate.
- the R7 review of gen-2c, pass 1 (on b8fc151 to 4bf5ba5): not signed;
  C1 (kit 10's check) and C2 (the report) block; answered in the report's
  section "The findings of the first review". Pass 2 (on a3fdfbb, the
  same reviewer): not signed; C1 settled, P3 through layers.mark right;
  D1 (gen-3b's summary limit of 80 lines for several families, the m1
  pages have 86 to 91): base, for the owner, 2026-12-12: option (a), 100
  lines of 110 for several families, a slice kit keeps 60 by 100; made in
  the merge of gen-3b after it lands (the plant first: 100 lines pass,
  101 fail), with an ADR-049 amendment of decision 9 whose text goes to
  base before the commit (draft in the scratch folder), and the gate
  gen-3b run on the merge too; D2 fixed in 18bd37f; D3 to D5
  corrected in the report and the ADR. The seventh writing (18bd37f,
  scratch k13): all ten kits the bytes of the sixth, kit 10's check as
  before. Pass 3 after the merge of gen-3b and the gates.
- SME block of this track's second part: SME-120 to SME-129 (base,
  2026-12-12); SME-120, which records a number of events counts, is
  written in docs/reports/gen-2c.md (recommended A, every ADAE record of
  the cell with AESEQ, pending SME review; base approved A as written,
  2026-12-12). At the merge into main: SME-120's "Current state" line and
  a note on the block SME-120 to SME-129 go into docs/state/sme-review.md
  (base, 2026-12-12).
- base approved for the owner (2026-12-12) the texts of
  gen-2c-texts-for-base-2026-12-12.md (shared notes): the paragraph on
  fisher_walk_variant (with the edit "the kit's own, which it lists
  first"), decision 3 after D2, the end of the P2 half rule, SME-120, the
  ADR-049 amendment of decision 9 (committed in the merge of gen-3b, with
  "approved by the base session 2026-12-12"; draft in the scratch folder,
  adr049-amend.md), C3 fail closed (in pv.fisher-large-tables), C4 as
  written (ADR-049's amendment and SME-120 committed in `aa2e4e2`).
- gen-3b is on main (`2327578`), merged here (`3d59980`; lessons 196 and
  197 of gen-2c are 204 and 205). `e3896bd`: `_attempt_m1` hands the split
  to `documents.write`; `kits.phrasing_problems`, gen-3b's held-out lines,
  shared by `check` and `_check_m1`; `MAX_LINES_FAMILIES = 100`, plants
  first. The stand-in `m1patch.py` is dropped (gen-3b's `home_of`).
- Fourth slice compare (main `2327578` against `e3896bd`): every file of
  the ten slice kits is main's but kit.yaml's `registry_sha256` (pins,
  unbound by read-2a's kept run). Eighth writing on `e3896bd`: all ten m1
  kits, the same designs, data, results, grids and matrices as the
  seventh; documents, decision citations and kit.yaml differ;
  `kits.check` 0 problems in each (docs/reports/gen-2c.md).
- exam/job.py `write_kits`, agreed with gen-docs (2026-12-13): its
  test_only refusal (track/gen3 `659c97c`) takes the signature, the
  refusals call and a block after `secrets += [...]`; exam's scope item of
  this track adds only `scope=entry.get("scope")` to the
  `genkits.generate` call, with the scope in the seed's entry of
  kits/seeds/seeds.yaml (`exam encrypt --scope`, checked by `exam
  check`). After the merge of gen-2c; whoever lands second resolves.
- Gates, on clean clones of the final commit, two chains (scratch
  `g3/chain.sh`): gen-1b, gen-2c, gen-3b, gen-2a, gen-2b, gen-3a,
  issue-29, exam-1, exam-2; read-1a, read-2a, read-2b, read-2c, read-1e,
  issue-32, repo-1, std-2b, std-3. The real-* gates, issue-31 and
  phmpt-1 are left out: no real kit names count.records (only the house
  ARS of the SOC/PT table, which real kits do not build), the machine's
  change is a branch for count.records alone, and their check "registry"
  is the one issue-32 and repo-1 run. Review pass 3 (D7) added gen-1a,
  std-2c1 and read-3a (a third chain); read-1d's checks are read-1e's.
  Pass 3 waits for the gates (D6, the read-2a bullet of the impact list,
  fixed). Then "ready" to base for a merge slot.
- The 21 gates on `0715a89` (2026-12-13, 05:04 to 20:25 UTC) all failed:
  each in `test_gen_scopes.py::test_a_slice_study_keeps_its_sdtm_design_and_truth`
  (the study names `GENERATOR`, which gen-3b's bump changed; the test now
  writes it under read-2b.1 and keeps its hashes, 9b591f8, lesson 228),
  gen-2c also in its check "kits" (the plant of an unused ADaM column did
  not copy gold/spec, 6dba8fd, lesson 229). Main `65f7022` merged
  (`9c34807`: refcheck and exam; no gen file; lessons renumbered to 221
  to 224). The 21 gates run again on clean clones of `9c34807` (scratch
  `g5/chain.sh`); main's new gates issue-43 and issue-39 are left out
  with the real-* gates (docs/reports/gen-2c.md).
- Main `27580f6` (read-3a) merged while those gates ran (base, 2026-12-13:
  do not stop them; merge, renumber, and by the queue rule rerun on a
  clean clone only the gates that read a file read-3a changed or where
  the merge conflicts in src/ or tests/). Conflict: docs/lessons.md alone
  (track/gen's lessons now 224 to 227). Reruns on the merge: gen-3b,
  read-2a, read-2b, read-2c, read-3a, read-1e, exam-2 (the harness's
  canary scan, runs, binding, api), repo-1 and issue-32 (docs/lessons.md;
  repo-1 also CHANGELOG.md and ADR-038), std-2c1 (standard/BACKLOG.yaml);
  each reason and each gate not rerun in docs/reports/gen-2c.md. Queue
  after read-3: gen-docs (track/gen3), then the next "ready".
- gen-2c failed again on `9c34807`, in its check "kits" alone: the plant
  of a twin without one family's probes (`gate2c.planted_without`) had
  never worked (it emptied the family's recipes and `probes.chosen`
  raises KeyError for a listed probe without one) and had never run (the
  plant before it failed on `0715a89`). Now `kits.plant_without`: each
  recipe of the family's module, `LATE` too, keeps its name and plants
  nothing (lesson 230, unit test in test_gen_gate2c.py). Only gen-2c's
  plant enters it. Fixed, P4 refused the twins without the probes of the
  demographics and of the vital signs, but kit 1 without those of the
  organ class and term table was written: its other data separate every
  pair of that table. The writer of an m1 kit now also holds the twin to
  the probe check of gen-1b (`kits.twin_coverage`, after P4), which
  refuses it; the ten kits of the gate seed pass it, and no gate but
  gen-2c writes an m1 kit (no kit's bytes change; GENERATOR_M1 stays).
  Review pass 4 (9fe8a60): the refusal named every table of a shared
  entry (D8); it now names the decisions, `<entry>@<unit>`, and the test
  holds each plant to its own family (80ca5e9). D9: the writer's new rule
  is ADR-048's amendment of gen-2c of 2026-12-14, approved by base with
  four edits (06f7cdb, docs only). Main `730c041` (exam-testonly) merged
  as `00d7809`; it added no rerun. Main `57442fe` (catalog-4c: the stated
  design of a kit, the scoring of asks, population flags by meaning)
  merged next; only lessons.md conflicted (main's 225 first; gen-2c's
  rows now 226 to 230). It changes modules that 19 of the 21 gates reach
  (harness.task, score.reading and score.report, specfirst.kit and the new
  kitdesign, gen.separate, edit.rebuild); gen-1a and gen-1b reach none and
  keep their result on `9c34807` (docs/reports/gen-2c.md). On the clean
  clone of the merge `8d21650`, gen-2a failed A5 in "pilot tests" with
  main's code: read-3a's K28 (`67cfc6c`) added two `except (ValueError,
  RecursionError)` lines to harness/api.py that yamaa also has, and main
  `57442fe` fails gen-2a, gen-2b, real-1, real-2, real-3a, real-3, real-5a
  and real-5b the same way. With
  base's yes, `ce837e9` (tests/pilot/test_pilot.py alone) counts that
  clause as an idiom; gen-2a and gen-2b run again on `ce837e9`, the other
  17 stand on `8d21650` (lesson 231).

### What M1 is

catalog@3 has four table families (`units`, kind `table_family`):
`tfl-demographics`, `tfl-ae-summary` (the slice, done), `tfl-ae-soc-pt`,
`tfl-vitals-by-visit`; open-default@3 has one ARS and one layout template
for each (outputs `Out_DM`, `Out_AESUM`, `Out_AESOCPT`, `Out_VS`) and the
datasets ADSL, ADAE and ADVS. A kit of the scope `m1` carries all four;
the slice kits stay (below).

### The decisions to add (catalog@3, PG-FIX designs)

A kit of the slice decides 22 or 23 entries; a kit of `m1` 62 or 63 pairs
(entry, unit), by the design (an efficacy-evaluable set or not; the ten
designs of the seed `gen-2a`, counted with `catalog.keys()` and
`applies_when`).

- `mod-demographics` (drawn now, at the house default before):
  `demo.age.groups`, `demo.race.pooling`, `demo.baseline.record`,
  `demo.bmi.rule`.
- `mod-bds-visits` (new): `bds.timepoint.handling`, `bds.baseline.rule`,
  `bds.window.table`, `bds.window.tiebreak`, `bds.unscheduled.use`,
  `bds.eot.record`.
- The entries of every family, once per family that has them:
  `tfl.output.include`, `tfl.population`, `tfl.columns.arms`,
  `tfl.columns.total`, `tfl.rounding.rule` (four families),
  `tfl.percent.format` (demographics, AE summary, SOC/PT),
  `tfl.decimals.rule` (demographics, vital signs).
- `tfl-demographics`: `tfl.demog.rows` (no default: always stated),
  `tfl.demog.stats`, `tfl.denominator`, `tfl.quantile.definition`,
  `tfl.pvalue.format`, `tfl.tests.include`.
- `tfl-ae-soc-pt`: `tfl.ae.socpt.sort`, `tfl.ae.socpt.threshold`,
  `tfl.ae.socpt.counts`.
- `tfl-vitals-by-visit`: `tfl.vs.scope` (no default: always stated),
  `tfl.vs.layout`.

### The probes to add (catalog@3 probes.yaml; none has a recipe yet)

- Demographics: `age_at_cut_points`, `race_value_the_map_regroups`,
  `weight_at_screening_and_day_1`, `collected_bmi_differs_from_derived`,
  `derived_bmi_with_more_decimals`, `missing_characteristic_value`,
  `group_size_separating_quantiles`, `sparse_categorical_row`,
  `pvalue_below_display_limit` (stress), `pvalue_column_shown`
  (structural).
- Vital signs: `day_1_value_after_first_dose_time`,
  `only_unscheduled_predose_value`,
  `record_in_other_window_than_collected_visit`,
  `record_in_gap_between_protocol_windows`,
  `two_records_equally_far_from_target`,
  `two_records_in_window_later_one_farther`,
  `two_time_points_of_one_parameter_in_one_visit`,
  `two_positions_at_one_time_point_in_one_visit` (stress),
  `unscheduled_record_inside_window` (stress),
  `last_visit_after_treatment_end`, `last_visit_early`,
  `end_of_treatment_visit_shown` (structural),
  `data_decimals_differ_from_stated` (also demographics).
- SOC/PT: `term_frequency_order_not_alphabetical`,
  `term_order_differs_between_columns`,
  `soc_frequency_order_not_alphabetical`, `term_at_display_threshold`,
  `terms_with_equal_frequency` (stress).
- Recipes that exist and now serve more tables: `statistic_at_rounding_half`
  (one counted column or statistic per table that the kit includes, each
  for that table's own set, grouping, rounding rule and decimals: a percent
  of a term for SOC/PT, a mean of an integer measurement at a half for
  demographics and vital signs), `category_with_zero_count` (a term and a
  category in one arm and not another), `randomized_never_dosed` and
  `dosed_without_postbaseline_value` (inside each table's set).
- Every recipe gets its finder in `present.FINDERS` and a planted defect in
  the tests (rule R5).

### What changes in the generator

- Design model (`pgfix`, `design`): the vital signs measured at time points
  in some visits (VSTPT, VSTPTNUM, a reference to the dose) and in two
  positions (VSPOS); a collected body mass index in some designs; the
  protocol windows of every visit stated (they are: `windowLower`,
  `windowUpper`); unscheduled visits that measure vital signs. New draws
  take new child streams, so the draws of today stay as they are.
- Subject process (`subjects`): times of collection on the first dose date;
  records off the target day, inside and between windows; ages and races
  the probes need; a missing value of a categorical characteristic; an
  adverse event dictionary whose frequencies the sort and threshold probes
  can set.
- SDTM writers (`sdtm`, `define`): VS with VSTPT, VSTPTNUM, VSPOS, VSDTC
  with a time, unscheduled VISIT and VISITNUM; SV for unscheduled visits;
  Define-XML for every new variable; `core_findings.yaml` explains what
  CORE reports on the new records.
- Decisions (`decisions`, `probes.REACHES`): a value per (entry, unit), as
  the records already are; `REACHES` per output (an entry may be read by
  several tables; it is applicable when an included output reads it and no
  other decision of the kit makes its alternatives give the same output on
  any data of the design that follow SDTMIG v3.4, as ADR-023 reads the
  gate). New rows of kind (a), for example: `tfl.quantile.definition` only
  with quartiles; `tfl.pvalue.format` only with tests; `bds.eot.record`
  `none` only where `tfl.vs.scope` shows the visit End of Treatment.
- Gold (`gold`, `kits`): the four outputs compiled and built, ADVS
  included, with both engines; grids by `specfirst.machine.grid` (layout
  spec v0, as the slice since std-2c2).
- P2 (`reference`): the hand calculation of the three families from SDTM
  rows and decision values, by the words of the entries, sharing no code
  with the compiler, yamaa, the engines, the registry or the grid builder
  (ADR-007, decision 5): demographics (counts, percents, n, mean, SD,
  median, quartiles by sas5 and r7, minimum, maximum, ANOVA, chi-square
  and Fisher's exact test for r x c tables, the decimals rule), SOC/PT
  (subjects and events by organ class and term, the three sorts, the
  threshold), vital signs by visit (baseline, windows, tiebreak,
  unscheduled records, time points, end of treatment, value and change).
- P3: "no spec element is unused" (owed since gen-2a): with four outputs
  the check fails on an ADaM column no cell reads unless it is listed as a
  conformance variable (the house specs carry no `conformance_only` tag; a
  list in gen, and a note to the std track for open-default@4).
- P4 (`verify`): the mutation of every decision over every output of the
  kit; the matrix names per decision the outputs that read it.
- Scenarios (`decisions.SCENARIOS` for `m1`): over a set of ten every
  decision is read and claimed in some kit; one kit of ten leaves one
  family out (`tfl.output.include` not_included).

### What changes in a kit's files (scope `m1`)

- `kit.yaml`: `scope: m1` in place of `slice`, `outputs` lists four, the
  properties per output; `GENERATOR` new.
- `gold/decisions.jsonl`: 62 or 63 records; `gold/identifiability.json`:
  one entry per (entry, unit), with the outputs that read it.
- `gold/spec/`: adam/advs.yaml, layout/ of four outputs, one ARS file with
  four outputs; `gold/data/adam/advs.parquet`; `gold/grid/` and
  `gold/out/` for `Out_DM`, `Out_AESUM`, `Out_AESOCPT`, `Out_VS`;
  `gold/reference/<output>.json` for each; the same under `twin/gold/`.
- `inputs/data/sdtm/vs.*` and `sv.*` with the new variables and records;
  `probes.jsonl` with the new probes.
- `inputs/docs/` and `gold/docs/`: written by `documents` for the units of
  the scope, as today (gen-3b fills the store of the natural form for the
  new statements; until then those paragraphs are `missing`, which
  `kits.check` counts (the gate gen-2c's check `kits`, as gen-2c's sixth
  writing showed), as does the gate gen-3a on slice kits).

### The slice stays

`kits.generate` takes the scope. The gates of the slice and of the read
track keep kits of the scope `ae-summary-first` of the seed `gen-2a`
(gen-2a, gen-2b, gen-3a, read-1a, read-2a, read-2b, read-2c, issue-29).
Their kits get new bytes from the new `GENERATOR` (and the two texts of H8
are corrected then); their decision vectors are to stay the same, so the
store of the natural form needs no text for them. read-2a's kept dry run
is made again once per merge that changes a slice kit (pre-approved, USD 5
a run at most; base is told first).

### Parts and gates

- gen-1b: the design model, the subject process, the SDTM writers and the
  probe recipes for every M1 decision. Gate `gen-1b`, the gate of gen-1:
  for 10 seeds (`gen-1b-1` to `-10`, each with the vector of scenario n of
  `m1`), visible and twin SDTM pass CDISC CORE with no unexplained error;
  generating again gives identical hashes; `probes.jsonl` shows at least
  one probe in the twin for every pair of alternatives of every M1
  decision that applies to the design. Each check fails first on planted
  defects. The gate gen-1a stays as it is.
- gen-2c: kits of the scope `m1`. Gate `gen-2c`, the gate of gen-2: 10
  kits of the seed `gen-2c` pass P1 to P4; every applicable decision is
  separated on the twin; the engines agree; splits and held-out factors as
  in gen-2a. Plants: a kit whose twin lacks a probe of each new family must
  not be written; a reference defect per family; an orphan ADaM column.
- Order of the work: the vector per (entry, unit) and the scope first
  (slice vectors unchanged, a test holds it); then SOC/PT (ADAE exists),
  demographics, vital signs; then the gates, the review (R7) and clean
  clones of gen-1b and gen-2c and of every gate that uses slice kits.
- Domain choices go by recommendation, pending SME review, with a section
  "Numbers for SME-..." in the report (time point and position names,
  unscheduled visit names and numbers, the collected body mass index, the
  missing categorical value).

How to run things:

- After merging `main`: `make install` once; `specfirst doctor`.
- `specfirst gate gen-2a` writes ten kits twice (20 builds, four at a
  time) and decides each again: about 15 minutes. `specfirst gate gen-1a`
  takes about 20 minutes, nearly all of it CORE. A gate takes its slot of
  the heavy lock itself; every other test suite or generator run goes
  through `python -m specfirst.resources hold JOB -- CMD`, never `flock` by
  hand (ADR-034 and its amendments; lesson 32).
- One kit takes about a minute and a half without R. A kit that does not
  separate a decision the output reads is not written (no second vector).
- `scripts/clean_clone_gate.sh <wp>` runs a gate on a clone under `/tmp`;
  when it ends it copies the clone's `build/gates/<wp>/` into the
  checkout's `build/gates/<wp>/clone/` and deletes the clone (lesson 73;
  `SPECFIRST_KEEP_CLONE=1` keeps it). Lesson 39 counted on WSL clearing
  `/tmp`; it does not while sessions run commands, so nothing outside the
  copied folder lasts.

## gen-3b: what it holds (2026-12-12, session gen-docs)

Worktree `specfirst-gen3`, branch `track/gen3`, from `main` `a257938`,
with `main` merged in six times, the last `e28212b` (`b4c0576`). The
rest of gen-3 (PLAN.md 13.5) for every M1 family. Choices:
docs/decisions/ADR-049.md, accepted by the base session for the owner on
2026-12-10 (it supersedes the plan this section held before). Report:
docs/reports/gen-3b.md.

What the part does:

- The model rewrites the 105 statement templates of catalog@3 (one per
  entry and alternative, `{slot}` and `{output}` kept), not the statements
  of a kit: the store `src/specfirst/gen/rewrites/families/<family>.jsonl`
  covers every seed and holds no statement of any kit (append only; the
  older `paragraphs.jsonl` stays for the kits that cite it).
- Families: `m1` (reworded) and `m2` (moved further), open, drawn by a
  kit of split train, dev or test by its seed; `h0-test`, a public
  stand-in of the held-out family, marked test-only (`test_only: true` in
  each record, `documents.test_only` in a kit's manifest), which a sealed
  kit draws alone. No text of m1 or m2 equals the statement or the other
  family's text. The real held-out family is written in gen-3c only,
  encrypted to the exam's recipient; no text of it exists before then.
- Each template is read back on two renderings (probe values; edge values:
  0 and 1, one item, the longest text, another table family), each
  read-back bound to the SHA-256 of the text it read. Every read-back
  request holds planted items (a condition added; another alternative's
  statement), and a call that misses one records nothing.
- `decisions.HELD_OUT["phrasing"]`; `kits._attempt` passes the split to
  `documents.write`; `kits.check` fails a sealed kit with an open family
  or none of the held-out one, and any other kit with a paragraph of it
  (agreed with gen-rest, who adds the same lines to `_attempt_m1` and
  `_check_m1`).
- The documents of every M1 unit: a home for every decision
  (`documents.home_of`), the SAP section "Analysis visits and baseline
  values" and one subsection of "Planned outputs" per table family.
- The read track: `harness.knowledge.store_paragraphs` reads the families
  (the literal runs of each template, six words); `runs.store_prose` takes
  the open families and leaves the held-out one out (read-3 and rounds
  told).
- `GENERATOR = "gen-1b.1"`, the one bump shared with gen-1b (agreed with
  gen-rest: made by the part that reaches `main` first).

The store: m1, m2 and h0-test 105 of 105 accepted each, every rewrite on
its first read-back; median likeness to the standard form m1 0.830, m2
0.638; 622 planted items caught. The part made 36 calls of Sonnet
subagents (2,940,173 tokens), all recorded. 15 of them are voided and
count for nothing: the 3 of the pilot in a scratch store (`07c16f7`), and
the 12 of the read-back pass whose requests had the defect fixed in
`fa0a047`. The store holds 49 calls in all (3,670,079 tokens), and the
gate holds each call's files to their hashes. SME-91 (the briefs of the
families) and SME-92 (the headings) are in the report, section "Numbers
for SME-91 and SME-92".

How to run the loop (each step prints what it decided; a subagent reads
one request file and writes one answer file):

```text
specfirst gen natural requests --family m1|m2 [--part I/N] --out R.json
specfirst gen natural propose A.json --family F --call ID --request R.json --message M.txt --tokens N --tool-uses N --seconds N
specfirst gen natural stand-in --templates
specfirst gen natural readback-requests --templates [--part I/N] [--filler] --out R.json
specfirst gen natural readback A.json --templates --call ID --request R.json --message M.txt --tokens N --tool-uses N --seconds N
specfirst gen natural void A.json --templates|--family F --call ID --request R.json --message M.txt --tokens N --tool-uses N --seconds N --voided-by COMMIT --reason TEXT
specfirst gen natural status
```

Done for the merge of gen-3b: `make test` on each merge of `main` and on
`d2c2b15`; read-2a and read-2b on clean clones of `722f484` (`main`'s
harness changed); gen-3b, read-1a, read-2a, read-2b and read-2c on clean
clones of `b4c0576` (`main`'s harness and scorer changed); the gates (see "Passed"; the table is in the report's
Verdict); the review, signed in pass 3; read-2a's kept dry run made again
after the bump (`R-task-6cf99148646a`, USD 0.7380, the base session's
approval for the owner).

Next: **gen-3c** (after gen-rest's kits of every family are on `main`): the
gen-3 gate on those kits, the probes visible per kit, the ask demo with
their data, and the real held-out family, encrypted to the exam's
recipient (only its ciphertext and SHA-256 committed). gen-3c also takes
the limits in docs/reports/gen-3b.md, section "Limits, carried to gen-3c":
- canaries per accepted text of the held-out family, and a denial plant
  that removes the store only (G6);
- planted read-back items that leave out a clause (G7);
- each stored read-back rebuilt from its call's answer, and the planted
  items counted again (G9).

Handed over by track exam (2026-12-12, at the base session's request): the
exam code's part of ADR-049, in src/specfirst/exam/, once gen-3b is on
`main` (exam-1 and exam-2 are on it from `b3e7a87`; merge `main` first):
- `specfirst exam kits` refuses a sealed seed's kit set whose manifest
  says `documents.test_only`, before the paid round: a second guard beside
  ADR-046 decision 10 (`exam/job.py`: `refusals`, and `write_kits`, which
  calls `genkits.generate`). Under ADR-049 every sealed kit is written in
  `h0-test`, so the refusal holds every sealed seed until gen-3c;
- the gate exam-2's check "the job" (`exam/sealgate.py`) writes kits 1 to
  5 of a throwaway sealed seed `sealed-1` and runs a sealed round on them:
  the refusal must leave that path open, or the gate needs a kit set that
  ADR-049 allows (exam-2 review P11-F2). The way is proposed to track exam
  before it is written;
- with the real held-out family (gen-3c), the exam job checks its
  ciphertext and SHA-256 (`exam/seeds.py` `problems`, or `job.refusals`).

Each refusal is planted first (R5); `make test` and the gate exam-2 run on
a clean clone of the final commit; an amendment of ADR-041 goes to the
base session first. gen-rest changes the same `write_kits` (its scope
items): agree the lines with it.

## Handed over by base-0

- CDISC CORE: installed by gen-1a through `env/` (docs/decisions/ADR-006.md).

## exam: where reading rules were learned, seen kits, sealed seeds (issues #37 and #57)

Worktree `specfirst-exam`, branch `track/exam`; ADR-041. exam-1 is issue #37,
exam-2 is issue #57 (in progress).

exam-1 (issue #37; report docs/reports/exam-1.md, gate `specfirst gate exam-1`):

- `standard/provenance/catalog@<n>.yaml`: each paragraph and bullet of the
  reading notes of a catalog version, by its entry and anchor (12 hex
  digits of the SHA-256 of its text), with its evidence: a source, the
  catalog entry, a kit by split (a gate kit by number; any other kit by its
  `seed_sha256` only), or a study of tier B or C (`provenance.STUDIES`:
  the pilot, kn189, kn564, and the four PHMPT studies of ADR-043, with
  BNT162-01 reserved for its reading exam; a catalog source that holds
  PHMPT documents must join `provenance.STUDY_SOURCES` when it is added,
  review N4). Outside every version
  folder and every task folder; catalog@1 to @3 backfilled from the history
  (ADR-041, decision 5).
- `specfirst run provenance [--stub LABEL]` (`specfirst.harness.provenance`):
  every item has a record; a new item of a draft learned from held-out
  evidence alone is refused (in any version but catalog@1 to @3, frozen or
  not); `{entry}` counts for the item's own entry only, and for a new or
  removed item only when the entry's file changed; a carried item keeps its
  evidence; pruning is one way. Items of catalog@1 to @3 (reconstructed,
  `provenance.RECONSTRUCTED`) learned from held-out evidence alone are
  listed to prune: nine today (one of catalog@1, four of catalog@2, four of
  catalog@3), all from the pilot or the ARS example of its displays, which
  counts as the pilot (ADR-041, decisions 3 and 5, point D). Also in `specfirst run
  skills` and in unit tests of the committed standard (CI), one of which
  holds that a bullet naming an alternative whose only sources are the
  pilot's documents cites the study.
- `kits/seen.yaml` (`specfirst.gen.splits`, `specfirst gen seen [check|add]`):
  dev and test kits read beyond their aggregate scores, per unit, by split
  and `seed_sha256`; the kit's number and ID go beside its seed file
  (`<seed file>.kits.yaml`). `add` refuses a seed file of fewer than 32
  characters: a dev, test or sealed seed holds at least 128 bits of
  randomness (`python3 -c "import secrets; print(secrets.token_hex(32))"`;
  kits/README.md). Empty at exam-1: the four dev kits of ADR-016 are marked
  by the base session after exam-1 is on main (ADR-041, "For the owner", C;
  approved 2026-12-08). The command, run from a checkout of main with
  `. scripts/env.sh`, with SEED the dev seed file of 2026-11-19 and KIT5,
  KIT6, KIT7, KIT15 the folders of its kits 5, 6, 7 and 15 (each with its
  kit.yaml), all outside every checkout:

  ```text
  for kit in "$KIT5" "$KIT6" "$KIT7" "$KIT15"; do
    for unit in mod-treatment mod-populations mod-ae-emergence tfl-ae-summary; do
      specfirst gen seen add --kit "$kit" --unit "$unit" --by person \
        --read records --date 2026-11-19 --seed-file "$SEED" || break 2
    done
  done
  specfirst gen seen check
  ```

  It writes 16 rows into kits/seen.yaml (commit them) and
  `$SEED.kits.yaml` beside the seed file (never commit it). If the seed
  file holds fewer than 32 characters, the first `add` refuses it and
  nothing is written: the question goes to the owner.
- A score's lines by unit end with `seen` (`1 of 1`, `0 of 1`, `train`, `-`);
  `splits.seen_count` for a summary over kits (the round record of #47).
- A new catalog version needs its provenance file from its first commit:
  exam-1 merges after catalog4 is on main and writes
  `standard/provenance/catalog@4.yaml` when it merges main.
- Gates on clean clones of `3907340` (the last commit that changes code):
  exam-1, read-2a, read-1a and gen-2a pass, 2208 unit tests each
  (docs/reports/exam-1.md, "The gate on clean clones"; logs
  docs/reports/exam-1*.gate.log). The review is signed (pass 3). Main
  `6b83949` (read-1d, #47) is merged into track/exam; its conflict in
  src/specfirst/gates.py (both sides kept) means the touched gates run again
  on clean clones before exam-1 merges. Lessons 110 and 111 of the review
  are 149 and 150 (renumbered after the merges of ops, site-2 and real-6). Before
  the merge: catalog@4 on main, its provenance written.
- exam-2 (issue #57; ADR-041, decisions 10 to 16; docs/exam.md;
  docs/reports/exam-2.md): seed files encrypted with pyrage 1.4.0 to the
  owner's key (kits/seeds/, no recipient and no seed yet), the job
  .github/workflows/exam.yml (kits, round, record, log, one upload: the
  round records), the gate exam-2 (a throwaway key pair, planted API
  answers; no model is called). Until the owner's steps (ADR-041 point E)
  the job reports which is missing, writes no kit and passes. Every
  checkout runs `make install` once after the merge (pyrage). Limit: the
  API reader's api.json has no input selection or unit hashes (ADR-037,
  decision 13, read track), so a record of the job counts its runs
  `set_unknown`. PLAN.md text (point G) waits for the base session.
  Review N5 of read-1e (issue #52) holds by construction: each seed names
  its kits, a sealed seed its one freeze, written once; a freeze has one
  sealed seed (ADR-041, decision 11; agreed with the rounds session, its
  option S1). A seed of kits/seeds/ is the exam's alone. Follow-up: when
  read-1e's `conditions.kit_sets` (round@0, ADR-046) is on main,
  `job.record_round` passes `kit_sets="seeds"` to `rounds.make`, with a test.
  The first review (on 0f15048) did not sign; its findings F1 to F8 and
  notes N1 to N9 are answered (docs/reports/exam-2.md, "The review and what
  changed"): one freeze-tag form (`roundcheck.FREEZE`); a sealed exam waits
  while `job.SEALED_WAITS` names ADR-037 decision 13 (the read track lifts
  it with that change; the gate fails if a dev record scores a line while
  it is set); a sealed seed is no other seed of the index; the plaintext
  check reads runs inside lines, seen kits' set seeds and, with `exam check
  --history`, every blob of the history (the job's first step); the gate
  runs the job's steps as processes and checks their output; the workflow
  check holds job and step keys, the checkout's `with` and every script;
  the mask commands go to descriptor 3; `encrypt --new`; the guide keeps the
  key and seeds off the agents' machine. Lessons 151 to 153.
  Pass 2 (P2-F1: the workflow's keys and every step's `env`, word for
  word) and pass 3 (P3-F1: the reviewed pins and the order of the steps;
  P3-F2: every script character for character, lesson 154) are answered
  too; a seed file's seed is 64 hexadecimal digits. Passes 4 and 5 (P4-F1,
  P5-F1: the key goes into the secret with no editor, no clipboard history
  and in a private window of the browser, docs/exam.md step 3) are
  answered. Review pass 6 signed cc69436 and pass 7 signed c68320a (its
  notes: docs/exam.md step 3, the texts of the limit and the report);
  pass 7's notes are answered in step 3 (lettered steps a to f, the
  password manager's web vault), "The limit, stated", ADR-041 point E, the
  report's order and this file; pass 8 signed b697ca6, and its notes are
  answered in step 3, the texts of the limit, the report and this file;
  pass 9 signed 1085a7f with no finding, and its notes P9-N1 to P9-N3
  (docs/exam.md step 3 b and the texts of the limit) stay open for a later
  pass (the report lists them). Status: on track/exam with main (real-6 and after)
  merged; the clean-clone gates of the final commit are next, and the
  merge waits for catalog4 with exam-1.
