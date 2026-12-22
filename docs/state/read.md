# Track read

Result: scorer, harness, reader agent, first scores (PLAN.md section 13.6),
first for the slice "adverse event summary first" (ADR-005).

## Passed

- read-3a (2026-12-11): fresh runs, their provenance and their spread;
  the API reader in run.json (issue #40 and G1 to G6 of read-2c, ADR-038,
  ADR-037's amendment; section "read-3" below). An API run writes
  run.json, record version 2, and logs its asks; every run record and
  every score line names its provenance (`fresh`, `stored`, `replayed`,
  `none`, `unknown` before read-3a), and every record its `purpose`;
  `runs.no_score` gives the reason a run has no score; `specfirst run
  repeats` gives per dimension the mean and range of three fresh runs or
  more and a difference only where the ranges do not overlap; `run round
  --repeats N`, `run arm --repeat N` and `run arm --cap USD` (ADR-016's
  rule for every repeat). The round record of read-1d reads an API run in
  run.json as one (`a5de975`, `1b25784`). Report: docs/reports/read-3a.md.
  Review: docs/reports/read-3a.review.md (pass 1 of `8d1abea` not signed,
  K1 to K4 blocking; signed in pass 2, K11 to K16 left open, section
  "read-3"). The gates read-3a (14 of 14), read-1d (10 of 10), read-2c
  (18 of 18) and read-2b (15 of 15) passed on clean clones of `9dd223c`,
  read-2a (19 of 19) on `9ab3ac6`, the merge of main with the methods of
  issue #32; read-3a again on `1a092ea`, the merge of ops-1's four slots
  (2511 unit tests). Merged into main as `4a2ff9f` (2026-12-11; track/read
  at `4f329b2`); CI on main green (runs 48748395280, ci, 48748395265,
  reader, and 48748395184, pages). Model use: none; spend: USD 0. The
  amendment of ADR-038 (2026-12-11) closes K11 to K14 on track/read
  (`b5010e9`; review pass 3 signed; section "read-3"). Its second
  amendment closes K17 to K22 and widens the canary scan (item 4), and
  review pass 4's K23 to K27 are closed with it, and the false positive
  the gate read-2a found on `b80a769` (`481b4b1`; pass 4 and its three
  subsections signed; the gates read-3a, read-2a, read-2c, read-2b and
  read-1d on clean clones of `481b4b1`). The first live
  round waits for the owner's amount (30 runs on the dev kits 16, 17,
  25, 26 and 27, a cap of USD 25 recommended) and for K28, K29 and K30
  (below), fixed before any live round.

