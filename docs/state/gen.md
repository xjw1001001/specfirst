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
  set). Both texts stand in the bytes of every kit; they change with the
  next `GENERATOR` (finding H8 of the gen-2b review). A decision that the output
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
- With the next `GENERATOR` (finding H8 of the gen-2b review, not
  blocking): the note of the row of `pop.safety.rule` in `probes.REACHES`
  says "only a table on the safety set reads the rule" (the efficacy-
  evaluable set reads it too), and `verify.NO_PROBE` says "on any data of
  this design that follow SDTMIG v3.4" where the premise is that the study
  records a randomization for every subject with an arm. Both stand in the
  bytes of every kit (the log of probes, the matrix), so they wait for a
  change that makes new kits anyway.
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

## Next

- read-2a (needs read-1a and gen-3a): the task folder takes `inputs/` of a
  kit (the natural documents in `inputs/docs/`); `specfirst ask` answers from
  `gold/oracle.yaml`. See "The documents of a kit".
- Then the rest of gen-1, gen-2 and gen-3. For gen-3: gen-3b (below; see
  "Passed") did the documents of every M1 family, two open phrasing
  families of every statement template, rewrites further from the
  standard form, and the mechanism of the held-out family with a test-only
  stand-in; gen-3c is next: the gate on gen-rest's kits and the real
  held-out family (section 6.7).
- The rework owed before the gate of the full gen-2 (the owner's answer of
  2026-11-17 on finding G1 of the gen-2a review) is done: part gen-2b,
  ADR-023 (see "Passed").

How to run things:

- After merging `main`: `make install` once; `specfirst doctor`.
- `specfirst gate gen-2a` writes ten kits twice (20 builds, four at a
  time) and decides each again: about 15 minutes. `specfirst gate gen-1a`
  takes about 20 minutes, nearly all of it CORE. Wrap every gate, test
  suite or generator run in `flock /run/lock/specfirst-heavy.lock
  <command>` (lesson 32).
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
