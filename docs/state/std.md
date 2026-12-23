# Track std

Result: catalog and standard form, identifiability, the edit loop (PLAN.md
section 13.4).

## Passed

- std-1 Catalog, standard form, compiler, house standard. Gate:
  `scripts/clean_clone_gate.sh std-1` (2026-11-11). Evidence:
  docs/reports/std-1.md and std-1.gate.log. Review:
  docs/reports/std-1.review.md. Choices: docs/decisions/ADR-004.md.
- Owner node N1, 2026-11-17. The owner chose "as delivered" for all 14
  questions of the reading guide and called the answer provisional, then
  confirmed the freeze ("Freeze", in translation). The catalog is version
  1, tagged `catalog@1`. The words and their limits are in
  docs/decisions/ADR-004.md, "Node N1: the owner's answer". The gate on
  the frozen commit is in docs/reports/std-1.md, "After node N1".
- std-issues (2026-11-18 and 19): the parts of issues #26, #24 and #25
  that change neither `catalog@1`, nor `open-default@1`, nor the
  generator. Gates on clean clones of `42212b8`: std-1, real-2, real-3a,
  gen-2a, gen-3a, read-1a, read-2a, all PASS. Generated kits 1 to 4 of
  the seed gen-2a are the same bytes. Evidence: docs/reports/std-issues.md
  and its seven logs. Review: docs/reports/std-issues.review.md (pass 2
  signed). Choices: docs/decisions/ADR-014.md, approved by the owner on
  2026-11-18 (it changes ADR-005, decision 3).
  - #26: the scorer compiles in the pending mode
    (`compile_decisions(pending=True)`): a decision without a value that
    the build needs leaves out what it binds (columns and lookups and
    what derives from them; a dataset whose records rest on it; analyses,
    rows, whole outputs), and the build score counts those gold cells
    apart, neither right nor wrong. Arm S now builds the chain.
    `specfirst compile` and the generator are unchanged.
  - #25: `compile_decisions(sdtm=...)` leaves out a column, or a dataset
    whose records rest on one, that derives from a variable the SDTM lacks
    and SDTMIG v3.4 does not require (warning); a table reading what is
    left out is not produced; a Required one stops the compile.
  - #24: the scorer's build stops after ADaM when no subject has TRTSDT,
    naming the decision, its alternative, its filter and the empty
    variable.
- catalog-2a (2026-11-21): the versions of the standard (ADR-020, approved
  by the owner the same day). Versioned folders `standard/catalog@<n>/` and
  `standard/houses/<house>@<n>/`, listed with status and tree in
  standard/versions.yaml; the defaults move into the house
  (`defaults.yaml`); `migration.yaml` and standard/BACKLOG.yaml; the checks
  of the versions. Gates on clean clones: catalog-2a, std-1, gen-2a, gen-3a,
  read-1a, read-2a, all PASS. Evidence: docs/reports/catalog-2a.md. Review:
  docs/reports/catalog-2a.review.md (pass 2 signed).
- catalog-2b (2026-11-21): the content of `catalog@2` and `open-default@2`
  (ADR-020, decision 7): issues #1 to #24, #28 and #33 of the owner-side
  review, with the eight new house defaults and the two changed N1 answers.
  The owner accepted three departures as built before the freeze (ADR-020,
  "The owner's answer on the three departures"). Version 2 is frozen and
  tagged `catalog@2` and `open-default@2`. Gates on clean clones: catalog-2b,
  std-1, gen-2a, gen-3a, read-1a and read-2a, all PASS; then catalog-2b and
  std-1 again on the freeze commit. Generated kits are the same bytes.
  Evidence: docs/reports/catalog-2b.md. Review:
  docs/reports/catalog-2b.review.md.