- read-1b and read-1c (2026-12-09): output identity and the plan as a
  score (issue #38), the parts of an output scored apart (issue #50);
  ADR-033 (section "read-1b and read-1c" below). An output is a family
  and a variant key; `specfirst kit cut` takes every component of a table
  or none; the pilot kit states `design.features`, which every caller
  reads from the kit of its own root; the build score gives the plan
  (recall and precision over variant IDs, missing and extra by axis) and
  a verdict per part (titles, column headers, row labels, cells,
  footnotes), rows paired in two passes. Reports: docs/reports/read-1b.md,
  docs/reports/read-1c.md. Reviews: docs/reports/read-1b.review.md (pass
  1 not signed for F1; pass 2 signed on G1 to G4; pass 3 signed on H1;
  all met) and docs/reports/read-1c.review.md (pass 1 not signed for F1
  and F2; pass 2 signed). Ten gates passed on clean clones of `66a3fe7`:
  read-1b, read-1c, read-1a, read-2a, read-2c, real-3, real-5b, std-2b,
  std-2d, std-3; after the merges of `main`, read-1b and real-6 on
  `13da6ac`, read-1b and read-1c on `6acdc19`, and `make test` and
  `make lint` (the gate read-1b) on `9a417f4`. Model use: none;
  spend: USD 0. SME-54, SME-55 and SME-56 wait for a subject matter
  expert.

- read-2b (2026-12-08): the hash of a unit, the input set of a run, leak
  proofs that do not rely on the reader (issues #46, #51 and #44,
  ADR-031; section "read-2b" below). run.json is record version 2
  (`units`, `core`, `machine`, `inputs`), binding.json of a kept run
  format 2; `specfirst unit hash|current|pair`; `--inputs
  docs|person|extra:<names>`; a generated kit holds inputs/person/
  (generator `read-2b.1`); the builder takes a file of a kit only through
  the allow list; a scrambled copy of gold gives the same task bytes; a
  trace of what the steps before a run open. The kept dry run is
  `R-task-65d0aae26078` (below). Report: docs/reports/read-2b.md. Review:
  docs/reports/read-2b.review.md (pass 1 of `b7a5e59` not signed, H1 to
  H3; pass 2, part 1 of `8b55e5c`, P2-H1; signed in pass 2, part 2, for
  `854c01c`, the code of `e6a98d1`). The gates
  read-2b (15 of 15), read-2a (19 of 19), read-1a (14 of 14), gen-2a (13
  of 13), gen-3a (15 of 15) and read-2c (18 of 18) passed on clean clones
  of `e6a98d1`, the merge of main `9d41fad`. Merged into main as
  `bad3089` (2026-12-08; track/read at `467ad17`); CI on main green (runs
  48137276232, ci, and 48137276071, reader). Model use: the kept dry run
  made again once, USD 0.7842. With record version 2 on main, read-2c's
  open step (an API run's keys into run.json) can be taken up.

- read-2c (2026-12-08): the reader through the public API (issues #41 and
  #53, ADR-037; section "read-2c" below). Answers come back as name/value
  text, are read back by slot type and converted without loss (393
  existing records, 260 probes); a failed run is recorded with its kind
  and never scored; answers are cached by request key and replayed byte
  for byte; each round has a ledger held to its run records; the workflow
  `reader.yml` has a replay job and a live job held by `specfirst run
  workflow`. Report: docs/reports/read-2c.md. Review:
  docs/reports/read-2c.review.md (pass 1 of `3db80fe` not signed, F1 to
  F3 blocking; pass 2 signed). The gates read-2c (18 of 18) and read-2a
  (19 of 19) passed on clean clones of `59f40a3` and of the merge of main
  `ceca528`. Model use: none; spend: USD 0. No live call: the owner's
  environment, key and amount come first.

- adr-017 (2026-11-20): carries out ADR-017, which the owner approved for
  the slice only (2026-11-19). A kept dry run of arm R is bound by bytes to
  everything the reader of the slice reads and the check scores or scans
  against, and by version to the method registry (the entries the slice
  reaches on kit 4 of the gate seed: `count.subjects`, `percent.subjects`,
  `display.pattern`, `display.round.half_away_from_zero`) and to kit.yaml
  without `pins`; its outputs are written again from its transcript and
  tied to the record (K4 of the real-5a review). New: `harness/binding.py`,
  binding.json beside every kept run (`runs.keep`), `runs.held`,
  `specfirst run bind` (decision 6, no model call), the plants of decision
  7 in the gate read-2a. R-task-04119188ff71 has its binding.json. A new R
  or pyarrow still makes the run stale (ADR-017, "Found while carrying it
  out"); the owner keeps it so (2026-11-20, "Open"). Report:
  docs/reports/adr-017.md. Review:
  docs/reports/adr-017.review.md (signed in pass 2; pass 1 found F1, the
  engines, and F2, a check without a plant of its own, both fixed). The
  gates read-2a (19 of 19) and read-1a (14 of 14) passed on clean clones
  of `13b946e`. Model use: none. real-5b may merge once this is on `main`
  (the owner's answer).

- slice-ae-summary (2026-11-19): the report of ADR-005, decision 1, last
  paragraph: the first scores of the slice on four dev kits (kits 5, 6, 7
  and 15 of a dev seed whose file lies outside every checkout), arms S, R
  and C at stages T and C, and the pilot of decision 5 (stage T on the
  reference ADaM of CDISCPILOT01, arms S and R, arm R reading the real
  SAP). Not a delivery: N3 applies first. Report:
  docs/reports/slice-ae-summary.md. Review:
  docs/reports/slice-ae-summary.review.md (signed in its third pass; pass
  1 found a decision of a dev kit named with its gold class, pass 2 the
  same pairing in unpushed commits, both fixed before anything was
  pushed). Choices: docs/decisions/ADR-016.md. The owner's answers
  (2026-11-19, relayed by the base session): the first scores stand with
  the limit stated that 8 of the 66 decision paragraphs are the phrasing
  template (Q2); no more runs (Q3). The gates read-2a and read-1a passed
  on clean clones of `0a58979` (this part with `main` `548c0f5` merged in).
  Nine runs of arm R, USD 4.05 computed from the tokens, within the
  owner's USD 10. No run folder, task, transcript or log of these runs is
  in the repository (ADR-016, decision 4); the report holds their numbers
  and command output, values of dev kits withheld. Kits, logs and the
  pilot folder lie in WSL `/root/scratch-slice/`, the seed files in
  `/root/specfirst-secrets/slice-ae-summary/`, tasks and runs in a folder
  of drive C outside every checkout. New: `specfirst run pilot`,
  `specfirst score pilot --run` (`harness/pilot.py`, `task.render_real`,
  arm R in `score/pilot.py`).

- read-2a (2026-11-18): the reader harness for the slice. The task builder,
  the oracle (`specfirst ask`), the canary scan, run records with cost, the
  adapter (`claude -p`, CLI 2.1.327 on the owner's subscription) and a stub
  reader, the arms S, R and C on one run folder and record; `core-reader`
  and the reading notes v0 of the four units (skills/); the gate
  `read-2a`. Report: docs/reports/read-2a.md (the gates on clean clones,
  the isolation probe, the dry runs and their cost, the limits, the M1
  isolation limit first). Review: docs/reports/read-2a.review.md (signed in
  its second pass). Choices: docs/decisions/ADR-010.md. The owner approved
  decision 9 (the gate checks the kept dry run of arm R from its record)
  and accepted decision 5 (the canary scan), each for the slice only, and
  logged in the CLI. The dry run of arm R and the isolation probe are kept
  in src/specfirst/harness/kept. Model use of the part: USD 1.24, computed
  from the tokens.

- read-1a (2026-11-18): the scorer for the slice. Reading score, build
  score with the four scores of ADR-005, decision 4, attribution, the arms
  S and C, the planted defects of section 9.5 that apply to the slice; on
  a hand-made study, on the pilot (report only) and on the ten kits of the
  gate of gen-2a; the gate `read-1a`; `specfirst score ...`. Report:
  docs/reports/read-1a.md (the gate on a clean clone of `a95d9a9`, its
  numbers, the pilot table, the limits). Review:
  docs/reports/read-1a.review.md (signed in its second pass). Choices:
  docs/decisions/ADR-008.md; the owner approved its reading of the gate
  text, for the slice of ADR-005 only.

## What exists (`src/specfirst/score/`; each module says what it does)

- `reading`: the reading score of section 9.1, by class and by unit.
- `build`: the four scores of ADR-005, decision 4, each with its
  denominator, for the visible data and for the twin.
- `candidate`: a decision vector built on a dataset, as gen-2a builds the
  gold of a kit (listed groups, `specfirst.gen.display`). A `Build` is
  what the rest of the scorer reads.
- `attribute`: section 9.4. Every layer with a difference on the path of
  a wrong cell makes a claim; a claim is run by building again, and the
  owner is a claim that held (ADR-008, decision 5).
- `scorer`: a candidate on a case; arm S and arm C; stage C (the chain)
  and stage T (table decisions on the ADaM of gold).
- `defects`: the planted defects of section 9.5 for the slice.
- `hand`: the study HAND01 (7 and 9 subjects) with its table by hand.
- `kit`: a generated kit as a case; `gold_problems`, `matrix_problems`,
  `sweep`, `score_kit`, `score_set`.
- `pilot`: arms S and R at stage T on the reference ADaM of CDISCPILOT01.
- `gate`, `command`: `specfirst gate read-1a`, `specfirst score ...`.

`src/specfirst/harness/` (read-2a, ADR-010; each module says what it does):
`task` (the task folder), `knowledge` (core-reader and the reading notes,
skills/), `oracle` (`specfirst ask`), `outputs` (the validity of out/),
`canary` (the scan), `record` (cost and budget), `adapter` and `stub` (the
CLI and its stand-in), `runs` (a run of an arm, the probe, a kept run and
its check), `binding` (what a kept run is bound to, by bytes and by
version, and its outputs written again from the transcript; ADR-017),
`gate`, `command` (`specfirst run ...`), `pilot` (the pilot as a task of
stage T, ADR-016); `kept/` holds the dry run of arm R with its
binding.json, and the probe.

## How to score a candidate on a kit (for read-2a)

```python
from specfirst.score import kit as kits, report, scorer

kit = kits.load(kit_dir)                       # a folder that `specfirst gen kit` wrote
machine = kits.machine_of(root, kit)           # builds ADSL and ADAE, each vector once
assert kits.gold_problems(machine, kit) == []  # else the kit or the scorer is wrong
case = kits.case(kit, machine.catalog)         # stage C; kits.case(kit, catalog, "T")
result = scorer.run(machine, case, records, arm="R", asked=asked, unmapped=unmapped)
print("\n".join(report.lines(result)))
```

- `records` are the lines of `out/decisions.jsonl` (decision-record schema
  v0); `asked` and `unmapped` come from `reading.ask_keys` and
  `reading.unmapped_keys` on the other two files of section 11.1. The
  command line does the same: `specfirst score kit DIR --decisions FILE
  [--questions FILE] [--unmapped FILE] [--stage T]`.
- A record of a decision that gold makes in a unit that is not scored is
  counted and ignored. A record of a decision that gold does not make
  (another unit, a unit the catalog does not have) is listed, and the
  reading score is then not perfect. A decision the candidate leaves out
  takes the house default; one without a default stays open
  (`ae.related.values`), and the chain is then not built. Since ADR-014
  (std track, approved 2026-11-18) the build leaves out only what such a
  decision binds: its gold cells are pending (`result.pending`, a line
  "pending" in the build score), counted apart, and the rest is scored.
- `result.reading` has every dimension per decision (`counts("class")`,
  `counts("unit")`, `wrong()`); `result.builds[dataset]` the four scores
  (`lines()` names every denominator); `result.owners[dataset]` and
  `result.axes[dataset]` the owner of every wrong cell and axis;
  `result.silent` the wrong decisions that no cell of the case can show;
  `result.behind` those that stand behind another owner.
- An owner has `layer`, `element`, `decisions`, `confirmed` and `note`.
  `confirmed` True: with these decisions at their gold values the cell has
  the gold text; they are the fewest among the decisions that the claims
  name, so two decisions mean that neither is enough (`note`: JOINT, or
  HIDDEN when another wrong decision hides one of them). None: no
  decision is named (a step of the build). False: a claim that failed
  when it was run; read it as "no owner was found" and count it apart.
  The lines of a kit do (`kit._owned`); `report.lines` prints such a
  claim in the line of its layer and decision, as "confirmed 6 of 20". It
  can happen only where a step of the build was changed: without that the
  gold decisions give the gold text. A table of errors by unit and layer
  takes the first decision of an owner as its unit.
- `scorer.run(..., prove=False)` runs no claim: fast, and every owner is
  the far-end claim, unconfirmed. Do not report owners from it.
- The arms that need no reader: `scorer.standard_alone(machine, case)` and
  `scorer.control(machine, case)`. Arm C reads `gold/docs/sap.md` of the
  kit with the parser; gen-3a replaces that file, and a kit whose
  standard-form document has another ID needs `Case.standard_form`.
- One `Machine` keeps every build it made: a vector is built once per
  dataset. A kit takes about a second per new vector.
- `kits.load` holds the files of a kit against the hashes of its manifest
  and refuses a kit that differs. A kit of another generator version than
  the checkout fails `gold_problems`: generate the kits again, never patch
  them.

## What the scorer says about the kits of the gate of gen-2a

Numbers are in docs/reports/read-1a.md. In short:

- On each of the ten kits the gold decisions, built again, give the files
  of the kit, and arm C scores 100% in both stages.
- Arm S builds nothing on the chain in any kit (below; superseded by
  ADR-014: arm S now builds the chain, and the cells of the row of related
  events are pending, docs/reports/std-issues.md). At stage T it
  gives between 0 and 25 of the 15 to 30 gold cells of a kit's twin: the
  report has the line of every kit. That is the floor arm R is compared
  with.
- Every decision of every kit, read as each other value of its matrix,
  is found by the reading score, shown on the twin exactly where the
  matrix says and in as many cells, and attributed to that decision at
  its layer in every wrong cell. With two wrong decisions (120 pairs of
  a module decision with a table decision) every wrong cell is owned by
  the decision that changes it alone, or by both where each does.

## From catalog-2c (std track, 2026-11-21)

The slice moved to version 2 of the standard (ADR-020, decision 8 as
amended); the std track made the change in the files of read, which this
track left alone meanwhile. Report: docs/reports/catalog-2c.md.

- The scorer takes the features of the study's design (`Case.features`,
  `candidate.vector(..., features)`): a default of open-default@2 may depend
  on the design (`pop.safety.rule`). A kit's case gives its design's
  features; HAND01 has `hand.FEATURES`.
- HAND01 states two decisions of the slice: `ae.related.values` and a total
  column over all arms (the house has none; the planted defect S5 leaves
  the total column out). Its table has the six standard rows of catalog@2
  (28 cells), worked out again by hand; mutation finds ten decisions it
  cannot show (the grouping of the safety set is the tenth).
- The checks of read-1a on HAND01: the control plants the list of related
  causality values ("PROBABLE" in place of "POSSIBLE", "PROBABLE"); arm S
  leaves the six cells of the two rows of related events waiting and the
  seven cells of the total column to `tfl.columns.total`.
- The reader's skills render the house defaults of open-default@2 (a
  default by design names its cases); TASK.md and the core-reader skill
  describe the anchors by entry ID, the cases and the fixed rules.
- The kept dry run of arm R was `R-task-6e527ae6baab` (kit 4 of the gate
  seed, generator `catalog-2c.2`), in place of `R-task-04119188ff71`;
  gen-2b made it again (see "From gen-2b").
- The pilot task of ADR-016 takes catalog@2: the real kit names no catalog
  version (BACKLOG i28.real-kit-pins waits for real-4).

## From gen-2b (gen track, 2026-11-27)

The probes of a kit follow its decisions (ADR-023); the gen track changed
the files of read that this needs. Report: docs/reports/gen-2b.md.

- The kept dry run of arm R is `R-task-087cf121e580` (kit 4 of the gate
  seed, generator `gen-2b.2`), in place of `R-task-6e527ae6baab`: the
  data of kit 4 changed, and the old run was bound to them by bytes
  (ADR-017). Its scores: 21 of 22 values (`disp.status.record` wrong, the
  same value and citation as the two runs of catalog-2c), 21 of 21 cells
  on the visible data and on the twin.
- std-2c2 (2026-12-06): the kept dry run of arm R is now
  `R-task-a740d454ba4c` (kit 4 of the gate seed on version 3, generator
  `std-2c2.1`, 23 decisions), in place of `R-task-087cf121e580`. Its
  scores: 22 of 23 values (`disp.status.record` wrong, the same value and
  citation as before), 21 of 21 cells on the visible data and on the
  twin; USD 0.80. Report: docs/reports/std-2c2.md. From the owner's answer
  of 2026-12-06 (the review of std-2c2, F1) a run made with `specfirst run
  arm ... --keep` has a cap of USD 5 (`record.kept_budget`), `runs.keep`
  refuses a run of arm R made with more, and the check of a kept run takes
  arm R's budget with a cap at or below its USD 10.
- std-2d (2026-12-06): the kept dry run of arm R is now
  `R-task-00509c1d51c5`, made with `--keep` (a cap of USD 5), in place of
  `R-task-a740d454ba4c`: the owner approved on 2026-12-06 the record-level
  description of `evidence` in standard/schemas/decision-record.v1.schema.json
  (ADR-024), a file of every task folder that the run is bound to by bytes
  (ADR-017). USD 0.8353, reported to the base session. Report:
  docs/reports/std-2d.md.
- std-2d's amendment (2026-12-07): the kept dry run of arm R is now
  `R-task-aa55fc6174d0`, made with `--keep` (a cap of USD 5), in place of
  `R-task-00509c1d51c5`: the owner approved on 2026-12-07 the description
  of `separation` in standard/schemas/decision-record.v1.schema.json
  (ADR-027), a file of every task folder. 25 turns, 80.1 s, USD 0.8201,
  reported to the base session; 22 of 23 values (`disp.status.record`
  wrong, as in every run before), 21 of 21 cells on the visible data and
  on the twin. Report: docs/reports/std-2d.md.
- read-2b (2026-12-07): the kept dry run of arm R is now
  `R-task-65d0aae26078`, made with `--keep` (a cap of USD 5), in place of
  `R-task-aa55fc6174d0`: its record is version 2 (units, core, machine,
  inputs) and its binding.json format 2, and the generator `read-2b.1`
  changed its task (the version of the generator stands in every SDTM
  file of a kit and its Define-XML; inputs/person/ is not in a task of
  the set `docs`). The owner's standing
  pre-approval of kept dry-run remakes, confirmed by the base session as
  the only remake of the part. 23 turns, 82.3 s, USD 0.7842, reported to
  the base session; 22 of 23 values (`disp.status.record` wrong, as in
  every run before), 21 of 21 cells on the visible data and on the twin.
  Report: docs/reports/read-2b.md.
- `score.kit` reads the parameters of a kit from its log of probes, as the
  matrix does, not from its design.
- The decision vectors of 5 of the 10 kits of the gate seed changed
  (ADR-023, decision 6). A matrix lists as `unseparated` and read only
  decisions that another decision makes equal on any data of the design
  that follow SDTMIG v3.4 (and the premise its row of `probes.REACHES`
  names); every other read decision is separated, or the kit is not
  written.

## read-2b: unit hashes, input sets, leak proofs (harness-ids, 2026-12-07)

Issues #46, #51 and #44; docs/decisions/ADR-031.md; report
docs/reports/read-2b.md; gate `specfirst gate read-2b`.

- run.json is record version 2 (`record.RECORD`): the fields of version 1
  and `units` ({unit: SHA-256}, the units in scope), `core`, `machine`,
  `inputs`: {`set`, `items`: [{`name`, `sha256`}], `selection`,
  `considered`: {`taken`, `refused`} by kind of kit file, `trace`: {`kit`,
  `gold`, `sealed`, `problems`}}. task.json of a run has `inputs` too. A
  field added later (api-prep's failure and refusal fields of #41 and #53,
  `provenance` of #40) needs no new version as long as no reader of a
  record depends on its absence; say so in docs/state when one is added.
- The hash of a unit (`harness/units.py`; `specfirst unit hash
  UNIT|core|machine|all [--files]`): SHA-256 over a sorted manifest of
  (path, SHA-256) of its entries with their notes, phrasings and
  templates, its declaration and the catalog `terms` of its entries, its
  probes rows, its house defaults, the house ARS and layout templates of
  a table family (and `ars/common.yaml`), `skills/<unit>/`, and the files
  `units.<unit>.code` of catalog.yaml names (no frozen version names any:
  the key comes with the next draft version of the catalog). A file of a
  version of the standard stands as `catalog/...` or `house/...`, and the
  sentence of a rendered skill that names the versions is normalized: a
  unit has the same hash in another version when its content is the same
  (the gate copies the standard to `@99` and checks it). CRLF is read as
  LF; dot files, Thumbs.db, desktop.ini, .pyc/.pyo/.orig/.rej/.swp and
  names ending in `~` are skipped. `core` is skills/core-reader/,
  `machine` is src/specfirst/compile/ and src/specfirst/machine/.
- Two scores pair for a unit only when the unit hash, `core`, `machine`,
  the input selection and the model are equal, and also the arm, the
  stage, the condition and the reader adapter (`units.SAME`; a run of the
  api reader never pairs with one of the CLI; a record that names a model
  and no adapter counts as `claude-code`, the CLI's; one that names no
  reader at all pairs with nothing) (`units.pairing`;
  `specfirst unit pair RUN RUN --unit UNIT` says "not comparable" and
  why). A score is current when the hashes of its record are those of the
  checkout (`specfirst unit current RUN...`); a record of version 1 holds
  no hash and is never current. The round record (#47) reads both.
- Input sets (`harness/task.py`: `INPUT_SETS`, `Inputs`, `EXTRAS`):
  `--inputs docs|person|extra:<names>` on `specfirst run task` and `run
  arm`. `docs` is the task of before, byte for byte. `person` adds the
  kit's inputs/person/outputs.yaml and start.yaml; `extra:shells` adds the
  blank shells of gold (inputs/extra/shells/). `define` is in the registry
  and no generated kit has the file: a run that names it is refused. The
  selection is `<set>/<sorted names>` (`docs`, `person/outputs,start`,
  `extra/outputs,shells,start`).
- A generated kit holds inputs/person/ from generator `read-2b.1` on
  (`gen/person.py`): the planned outputs (those gold includes) and the
  answers to three questions asked before a run (comparator, analysis
  sets, data cutoff), each a statement of the design. `specfirst gen verify`
  refuses a derived value, another key, another question, another file.
  A reader cites them as document `answers`, anchor `person/outputs` or
  `person/start`. Limit, for #47: the reading score still counts a
  `study_input` value that was not asked as a guess, so a score of the set
  `person` on such a decision is not yet comparable with `docs`.
- The builder takes a file of a kit only through the allow list
  (`task.considered`: every file kit.yaml lists, by kind, with its place
  in the task or refused). It lists no folder of the kit, so a file that
  kit.yaml does not list is never taken; a path not in normal form (`..`,
  `.`, an empty part, a backslash) is of no kind and refused.
- Leak proofs that do not rely on the reader: `harness/leak.py` (a
  scrambled copy of a kit, every field of gold's decisions and of the
  oracle's answers changed but which decision it is, gives the same task
  bytes; `leaky_build` is the plant) and `harness/trace.py` (an audit hook
  records what the steps before a run open and list; twin/, the seed's
  folder, another kit beside the kit and unlisted files of gold/ are
  problems of the run). A run with a trace problem starts no reader and
  fails. The trace does not see reads by a C library or a subprocess, a
  process cache filled earlier, `dir_fd` names, or case differences
  (ADR-031, decision 11).
- The canary scan draws no canary from `design.features` of a kit's
  kit.yaml (`runs.design_features`): the pilot's folder states the
  features of the design from read-1b (issue #38), and the task gives
  them to the reader (score-parts, its review's F10, through the base).
- PLAN.md sections 8, 11.1 and 11.2 carry ADR-031's text (point B,
  approved 2026-12-07 by the owner's standing answer, through the base).
- The kept dry run stays on the set `docs` (ADR-031, decision 8). Its
  binding.json is format 2 and holds the record's `units`, `core` and
  `machine`; when they are no longer those of the checkout the gate says
  `not current` and does not fail.

## Open

For the read track, from the owner (2026-11-19, relayed by the base session
in real-5a). The binding of a kept run to versions (K5, the owner's choices
item 1) and K4 are settled by ADR-017 and the part adr-017 ("Passed").

- Review of adr-017, F1: ADR-017 as approved frees a kept run from
  yamaa's version only. R's version also stands in kit.yaml's
  `properties`, and pyarrow's in every Parquet file. The owner keeps it as
  it is (2026-11-20, relayed by the base session; ADR-017, "The owner's
  answer on R and pyarrow"): when R or pyarrow really is upgraded, the dry
  run of arm R is made again, once (about USD 0.6), and kept with
  `specfirst run arm KIT --arm R --keep`. Freeing R or pyarrow is not
  taken.

- Review of real-5a, K3: the kept transcripts hold the CLI's
  `rate_limit_event` (the subscription's usage, no credential). The owner
  keeps it as it is (2026-11-19, relayed by the base session): `runs.keep`
  need not drop it.

From the review of read-2a (docs/reports/read-2a.review.md), not blocking:

- H10, before read-3 relies on the scan: a list slot filled with texts the
  task holds still takes most canary pieces of a twin Dataset-JSON row out
  of the scan (38 of 58 over 30 rows; no row lost all of them). What
  settles it: the reader's own statements stop counting for the slack of
  16 characters, or a row-shaped candidate is held whole.
- H12: the record's `reader.deny` lists the folders denied to every file
  tool and not the rule on `bin/` (Edit and Write only); and
  `runs.tool_writes` counts a write of `bin/` even when the CLI denied it
  (strict; `specfirst run check` on the kept probe fails for it, and for the
  probe's budget and missing files, and the gate does not check the probe).

- H8: the reader is never told the status `conflict`, which PLAN.md 4.3
  and 9.1 score; TASK.md and core-reader name three statuses. No kit of the
  slice has a conflict. For the part that first writes a kit with one; a
  change of TASK.md or core-reader gives another task, so the dry run of
  arm R is made again with it.
- H6: whether the CLI keeps a file tool inside the working directory is not
  shown (the probe names only denied paths); a probe step on a harmless
  file beside the task, with a planted canary, would show it (model use,
  the owner's to want).

From the review, booked for the rest of read-1 (they did not block;
docs/reports/read-1a.review.md, findings R8 and R9):

- Where more than one decision is wrong, nothing holds the layer of an
  owner (the sweep of pairs holds the decisions of an owner and that the
  claim held), and nothing holds that an owner has no decision too many.
  In the reviewer's runs both were right: 8,590 owners of one decision,
  each at the layer of its decision, and no owner with a part that would
  do. What settles it: the pairs held against `kit.OWNING_LAYER`, and a
  test with three wrong decisions whose owners are worked out by hand.
- The decisions of an owner are the fewest among those that a claim
  names. A wrong decision that no claim names (the gold table does not
  read what it sets, the candidate's table does) is tried only when the
  named ones fail. In 7 of 8,445 wrong cells and axes of the reviewer's
  312 candidates with two to four wrong decisions, one such decision
  alone would have done, and the owner was two others together. Both are
  true. What
  settles it: every wrong decision is tried alone before two are taken
  together.

For the owner (docs/decisions/ADR-008.md):

- How this part reads the text of its gate (decisions 7 and 8): which
  planted defects apply to the slice, and what "detected" means on a kit
  that cannot show a decision. Asked and answered: the last section of
  ADR-008.
- Arm S builds nothing on the chain. `ae.related.values` has no house
  default in `catalog@1`, ADAE needs it, and ADR-005 says that what cannot
  be built without a decision counts as not produced. So "R against S" on
  the chain compares with zero in every study. A default for that
  decision, or an ADAE that builds without it, is the std track's.
  Settled by ADR-014 (approved 2026-11-18): the chain is built without
  what the decision binds, and those cells are pending.
- The sweep of the matrices is a check of the gate that its text does not
  ask for.
- The crosswalk of the pilot rows.

Not done, and not part of read-1a:

- The three layers of ADaM scoring of section 9.3 (variables that reach a
  printed number, used but not printed, conformance only): they need all
  four table families. `build.adam_differences` compares every column.
- The cost dimension of section 9.2 in the scores: read-2a records tokens,
  turns, time and dollars per run (`specfirst.harness.record`); the reading
  report does not print them yet.
- Citations into natural-form documents: the span of an anchor is read
  from a standard-form line (`reading.Documents.span`); gen-3a decides how
  a natural-form document marks its anchors.
- `asks` and `unmapped` have no gold in a kit of gen-2a: no decision has
  the status `asked`, and no kit lists what the catalog lacks. Both rates
  are computed and are "none to judge" until gen-3a writes such kits.
- The inclusion dimension of section 9.2 beyond outputs (datasets,
  variables, analyses) is not reported as precision and recall.
- Two wrong decisions can cancel in a table (docs/state/gen.md): a cell
  that is right by cancellation is no wrong cell and has no owner. A
  wrong decision that owns no cell at all is listed as `behind`, with
  what it changes alone.
- Three or more wrong decisions behind one cell are attributed (the
  decisions are added one by one until the cell has the gold text, then
  pruned). No check of the gate and no unit test holds that: the sweep
  has pairs, and the lines of arm S are printed, not checked. The
  reviewer ran 312 candidates with two to four wrong decisions and found
  every owner confirmed and honest (review, pass 2).
- The reading score compares a list in its order (`ae.related.values`:
  the same values in another order count as a decision to change), and a
  quote passes when it stands in the document and inside the gold anchor,
  however short it is (review, finding R4). The first is for the catalog
  to settle (ADR-008, "For the owner"); the second belongs to citations
  into natural-form documents, with gen-3a.

For other tracks:

- std: `ae.related.values` without a default (above; its effect on the
  build is settled by ADR-014, a default is still `catalog@2`'s). The pilot shows
  three rows that `tfl.ae.summary.rows` cannot name: related serious
  events, related events leading to death, events leading to dose
  modification (ADR-005, "For the owner", item 3).
- std, gen: the 22 decisions of the slice do not compile alone with the
  full house standard. `date.studyday.origin` writes into ADVS, so ADVS
  needs every decision of mod-bds-visits (lesson 50). A kit builds from a
  view of the house with ADSL and ADAE; HAND01 holds the decisions of
  mod-bds-visits.
- gen: the visible data of every kit of the gate set hold every causality
  value, so "a frozen list" can be planted only with visible data that
  lack one value (ADR-008, decision 7). A kit whose visible data lack a
  value the twin has would show it as it is.
- gen: when `GENERATOR` changes, the unit tests of the scorer write their
  kit again and assert nothing that depends on its seed.

## read-1b and read-1c (track score, issues #38 and #50, 2026-12-07)

Branch `track/score`. ADR-033. Reports: docs/reports/read-1b.md,
docs/reports/read-1c.md. Reviews: docs/reports/read-1b.review.md,
docs/reports/read-1c.review.md. Passed 2026-12-09 (above, "Passed"): the
ten gates on clean clones of `66a3fe7`. `main` was merged into the branch
nine times after (docs/reports/read-1b.md, "The merges of `main`"): on
`13da6ac`, whose conflict was in src/specfirst/kit.py (`features` and
real-6's `compile`, both kept), the gates read-1b and real-6 passed on
clean clones; on `6acdc19` (read-3a), the gates read-1b and read-1c; on
`9a417f4` (catalog-4a), `make test` and `make lint` on a clean clone
(the gate read-1b); on the last, `812da34` (documents and records of
the BACKLOG, no code), the base session's light set. CHANGELOG.md now
lists ADR-033 and the gates read-1b and read-1c (lesson 179).

What exists now:

- `src/specfirst/outputid.py`: an output is a table family and a variant
  key on the axes `subset`, `population`, `period`, `cut`, `component`
  (SME-54); `variant(...).id` writes the variant ID, `parse` reads one back
  (issue #51 lists planned outputs by it); `plan` scores a plan both ways.
- kit.yaml of a real kit: `family` and `variant` per output (the pilot's
  ten: SME-55); `design.features` (the design record of ADR-030, of which
  read-1b writes the features only). `specfirst kit cut <kit> --outputs
  ID...` takes every component of a table or refuses.
- The pilot folder (`specfirst run pilot`) is `pilot-2`: a cut of the kit
  with `design.features` in its manifest; a run is scored with the
  features of the folder it read. A folder or run of `pilot-1` is refused.
- The build score: `planning` (recall and precision over variant IDs,
  missing and extra by axis); the parts of each output (titles, column
  headers, row labels, cells, footnotes) with a verdict each, the output
  taking the strictest; rows paired in two passes (SME-56); the stamp
  "Unconfirmed decisions (N): ..." of catalog version 4 left out of the
  footnotes. The four scores and `perfect` do not read the parts; a row
  paired in the second pass counts its cells as right, so `correct` and
  `lenient` can rise where rows of zeros pair (limit (b)), and the counts
  of wrong cells the sweep prints can fall. The attribution follows the
  same pairing.
- `specfirst score defects` runs the twelve defects of section 9.5, then
  the three of the parts (`defects.PART_DEFECTS`: W1-footnote, W2-label,
  W3-numbers).
- Every caller of the pilot's features reads the kit of its own root,
  `score.pilot.features(root)`: the rebuild (`pilot_vector`), the matrix
  (`pilot_matrix`) and std-3's edit loop (`known_records`, two lines of
  std's file, 2026-12-08); a unit test fails on any other module of
  `src/` that names `PILOT_FEATURES`.

Left for later (none is this part's):

- A second pass for columns (ADR-033, decision 5, limit a). A reworded
  row whose label stands twice in its section is not paired (limit d).
- Titles and footnotes go by position (decision 6): on the pilot all three
  titles of arm S differ because the key's first is the output number.
  Pairing lines in order, as rows pair, would find "Safety Population".
- The adapter of `Accept` over `specfirst.machine.accepted` (issue #43)
  once that is on `main`: titles to `title`, footnotes to `footnote`,
  column headers to `column` (which needs the column pass first); row
  labels and cells have no kind there.
- The review page (`viewer/model.py`) reads no features yet ("no kit
  states them yet"): it could read `design.features`, which changes the
  page.
- On catalog@4 the pilot kit must state `design.crossover` and
  `design.ascending_dose_cohorts` too (`feature_problems` refuses it
  otherwise); catalog4's part 4c writes the rest of `design`.
- The round record (issue #47) can take `part_counts()`, `verdicts()` and
  `planning` as they are.
- `specfirst edit` and `specfirst rebuild` do not catch `PilotError`: a
  pilot kit that states no features ends both with a traceback, not a
  FAIL line (read-1b review pass 3, H5; it did before read-1b too).

## Next

- The rest of read-1 Scorer (needs real-3 for fixtures, then gen-2),
  read-2 (needs gen-2) and read-3 (D3, node N3).
- From the report slice-ae-summary, for whoever takes them up:
  - The reader read a design paragraph of the natural protocol as stating
    a decision of `mod-populations` in three of the four dev kits (which
    one is withheld: ADR-016, decision 4). No cell shows it. A change of
    the reading notes is the training loop's (M2) to propose and the dev
    kits' to accept; a design paragraph that reads like a decision may also
    be the generator's to rephrase.
  - The pilot: the real SAP plans no adverse event summary; the reader
    said so (`tfl.output.include` = `not_included`). A pilot task that
    gives the output as planned (one run of about USD 0.6) was offered;
    the owner wanted no more runs for this report (2026-11-19). It stays
    a choice for a later part (ADR-016, "For the owner").
  - Dev kits of another seed state statements the store lacks (8 of 66
    decision paragraphs here are the phrasing template; the owner accepted
    the first scores with that limit): the loop of the natural form for
    dev seeds is the gen track's (ADR-009).

How to run things:

- `specfirst score hand --arm C` (or `--arm S`, `--stage T`,
  `--decisions FILE`), `specfirst score defects`, `specfirst score pilot`.
  The first two need neither the fetch cache nor R; a run takes seconds.
- `specfirst gen kits --seed gen-2a --count 10 --out DIR` writes the kits
  of the gate, each twice (P1). `specfirst.score.gate.write_kits` writes
  each once, four at a time: a minute and a half. `specfirst score kits
  DIR` is what the gate runs on them (under a minute per kit on the Linux
  file system, two to three minutes from the worktree on `/mnt/d`);
  `specfirst score kit DIR/kit-001` scores one kit.
- `specfirst gate read-1a` takes about 14 minutes on a clone in the Linux
  file system (the log of `a95d9a9`: 805 seconds, 254 of them the unit
  tests and 509 the kits). Wrap a gate, a test suite or a build of kits
  in `flock /run/lock/specfirst-heavy.lock <command>` (lesson 32).
- A gate of a commit runs on a clone (lesson 28). On this machine a clone
  in the Linux file system that uses the environment of the worktree is
  four times faster than the worktree on `/mnt/d`; it is not the clean
  clone of `scripts/clean_clone_gate.sh`.

## Handed over by base-0

- The planted-defect pattern of rule R5 is in use already:
  `tests/unit/test_evidence_checks.py` and the invalid examples in
  `standard/schemas/examples/`.

## read-2c: the reader through the public API (track api, issues #41 and #53)

Worktree `specfirst-api`, branch `track/api`. ADR-037; report
docs/reports/read-2c.md; review docs/reports/read-2c.review.md; gate
`specfirst gate read-2c`; the guide for contributors and the owner's steps:
docs/reader-api.md. No call to the API was made and no key exists: every
answer of the tests and the gate is planted.

What exists (`src/specfirst/harness/`, each module says what it does):

- `answers.py` (#41): the answer form and its JSON schema (no union, no
  optional parameter); `schema_problems` against the documented limits of
  structured outputs; the read-back by slot type (`record_of`,
  `read_reply`); the conversion check (`conversion`) and its probes.
- `api.py` (#53): the request of a task (version `api-1`), its key, the
  cache (append only), replay and live, the failure kinds, `api.json`,
  `api.score` (a failed run has no score), the planted reader
  (`planted_reply`) and planted transport (`Planted`).
- `ledger.py`: the ledger of a round, its check against the run records,
  the cap rule (ADR-016, decision 7, extended), a kept round and its
  replay from the store.
- `workflow.py`: the rules of `.github/workflows/reader.yml`.
- `apicommand.py`: `specfirst run api|round|replay|workflow`.
- `apigate.py`: the checks of the gate read-2c.
- `replies/`: the store of answers on gate kits; empty (no live round).

Left open, for whoever takes them up:

- Record version 2 (read-2b, harness-ids): once it is on main, the keys of
  `api.json` go into `run.json` at the top level (ADR-037, decision 13;
  harness-ids saw no clash), `runs.score` reads an API run, and an API run
  gets the canary scan, the check of the task folder, `inputs.trace`, and
  the log of an `asked` answer as an ask. `reader.adapter: "api"` is
  always written: version 2 pairs runs by it.
- The owner's acts before any live round: the environment `reader-live`
  with a required reviewer, the key as its secret, an amount
  (docs/reader-api.md). The first live call may change the parameters of
  ADR-037, decision 6, the bound of a request, or the transport: a new
  adapter version.
- `custom:` records (26 of the pilot's 74) have no answer form: no catalog
  entry types their slots.
- Found while building the conversion check, not fixed here (the compile
  and harness checks are other parts'): `records.statement_problems`
  compares a statement with its rendering after collapsing blanks, and
  `outputs.problems` does not compare a reader's statement with its value
  at all. Two of the 23 records of the kept dry run state a text slot
  without its double quotes and pass today's checks.
- Encrypting the answers on dev and test kits is issue #57.

The first review of commit `3db80fe` was not signed (F1 to F3 blocking): a reply
with no decision, or with an answer not read back, could be scored with the
house defaults. Fixed with plants for each finding F1 to F10 (the report's
table); a run is now scored only when every answer of its reply was read back
into valid output files (`api.no_score`, and `ledger.entry` by it). The live
job starts its cache from a copy of the store, and its step's script is held
word for word by `specfirst run workflow`. The second review signed; its
notes G1 to G6 are open (the report, "Found, not fixed here"):

- G1, a precondition of the first live round: carry out ADR-037,
  decision 15 (decided 2026-12-08 through the base session). Of the
  problems `outputs.problems` finds, only a second record of a key and a
  key the task does not ask make an API run `invalid_output`; a citation
  or an unmapped line whose anchor the document lacks leaves it scored, as
  for the CLI reader. Today every problem voids the run (`api.run`, the
  `invalid` branch, and `api.no_score`). Plant "one citation of an anchor
  the document lacks" in the gate check "failures" and in test_api.py.
  The review's addendum (docs/reports/read-2c.review.md) adds two points:
  "any other" problem covers more than anchors (an answer read back
  cleanly can still break the record schema, such as "stated" with
  `source: house_default` or "stated" with no citation), so decision 15
  should say which are meant, with a plant; and decisions 2 and 10,
  `api.no_score` and `ledger.entry` change in the same commit.
- G2: hold the key step whole in `workflow.problems` (its keys, its `env`
  names, no `shell`, no `defaults`); plant `BASH_ENV` and `shell`.
- G3: send a request only while a floor of time is left; say what the
  timeout bounds.
- G4: a unit test of the early `run round --keep` refusal.
- G5: refuse a round name that is not a plain file name.
- G6: wording in ledger.py and decision 10.

All of them, G1 to G6, are done by read-3a (below; ADR-038, decisions 1
and 2), and so is the step "record version 2" of the list above
(decision 3).

## read-3: fresh runs, provenance and spread; the API reader in run.json (read-3a)

Part read-3a (track read, session read-3, 2026-12-08; issue #40 and the
open notes of read-2c; ADR-038). No model was called and no key exists:
every answer is planted. What it adds:

- ADR-037, decision 15: only a second record of a key or a key the task
  does not ask voids an API run (`outputs.key_problems`); any other
  problem of its output files is recorded and the run is scored.
- G2 to G6 of read-2c: the key step of reader.yml held whole; a floor of
  60 s of time before a request (`no_time`); the early refusals of `run
  round` tested; a round name is a plain file name; wording.
- An API run writes run.json, record version 2 (units, core, machine,
  inputs and trace, task_problems, canary): `sealed` and `task_folder`
  stop it before anything is sent, a canary hit is the failure `canary`,
  an `asked` answer is logged as an ask. `runs.score` (and `specfirst run
  score`) reads an API run; `runs.no_score` refuses a failed one for
  either reader. `api.json` is gone.
- `provenance: {source, id}` on every run record: `fresh`, `stored`
  (request key), `replayed` (kept run's name, given when a kept run is
  read: its run.json is unchanged), `none`; `unknown` for an older record.
  The first and last line of every score name it, and the pilot report's.
  Ledger version 2: `answered {fresh, stored}`, `calls {live, stored,
  retries}`, label `live | stored_only | mixed`.
- `specfirst.harness.repeats`, `specfirst run repeats --runs DIR...
  --kits DIR`: three fresh runs or more a kit and condition; the mean and
  range per dimension (total, class, unit); a difference only where the
  ranges do not overlap; the decisions that change, by unit and class.
  `run round --conditions notes,catalog --repeats N` (repeat by repeat,
  folders `<kit>-<condition>-r<n>`); `run arm --repeat N --cap USD`.
- reader.yml takes `conditions` and `repeats` (closed choices).
- PLAN.md 11.1, 11.4 step 3, 13.6 (read-3's gate) and 16 question 2, by
  ADR-038, decision 7.
- The gate `read-3a` (src/specfirst/harness/gate3a.py).

The fresh-context review of 8d1abea was not signed (K1 to K4 blocking,
K5 to K10 not): every finding is fixed, planted or answered
(docs/reports/read-3a.md, "The review, pass 1"); the plants still
missing came with the amendment below (K14). The second pass, of
`1660347`, `dd74383`'s gates.py, `a5de975` and `1b25784`, is signed; its
findings K11 to K16 did not block (below). The texts the fixes changed
(ADR-038, decisions 2 to 6; ADR-037, decision 14) were approved by the
base session for the owner on 2026-12-08.

Merging main brought read-1d's round record (`dd74383`). Its
score/rounds.py told an API run by the file name api.json, which read-3a
removed; with the base session's approval read-3a's commit `a5de975`
reads an API run by its adapter and reads its asks (test_rounds.py
`test_an_api_run_in_run_json_is_read_as_one`), and `1b25784` counts the
runs of read-1d's own test as provenance `none`, not `unknown`. Its
`cli_failure` does not yet refuse every run `runs.no_score` refuses; told
to the rounds track.

The review's second pass (docs/reports/read-3a.review.md, "New
findings") left K11 to K16 open, none blocking. K15 and K16 went to the
rounds track, for read-1e with plants (the base session, 2026-12-09):

- K15, before a round of API runs is recorded: `rounds.FAILURES` lacks
  `sealed` and `task_folder`, so the content check makes `rounds.write`
  refuse a round with an API run that failed so (loudly; no wrong
  record).
- K16 (the first point before a run is kept from read-3a on):
  `rounds.provenance_of` reads the record only, so a kept run whose
  record says `fresh` counts as fresh and live (K2 in the round record);
  the line of `set_unknown` in the docstring of rounds.py still names
  api.json, as what was before ADR-037, decision 13; `line_key` holds no
  reader version (K7).

K11 to K14 are closed by the amendment of ADR-038 (its section
"Amendment of read-3a (2026-12-11)", approved by the base session for
the owner; plants `9df8431`, tests only, then the fix `b5010e9`;
docs/reports/read-3a.md, "The amendment of K11 to K14"):

- K11: a CLI run's record counts the records of out/decisions.jsonl that
  read back (`records` beside `lines`, `outputs.records_read`);
  `runs.score_reasons` gives `not_read_back` when the file is missing,
  is not UTF-8 or holds a line that is not a JSON object.
- K12: a run of a model writes started.json before its reader starts and
  removes it after run.json; `runs.charged` charges such a folder at the
  run's budget and reads run.json first, so no run is charged twice; a
  run under a cap holds a lock on its folder of runs (.cap-lock); `run
  probe` refuses to write over a probe a model answered.
- K13: "no price for <model>" gives the reason `unpriced`
  (`record.unpriced_line`); `runs.cap_budget` refuses the next run of a
  capped series while a charged run's cost is not known.
- K14: plants of the fallback's bound in `api.preview`, the version check
  of `ledger._kept_problems` and the asks of an API run in
  `Scorer.score`.
- The gate read-3a has four more checks (18): read back, cap, unpriced,
  plants; each fails on its plant and on each in-process mutation of its
  fix. The gates read-3a, read-2a, read-2b, read-2c and read-1d passed on
  clean clones of `b5010e9`, and read-3a on `d79b15f`, the merge of main
  `c3ecbfc` (catalog-4a, read-1b and read-1c), and on `0374b08`, the
  merge of main `cf80a27` (ops-1's K2; 2765 unit tests).
- Review pass 3 of `b5010e9` is signed. Items 2, 3 and 4 and the
  Consequences of the amendment were then corrected, text only, to what
  the code does (K18 to K20; the base session approved a text-only
  correction for the owner on 2026-12-11; `573868d`). Item 3 now says
  that on main the round record files a run that does not read back or
  has no price as `invalid_output` or `over_budget` (`rounds.cli_failure`),
  and that the rounds track's amendment of ADR-039 brings it to
  `runs.no_score`.

K17 to K22 are closed by the second amendment of ADR-038 (its section
"Second amendment of read-3a (2026-12-11)", approved by the base session
for the owner with two edits and the round-record sentences of item 5;
item 4 widened the same day to the canary scan and a kept run's binding;
plants `7db6981` and `1620010`, tests only, then the fixes `3b2d079` and
`3200620`; docs/reports/read-3a.md, "The second amendment of K17 to
K22"):

- K17: a CLI run with no result event (`runs._no_result`) is charged the
  most it could have cost: the largest of `cost.usd`, the cost of its
  transcript (`record.transcript_tokens`, each message once by id, cache
  writes at the one-hour price) and `budget.usd`. Such a run with no
  `budget.usd` has a cost that is not known: a capped series stops, as
  for K13. A folder with started.json and no run.json is listed by `run
  repeats` as left out, `no_record` (`repeats.no_record`).
- K18: a run that used a model with no price is priced again from its
  `tokens_by_model` at the `record.PRICES` of the checkout that charges
  it, once every model it used has a price: the stop lifts, and the run
  is charged the whole cost, never less than `cost.usd`
  (`runs._repriced`). The refusal names "add the price" only when a
  model has no price.
- K19: `runs._budget_reasons` puts every `no_end` before `unpriced`.
- K20: record.py's docstring says `records` is in every record of
  `runs.run`, and names `key_problems`.
- K21: `outputs.split_lines` splits at "\n" only (a "\r" before it is
  dropped); `outputs._lines`, `runs._file_line`, `runs.tool_writes`,
  `runs.transcript_events`, `pilot.records_of`, `canary.scan_transcript`
  and `binding.kept_form` and `replay` use it.
- K22: a CLI run of arm R records `key_problems`; `runs.score_reasons`
  gives the reason `keys` for a stray key or a key twice, after
  `not_read_back`.
- Item 4, the canary scan: every file of a workspace is read as raw
  text, always, and decoded as JSON, whole and line by line; a
  transcript line that decodes is read by its decoded strings, a piece
  of it that does not decode by its raw text, and a line that does not
  decode as raw text; lines are split at line feeds and at every
  boundary `str.splitlines` knows, and a decoded value is walked whole,
  however deep. A canary holding a quote in an event or a line with
  U+2028, or in a JSON file written over several lines, gives its hit,
  and every hit the scan found before still does. A canary that another
  syntax escapes (YAML, a Python string) was still not seen
  (`i40.canary-escapes`, done in read-3d).

Review pass 4 of `3200620` is signed, with no blocking finding. Its
findings K23 to K27 were closed on track/read, plants first, and the
reviewer signed each fix in a subsection of pass 4 (`b074014`,
`ac6af25`; `afd35e3`, `b80a769`):

- K23: the scan of item 4 could miss a hit the scan before it found
  (records on lines split at a lone carriage return or U+2028; the raw
  JSON of a transcript event; a file nested too deep to decode, which
  raised RecursionError).
- K24: `record.transcript_tokens` raised on a transcript line that
  decodes to something other than an object; `repeats.no_record` on a
  started.json cut short.
- K25: no plant held "never less than `cost.usd`".
- K26: words (docstrings, docs/reader-api.md: no code holds item 5's
  rule yet; the counts of `7db6981`'s message).
- K27: a line the decoder takes, nested deeper than Python's recursion
  limit, gave no hit at `ac6af25` (a walk that recursed, its error
  caught); `canary.json_strings` now walks with a stack of its own.

Then the gate read-2a on `b80a769` failed its checks "canary scan" and
"arm R, kept dry run": since `ac6af25` the scan read the raw JSON of
every transcript line, which escapes a quote of the task's own house
standard (read by the kept dry run R-task-65d0aae26078 at transcript:22
and :28) as a canary drawn from the raw JSON of the store does
(store:calls/catalog-2c-readback-1.request.json:82). A false positive,
no gold quote; the session stopped and reported it, and the base
session approved the fix for the owner (2026-12-12): a transcript line
that decodes is read by its decoded strings again (plants `17a73b4`,
fix `481b4b1`; item 4's sentence in the base session's words; review
pass 4, its third subsection). The root cause, a canary drawn from raw
JSON keeps its escapes, is standard/BACKLOG.yaml `i40.canary-forms`
(open), done with K28 (below).

The gate read-3a keeps 18 checks; read back, cap and unpriced hold the
plants of K17 to K27, each failing on an in-process mutation of its fix.
The gates read-3a, read-2a, read-2c, read-2b and read-1d passed on clean
clones of `481b4b1`; with its scan, read-2a's kept dry run and read-2c's
kept replies give no canary hit.

K28 to K30 and `i40.canary-forms`, then K31 to K35 of review pass 5,
K36 to K38 of review pass 6, K39 to K42 of review pass 7, K43 to K47
of review pass 8 and K48 to K53 of review pass 9, are closed on
track/read (plants first: `be69d70`, `8cdcbca`, `ee4b4ab`, `180bef2`,
`abd3d9b`, `c7e1a69`, `9ab3285`; changes `67cfc6c`, `a6f8f27`,
`551194d`, `8f6bd53`, `7333da0`, `4a0b4e7`, `144a658`; each approved by the
base session for the owner, 2026-12-12; docs/reports/read-3a.md, "K28
to K35 and i40.canary-forms"). Review pass 10 signed `144a658`; its K58
(make test failed: a unit test of the reader's records judged its case
with the answer forms in) is fixed in `6b6d911`, and K54 to K57 are open
records under i40 (`i40.canary-stray-quote`, `i40.canary-answer-order`,
`i40.canary-words`, `i40.canary-planted-store`). Review pass 11 signed
`6b6d911`; its K59 to K61, words of those records, are fixed in
`2ffd775`, which its addendum signed. make test (3138 passed) and the
gates read-3a, read-2a, read-2c, read-2b and read-1d passed on `2ffd775`
and again on `8b48893`, its merge with main's read-1e (clean clones;
docs/reports/read-3a.k28*.gate.log; make test 3229 passed on the merge):

- K28: a RecursionError in decoding a text, in `json.loads` or in the
  walk, makes it a text the scan cannot read whole: a CLI run has no
  score under the reason `canary` ("a text the canary scan cannot read
  whole (nested deeper than the decoder goes)"), an API run fails as
  `canary`; no reader of a run stops on it. The limit stays
  (`i40.canary-depth`, rejected in read-3d).
- `i40.canary-forms` (open): a JSON source gives the canaries of its
  decoded strings; a raw piece with a backslash stays a canary unless
  the allow list holds it raw or with its escapes undone; a candidate is
  dropped too when the allow list holds its core, the piece with the
  JSON quotes and punctuation at its edges taken off (K31, rule (3): no
  key is taken off, since a key with its value can say which of the
  alternatives a task lists gold chose); both only when the core holds
  no quote that no backslash escapes (fix Q of K48, K49: a piece whose
  core spans JSON structure is compared raw only, as on main), and a
  piece cut at a value's opening quote right after a colon, or at or
  inside a string of at most 80 characters (escapes undone) that no colon
  follows, is compared raw only (K36; fix A of K39, K40; fix D of K44).
  The allow list holds the answer forms: for each key the task asks and
  each alternative the catalog offers, `, "value": V}`, `, "unit": U,
  "value": V}` and the statement the catalog renders, as a line of
  decisions.jsonl holds them (the base session, 2026-12-12: a text a
  correct answer writes is no canary). Tested: on the gate kit a line for
  every alternative of every key, written six ways, gives no hit (gate
  read-3a, `_answers`); on the sweep (values of 23, 28, 64 and 80
  characters and two objects, at the end of a line, second or alone in a
  list, bare or quoted in Markdown, YAML or JSON) a leak of a key with
  its value is found at every offset main's drawing finds it. Known
  misses (i40.canary-forms): a piece inside a value longer than 80
  characters, or at its opening quote after a comma, an `=` or a
  backslash, is compared by its core. Every canary is found as drawn and
  in its JSON-escaped forms. On the gate kit 32438 canaries: K31
  dropped 33 and the answer forms 51, all of the store, none of
  gold. `in_short`'s cost on a long string with escapes was
  `i40.canary-short-cost` (done in read-3d).
- Six false alarms are known, each failing closed, named in the record
  (K37): of this change, a text that holds, as JSON text, the key of a
  line of a JSON source and the words the task gives after it (an
  honest reader's JSON notes or quotes; the likeliest; the code of main
  gave the same hits), a piece that starts inside an escape other than
  `\"` (K34), and a piece compared raw, in any source, held by a text
  that quotes its words with what follows them (K36, K40, K41, K43, K45,
  as at `a6f8f27` and on main); older, a piece that ends or starts with the
  quotes between two strings, and a surrogate pair a piece boundary
  cuts. No check of
  the harness refuses a citation whose quote the task's documents do
  not hold; the reading score's dimension `quote` marks it, but a run
  with a canary hit has no score.
- K29 and K31: a sentence the task gives, held escaped by a JSON file of
  the store, gives no hit in a transcript line `str.splitlines` breaks,
  a line that does not decode, a citation or a workspace JSON file. K30
  and K33: the gate read-3a's canary part held 17 cases and 19
  mutations (22 and 23 since `144a658`). K32: every reader of a run catches ValueError around
  `json.loads` alone (an integer over 4300 digits); the scan decodes
  integers as floats; `runs.keep` reads every file before it writes one
  and refuses a line it cannot write again (`binding.NotKept`; `run arm
  --keep` prints "not kept" and exits 2; K38 plants both). K34: a
  surrogate pair is undone whole. K35: the allow list's strings are
  joined by U+001F.

Slot 8 (2026-12-13): the track merged main `65f7022` (gen-3b, refcheck,
exam) as `aa5c4f0`; one conflict, docs/lessons.md (read-3a's rows are 221
to 223). Every gate of the track reads a file main changed, so all six
ran again on clean clones of `aa5c4f0` and passed: read-3a, read-2a,
read-2c, read-2b, read-1d and exam-2, each with 3775 unit tests passed
(standing in for make test); logs docs/reports/read-3a.slot8*.gate.log.
The gate kit holds 40692 canaries against 38585 of main's scan on the
same kit: 2274 added, 167 dropped, none of gold; each dropped piece is a
text the task gives with JSON at its edge (101) or an answer form of the
catalog (66). gen-3b's pre-check on the trial merge passed before it
landed. Merged into main as `27580f6` (2026-12-13, on the base session's
word; report: docs/reports/read-3a.md, the section of the merge queue).
Lesson 237 (a push piped into `tail` hides the hook's failure) is on
track/read and goes to main with a later docs merge.

read-3b (2026-12-14; merged into main as `5da260d` on 2026-12-16, by the
base session): the first live round,
the real SAP report and the ask demo of PLAN.md 13.6 (report
docs/reports/read-3b.md). The owner approved it in the base session's
question dialog: "CLI, subscription (Recommended)" and "USD 30". 30 runs
of arm R (CLI 2.1.327, Opus 5.5, the owner's subscription, no key) on dev
kits 16, 17, 25, 26 and 27 x `notes`, `catalog` x 3 repeats: all passed,
all fresh and scored, canary scans clean; USD 22.6702 as the CLI's
estimate, plus USD 0.7111 for the pilot run: USD 23.3813 of the cap of USD
30. Round 1 of the four units of the slice, split dev, in
docs/rounds/<unit>/round-001.json (`480d95f`); the ledger of kit sets
lies beside the dev seed, outside every checkout (rounds.ledger.jsonl).
The round records merge into main only on the base session's go (main's
progress page reads docs/rounds/). One kit of the round is seen for
tfl-ae-summary (kits/seen.yaml, 2026-12-14, by person, read transcript): a
masked error result of `bin/check` still showed an alternative's name
(report, section "Seen"); the other four kits are not seen, on the base
session's rule.
The first committed records broke 4 tests (one named in the output, in
test_progress.py, the only test file that uses progressgate): the
repositories of the progress page's checks took HEAD's round records along
with the planted ones; `progressgate.repository_with_rounds` now leaves
HEAD's records out (lesson 239).
Review: docs/reports/read-3b.review.md, signed in pass 2, pass 3 (on
`db9f391`), pass 4 (on `490f749`, the merge of main `5c7bef6`) and pass 5
(on `4474735`); R3B-17 (the report named the seen kit's number beside
the only 2026-12-14 row of tfl-ae-summary) is fixed on the base session's
word of 2026-12-16: the repository names it one kit of the round. On
clean clones: read-1e,
site-1 and site-2 passed on `db9f391`, and the base session dropped
their reruns on the merge; read-1d passed on `db9f391` and on `490f749`;
exam-1 on `490f749` fails only its check "seen list", whose plant is dead
on main since c6bd75b (fixed by fix-2, which was not in `490f749`);
exam-2 passed on `490f749`; make test passed on `c5180ff` (4267) and on
`490f749` (4316). Logs:
docs/reports/read-3b.<gate>.gate.log. Main `67fdb33` (fix-2) is merged
into track/read as `44b302b` (conflict in docs/lessons.md only); exam-1
was not run again after it.

read-3c (2026-12-16; merged into main as `7e8b40e`): the run's own tools by
absolute path, the CLI's scratch folder denied, the line of TASK.md
(issue #70; the amendment of ADR-010 of read-3c, approved by the base
session for the owner; report docs/reports/read-3c.md). `adapter.command`
takes the task folder and allows `bin/ask` and `bin/check` by its absolute
path too (8 rules for a Windows reader, 4 for a Linux one), and
`flag_problems` names any other allow rule; `runs.required_roots` adds
`claude` under the Windows user's %TEMP% (no Windows reader runs without
it); TASK.md and the core skill say "Run bin/ask and bin/check with Bash,
by these relative paths from this folder; the run's permission rules allow
no other command. Read files with Read, Glob and Grep." The core hash is
`9d99248a633f...` (sent to the base session and catalog4; `fde369ffeaa0`,
of the first line, is void). The kept dry run is `R-task-8a00a4d22fc4`
(USD 0.7288; with the first, unkept run and the probe, USD 1.5099). The
CLI ran `ls` inside the task folder by rules of its own in both runs of
arm R; a listing outside it was not tried (a known miss by shape). The
kept run's `ls -la` printed the Windows account as each file's owner: the
keep now writes it `<user>` where it stands as a word, and the kept check
names a kept file that holds it (R3C-1 of the review; the commit that held
the name, `6562306`, was replaced by `0e5fd01` before any push). Code
commit `0e5fd01`; on clean clones of it read-2a, read-2b, read-2c,
read-3a, gen-3b, exam-2, read-1d and read-1e pass, and make test passes.
Review: docs/reports/read-3c.review.md, signed in pass 2. origin/main
`00e3bb2` (fix-1, catalog-4d1) is merged into track/read as `c837d6c`
(conflict in docs/lessons.md only: read-3c's rows are 242 and 243). On
clean clones of `c837d6c` read-2a, read-2b, read-2c, read-3a, exam-2,
read-1d and read-1e pass, and make test with SPECFIRST_STRICT=1 passes
(4425); gen-3b stands on `0e5fd01` (its checks reach none of the functions
both sides change). Logs: docs/reports/read-3c.merge.<gate>.gate.log. The
review of the merge is signed, no finding of the merge.

read-3d (2026-12-21, on track/read, not merged): the 16 open records of the
reader's checks (amendments of ADR-010, ADR-034, ADR-037, ADR-038, ADR-039
and ADR-041, approved by the base session for the owner; report
docs/reports/read-3d.md). 14 records are done, `i40.canary-depth` is
rejected, and `i40.canary-forms` stays open, cut to the shapes it names.

- A run holds `<tasks>/.held-<task ID>` (`harness.task.Hold`) and hands the
  lock to its reader (`adapter.run(held=...)`), so a killed run's reader
  keeps it. The path `<tasks>/<task ID>` is unchanged. A build clears the
  `.building-*` folders whose lock is free; one made before read-3d holds no
  lock file and is left alone (remove it by hand).
- The API reader holds the kit to its kit.yaml before it writes a run or
  sends anything; in a live round the preview has built the task by then.
- The canary scan: `canary.other_readings` (the escapes of YAML and Python
  undone), `canary.neighbours` and `is_short` (the raw-only rule between two
  neighbouring quotes, each measured once).
- `rounds.failure_of` reads the keys of a CLI run recorded before
  `key_problems`; `rounds.make` refuses a test-only kit in a sealed round
  unless `allow_test_only` is given, which exam-2's driver alone does
  (`exam.workflow.test_only_problems` reads every module by AST).
- `pushcheck` refuses the local account name as a word
  (`pushcheck.account_name`, read when the scan runs).

The review is signed at `91d1ee1b` (two passes and an addendum). After it:
A5 counts the type test of a syntax tree's node as an idiom (lesson 278),
and `9d300b97` (real-4's final code and ops-3) is merged into track/read,
two conflicts, both sides kept (ADR-034, standard/BACKLOG.yaml); lessons
277 to 279. On clean clones of the merge `2e333513` the 14 gates pass
(read-2a, read-2b, read-2c, read-3a, gen-3b, exam-2, read-1d, read-1e, ops-1,
site-1, site-2, read-1a, read-1b, read-1c), and the strict suite passes in the
worktree (5392 passed, 112 deselected; 2026-12-22). Logs:
docs/reports/read-3d.<gate>.gate.log. No kept run was made again; USD 0.

What is left of read-3:

- The base session's merge of read-3d. Then N3, the owner's node.
- Not tested in read-3c: a listing by Bash of a folder outside the task
  folder (the CLI ran `ls` inside it by rules of its own). A probe
  attempt would be an `ls` of the tasks folder and of the Windows home,
  chained after `bin/check`; the base session decides whether it gets an
  issue (report read-3c, "Open points").
- Open code points of read-3c's review, none blocking: R3C-5 (a %TEMP% in
  its 8.3 form), R3C-6 (the kept check does not require `<task>` as the
  init event's cwd), R3C-8 (the gate's random scratch names in two plant
  lines; no task folder rule in its "command:" line), R3C-7 (a nit: the
  stub test's control could assert no error), N1 of the review of the
  merge (`adapter.own_rules` refuses a task folder with `,()*?` after
  started.json is written, so the cap counts that run at its budget; a
  fix checks it in `_made` before started.json); report read-3c, "Open
  points".

Item 5 of the second amendment: the rounds track takes `keys` and
`no_record`, and `round record` then refuses a run whose reason it does
not know. Both reasons are on main (specfirst.score.rounds). On `c1ee7b5`, `round record` files a CLI run
whose only problem is a key as `invalid_output`, refuses a folder with
started.json and no run.json given alone, and passes over one inside a
folder of runs.

The kit sets of read-3's dev and test rounds follow the rule decided for
the owner (N5 of the read-1d review, given by the base session on
2026-12-09): for each line of a unit and split, the kit sets of any two
rounds are equal or share no kit; `specfirst round check --ledger` holds
it against the ledger beside the dev seed.

## rounds: the round record (track rounds, issues #47 and #52)

Worktree `specfirst-rounds`, branch `track/rounds`. ADR-039 and ADR-046;
reports docs/reports/read-1d.md and read-1e.md, each with its review;
gates `specfirst gate read-1d` and `read-1e`. Read docs/rounds/README.md
first.

Where it stands (read-1d, issue #47):

- Review signed on c94a4ed (pass 2; pass 1 not signed, F1 to F3 fixed).
- Clean-clone gate read-1d passed on f0a3e66 (2026-12-09, slot 3; 2319
  unit tests, 33 plants found). Run 1 on 0804890 failed one test:
  CLAUDE.md had 60 lines (lesson 123).
- No round file is committed: the gate writes its rounds to scratch, and
  the first committed round comes from read-3's fresh runs (issue #40).
- Merged to main in 6b83949 (2026-12-09 UTC), by `git commit-tree` from
  the tree of the tip 0f916b2, right after `git merge-base --is-ancestor
  origin/main` held (lesson 72); 0 lines of diff against the tip. main and
  `track/rounds` pushed. Runs on 6b83949, all success: ci (48242643423),
  reader (48242643491), pages (48242643707). `progressgate rounds` exit 0
  on 0f916b2, whose tree the merge takes.

Where it stands (read-1e, issue #52):

- ADR-046 (approved 2026-12-09) and its amendment after score-parts
  (approved 2026-12-11), both by the base session for the owner.
- Review pass 1 on 55c3ea0 not signed: F1 (the gold of stage T had no
  `derives_from` edges and no working columns) fixed with N1 in edaed33,
  plants first (5672405).
- Review pass 2 on a6fbc13 signed (2026-12-12): F1 fixed with its plants
  (each fix line undone alone, a plant caught it); N1, N4 to N7 closed,
  N3 as noted; ADR-039 point 4 against the code and read-3a's second
  amendment; the BACKLOG record's claims; the gate log. Its P2-N1 (the
  record's comment names #52, where it was found) and P2-N2 (the
  report's two N2 bullets name the residual) taken with the review file.
- Read-3's reasons folded in (ADR-039, amendment of read-1e, point 4,
  approved 2026-12-12): `unpriced` and `keys` are kinds a round counts;
  `no_record` is a name the content check knows, which no round counts; a
  reason of no kind refuses the round; so does a folder with started.json
  and no run.json.
- Until read-3's second amendment of ADR-038 is on main, no round record
  is written: before it, a CLI run whose decisions repeat a key or name
  one not asked for is scored on its first record of the key (N2 of the
  review; ADR-039, amendment of read-1e, point 4).
- The window above closed at 7d59929 (2026-12-12): read-3a's second
  amendment of ADR-038 is on main, merged into the branch at a0fa8b6.
  Read-3's own window (ADR-038, second amendment, item 5: no round record
  from a run made after it until the rounds track takes `keys` and
  `no_record`) closes when read-1e is on main. A record made before that
  amendment has no `key_problems` and reads as before. Every reason and
  failure name main gives at 7d59929 is a kind of `rounds.FAILURES`
  (`runs.score_reasons`: canary, command, keys, no_end, not_read_back,
  sealed, task_folder, tools, unpriced; the purpose probe; the API
  reader's 22 kinds); `no_record` is the one kind no record gives. `keys`
  is planted through a record now, as well as through `score_reasons`.
  read-1e's lessons 180 to 183 are 191 to 194 (after main's 180 to 182
  and exam's 183 to 190).
- A live round stays held: it needs K28, K29 and K30 of read-3a's review
  on main, read-3's next change.
- The clean-clone gate of read-1e passed on 8016f2b, the final commit of
  the code (2026-12-12, slot 1, ended 09:51:57Z): 12 checks, 2880 unit
  tests, the round record of the gate left out no run; CI on 8016f2b
  success (ci 48945219116, reader 48945219176).
- Merge held (the base, 2026-12-12) while exam had the next code merge
  into main; exam landed in b3e7a87 and read-1e took slot 2.
- 9fc57fd merges track/exam (ee5b7da, its code final at 3fc0610) at the
  base's word: five conflicts, both sides kept; read-1e's lessons are 191
  to 194. Review pass 3 on it not signed (P3-F1: exam's
  `job.record_round` called `rounds.make` without `kit_sets`, so every
  dev and sealed round of the exam job would be refused). Fixed here at
  the base's word, plants first (915bed4), then `kit_sets="seeds"` and
  P3-N1 (0f5369f); 7bae15f gives the test through the real `make` one
  unit (23 minutes to 4.5; lesson 195). Pass 3b signed for 0f5369f,
  carried to 7bae15f by the reviewer.
- The gates on 7bae15f, the final commit of the code: make test (3115
  passed) and make lint; the clean-clone gate read-1e, 12 checks, 3115
  unit tests (ended 13:15:35Z); the clean-clone gate exam-2, 12 checks
  (ended 16:58:14Z), its check "the job" writing a dev and a sealed round
  through the record step.
- 6bec739 merges main at 449dcaf (exam's merge b3e7a87 and exam's state
  after it): docs only beyond track/exam, so the gates on 7bae15f hold
  (the base); the docs-only checks passed on it.
- Merged to main in b9ff762 (2026-12-12 UTC), by `git commit-tree` from
  the tree of the tip adc33c8, right after `git merge-base --is-ancestor
  origin/main` held (lesson 72); 0 lines of diff against the tip. main and
  `track/rounds` pushed. Runs on b9ff762, all success: ci (49001261469),
  reader (49001261519), pages (49001261445).
- No round file is committed: `git ls-files docs/rounds/` names the README
  alone, so round@0 took ADR-046's keys (decision 6).

What exists:

- `src/specfirst/score/rounds.py`: `specfirst round record|check`; the
  runs of a round found, left out by reason, scored on their kits, summed
  by line (ADR-031, decision 3); the sets person and extra apart
  (`given`); spread from five kits; gap to arm C; the record written once.
  From read-1e: per dataset of a line, ADaM by layer (`adam`), the results
  (`ard`), the parts, verdicts and plan of ADR-033; `conditions.path`, the
  units on the path of the unit's gold cells with their hashes, read from
  each kit's gold/spec/compile.json (lesson 193); a run holding another
  hash of a unit on the path is `not_current`; `specfirst round show`;
  `round record --ledger` and `specfirst.score.roundledger` (decision 8).
  A run whose reason for no score is no kind of `rounds.FAILURES` refuses
  the round, and so does a folder with started.json and no run.json
  (ADR-039, amendment of read-1e, point 4).
- `src/specfirst/score/layers.py` (read-1e): the layer of each ADaM column
  of a gold build (`mark`), the shares per layer and of the results
  (`score`), the decisions on the path of a cell (`on_path`), the line
  `specfirst score kit` prints after each arm (`text`);
  `scorer.run(..., layers=True)` fills `Result.layers`.
- `src/specfirst/score/layergate.py` (read-1e): the checks "layers on kits"
  and "end-to-end rows" of the gate read-1e; read-1d's checks run in it too.
- `src/specfirst/score/roundcheck.py`: the content check (closed lists,
  refused kinds with their reason, five kits outside train) and the check
  of committed round files and of git history.
- `src/specfirst/score/roundgate.py`: the checks of the gate read-1d, on
  five train kits of the gate seeds (25 runs) and one dev kit (one run), no
  model.
- `standard/schemas/round.schema.json` (`specfirst/round@0`) and its
  examples.
- Site's reader (`specfirst.roundfiles`, site-1) runs this content check
  before its own reading, beside its kit-ID check. The content check reuses
  `roundfiles.KIT_ID`: a string of the form of a kit ID is refused with no
  kit given (site-1's lesson 117). tests/unit/test_progress.py tests site's
  reading behind the kit-ID check alone and holds this check's own words
  for four plants (7783b0d; approved through the coordinating session).

Left open, for whoever takes them up:

- catalog4 (ADR-029) on main: fill `reading.review`.
- The guard
  test_every_reason_and_failure_a_run_can_record_is_a_kind_a_round_counts
  reads the reasons of `runs.score_reasons` from its source (with
  `_read_back` and `_budget_reasons`, after read-3a's second amendment); a
  reason it gives some other way (not a pair, a conditional, a bound name
  or a helper of `runs`) refuses the round until it is a kind (fail
  closed). runs.py exporting its reasons as a constant would end the
  reading of source (review N3).
- For the read track (review N2): a CLI run with a key twice, or a key the
  task does not ask for, was scored on its first record, an API run
  `invalid_output`; read-3's `keys` (7d59929) closes it for a run made
  after its second amendment, and read-3d for a record made before it (its
  keys are read from its files; `i52.keys-before-amendment`, done).
- For exam (review P3-N2): the content check takes a line whose `seen`
  exceeds its `of`, or whose `of` is not the line's `kits`; the round
  schema's text still says `seen` is null until exam is on main, and
  round.examples.json has no line with `seen` filled. The schema text
  changes only through an ADR: its text goes to the base first.
- round.schema.json has no invalid examples for `adam.core` not null or a
  missing `conditions.path` (review N7): standard/schemas/ changes only
  through an ADR; the content check's plants hold both.
- `adam.core` is null until a CORE pin with ADaMIG rules (ADR-006).
- site: `progressgate._round` builds round@0 records for its page tests;
  a train round's `kit_sets` is null (fixed in read-1e, lesson 192).
- For the read track, not fixed here: `canary.Canaries.find` misses a string
  that is a canary piece alone when the piece begins or ends with a blank
  (lesson 122); the round check has its own matcher.
- For site: `roundfiles.is_note` takes any file directly in docs/rounds/ as
  a note, and `roundfiles.parse` starts its errors with the raw path
  (review P2-N3; `round check` refuses both cases).
- For CI: the unit-test job checks out one commit, so the history half of
  the checkout's round check reads one commit there (review P2-N4;
  `fetch-depth: 0` would close it).
- For the owner, before read-3 commits dev rounds: two records of one unit
  and split whose kit sets differ by one kit give that kit's counts by
  difference. The report recommends that for each line of a unit and split
  the kit sets of any two rounds be equal or disjoint, held in read-3's
  ledger of runs (review N5; read-1d.md, "For the owner").