- catalog-2c (2026-11-22): the slice of ADR-005 on `catalog@2` and
  `open-default@2` (ADR-020, decision 8 as amended), the gen and read files
  included. The default pair is version 2; the gate std-1 checks `catalog@1`
  and `open-default@1` by label. The generator is `catalog-2c.2`; the
  natural texts of 26 statements were written and read back in four Sonnet
  subagent calls; the kept dry run of arm R is `R-task-6e527ae6baab`. Model
  cost about USD 2.14 (2.88 without any cache) of the owner's USD 3.0.
  Gates on clean clones of `9d4b48f`: catalog-2b, std-1, gen-1a, gen-2a,
  gen-3a, read-1a and read-2a, all PASS; on the merge with main `1e24e3c`
  (issue #29): those, issue-29, real-2, real-3a, real-5a and real-5b, all
  PASS; read-1a again on `03f12fe` (G1 of the review: the pilot report's
  summary), PASS. Evidence: docs/reports/catalog-2c.md. Review:
  docs/reports/catalog-2c.review.md (pass 2 signed of `1e24e3c`, on the
  condition of the gates of the merge; G1 fixed in `03f12fe`).
- std-2a (2026-12-04): the pilot's records over `catalog@2`, checked by
  result (ADR-025; the owner's answers of 2026-12-04 to the four
  questions of std-2). `specfirst check <kit> --by-result [--others]`
  swaps each catalog record's fragment into Pilot 7's specs as a yamaa
  child spec and compares every ADaM dataset; a probe per record shows
  its fragment reaches a cell; kits/cdiscpilot01/gold/sockets.yaml
  bridges differences of form. All 12 catalog records of the pilot whose
  fragments write into ADaM are covered; the kit holds 73 records, 30
  custom (7 of them std-2a's: ADR-025, decisions 6 and 7).
  `python -m specfirst.machine.smefacts` gives the data facts of the SME
  points. Gates on clean clones: std-2a, issue-31, real-3 and issue-29
  on `ea42e2d`, catalog-2a on `eebc994`, all PASS. Evidence:
  docs/reports/std-2a.md. Review: docs/reports/std-2a.review.md (pass 1
  not signed, F1; pass 2 signed on the condition of the clean clones;
  pass 3 signed on the clean clones of `ea42e2d`, which passed). Merged
  into main as `dcc5757` (from `5a16d0d`); CI on main, run 47442030456,
  success.
- std-2b (2026-12-05): `specfirst rebuild <study> --edit NAME|all --diff
  [--full]` on compiled builds of the scorer's chain (ADR-026; the owner's
  answer A to question 4 of std-2). It recompiles an edited vector, runs
  again the datasets with a column the changed elements reach along the
  derives_from edges, the analyses that read one (or whose ARS element or
  listed groups changed) and the grids that name them, takes the rest from
  the old build, and writes the diff of every changed column, result and
  printed cell with its path, build/rebuild/<study>/<edit>.json. On the
  pilot's own vector (`cdiscpilot01`) std-3's three edits and four more,
  on SEP01 six: each rebuild is the full build of the edited vector, byte
  for byte, with no change unpredicted; 0.9 to 1.4 seconds against about
  20 when ADVS is not reached. Edits that take analyses or every output
  out are predicted too (`demographics-out`, `rows-any`, `summary-out`).
  `runner.run_project` takes `given` datasets (optional). Gates on clean
  clones of `c5cf433`: std-2b and real-3, both PASS; the SHA-256 of the
  13 diffs equal those written in the worktree. Evidence:
  docs/reports/std-2b.md. Review: docs/reports/std-2b.review.md (pass 1
  not signed, F1; pass 2 signed on the condition of the clean clone and
  the hashes, which hold). Merged into main as `5bf0803` (from `2f50610`,
  track/std with main's `286d623` merged in); CI on main, run
  47486588105, success.
- std-2c1 (2026-12-05; first half of std-2c, the owner approved the split
  on 2026-12-05 through the base session: "two steps (Recommended)", in
  translation): version 3 built on track/std, from `44e076a` to
  `3a325c4`, and `ad9ee8f` (the review's F7); gates on clean clones of
  `3a325c4`: std-2c1, real-3 and std-2b; of `ad9ee8f`: std-2c1 and
  gen-2a; all PASS. Evidence: docs/reports/std-2c1.md and
  std-2c1.gate.log. Review: docs/reports/std-2c1.review.md (pass 2
  signed; pass 3 signed the freeze). Merged into main as `4d539f6`, CI
  success. The owner froze
  version 3 on 2026-12-05, through the base session ("Freeze now
  (Recommended)", in translation; ADR-024, "The owner's answers of
  2026-12-05"): `catalog@3` and `open-default@3` are frozen as merged,
  only their marks changed (and two README lines: the gate of the
  catalog, the source `house_default` of the house), with their trees in standard/versions.yaml and
  `versions.PINNED`, and tagged `catalog@3` and `open-default@3` on the
  merge of the freeze. The known risks are version 4 candidates of
  standard/BACKLOG.yaml: `i17.eot-visit-number`, `i17.visit-subset`, and
  `i23.relative-decimals` if its fix needs the ARS or the layouts.
- std-2c2 (2026-12-05 and 06; second half of std-2c): the slice on the
  frozen version 3, on track/std from `4293907` to `23e6db1`. The readers
  of compiled layouts take layout spec v0; decision records of version 1
  throughout the slice (a reader's answered ask is `stated`,
  `study_input`, citing the answer: doc `answers`, anchor `ask-<n>`); the
  generator on version 3
  (GENERATOR `std-2c2.1`; no generated study reads QS,
  `probes.NOT_WRITTEN`, per recommendation, pending SME review); the
  default pair is `catalog@3`, `open-default@3`; HAND01 and the pilot on
  version 3; the natural form of the gate's kits; the pilot's records on
  version 1 over version 3, with their `evidence` (the owner approved
  `ars` in `evidence.in` on 2026-12-05, through the base session; recorded
  in ADR-024); ADR-025's amendment of std-2c2 (a socket that takes the
  house parent's rule, N as form for a flag, a record held by an other
  value) and the pilot by result over version 3, PASS;
  `i23.relative-decimals` in code only; the kept dry run of arm R made
  again (`R-task-a740d454ba4c`). Model spend: the natural form USD 0.55
  (1.24 at most) of the owner's cap of USD 3; the dry run USD 0.80, run
  with arm R's own cap of USD 10, not the USD 5 its pre-approval asked to
  be set in each run, without going back to the owner (the review's F1);
  each spend reported to the base session. The owner's answer of
  2026-12-06, through the base session: "change the check, cap USD 5
  (Recommended)" (in translation): a run made with `--keep` has a cap of
  USD 5, `keep` refuses a run of arm R made with more, and the check of a
  kept run takes arm R's budget with a cap at or below its USD 10
  (`record.KEPT_USD`, `kept_budget`); ADR-010 does not change.
  Gates on clean clones of `23e6db1` (2026-12-06): std-2c1, std-1,
  catalog-2b, gen-1a, gen-2a, gen-3a, read-1a, read-2a, real-3, std-2a,
  std-2b; all PASS. The review's first pass (docs/reports/std-2c2.review.md)
  signed on conditions; fixed in `e0a6fce` (F2: the decimals of the data
  read at 9 places at most, kept per ARD row and taken per row of the
  grid, a pattern the rounding cannot take refused; F3; F7) and
  `135163d` (F1, the owner's answer A, above). Gates on clean clones of
  `0529164`: std-2b, std-2c1, read-1a, gen-2a, real-3, issue-31, real-5a,
  real-5b, issue-29, real-2, real-3a, std-2a, read-2a, gen-3a; of
  `135163d` and of `9732322` (the review's pass 2: F8, F11): read-2a; all
  PASS (the 13 diffs of std-2b the same bytes as on `23e6db1`). Evidence:
  docs/reports/std-2c2.md and its logs (std-2c2.<gate>.gate.log,
  std-2c2.<gate>.0529164.gate.log, std-2c2.read-2a.135163d.gate.log,
  std-2c2.read-2a.9732322.gate.log). Review:
  docs/reports/std-2c2.review.md (pass 1 signed on conditions, met; pass
  2 signed; its F9 and F10, the decimals of the data on the pilot's
  height and the row as the display row, are pending SME review, for the SME
  list before real-4 or std-2d builds a table by relative decimals).
  Merged into main as `8a69dda` (from `a221336`, track/std with main's
  `130df0d` merged in, no file changed); CI on main, run 47691464967,
  success. For base: the records of SME-35, SME-38 and
  SME-41 now carry catalog IDs, on lines 4, 14 and 18 of
  kits/cdiscpilot01/gold/decisions/safety.jsonl; `pop.efficacy.rule`
  (line 11) has no SME point; SME-40's `per_timepoint` is line 56.
- std-2d (2026-12-06 and 07; the last part of std-2, its gate): the
  identifiability matrix of the pilot's own vector on the frozen version
  3 (ADR-027): `specfirst gen separate cdiscpilot01 --vector own`, every
  other value rebuilt from gold (`--full`: built in full, the same bytes),
  the changed ADaM columns and printed cells by name; the pilot's 48
  catalog records carry `separation` and `identifiable`
  (`--write-records`; kits/cdiscpilot01/gold/decisions/safety.jsonl):
  28 separated (3 of them only by values that cannot be built), 12
  unseparated, 2 separated at dataset level only, 6 inert; the vector of
  56: 29, 12, 3, 12; 136 values tried, 137 builds. By result over
  version 3: 17 `adam_covered`, 0 `adam_not_covered`, every ADaM dataset
  unchanged. Worked examples: `demo.age.groups` (separated),
  `ae.teae.end` (unseparated). The gate std-2d (11 checks; the matrix's
  SHA-256 `c9de2262198d600eeafc215e7058e2b27df712765d4622732934f15d98db6b45`
  on a clean clone). The owner's sentence of 2026-12-06 for the
  record-level description of `evidence` (through the base session) in
  the schema and ADR-024 (`aee12d5`); the kept dry run made again for it,
  `R-task-00509c1d51c5`, USD 0.8353 under the pre-approval of USD 5
  (`69c8e8d`), reported to the base session. The review's first pass
  signed on conditions (F1, F2 fixed in the docs; F3 to the owner; F4 to
  F8 fixed in `7c9de22`: the reason of a decision separated only by
  failing values, S1 against its own control, `Context.made`, the guards
  of `--write-records` and `--full`); its second pass signed on
  condition G1 (the clean clone's SHA-256), met. Gates on clean clones of
  `7c9de22` (2026-12-07): std-2d, std-2b, std-2a, read-2a, read-1a,
  gen-2a, gen-3a, issue-31, issue-29, real-5b; all PASS. Evidence:
  docs/reports/std-2d.md and its logs (std-2d.<gate>.gate.log). Review:
  docs/reports/std-2d.review.md. Merged into main as `2fb0bd2` (from
  `1fe3239`; main's `970a039` was its ancestor, no file changed); CI on
  main, run 47761124592, success.
- std-2d's amendment (2026-12-07): the owner approved, through the base
  session ("approve this sentence (Recommended)", in translation), the
  description of `separation` in
  standard/schemas/decision-record.v1.schema.json: "inert: no value tried
  changes an element that an output reads." in place of "inert: no value
  of the decision changes any element." (the review's F3; ADR-027, "The
  owner's answer of 2026-12-07"; `6f390be`). No record and no frozen
  version changed. The kept dry run made again for it under its
  pre-approval: `R-task-aa55fc6174d0`, USD 0.8201, reported to the base
  session (`46194d7`). Gates on clean clones of `46194d7` (2026-12-07):
  read-2a, std-2c1; both PASS (docs/reports/std-2d.read-2a.46194d7.gate.log,
  std-2d.std-2c1.46194d7.gate.log). The review's third pass
  (docs/reports/std-2d.review.md) signed on conditions H1 to H3, met in
  the docs. Report: docs/reports/std-2d.md, "The owner's second sentence"
  and "The amendment on clean clones". Merged into main as `9a442e8`
  (from `4f1271f`, track/std with main's `4c48f09` merged in, no file
  changed); CI on main, run 47886734595, success.

## For other tracks (from std-issues)

- read: `scorer.Result.pending` and `BuildScore.pending_by_decision()`
  name the gold cells that wait for a decision without a value; a waiting
  output leaves `in_gold`. A candidate that asks and gets no answer is
  built and scored on the rest (ADR-014).
- gen, read: `compile_decisions` takes `pending` and `sdtm`; both are off
  by default, and a compile that needs neither gives the files it always
  gave (the kits are the same bytes).
- Left for later: a `trt.end.source` alternative that reads no dose
  (`catalog@2`, #23), a probe with EXDOSE missing everywhere (generator),
  `specfirst compile --sdtm`.

## Open

- `catalog@1`, `open-default@1`, `catalog@2`, `open-default@2`,
  `catalog@3` and `open-default@3` are frozen. A change of an entry, an
  alternative, a default or a statement is a new version (`catalog@4`,
  `open-default@4`) with its own `migration.yaml` and backlog records, and
  needs an ADR. Its candidates so far are the records of
  standard/BACKLOG.yaml with status `open`.
- What waits, and for what, is in standard/BACKLOG.yaml (status `waits`).
  Version 3 took what waited for std-2 (the refusal of a VS dataset with
  several positions or time points, DTYPE null on collected records, the
  unscheduled visit of an SDTM without VISITDY, ARS templates from the
  decision records, the decision record schema).
- The four schema points of ADR-000 item 7: the owner took the
  recommendations of ADR-004. Point 3 (which records must cite) is for
  std-2 to apply; point 4 (the prefix `layout:`) for real-3 with ADR-003.
- Deferred by std-1 (standard/catalog@1/catalog.yaml, `deferred`): four
  entries of appendix B and two alternatives that need a derived record by
  aggregation.
- The layout templates of `open-default@1` and `@2` are layout draft 0;
  those of `open-default@3` are layout v0 (ADR-003, amendment of std-2c).
  From std-2c2 the readers of compiled layouts read both forms.
- `yamaa check` is the gate; yamaa's lint is not run on compiled files (its
  findings are spacing and line width, and `unused_input_key`).
- The compiled specs are proven to run on a tiny hand-made study. For the
  alternatives that study can tell apart, 50 cases compare a built value
  with the statement (`tests/unit/test_alternatives_on_tiny.py`). That is
  not a proof on real or generated data: std-2 checks by result on the
  pilot; gen-2 checks P4 on the twin.
- Known limits of the house specs of `open-default@1`, for the owner and
  for std-2 (`open-default@2` gives PARAM the unit of its parameter and
  makes post-baseline time-aware, so that no record falls between baseline
  and post-baseline; the rest stands there too): ADVS has
  one parameter per VSTESTCD (position and time point, VSPOS and VSTPT, are
  not read) and PARAM is VSTEST without the unit; AOCCFL, AOCCSFL and
  AOCCPFL take the first event by AESEQ; BMI assumes kg and cm; a record
  on the first dose day timed after the dose is neither baseline nor
  post-baseline; the baseline weight of ADSL and the baseline of ADVS
  follow two rules (ADR-004, item 7).
- Left open after the second pass of the review: when two dosed exposure
  records start on the first dose day, one with a time and one without,
  the one without gives the treatment start (00:00, time flag set);
  `checks.structural_probe_problems` compares compiled files, so it cannot
  see a structural claim that fails only because two layout rules give the
  same table for a given design (the kind `design` exists for that); a
  bind is complete for the values `compiler.other_values` tries, not for
  every value a slot can take.
- Three alternatives of `catalog@1` have no public source of their own
  (`unsourced_alternatives` in standard/catalog@1/catalog.yaml);
  `catalog@2` removes them (ADR-020, question 3).
- Left open after the second pass of the review of std-2a
  (docs/reports/std-2a.review.md): the probe of the check by result writes
  a record's columns missing, so it shows that the fragment reaches a
  compared cell, not that each value it can write does (G6: a socket's
  derivation that reads a column only for being missing, or a fragment
  with one column that reaches and one that does not); `outside_problems`
  reads the values of an ARS condition whatever its comparator (NOTIN, NE)
  and holds `not_pooled` by its grouping variable only, and a value with
  a list of mappings raises TypeError (G7); a list in place of a mapping
  under a dataset's `give` or `take` raises AttributeError (pass 3, H4: it
  stops the check, it does not pass it). None occurs on the pilot.
  The count of the SME-37 cells was a script outside the repository (G4):
  std-2c moved it into `python -m specfirst.machine.smefacts`.
- From std-2b (ADR-026, "What it does not do"): under layout draft 0 the
  chain prints the adverse event summary only, so on the pilot the age
  groups change ADSL and results and no printed cell until std-2c moves
  the house templates to layout v0; the prediction is static and may be
  wider than the change; the old build lives in memory for one run (a
  store of builds, the decision log and the Changes view are std-3's).
  Without `--full` nothing checks the prediction. PLAN.md asks of std-3's
  gate that the predicted cells "equal the observed diff": the prediction
  is wider by design, and how std-3 reads "equal" is std-3's to settle
  (ADR-026). Left open after the review's second pass
  (docs/reports/std-2b.review.md), none occurring on the scripted edits:
  an output whose old layout named an analysis taken out while the output
  stays is built again by a branch no test reaches (G3); a changed
  result's groups are named only up to the first group number without a
  grouping (G4); a vector on which both the graph and yamaa fail would
  fail `--full` on two error texts (G5).

## Next

- std-2 is done with std-2d (Passed, above). What comes next on the
  track is the base session's call (PLAN.md section 13.4: std-3, or the
  points below first).
- Left by std-2d (docs/reports/std-2d.md, "What it does not do"; its F3,
  the schema's description of `inert`, was approved by the owner on
  2026-12-07 and is in the schema, Passed above):
  - the pilot's vector has no records for the vital signs tables, so its
    ADVS decisions are inert (a scope for the owner);
  - three records are `identifiable: separated` only by values that
    cannot be built: `trt.planned.source` (the catalog's example ARMCD
    maps; a value with the pilot's own codes was not tried),
    `tfl.ae.socpt.counts` (`Mth_EventCount_n` is not bound in the method
    registry) and `bds.timepoint.handling` (a fact of the data); whether a
    scorer credits a separation by failing values alone is for std-3 and
    the reader's track (review F4).
- The pilot's three ADVS records stay custom over version 3
  (`i17.eot-visit-number`, `i17.visit-subset`, open in
  standard/BACKLOG.yaml): version 4 candidates. A remake of the kept dry
  run stays under its pre-approval: USD 5 a run, set in the run by the
  tool (`--keep`), the spend reported to the base session after it.
- The SME numbers of the new records of ADR-025 (point A: five conflicts,
  and `custom:advs-nominal-visits`, stated on the Define-XML's code lists)
  come from the base session (docs/state/sme-review.md): SME-35 to SME-38,
  SME-41 and SME-42, per recommendation, pending SME review.
- Then std-3 (D1).

## For other tracks

- From catalog-2a and catalog-2b: build a path to the catalog with
  `specfirst.compile.catalog.default_dir(root, label)`, never by hand; the
  loaders take a label (`house.load_pair(root, catalog, house)`). From
  `catalog@2` the defaults are the house's (`house.default_value`), and a
  default may depend on the design. STANDARD.md of `open-default@2`
  anchors by entry ID (`[ae.teae.end]`), with fixed rules
  (`[ae.teae.start/no_start_date]`) and one statement per case of a
  default by design (`[pop.safety.rule/1]`). In `open-default@2` a visit is
  unscheduled when VISITDY is missing or VISIT contains UNSCHED, a subject
  is randomized by the disposition record first, and PARAM carries the
  unit. What changed is in standard/catalog@2/migration.yaml.
- From catalog-2c the slice (the generator, the kits of every gate seed, the
  store of natural texts, the reader's task folders, HAND01) works from
  `catalog@2` and `open-default@2`; a new statement of a kit needs an
  accepted text in src/specfirst/gen/rewrites, or the gate gen-3a fails.
  What changed is in docs/reports/catalog-2c.md, "What changed".
- gen-1 and gen-2 worked from `catalog@1` until catalog-2c. Entries,
  alternatives, slots with examples and probe recipes
  (`standard/catalog@1/probes.yaml`) are usable as they are. A probe of the
  kind `design` asks for a property of the design (arms listed out of dose
  order), not for a planted record.
  What gen-1 should know:
  - SDTM variables the house specs read: DM (ARM, ARMCD, ACTARM, RFSTDTC,
    RFXSTDTC and the demographics), EX (EXSEQ, EXTRT, EXDOSE, EXSTDTC,
    EXENDTC), DS (DSSEQ, DSCAT, DSSCAT, DSDECOD, DSSTDTC), SV (VISIT,
    VISITNUM), VS (VSSEQ, VSTESTCD, VSTEST, VSSTRESN, VSDTC, VISIT,
    VISITNUM, VISITDY) and AE (AESEQ, AETERM, AEDECOD, AESOC, AESEV, AESER,
    AEREL, AEACN, AEOUT, AESDTH, AESTDTC, AEENDTC).
  - A visit is unscheduled when VISITDY is missing. A placebo record has
    EXDOSE 0 and an EXTRT that contains PLACEBO. A subject is randomized
    when ARMCD is present and is neither SCRNFAIL nor NOTASSGN.
  - `specfirst.compile.tiny` is a four-subject study in these domains.
- std-2 and std-3: `compiler.bind_tables` gives the `decides` edges to ARS
  elements and layout parts by mutation; `specfirst compile` writes them to
  `compile.json`. An ADaM bind is the column a fragment writes, often a
  working column; the dataset variables behind it follow from the
  `derives_from` edges that real-1 builds from the resolved spec.
- gen-2: a decision can compile into files no output reads (for example
  `pop.efficacy.rule` when no table uses the efficacy-evaluable set), and
  `tfl.pvalue.format` shows only beside a treatment comparison. Such a
  decision cannot be separated in that kit (ADR-004, consequences).
- real-2 and real-3: the compiled ARS file follows the CDISC example. Method
  IDs are `Mth_Count`, `Mth_CatSumm`, `Mth_ContSumm`, `Mth_EventCount`,
  `Mth_Anova`, `Mth_ChiSq`, `Mth_Fisher`; the method description names the
  registry entry; the quantile definition is an analysis parameter
  (`programmingCode.parameters`). Treatment groupings are data-driven; the
  column order rule and the total column are in the layout. Tell std when a
  convention of the engines differs: the house templates follow.
- read-1 and read-2: `specfirst parse` is the parser control of section
  9.3; `standard/catalog@1/knowledge/` holds reading notes v0.
- From std-2c2: the slice works from `catalog@3` and `open-default@3`
  (`versions.DEFAULT_CATALOG`, `DEFAULT_HOUSE`); a kit, task or run that
  names version 2 keeps it. A catalog names its record schema: version 1
  from `catalog@3` (`source` and `scoring` in place of `class`);
  `specfirst.compile.records` reads both and the writers write the one
  the catalog names. read: a reader's answered ask is `stated`,
  `study_input`, cited to doc `answers`, anchor `ask-<n>` (TASK.md and
  the core-reader skill say so); the kept dry run is
  `R-task-aa55fc6174d0` (from std-2d's amendment of 2026-12-07;
  `R-task-00509c1d51c5` and `R-task-a740d454ba4c` before it).
  gen: GENERATOR `std-2c2.1`; `probes.NOT_WRITTEN`
  lists the alternatives no generated study can state (those that read
  QS), and gen-2a's matrix leaves them out (`gate2.written_rules`).

## Handed over by base-0

- `standard/schemas/decision-record.schema.json` is version 0 of the
  decision record. std-1 added `catalog-entry.schema.json` and changed no
  version 0 schema. A change to one needs an ADR.

## catalog-4 (track catalog4)

Issues #35, #36, #34 and #42: version 4 of the standard (ADR-029,
ADR-030, approved 2026-12-07 by the owner's standing answer, through the
base session). Worktree ../specfirst-catalog4, branch track/catalog4.

Status (2026-12-11): every gate of catalog-4a has passed on a clean
clone (the last run of each passes), and the section "The gate" of
docs/reports/catalog-4a.md says which gate ran on which commit. On the
merge `3603a84` (main with issue-32) catalog-4a, read-2b, read-2a,
gen-3a, read-1a, gen-2a, real-6, issue-31 and real-5b passed; read-1a
and real-6 ran there again on 2026-12-11 after the machine's restart of
2026-12-10 stopped them, and gen-2a, issue-31 and real-5b ran there
for the first time in this part. On `d00e0aa` catalog-4a, real-6,
repo-1, read-1d, read-2a, read-1a, site-1, site-2 and issue-29 passed;
read-2b failed there in
one test of ops-1 (the free bytes of /tmp) and passed on `3603a84`. The
earlier gates ran on `56a054b` and `abc6ec3`. The merge `5471ad9` (main
by documents only) passed the base session's checks for such a merge.
`8c05f2a` puts back an assertion of the progress test (the last look's
H1). The merge `8f92f98` (main `8facc96`: ops-1's four slots and
read-3a; no conflict in src/ or tests/; the lessons of catalog-4a are
166 to 173) passed the gate catalog-4a on a clean clone, its `make test`
and `make lint` (2667 passed), and the light checks. The review
(docs/reports/catalog-4a.review.md) is signed on conditions in two
passes and a last look, whose conditions H1 to H4 are met (its addendum
1); its addendum 2 signs the last runs, the merge `8f92f98` and its gate
on the condition H9, met in the commit of the addendum. Merged into
main as `a9f80b1` (from `ffd53e0`, track/catalog4 with main's `8facc96`
merged in at `8f92f98`); CI on main green: ci run 48773457923 (checks,
pushcheck), pages run 48773458045, reader run 48773458119. This record
stays on track/catalog4 until the next merge into main brings it (the
base session's word: no move of main by documents alone now).

- catalog-4a, version 4 as a draft: the review state of a record
  (decision-record.v2), provisional house defaults and rules
  (house-defaults.v1), known ambiguous wording (catalog-entry.v2), the
  subjects of ADSL as the decision `pop.adsl.subjects`, ADAE and ADVS on
  the subjects of ADSL, the threshold over all arms together (layout v0,
  amendment of ADR-003), the design features by definition, the review
  list (`specfirst status --review`), the gate catalog-4a. Report:
  docs/reports/catalog-4a.md.
- catalog-4b (ADR-030, decisions 1 to 3): `compile`, `build`, `rebuild`
  and `edit` refuse a rejected record and, without `--allow-proposed`, a
  decision nobody confirmed; `compile.json` and the build's manifest list
  the unconfirmed decisions and the provisional rules reached (a rule
  names its columns, `binds`); the stamp "Unconfirmed decisions (N): ..."
  on every grid they reach by the graph, in the scorer's chain, a partial
  rebuild and `specfirst build`, read by no comparison; the two scores
  (`BuildScore.two_scores`, one line, custom records apart); review lines
  in std-3's log check; the gate catalog-4b (catalog-4a's checks and
  "review list"); PLAN.md 7.6 and 9.3. The loaders of `rebuild` and
  `edit` and the scorer's gold keep the records' reviews (a house default
  takes the house's, `house.review_of_default`); an edit drops only the
  edited decision's, so on version 4 an edit needs `--allow-proposed`.
  Report: docs/reports/catalog-4b.md. On track/catalog4: `c6885dc`,
  `c26b0ac`, `1751c1c`, `1d0d1e9`, `708c16c` (the review's first pass,
  G1 to G7, fixed), `3ac8586`, the merges of main `bc79492` (cf80a27,
  with the conflicts the base session approved) and `1015407` (c1ee7b5);
  the eight gates pass on clean clones of `1015407`, and the fresh review
  signed in its second pass (docs/reports/catalog-4b.review.md). In slot
  4 of the base session's queue: the merges of main `b7b1278` (7d59929),
  `00b274d` (5d3a10f: exam, read-1e, phmpt; scorer.py's `staged` keeps
  read-1e's edges and catalog-4b's reach, as the base session approved),
  `a9aa894` (the test of that combined stage-T path, lesson 200) and
  `cee7276` (151a4ac, documents); on `cee7276` catalog-4b, read-1a,
  read-1e and real-6 pass again on clean clones (the report says why the
  other four gates did not run again). Merged into main as `e28212b`
  (parents `151a4ac` and `fb1ec4d`), pushed after pushcheck.
- The default pair stays version 3 until catalog-4d: no kit, task, kept
  run or score names version 4.
- For catalog-4d, from catalog-4b: the generator's gold grids take the
  stamp when the generator moves (BACKLOG `i35.generator-stamp`,
  `gen.gold.show` builds them outside the scorer's chain); once the
  pilot's records are `proposed`, `specfirst build cdiscpilot01` refuses
  them without `--allow-proposed`, so the gates that build the pilot and
  the two builds of P1 (`build.determinism`) need the flag, to be agreed
  with the base session, and so do `specfirst edit` and `rebuild --edit`
  on such a study; the round record's `review` counts get their values;
  `gen.layoutcheck.compare` leaves the stamp out once the generator
  stamps; `reproduce.build` screens a kit's records (review, G10); a
  kit's review lines (BACKLOG `i35.kit-review-lines`: which records file
  the log follows, a check of the kit that reads it, `kit lock`); the
  custom group of the two scores has no producer until a custom record is
  built and scored (G9); one rule for the stamp in `score.parts` and
  `compile.unconfirmed` (BACKLOG `i35.one-stamp-rule`, with a test of a
  stamp that is not last, and `score.parts.BUILD_STAMP`, which no code
  reads since the merge of main `cf80a27`); a score at stage T through
  `scorer.run` with reviewed gold, holding the cell IDs of gold's grids at
  stages C and T equal (review, second pass, G13).
- catalog-4c (ADR-030, decisions 4 to 6; in progress): the scoring of
  asks (gold `asked` that cites a document of the study is a wording with
  more than one known reading; a value given for it without the ask is a
  value error, counted apart as "guessed an ambiguous reading",
  `score.reading`, `score.report`; only where gold's value is scored), the
  stage-T paragraph on population flags by meaning (`harness.task`), the
  stated design of a kit (`specfirst.kitdesign`: the record `design` of
  kit.yaml, read into `kit.Kit.design`; its check of the data, which warns
  and changes nothing; `separate.pilot_arms` from the record), PLAN.md 8
  and 9.1, the gate catalog-4c (catalog-4b's checks and "stated design").
  The pilot's record in kits/cdiscpilot01/kit.yaml (after refcheck, main
  `f4086c6`): parallel, Pbo, Xan_Lo and Xan_Hi at 0, 54 and 81 mg, cited
  from the SAP's sections 4 and 1.2; its check warns of the 72 subjects
  of Xan_Hi with two dose levels (the titration). Its `arms` give the arm
  map of accepted@1's arm_code_vs_name (`machine.accepted.Arm(code,
  name)`), which no check passes yet (BACKLOG `i43.arm-map`). Report:
  docs/reports/catalog-4c.md; review: docs/reports/catalog-4c.review.md.
  On track/catalog4: `15f6761`, `d083d6c`, `f2d0f99`, the merge of main
  `63b5eb5` (f4086c6), `7ffe0bc`, `f3ea112`, `a9755e8` (review, first
  pass: signed on conditions), `ace9ca7` (its fixes), the merge of main
  `51e676b` (27580f6, read-3a), `cd1cde2` (documents), `5f3ae12` (the
  fixes of the review's second pass, signed on conditions: S1 to S3),
  the merge of main `6ebfb98` (730c041, exam-testonly; the lesson is
  225). Gates on clean clones: the seven on `ace9ca7`, and catalog-4c,
  read-2a and read-2b again on the merge `6ebfb98` (report, section
  "The gate"); review, third pass: signed on T1, fixed (`3dc2e48`);
  SME-61's current state (`951d4ab`). Merged into main as `57442fe`
  (parents `730c041` and `951d4ab`), pushed after pushcheck, in slot 10
  of the base session's queue.
- For catalog-4d, from catalog-4c:
  - the reader's rules (core-reader sections 4 and 5; TASK.md's sentence
    on when to ask, `harness.task`, to the same three cases), with read-2a's
    kept dry run made again once: it binds both files by bytes
    (`binding.task_problems`), so an edit before the remake fails the check
    "arm R" (the base session's answer of 2026-12-12). The skill text and
    its five planted tests are written and wait outside the checkout (the
    catalog4 session's scratchpad, hold4d/). Then report the `core` hash as
    "not current" (ADR-031) and tell read-3 (#40), whose canary scan reads
    core-reader text through the skills, to check its canary count at its
    next merge;
  - the generator writes a generated kit's record `design` from its design
    file (generated kits carry none before), and the kits of every gate
    seed and the kept dry run are made again once, with the move to
    version 4;
  - `gen.documents`' tier check refuses an asked decision that cites a
    document: the tier `ask` plants the ambiguous sentence, whose gold
    `asked` cites it, and the oracle answers it;
  - with that tier, the oracle's text of no answer
    (`harness.oracle.NO_ANSWER`), the rule of every generated
    `gold/oracle.yaml` and PLAN.md section 11.3 ("The oracle answers only
    decisions that have no house default and are not stated") name the
    three cases together; section 11.3 is not among ADR-030's sections of
    PLAN.md (decision 8): a point for the base session (review F4). The
    text catalog-4c wrote for it was taken back, so that main says what
    the oracle answers today;
  - the columns of a build from the planned arms of the stated design: a
    planned arm nobody entered is a column with a count of 0 (catalog@4,
    `tfl.columns.arms`, BACKLOG `i42.planned-arms`); today the columns
    come from the arms found in the data (`resolve_groupings`), and
    `pilot_arms` keeps such an arm only in its list (review F2). Done in
    4d1 for a build over catalog@4 (`gen.gold.planned_columns`); left for
    4d2: the generator's reference gives such an arm no column
    (`reference.columns`) and an empty set raises there while a planned
    build goes on with columns of 0, so P2 differs after the move; and
    only an arm nobody entered takes the protocol's name as its header,
    where ADR-030, decision 5, takes every header from the arms (review F6
    and F7 of 4d1);
  - the model `sequential_cohorts` held to the feature
    design.ascending_dose_cohorts once catalog@4 is the slice's catalog
    (`kitdesign.parse` holds crossover, multiple arms and a single
    group's one arm today; review F7). Done in 4d1, one way: ascending
    dose cohorts are no parallel or single group (review F9 of 4d1; per
    recommendation, pending SME review);
  - the pilot's kit.yaml states design.crossover and
    design.ascending_dose_cohorts, both false, cited: in 4d2, with the move
    (`score.pilot.feature_problems` holds the pilot's features to its
    pair's catalog);
  - BACKLOG `i43.arm-map`, if the base session agrees: `build.csr_against`
    passes `csr.compare` the kit's arm map from `Kit.design.arms`, with
    the gates that check the pilot run again (as proposed in catalog-4c's
    report). Done in 4d1 (the base session's answer P3); the map enters the
    facts of every column label and footnote (review F8 of 4d1);
  - a generated kit's gold ADaM keeps no column labels
    (`canonical.write_parquet` writes no field metadata), so at stage T
    the plan's definition decides which flag is a set (the stage-T clause
    "where the data has one"); whether the generator keeps the labels, a
    change of every generated kit's bytes, goes with the remake (review
    S2 and T5);
  - #38, item 4 (a repeat at another data cut): no rule for the reader in
    catalog-4c or 4d; BACKLOG `i38.cut-repeat-rule` waits for the table
    variants (the base session's answer of 2026-12-12, option A);
  - a planned arm of the stated design with subjects in ADSL and none in
    an analysis set: a warning of the build, a problem under `--strict`
    (machine.build and gen.gold reading `Kit.design.arms`; approved by
    the base session for the owner on 2026-12-14, with the fix of the
    zero-dose control). Done in 4d1 for a kit of real data
    (`machine.build.planned_arm_warnings`, `specfirst build --strict`);
    for a compiled build `gen.gold.planned_values` makes it, the scorer's
    build keeps it (`Build.warnings`) and edit.rebuild compares the
    rebuild's with the full build's, and it reads the grouping's variable
    over the union of the sets rather than ADSL's planned arm by set: 4d2
    brings the two together and puts it in the kit writer's record (review
    F4 and F5 of 4d1). Done in 4d1b (base session, 2026-12-16; review
    P3-1 of 4d1): the rebuild's `_tables` (edit/rebuild.py) passes
    `built.warnings` to `resolve_groupings`, as score.candidate does
    (`3a4e709`, after its test tests/unit/test_rebuild_warnings.py in
    `2caebc8`, which fails without it). Before it, over catalog@4, for an
    edit whose build has such a warning, `rebuild --full` and `edit --full`
    refused with "warnings: differ", and without `--full` the edit's diff
    listed the warning as gone when the edit did not change it (quiet and
    wrong; reproduced on SEP01 over the version-4 pair; not reached on the
    version-3 slice). Left for 4d2 by review pass 4: no case holds the
    order of the compile's and the planned arms' warnings, which the fix
    keeps as the full build's (P4-1); and the path over catalog@4 is held
    by that unit test alone, since neither the pilot nor SEP01's own data
    has such a warning, a line of 4d2's gate list (P4-6);
  - `with_dose` in gen.reference and gen.present states the rule of
    catalog@3 (EXDOSE above zero, or zero with PLACEBO in EXTRT); it
    agrees with catalog@4 on every generated study (the generator writes
    PLACEBO and gives an active subject EXDOSE 0 only beside a dose):
    name catalog@4's rule there, or say why not (catalog-4c's report,
    "Where else the rule is written"). Done in 4d1: `reference.dosed` knows
    both rules and takes the version read; left for 4d2:
    `plant_vitals.treatment_ends` and its check of a last record of dose
    zero keep `present.with_dose` record by record, and the planted change
    `no_dose` of tests/unit/test_gen_probes.py (F9) needs another form
    (review F11 of 4d1).
- After catalog-4d, from catalog-4c: the conflict of two documents
  (ADR-030, decision 4) has no tier of the generator and no score: BACKLOG
  `i34.conflict-tier` (gold's form of a conflict, an ask about it a right
  ask, a value without it a value error); until then a gold `conflict` is
  not scored (review F3). No script holds a design citation's anchor to
  the section it names, only its quote to the document (review F11).
- The fix of the zero-dose control (2026-12-14, before the freeze; the
  owner's answer "Fix in v4, then freeze (Recommended)", through the base
  session): in catalog@4 an exposure record with EXDOSE 0 has a dose when
  EXTRT names placebo (PLACEBO, Placebo or placebo) or when no record of
  the subject has a dose above zero; first_ex_with_dose and the three end
  alternatives with a dose, six migration lines, BACKLOG
  `i24.placebo-any-name` (with a note for users of catalog@3, which keeps
  the upper-case PLACEBO), SME-130 with its two known gaps held by named
  tests (tests/unit/test_catalog4_zero_dose.py); the CDISC pilot's
  treatment dates are the same under both rules (catalog-4c's report,
  "The fix of the zero-dose control").
- The freeze of version 4 (2026-12-14): the owner froze version 4
  through the base session ("Freeze now (Recommended)", on the catalog4
  session's readiness note), then answered "Fix in v4, then freeze
  (Recommended)" for the defect of the zero-dose control (ADR-029, "The
  fix of the zero-dose control" and "The freeze of 2026-12-14"). On
  track/catalog4: `2062292` (the merge of main at `9c0066e`: `27b8869`,
  gen-1b and gen-2c, and the base session's #37), `d058f44` (the fix),
  then the freeze commit `4237f9a`: `catalog@4`
  and `open-default@4` frozen as catalog-4b merged them in `e28212b`
  with the fix, only their marks changed (and two lines of the catalog's
  README: the entry schema `catalog-entry.v2`, the gate catalog-4c),
  trees `9cd2f65796657b5cb0be438b3494faf0002aaae2` and
  `3391e89a46dc9e0c3174c4784a57de520e730f7b` in standard/versions.yaml and
  `versions.PINNED`; the 20 BACKLOG records accepted for version 4 done.
  Report: docs/reports/catalog-4c.md, "The fix of the zero-dose control"
  and "The freeze of version 4". The gate catalog-4c on a clean clone of
  the freeze commit, the A5 test of tests/pilot (lesson 231) and the
  review's fourth pass sign both commits; then the merge through the base
  session's queue. No tag here: the base session puts `catalog@4` and
  `open-default@4` to the owner after the merge.
- The freeze is on main: merge `a4bf421` (parents `cbe417c` and
  `9659c3c`), then `eb99e42` (CLAUDE.md and SME-60 to SME-74 say frozen).
  The tags `catalog@4` and `open-default@4` are the owner's.
- catalog-4d (2026-12-14, in progress): the plan, its gates and costs were
  approved by the base session for the owner (docs/reports/catalog-4d.md,
  "The plan and the base session's answers"). Two parts, and 4d1b between
  them (the base session, 2026-12-16):
  - 4d1, code on the version-3 slice (no kit, task or kept-run bytes): the
    readers of record version 2; the planned arms as columns of a build over
    catalog@4 (`gen.gold.planned_columns`) and the warning of an arm with
    subjects in ADSL and none in a set (`specfirst build --strict` fails on
    it); `kitdesign` refuses design.ascending_dose_cohorts under a parallel
    or single group; `gen.reference.dosed` knows catalog@4's rule of a
    record with a dose and takes the rule of the catalog read (the
    reference: the default pair's; the probe finders: the design's); one
    rule of the stamp (`i35.one-stamp-rule`); the arm map of the CSR
    comparison (`i43.arm-map`). Its gates: catalog-4c, read-1a, read-2a,
    real-3, std-2a, std-2b, gen-2a, std-3, and issue-43 and real-5b for the
    arm map (the efficacy outputs). Status (2026-12-16): merged into main by
    the base session as `00e3bb2`, F12 confirmed. The ten gates passed on
    clean clones of `7f46098` (with the merge of main `5c7bef6`, gen-f8b);
    main `9354d14` (read-3b, fix-1, fix-2) merged as `0e1fbea`, on which
    catalog-4c, read-2a, real-3, real-5b and issue-43 passed again, the
    other five kept as passed on `7f46098` with the reason of each (report,
    "The merge of main `9354d14`"); review pass 3 signed with conditions,
    all met; CI success on every tip. Lessons 240 and 241 came into main
    with it.
  - 4d1b, right after 4d1 merges into main: the fix of review P3-1 (the
    rebuild's planned-arm warnings, list "For catalog-4d, from
    catalog-4c"), its failing test committed first; gates catalog-4c,
    std-2b, std-3 and std-2d (the checks that run `edit.rebuild.Rebuilder`:
    rebuild, edit and the matrix of the pilot's own vector), the whole unit
    suite under SPECFIRST_STRICT=1 through a slot, a fresh review, CI.
    Status (2026-12-16): ready for the base session's merge into main. The
    test `2caebc8` (three of its four cases fail without the fix), the fix
    `3a4e709`, review pass 4 with the texts of its notes `893384a`
    (comments and docstrings only); the four gates passed on clean clones
    of `3a4e709` and the strict suite on `893384a`; review pass 4 signed
    with conditions, all met; CI success on every tip (report, "Part
    4d1b").
  - 4d2, the move (code may be written now; its gates and merge after
    real-4, fix-1, fix-2, read-3b, gen-rest's KeyError fix and read-3c):
    the generator (GENERATOR bumped: the probes of ADR-029, the record
    `design`, the tier `ask` with the three texts of ADR-030's amendment,
    the stamp of its gold grids, the gold ADaM's column labels), the
    switch of the default pair, HAND01's cells by hand, the pilot's records
    proposed with their review lines and its design flags crossover and
    ascending_dose_cohorts (score.pilot.feature_problems holds the pilot's
    features to its pair's catalog, so they come with the move), the
    reader's rules on read-3c's TASK.md and core reader, the planted change
    `no_dose` of tests/unit/test_gen_probes.py (F9) in another form (under
    catalog@4 a subject whose every record has dose zero counts as dosed),
    `score/kit.py` reading a kit's Design object (`kitgold.arms_of`), what the
    list "For catalog-4d, from catalog-4c" leaves for 4d2, the natural form
    (cap USD 3 in all), and the kept dry run made again last. The list of
    its 34 gates, one line each on the check the move reaches, goes to the
    base session before the run; at most two slots at a time.
    In progress (2026-12-16; the base session's answers of that day):
    - the generator's readings of catalog@4 before the switch: the two
      probes of pop.adsl.subjects (planted, found, missed when undone), the
      reference's four rules of ADSL and the arm codes of randomized_subject
      in three spellings, the threshold min_percent_overall in the
      reference of the table by organ class and term (tests/unit/
      test_gen_v4.py). REACHES says never for pop.adsl.subjects, with the
      note of the exact case (SME-131, Recommended, pending SME review; a
      probe for it in catalog@5: BACKLOG `i36.randomized-undisposed-probe`);
    - review F6 of 4d1: the reference's treatment columns are the planned
      arms from catalog@4, as gen.gold.planned_values gives them (an arm
      without a subject in the set has a column of 0; an empty set gives
      every arm one); F7 is kept as the build reads it (an entered arm
      keeps the grouping's value, an arm nobody entered takes the
      protocol's name), per recommendation, pending SME review;
    - the threshold min_percent_overall in the probes of the table by
      organ class and term (scope m1): a study may state it at the
      percentages of min_percent_any_arm; every recipe that shows a term
      gives it the count that shows it under the kit's rule
      (plant_socpt.shown_at), and the checks read the rule; the term at
      the threshold is also catalog@4's third term (below the threshold
      over all arms together; tests/unit/test_gen_socpt_v4.py);
    - review F9 of 4d1: the planted change `no_dose` of
      tests/unit/test_gen_probes.py writes no dose (EXDOSE missing), since
      under catalog@4 a subject whose every record has dose zero counts as
      dosed; F11: plant_vitals.treatment_ends and its check read the
      records with a dose by the study's catalog (reference.dosed);
    - review F4 and F5 of 4d1: one reading of the planned arms' warning,
      `machine.build.arm_warnings` (for each set the analyses use, the
      planned arm of ADSL: ARMCD, else ARM by name), which
      `machine.build.planned_arm_warnings` (a kit of real data) and
      `gen.gold.planned_arm_warnings` (a compiled build: the scorer's,
      the rebuild's, the kit writer's) both call; the two cases the old
      reading missed are tested (an arm whose subjects have no value of a
      grouping by actual treatment, tests/unit/test_rebuild_warnings.py;
      an arm with subjects in one set and none in another,
      tests/unit/test_gen_arm_warnings.py). The text is machine.build's
      ("the planned arm HIGH has 2 subjects in ADSL and none in the
      analysis set AnalysisSet_SAF"), so an edit of the treatment grouping
      no longer lists the warning gone and new. A generated kit's manifest
      names the warnings under its properties (`warnings`, only when there
      are any, so a kit of version 3 keeps its bytes). P4-1: the
      compile's warnings stand before the planned arms' (a case of
      test_rebuild_warnings.py);
    - the record `design` of a generated kit's kit.yaml (ADR-030,
      decision 5), from catalog@4 on (`gen.documents.design_record`): the
      model, every design feature of the catalog (design.crossover and
      design.ascending_dose_cohorts false: PG-FIX is one parallel group
      per arm), the synopsis and the list of the arms of the natural
      protocol as its cites, the planned arms in the protocol's order
      (code, name, dose, unit), periods []; `score.kit` reads it as a
      `kitdesign.Design` (`stated_design`, refused when its arms are not
      the design file's) and takes the case's features from it
      (`features_of`); `kitgold.arms_of` still reads the design file,
      whose arms the record must be;
    - ADR-030, decision 7: two subjects who switch after the planned
      treatment (placebo, else an arm of another treatment, to the
      titrated arm's treatment, two days after the last planned dose, for
      a week) and a titrated arm (the active arm of the highest dose: half
      its dose in the first exposure record) in the base subjects of a
      parallel study over catalog@4, before the probes
      (`gen.plant_design`); the kit writer runs the consistency check of
      the stated design on both datasets, a planted subject it does not
      list is a defect, and the manifest counts its findings by kind
      (`design_check`); a switcher stays in its planned arm's column under
      every rule of the actual treatment (tests/unit/
      test_gen_design_plant.py). Per recommendation, pending SME review
      (the dose of the step and the length of the switch). Seen on a kit of
      the slice and one of m1 at version 4: the finding `dose` names every
      exposed subject of the switchers' arm (its highest dose is now the
      switch's), as kitdesign.check reads it since 4d1;
    - m1 over catalog@4: every table reads pop.adsl.subjects, so
      REACHES_M1 has its row too (never, on the exact case of the slice's
      row, SME-131); without it no kit of m1 over catalog@4 was written
      (its twin cannot separate the rules);
    - the tier `ask` plants the ambiguous wording of catalog@4 (ADR-030,
      decision 7, with its amendment in one commit): in a kit of the tier
      ask whose tfl.ae.socpt.threshold is a reading of
      `threshold_without_arm` (min_percent_any_arm or min_percent_overall;
      a kit of m1), the natural SAP states it in one of the wording's
      examples with the value's percent, the standard form says by the
      item's sentence that the study is asked, the gold record is `asked`
      and cites both, and the oracle file answers it
      (`gen.documents.ambiguous_asks`); the documents check takes such a
      record and refuses any other asked record that cites a document;
      the control (`score.scorer.control_records`) reads the standard form
      with `parse_asked`, asks, and keeps the sentence as the second
      citation of the answer. The three texts of ADR-030's amendment
      (option A): PLAN.md section 11.3, `harness.oracle.NO_ANSWER` and the
      rule of every generated kit's oracle file (`documents.ORACLE_RULE`)
      name the three cases (tests/unit/test_gen_ask_ambiguous.py);
    - the gold grids of a generated kit over catalog@4 end with the stamp
      of its unconfirmed decisions, by the scorer's reach
      (`gen.gold.stamped`: BACKLOG `i35.generator-stamp`, done): its
      records carry no review, so `score.kit.gold_problems` found every
      grid of a kit of version 4 apart from the scorer's build of its gold
      ("a footnote"); now equal (tests/unit/test_gen_gold_files_v4.py, on
      SEP01, and a written kit). The mock shell keeps the layout's
      footnotes; `gen.layoutcheck.compare` leaves the stamp out;
    - the gold ADaM of a generated kit over catalog@4 keeps its spec's
      column labels as the field's metadata `label`
      (`canonical.write_parquet(..., labels)`, `gen.gold.column_labels`;
      the base session's answer P4): at stage T the reader matches a set
      to its flag by its label first. The pilot's builds write no field
      metadata, as before;
    - one bump of the generator for all of this, shared by the slice and
      m1: `GENERATOR` and `GENERATOR_M1` are `catalog-4d2.1`; a kit of
      version 3 changes in its version and its oracle rule only;
    - two tests loosened for the time before the switch, which the switch
      commit restores to their plain checks, with a test that pins that:
      tests/unit/test_gen_v3.py
      (`test_reaches_has_a_row_for_every_entry_of_the_slice_of_version_3`
      leaves the row pop.adsl.subjects aside) and
      tests/unit/test_gen_reaches.py (`test_every_row_fits_the_catalog`
      allows that one row the default catalog lacks, and holds catalog@4).
      Restored in the switch: test_gen_reaches.py plain again;
      test_gen_v3.py reads the version-3 pair, and REACHES, one table for
      every version, has the row of pop.adsl.subjects for version 4, so it
      sets aside what the default catalog adds, computed from the two
      catalogs; the plain check of the slice is test_gen_v4.py's on version
      4 (review of 4d2, P5-1). tests/unit/test_default_pair_v4.py pins the
      pair and that every row fits it with nothing set aside;
    - the switch: `versions.DEFAULT` is catalog@4/open-default@4; the
      plant of the switchers ends a day before the end of participation
      (`plant_design.SWITCH_LEAST`, `SWITCH_ROOM`: a follow-up of 7 days had
      no room); the phrasings 'plain' of all_dm and exclude_screen_failures
      stand in the tests' lists of known failures, exactly those two
      (BACKLOG `i36.plain-phrasing-dm`; the base session checks them at
      the merge); harness.knowledge's runs and notes of catalog@4; the
      skills rendered again;
    - the pilot over catalog@4 (option A for the pilot, the base session
      for the owner, 2026-12-16): kit.yaml names the pair and the
      features design.crossover and design.ascending_dose_cohorts, both
      false; the 28 records a heading of docs/state/sme-review.md is
      written about (the pilot's record: its decision and, for a table's
      decision, the table in parentheses; SME-01 to SME-20, SME-35 to
      SME-38, SME-40 to SME-42, SME-60) carry {state: proposed, by: clinical-sme, point:
      SME-n}, the others no review (proposed, no role or point; five of
      them are named by a heading about the catalog's entry or the house's
      default: SME-66 to SME-68, SME-72, SME-74); both ways held by
      tests/unit/test_pilot_v4.py (review of 4d2, P5-2); no line goes to
      reviews.log.jsonl. The new record pop.adsl.subjects =
      exclude_screen_failures (SME-60, the source CDISC Pilot adsl_v1.yaml;
      254 of DM's 306; Recommended, pending SME review);
      tests/unit/test_pilot_v4.py and, on the data, tests/separation/
      test_pilot_adsl.py (A1-adsl, required by std-2d: the chain's ADSL
      holds the reference ADSL's 254 subjects by USUBJID, all_dm planted
      DM's 306). Every build of the pilot passes `--allow-proposed` and
      says so in the log: the gates (P1's determinism, build, rebuild,
      random edits), `specfirst check --twice --allow-proposed`,
      scripts/edit_demo.sh, the skill edit-decision, tests/defects and
      tests/recompute;
    - the check by result over catalog@4 (option A, the base session for
      the owner, 2026-12-16): the closed section `rows` of the sockets sets
      pop.adsl.subjects aside (its fragment writes the house's row template
      subjects, Pilot 7 selects ADSL's rows in treated-subjects): never
      built nor covered, counted apart and named on the line `rows: 1
      (pop.adsl.subjects)`; an entry whose record the kit lacks, whose row
      template the reference lacks, whose fragment writes no rows or whose
      why is empty is refused (tests/byresult, B10-rows). A socket of rows:
      BACKLOG `i36.byresult-rows`;
    - std-2d's matrix of the pilot over catalog@4: unseparated 13 (with
      pop.adsl.subjects, reproduced by randomized_or_dosed), sha256
      eb6dfb1d... in place of c9de2262 (accepted by the base session as a
      fact of the move); HAND01 scopes 12 unseparated of 23
      (`score.hand.UNSEPARATED`), SEP01's class of pop.adsl.subjects
      unseparated, `score.kit.OWNING_LAYER` puts it at L4;
    - the generator's reference: a count of zero in a column without a
      subject (a planned arm from catalog@4) under one_decimal_always is
      "0 ", as the house's cell shows a missing percent (BACKLOG
      `i42.empty-column-cell`, a candidate for open-default@5);
    - the plant in a study whose design doses every subject in one exposure
      record (two treatment visits: kits 1 and 6 of gen-2a's seed, which
      the kit writer refused over catalog@4, "no subject switches after the
      planned treatment", "no arm is titrated"): where no subject dosed as
      planned in two records or more has room for the switch, subjects dosed
      in one switch; where no subject of the titrated arm is dosed as planned
      in two records, its subjects dosed in one have the record split at its
      middle day, the first half at the titration's share of the dose, the
      second from the next day; a study where the first rule finds a subject
      keeps its bytes. The visible data and the twin are planted apart and
      may take different rules (kit 1: the visible data split 47 subjects,
      the twin titrated one by the first rule; review of 4d2, P5-5)
      (tests/unit/test_gen_design_plant.py);
    - the reader's rules on read-3c's TASK.md and core reader (main
      7e8b40e merged): skills/core-reader sections 4 and 5 (ambiguous
      wording is not silence; two documents that disagree; when to ask),
      tests/unit/test_core_reader.py; a task over a catalog of record
      version 2 says when to ask in `harness.task.ASK_WHEN_V2` (no default,
      a wording the entry lists under `ambiguous`, a conflict), a task of
      version 3 keeps its sentence and its bytes;
    - the natural form over catalog@4: the five new templates
      (pop.adsl.subjects' four rules, min_percent_overall) written in m1
      and m2 and read back, the stand-in h0-test, and the filler read
      again against catalog@4's entries: 110 of 110 templates in each
      family, 10 of 10 filler paragraphs; 7 calls of a Sonnet 5.5
      subagent (c4d-w-m1-0, -1, c4d-w-m2-0, -1, -2, c4d-r-0, c4d-r-1),
      401,032 tokens, about USD 1.08 (USD 2.51 without the cache) of the
      cap of USD 3; m2's all_dm and exclude_screen_failures took the
      phrasing 'formal' after three rewrites that named DM before ADSL;
    - read-2a's kept dry run made again last (the standing pre-approval, a
      cap of USD 5 in the run's own flag): `R-task-6cfc8b16badb` in place
      of `R-task-8a00a4d22fc4`, kit 4 of the gate seed over catalog@4
      (generator catalog-4d2.1, 24 decisions with pop.adsl.subjects), CLI
      2.1.327, USD 0.7926 and the isolation probe USD 0.0617; 24 of 24
      decisions, 2 of 2 asks, 21 of 21 cells on the visible data and on
      the twin; one command denied (a `cd ... && for ... grep` loop over
      the catalog's entries, which no rule names; not run), the others
      `bin/ask` twice and `bin/check`. The `core` hash is now
      e51816dc75f7 (core-reader sections 4 and 5): records that name the
      one before are "not current" (ADR-031), and read-3 (#40) checks its
      canary count at its next merge (this run's scan: 41938 canaries from
      194 files);
    - CLAUDE.md names the default pair (`catalog@3`, `open-default@3`):
      the 4d2 report's "Open points (for the base session)" gives the
      exact replacement line, which the base session applies at the merge.
- The provisional defaults and the provisional rule of open-default@4
  name their points of docs/state/sme-review.md (`SME-64` for
  pop.adsl.subjects; `SME-74` for pop.safety.rule, tfl.ae.summary.rows and
  adae.population-flags); the domain points of catalog-4 are SME-60 to
  SME-74 and SME-130, per recommendation, pending SME review.
- For other tracks: a record of `catalog@4` without `review` counts as
  proposed. catalog-4b adds `compile.unconfirmed.is_stamp` and
  `without_stamp`; score/parts.py (read-1c) tests its last footnote with
  `is_stamp` since the merge of main `cf80a27` and keeps its own rule (the
  stamp only as the last footnote) until `i35.one-stamp-rule`;
  machine/csr.py reads no footnote, and a test
  holds that the stamp changes none of its comparisons. The review lines of a kit go
  to kits/<kit>/gold/decisions/reviews.log.jsonl in std-3's line form
  (ADR-030, "What does not change"). PLAN.md section 7.6 names that file
  since catalog-4b; the description of `review` in decision-record.v2
  still names decisions.log.jsonl, and the schema's sentence changes only
  through an ADR (review F10).
- Readers of `record_schema` that compare it with version 1 alone
  (score/scorer.py, harness/oracle.py, harness/outputs.py, harness/task.py,
  harness/gate.py, edit/loop.py's `edited_record` and `custom_record`) took
  a catalog of record version 2 as version 0: they read `records.split`
  since catalog-4d's part 4d1, and a reader's record of version 2 may not
  carry `review` (`outputs.MACHINE_FIELDS_V2`). No kit or edited study
  names version 4 before part 4d2. `specfirst edit`
  compiles as `specfirst rebuild` does, so catalog-4b's refusal of an
  unconfirmed vector reaches it.
- For other tracks: the progress page (site-1, site-2) reads the newest
  catalog and house of standard/versions.yaml, now version 4 (frozen),
  so its review counts come from the provisional defaults of
  open-default@4 (ADR-029, decision 3); open-default@3 marks none. A
  test about the newest version takes it from versions.yaml
  (`progress._newest`), never by its number (lesson 173).

### ADR-051, step 2 (2026-12-21)

- i35.kit-review-lines: done (44161f3d tests first, 92024acd code). A
  kit's manifest names its review log as `build.reviews`
  (gold/decisions/reviews.log.jsonl, beside the records); the first line
  follows the SHA-256 of the records files in sorted path order
  (`loop.records_sha`); `specfirst check <kit>` runs
  `loop.kit_review_problems` with the decision records. The pilot names
  no log yet. i35.kit-review-state waits before a kit's first line (the
  build's state from the log; how a records file changes once the log has
  a line); no SME answer goes into a kit's log before it lands.
- i36.byresult-rows: the socket of rows (ADR-025, amendment under
  ADR-051, step 2): done. Tests first in d93d80e0, the code after it; the
  pilot's gold/sockets.yaml (the section `rows` keyed by ADSL, and
  _SCRNFAILDM brought) and `gates.BYRESULT_COUNTS` (covered 18, not
  covered 0; the count `rows` is gone) on 2026-12-22, after real-4 was
  merged. The interim state between the two (tests/byresult B8 and the
  gate std-2a failed on the track) has ended with it.
- i35.real4-points: done in the same commit. Of real-4's 50 records the 32
  a heading of docs/state/sme-review.md names carry its point; 60 of the
  pilot's 125 records are named, 65 are not (tests/unit/test_reviewlist.py,
  test_pilot_v4.py). `specfirst kit lock cdiscpilot01` changes nothing:
  kit.yaml holds the hashes of the files of the fetch cache, not of the
  kit's own files.
- The probe of a record taken by a socket of rows builds the socket's
  dataset alone: Pilot 7's specifications refuse any other subject set of
  ADSL (ADQSNPIX looks up ADSL for every subject of QS; ADSL's TRT01PN has
  no code for the screen failures' arm), so the whole build of the probe
  fails. The rule for being covered is decision 5's.

### ADR-051, part catalog-5a (2026-12-21)

- Done on the track: the drafts catalog@5 and open-default@5 (cfc77993);
  the tests first (fb0ba828; 39 failed on the code before); changes a, b
  (the probe) and d, the four records accepted, the migration comment, the
  change log line and the edits of ADR-051 (9a7e64c1); the generator
  (4f58ee85): the rows of REACHES by pair, keyed by the catalog the kit's
  design names, the pin whole for catalog@4 and by pair for catalog@5, the
  coverage of gate2 and gate2c by pair, the planter and finder of
  randomized_without_disposition_or_dose, and gen.reference's side of c and
  d (a column without subjects; UNSCHED in three spellings in both
  matches of ADVS). No kit of catalog@4 changes: GENERATOR stays, the
  rows of catalog@4 keep their hashes, and test_gen_scopes keeps the pins
  of the slice.
- Done after real-4's code (9d300b97) was merged into the track
  (2026-12-21):
  - the layout key `subjects` (specfirst.machine.layout, machine.grid), in
    the four layouts of open-default@5, with the amendment of ADR-003.
    A comparison with a reference (`grid.compare_reference`) reads such a
    cell by the parts that have a value: a value the reference shows for a
    part left out is a problem, or a difference where our cell is empty.
    Tests: tests/unit/test_layout_subjects.py (the toy event).
  - tests/unit/test_gen_subjects_v5.py: the four grids of a study of
    catalog@5 with a planned arm without subjects equal gen.reference, in
    both forms of the percentage and of the table of vital signs.
  - `specfirst gen verify`, the kit writer and the gates gen-2a to gen-2c
    pass the version of the catalog the kit's design names to
    gen.reference (`probes.catalog_number`): `verify.reference_of` reads
    the design, `verify.p2` takes the version from its caller. A kit of
    catalog@4 is held to the reference it had.
  - i54.versions-read-once: `versions.load` parses standard/versions.yaml
    once for the bytes it holds; the standard's files and the method
    registry are read by PyYAML's C reader (`specfirst.repoyaml`), never a
    text from outside the repository, on which that reader can end the
    process.
  - The headings SME-132 to SME-134 in docs/state/sme-review.md
    (2026-12-22, after track/base with real-4's thirty points was merged).
- The gate catalog-5a (2026-12-22; specfirst.gates `_catalog5`): the checks
  of catalog-4b on the pair of version 5, the migration from version 4, and
  "columns without subjects" (specfirst.gen.emptyarms), the check of change
  c on data that have such a column.
  - One study of m1 over catalog@5 in memory, 321 subjects, four planned
    arms; four ways of emptying an arm (the last arm gone, the first gone,
    all but the control gone, the last arm never dosed), ten vectors each,
    the machine's four tables against gen.reference. By its first run at
    this size: 37 of 40 vectors built (two stop at the bound of Fisher's
    exact test, one is refused by the hand calculation too), 148 tables,
    134 with a column of (N=0), one cell of one table different; 5.6
    minutes on processors shared with other jobs. Not printed by the check:
    24 cells in 13 tables at an exact half, printed as the two neighbours,
    which P2 accepts (ADR-048; the review's second addendum, S2).
  - The one cell is no rule of version 5: a mean of body mass indexes with
    ten decimals, in a column of 74 subjects, whose exact value lies one
    double beside a half (BACKLOG `pv.p2-beside-a-half`). It is listed with
    its text in `emptyarms.KNOWN`; the check prints it and fails once it is
    gone.
  - Planted (tests/unit/test_gen_emptyarms.py): the machine without the
    rule, the reference of version 4, data without an empty arm, a build
    that fails, too few builds, a known difference that is gone; and in the
    check itself each table from its layout without `subjects`.
- The counts of the part over the gate seeds (2026-12-22; in memory, no kit
  written; each study under both pairs): the ten studies each of gen-1a and
  gen-1b, the ten kits each of gen-2a and gen-2c, kit 1 of read-1d, and the
  ten kits of the exam gate's jobs (five sealed, five dev): 51 studies, 102
  SDTM datasets, the same counts under catalog@4 and catalog@5:
  - tables with a column of (N=0): 0 of 215. Not counted: three
    demographics tables above the bound of the hand calculation (the race
    table it names has subjects in every column), and the vital signs of
    two studies whose vector leaves that table out. No gate kit reaches
    change c; the gate catalog-5a does.
  - SDTM without VISITDY: 0 of 102. An unscheduled visit: 68 of 102, all
    named UNSCHEDULED, none with a planned study day: change d changes
    nothing in them. HAND01, SEP01, the pilot and mrna-1273-p201-d57 have
    VISITDY in VS too.
  - documents that take the phrasing 'plain' because no rewrite is accepted:
    0 of the 31 kits and 0 of the 26 sets of gen-3b (0 paragraphs
    `missing`). The one decision whose 'plain' changes (change a) is stated
    in an open family by 20 of the 31, in a sentence of the store that is
    neither the old nor the new 'plain', the same under both pairs.
  - Beside the counts: between the two pairs the number of rows of VS and SV
    differs in the twin of all 51 studies and in the visible data of 22. In
    the two studies looked at (gen-1a-3, gen-1b-1) the one difference in
    the probe log is randomized_without_disposition_or_dose, change b.
- Merged (2026-12-22): import-1's tip `3945d580` (track/base `76f1ae63`,
  read-3d, real-5 `d4b6d339`), as `c0208a4a`; then real-5's `b1af0d7a`
  (tests/defects) and import-1's `0e21eb76` (texts). A layout may hold both new
  keys of ADR-003, `lead.extra` and `subjects`
  (tests/unit/test_layout_subjects_lead.py). The gates of the three tracks
  run once, on one commit after this merge: all 51, with the reasons in
  docs/reports/catalog-5a.md.
- Part catalog-5d is not started: the owner's decision of 2026-12-22
  (docs/state/base.md, "Next"). Open before it:
  - Calls of the reference without a version, which take the default
    pair's: `probes.spared_column`, `plant_demog.table`,
    `plant_socpt.counts_of`, `plant_vitals.cells`, `.table_apart` and
    `.mean_texts`, and `kits.fisher_walk` and `.fisher_variants` through
    `reference_demog.fisher_tables`, which takes none
    (tests/unit/test_gen_versions_given.py holds the list). Two places
    keep version 4's rule without a call: `plant_vitals._scheduled`
    (UNSCHED in capitals only) and `smefacts.premises` (the rows of
    `REACHES_M1`). Between catalog@4 and catalog@5 none of them changes an
    output today: the planters give no planned arms, so no column of 0;
    the two of Fisher's test do, but its tables are counts, which the
    versions show alike; a generated visit is always named UNSCHEDULED (the
    review, question 4: ten studies of each version, planted under either
    default, the same). A study of catalog@3 or older needs its own pair as the
    default, as the job of `kits.generate_apart` sets it.
  - Whether the pin of catalog@5 (`probes.read_never_separated`) is
    narrowed so or removed: settled at catalog-5d, from gen-2a, gen-2b and
    gen-2c.
  - The gates of the part on clean clones, catalog-5a among them.
  - From the review's second addendum (2026-12-22, signed; no blocker), for
    the code of catalog-5d: the check "columns without subjects" prints the
    count of the cells at an exact half (S2); a test holds that the gate
    runs that check with every way and vector, and "review list", "frozen"
    and "backlog" on their pair, and four branches of the check get a
    planted defect (T1); a vector is excused as refused by the hand
    calculation only for the error of that refusal (T2); an entry of
    `emptyarms.KNOWN` that was not met is a problem, also when its vector
    was not drawn or not built (T3); test_gen_versions_given.py takes a
    version given as None or as a number for a call without one (T4).
- The freeze commit of version 5 (2026-12-22, dated 2026-12-23): written on
  top of `5820835f`, local until the 51 gates on `8010ca27` and catalog-5a on
  the freeze commit have passed and the base session has approved it for the
  owner (ADR-051, "The freeze of version 5"; docs/reports/catalog-5a.md). If
  the day slips, the date changes in versions.yaml, house.yaml, STANDARD.md,
  the READMEs, catalog.yaml, the pins and test_versions.py, and the gate runs
  again; so do the places no check compares: ADR-051 ("The freeze of version
  5": the date and both trees), docs/reports/catalog-5a.md (the same),
  CHANGELOG.md ("Standard versions frozen"), src/specfirst/compile/gate.py
  (the comment) and the message of the commit; search for the date and both
  trees. README.md and CHANGELOG.md ("four frozen versions", under "Added")
  and the version lines of CLAUDE.md are not changed: their text goes to the
  base session.
- The freeze commit was read by the reviewer of the second addendum: signed
  (docs/reports/catalog-5a.review.md, "Third addendum"), no finding in the
  two folders. Before the base session is asked for the freeze, read the log
  of catalog-5a on `58dd6488` for the two frozen trees and the four ways of
  "columns without subjects", ten vectors each (U3): no test holds that the
  gate runs that check.
- What that commit was held to, from the same addendum (S1; nothing in
  the two folders can be corrected after it): the date of open-default@5 in
  the change log of house.yaml, and STANDARD.md rendered from it, is the day
  of the freeze; the README of catalog@5 lists its gate (`specfirst gate
  catalog-5a`); the head of catalog.yaml says that migration.yaml has no line
  and why is in its comment; every word "draft" goes (catalog.yaml, both
  READMEs, STANDARD.md, versions.yaml); a test
  `test_version_5_says_it_is_frozen` holds all of it; `versions.PINNED` gets
  the two trees. The diff of the two folders against `8010ca27` shows these
  marks and nothing else, and the gate catalog-5a runs again on that commit,
  since it pins two new trees.

## std-3 (the edit loop; issue #45)

Status: the gates std-3, std-2b and std-2d pass on clean clones of
`156596f` (2026-12-08; docs/reports/std-3.gate.log, std-3.std-2b.gate.log,
std-3.std-2d.gate.log; std-2d's matrix keeps its SHA-256 `c9de2262...`).
The review (docs/reports/std-3.review.md) is SIGNED of the docs commit
`32cd878` (code `156596f`, 2026-12-08). Merged into main as `d386251`
(2026-12-08, after main's docs-only commits were merged into track/std as
`5837093`); CI on main green (run 48045977132: checks, pushcheck).

- What it gives (ADR-028; docs/reports/std-3.md):
  - `specfirst edit <study>`: `--list [ID]`, `--set ID UNIT VALUE --show`,
    `--set ... --reason TEXT [--full]`, a custom edit with `--statement
    TEXT [--fragment FILE]`, `--page`. The folder build/edit/<study>/
    holds `decisions.log.jsonl` (append only; each line names the SHA-256
    of the line before it, and the Decisions view seals the whole log),
    the records the edits wrote, the diffs and grids, the proposals, and
    the page `index.html` (Decisions; Changes with the kinds changed,
    predicted, not reached, missed).
  - A diff of `specfirst rebuild` says `referee`, `surplus` (cells in all
    and by output, results, ADaM columns) and `predicted.rerun`;
    `rebuild.sound`, `rebuild.equal`, `problems(strict=True)`;
    `--strict`, `--random N`, `--seed TEXT`.
  - The skill `.claude/skills/edit-decision`, the demo
    `scripts/edit_demo.sh`, the gate `std-3`.
- The owner's decision: ADR-028, decision 1, how the gate reads "equal"
  (soundness with the full build as referee and the surplus reported,
  recommended; or the strict reading, which fails all three edits of the
  plan on the pilot: 906 cells predicted, 64 changed). The owner approved
  the recommended reading on 2026-12-07 (through the base session); the
  gate runs it, PLAN.md is not changed.
- For other tracks:
  - A cell ID is a place (row and column number). After an edit that
    changes the rows of a table the text "before" of a cell is another
    row's: a changed cell carries `row_before` and `column_before` (std-2b)
    and the lines and the page name them. Read a diff by them, not by the
    new label alone.
  - The bytes of a diff changed (new fields): the SHA-256 that std-2b's
    report quotes are those of its commit.
  - viewer: the edit loop has a page of its own, held by
    `viewer.check.page_problems`; ADR-022's kit page is not changed.
  - catalog: a custom edit files a proposal in the edit folder, in the
    words of a backlog record. Nothing is added to standard/BACKLOG.yaml
    and no issue is opened: the owner's acts.
  - catalog (review states, ADR-029): the edit log is build output, not
    committed, and its reader takes kinds `catalog` and `custom` only.
    Agreed through the base session (2026-12-07; catalog4 has it): review
    events go in kits/<kit>/gold/decisions/reviews.log.jsonl, committed
    and append-only, in the edit log's line form with kind `review` (`n`,
    `previous`, `time`, `from`, `to`, `by`, `reason`). catalog4 adds the
    `review` branch to `loop.log_problems`, with its own planted defects,
    once std-3 is on main. `loop.log_problems` and `loop._line` (the
    canonical form and the chain by `previous`) are the points it extends:
    keep them stable.
- Left (docs/reports/std-3.md, "What it does not do"): a custom edit is
  not built and its fragment not checked; approvals by a named person are
  not in the log; the skill was not run by a model; an edit on the pilot
  takes about two minutes, most of it the cells each decision reaches in
  the Decisions view; rows are not aligned by label (an edit that changes
  the number of rows shows every later row as changed, counted apart as
  moved, gone or new); the page check holds each cell's kind and printed
  text, not where it stands, the counts of the headings or the values of
  the Decisions rows (review F13).
- The review's fixes: the first pass (F1 to F12) in `61a1446`, the second
  (F13 to F17) in `156596f`; each finding and its fix are in the report,
  "The review and the fixes". Lessons 99 to 103.
- Next: a Changes view that aligns rows by label (a follow-up, not
  planned in PLAN.md); catalog4's `review` branch of `loop.log_problems`
  (above).
- The window's edit on the CSR tables (catalog4, 2026-12-22; PLAN.md 13.4):
  `scripts/csr_edit.py` on the pilot's own build, ADR-028's amendment of
  catalog4, docs/reports/std-3.md and its review. The run with `--build`
  against a finished build of the kit passed on `f69370e4` (2026-12-23). The
  loop on that build is the backlog record `i45.edit-own-build`, after M1.
