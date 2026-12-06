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
  The readers of compiled layouts move to them in std-2c2.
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

- std-2c2 (second half of std-2c), on frozen version 3, started
  2026-12-05. Plan, in order (each step a commit or more on track/std,
  the unit tests passing after each):
  1. Done: F7 (`4293907`), the review's F3, F10, F21, F22 (`4293907`),
     F4 and F5 (`257d0a3`).
  2. Done (`006471a`). The readers of compiled layouts take layout spec v0
     as well as draft 0: `gen.display.build` hands a v0 layout to
     `machine.grid.build`/`shell`; the output ID by
     `compiler.layout_output`; harness/binding.py reads v0's `rounding`;
     score/defects.py's layout plants and score/pilot.py's labels for v0;
     edit/rebuild.py's texts. Version 2 builds as before.
  3. Done (`039ba24`). Decision records version 1 in the slice: one reading of a record of
     either version (cited, scored, counted only) for score/reading.py,
     report.py, machine/build.py, viewer/model.py; the writers
     (gen/documents.py, score/scorer.py, hand.py, defects.py, harness
     plants, runs.own_records) write the catalog's schema; validation by
     `records.problems`; for a reader's records `scoring` is filled by
     the machine (`scored`), and an answered ask is `stated`,
     `study_input`, citing `answers#<ask ID>` (ADR-024, 2c); TASK.md and
     the core-reader skill say so; the task ships the catalog's schema.
  4. Done (`1a36dcd`, finished in step 5). The generator on version 3:
     REACHES and the probe recipes for `ae.teae.no_start` and
     `trt.end.source`'s new alternative; the
     sampler (`scales`); reference.py (the new alternatives, the entry
     `ae.teae.no_start` in place of the fixed rule, the changed meaning
     of `ae.teae.start`'s alternatives); the SAP sections; SEP01's
     CLASSES; gate2's expectations; a new GENERATOR label.
     Done in part: GENERATOR `std-2c2.1`; REACHES row `ae.teae.no_start`
     (always); recipes and finders of `ae_without_start_date` and
     `last_record_without_end_date` (a death a few days after the last
     dose: the last record has no end date, and the fatal event tells the
     new end date apart in the row of fatal events, which every table of
     the slice shows, where the serious events of `no_exposure_end_date`
     turn the other way); under `ae.teae.no_start/not_emergent` a second
     subject of `partial_ae_start_before_month_of_first_dose`, its partial
     start in the month after the first dose (else `not_completed` and
     `first_of_month` give the same table); the reference reads
     `ae.teae.no_start` (`emergent` without it, as version 2's fixed rule)
     and the new end date; a missing AE start date is written as no
     AESTDTC and no EPOCH; `ae.teae.no_start` in the SAP's section on
     adverse events. A generated study holds no questionnaire, so
     `pop.efficacy.rule/post_baseline_records_of_scales` and the probe on
     QS are left out (`probes.NOT_WRITTEN`, `WRITTEN`; per
     recommendation, pending SME review). SEP01's CLASSES and gate2's
     expectations move with the switch (step 5), where the generator
     first runs on version 3 by default.
  5. Done (`0d4fa12`). The switch: the default pair is version 3
     (`versions.DEFAULT_CATALOG`, `DEFAULT_HOUSE`). std-2c1's check
     "layout v0" keeps comparing with version 2's kits: a build in a
     process of its own takes a given pair as its default
     (`kits.generate_apart(pair=...)`, `layoutcheck.KIT_PAIR`). The hand
     calculation reads `pop.efficacy.rule/post_baseline_records_of_scales`
     on the tiny study's QS; the table's title has the population line
     (ADR-024, 3); the scorer's layout plants read v0 layouts
     (`defects._shown`); HAND01 takes 22 decisions, 11 unseparated
     (`ae.teae.no_start`: no event without a start date); the gate's honest
     reader and arm C write version 1 records (an answer `stated`,
     `study_input`, citing `ask-<n>`; no `scoring`); the skills are
     rendered again. Tests that test version 2 name it by label.
  6. Done (`3ef716e`). HAND01's EXPECTED worked out again by hand on
     version 3: the same cells (a note in score/hand.py). The pilot report
     (read-1a, on the worktree): PASS, 15 of 27 gold cells as before. The
     skills were rendered again in step 5. The std-2b gate on the worktree
     failed on the pilot: `rebuild cdiscpilot01` built the pilot's records,
     written over `catalog@2` (kits/cdiscpilot01/kit.yaml, `standard`), on
     the default pair, so `bds.timepoint.handling` took the house default
     `one_per_visit`, which refuses the pilot's VS (three time points of
     the blood pressures and the pulse in one visit). The rebuild now builds the pilot
     over the pair of its kit (`candidate.Machine(pair=...)`), as the
     decisions check does; PASS, 54 decisions as before. Over version 3
     with `per_timepoint` (a scratch run) all seven edits pass too, and
     the demographics table is still not built, for another reason:
     `i23.relative-decimals` (step 11), not layout draft 0.
  7. Done (`856f8cf`). The ten kits of the gate seed, written on version
     3 (without R, in /root/scratch-std2c2/kits), state 51 statements, 6
     without an accepted text: both alternatives of `ae.teae.no_start`, an
     arm code map, the efficacy set by the visits WEEK 20 and WEEK 18, and
     a total column of the arms other than PLACEBO. Two calls of Sonnet 5.5
     subagents, under the owner's cap of USD 3 (2026-12-05), each spend
     sent to the base session after the call: `std-2c2-rewrite-1` (6
     paragraphs, 51,092 tokens, 2 tool uses, 8 s; 6 of 6 slots ok) and
     `std-2c2-readback-1` (a fresh verifier, abstention `(none)`, 52,900
     tokens, 2 tool uses, 7 s; 6 of 6 read back as their alternative,
     accepted). Priced as in docs/reports/catalog-2c.md: USD 0.28 with the
     context cached, 0.63 at most without; the store grew by 6 lines of
     paragraphs.jsonl and 2 of calls.jsonl, no line changed; the kits
     state no statement without an accepted text. Those were not the
     gate's kits: nine of the ten were one kit (sf9wvrn7, train). gen-2a's
     check `kits_pass` found the gap (2026-12-05): kit 5 of the set
     (sflnykvq, dev) states `trt.end.source`/
     `last_ex_record_end_else_disposition` in its SAP, with no accepted
     text. Written as the gates write them (`kits.kit_seed`,
     `kits.split_of`, without R, in /root/scratch-std2c2/kits2a), the ten
     kits state 71 statements, 1 without an accepted text; two more calls
     under the same cap, each spend sent to the base session after the
     call: `std-2c2-rewrite-2` (1 paragraph, 50,258 tokens, 2 tool uses,
     5 s; slots ok) and `std-2c2-readback-2` (a fresh verifier, abstention
     `(none)`, 51,092 tokens, 2 tool uses, 6 s; read back as its
     alternative, accepted): USD 0.27 with the context cached, 0.61 at
     most; the four calls of std-2c2 USD 0.55 (1.24). The same check of
     gen-2a, `separation`, counted two holes: the pairs of
     `pop.efficacy.rule`/`post_baseline_records_of_scales`, which no
     generated study can choose (it reads QS; `probes.NOT_WRITTEN`, step
     4). The matrix now leaves such an alternative out of its pairs and
     names it (`gate2.written_rules`).
  8. Done (this commit). The kept dry run made again under its own
     pre-approval (USD 5 a run, the spend sent to the base session after
     the run), after steps 9 to 11, 7b and gen-3a's fix, and after gen-3a,
     gen-2a, std-2b and read-1a passed in place (their checks without the
     unit tests; the unit suite once: 1792 passed). Kit 4 of the gate seed
     as `harness.gate._kit` writes it (`sfrrl2uh`, train, generator
     `std-2c2.1`); `specfirst run arm <kit-004> --arm R --seed gen-2a/kit-4
     --keep`: `R-task-a740d454ba4c`, 23 decisions, 22 turns, 82.4 s, USD
     0.8010, PASS; the flags carry arm R's budget of ADR-010 (USD 10, 100
     turns), which the check of a kept run requires. `specfirst run check
     ... --score`: PASS; 22 of 23 values (`disp.status.record` wrong, as in
     every run before), 21 of 21 cells on the visible data and on the
     twin. `R-task-087cf121e580` is deleted.
  9. Done (`7233275`). The pilot's records on version 1 over the frozen
     version 3 (kits/cdiscpilot01/kit.yaml, `standard`: catalog@3,
     open-default@3; ADR-024, 2d), safety.jsonl and efficacy.jsonl moved by
     `records.to_v1`. The owner answered on 2026-12-05, through the base
     session: "approve adding ars (Recommended)" (in translation), so
     `evidence.in` takes `ars` (`960efa4`). The 11 conflicts of one
     citation get their `evidence`: 9 in CDISC's ARS example (the analysis
     set of Out14-1-1, the result patterns of the percents, p-values and
     continuous statistics, the quartiles, the rows of Out14-3-1-1, the age
     grouping), 2 in the reference ADaM (ADVS.ABLFL and BASE; the 2,496
     records of AVISITN 99). The two gold quirks are rule choices:
     `ae.related.values` (ars: the data subsets Dss02, Dss04, Dss06) and
     `trt.date.imputation` (adam: no exposure date of the pilot is
     partial, so `not_completed` gives the same dates). Four custom records
     become catalog records over version 3 (ADR-024, decision 7):
     `trt.end.source` (`last_ex_record_end_else_disposition`),
     `pop.efficacy.rule` (`post_baseline_records_of_scales`, the QSCAT
     names of ADAS-Cog and CIBIC+), `demo.bmi.rule` (`derived_rounded`, 1
     decimal), `ae.teae.no_start` (`not_emergent`), each on the line of the
     custom record it replaces, with its status and citations; the three
     ADVS records stay custom (`i17.eot-visit-number`, `i17.visit-subset`).
     A new record, `bds.timepoint.handling` (`per_timepoint`, stated by the
     Define-XML's ADVS.ATPT), is the last line of safety.jsonl, so that the
     lines the SME list cites stay where they are (for base: the records of
     SME-35, SME-38 and SME-41 now have catalog IDs on lines 4, 14 and 18;
     `pop.efficacy.rule`, line 11, has no SME point; SME-40's
     `per_timepoint` is line 56). No statement of a catalog record changed
     with version 3's rendering. 56 safety records (20 stated, 12 default,
     22 conflict, 2 asked), 18 efficacy records, 8 custom records in
     safety.jsonl. The comments of `specfirst.machine.smefacts` name the
     catalog records over the custom IDs it keeps for the SME list.
  10. Done (this commit). The sockets amendment (ADR-025's amendment of
      std-2c2): a socket may take the house parent's own rule
      (`house: true`, under a working name with the house's type), N is a
      text of a missing value that is form for a flag, and a record whose
      probe changes nothing is held by an other value that changes a cell
      (`held_by_others`, with `--others` only; the gate's check of R4
      compares it too). The pilot's sockets over version 3: the given end
      date texts go, TRTEMFL takes the house's rule with N, ADVS brings
      VS_REC and gives `_ROWKIND` for `custom:advs-eot-last-visit`. The
      pilot by result: 74 records, 17 of ADaM, all covered (16 by their
      probe; `ae.teae.no_start` held by `emergent`, 27 cells); other
      values 21 changed, 6 same, 12 fails; PASS. tests/byresult: B2, B3,
      B4 and B6 rework on the kit's sockets of version 3; B9-held, the
      control of B6-inert, is new (`gates.BYRESULT_DEFECTS`).
  11. Done (`bd5ef1e`). `i23.relative-decimals` in code only: the
      Python engine gives the decimals of the data of each continuous
      summary beside the ARD (`ard.Engine.data_decimals`, the largest
      number of decimals among the values its cells summarize), and the
      grid builder shows a part with `relative` by them
      (`grid.build(..., decimals)`, through `gen.display`, the kits' gold,
      the scorer's machine and the rebuild, whose check holds them equal
      to the full build's); no ARS template or layout of open-default@3
      changes; BACKLOG done. On version 3 the pilot's demographics table
      is now built (a scratch run with `per_timepoint`: age 75.2 ( 8.59)
      for placebo, as the CSR). Its age-groups edit then moved every later
      row and failed the prediction (the review of std-2b, F4: a cell is
      named by its place), so an output whose analyses use a grouping
      listed otherwise is predicted whole; all seven edits pass. F8: the
      layout check prints per kit the total column, the cells of the zero
      cell, the rounding and the decimals of percents; on the ten kits the
      total column, both roundings and 0, 1 and 2 decimals occur, the zero
      cell in none (held by `test_a_count_of_zero_shows_its_own_cell`).
      F11: SME-37 prints the columns an End of Treatment record keeps:
      AVISIT and AVISITN; 69 cells as before.
  12. Gates on clean clones (std-1, catalog-2b, std-2c1, gen-1a, gen-2a,
      gen-3a, read-1a, read-2a, real-3, std-2b), the report, a
      fresh-context review, the merge.
  Left for std-2c2: the pilot by result of `ae.teae.no_start` (needs a
  sockets amendment: a derivation of the house's fixed rule that differs
  only in form) and of the ADVS alternatives (the house's BDS chain
  bridged to Pilot 7's ADVS); `i23.relative-decimals`; the readers of
  compiled layouts move to version 3 with the default pair (score.pilot and
  score.defects included); ADR-024 2d; the review's F3 (terms sorted by
  the catalog's alphabetical order), F4 (planted defects of three checks of
  `fc56396`), F5 (a unit test of the compiler's v0 pending mode), F8, F10
  and F11 (docs/reports/std-2c1.review.md). Its model calls of the
  natural form (the new choices of version 3, the generated kits'
  natural-form texts, the four calls of version 2) are approved by the
  owner on 2026-12-05, through the base session, with a cap of USD 3 in
  all across std-2c2 and the spend reported to the base session after
  each call; a call that would pass the cap stops and goes back to the
  owner. The kept dry run's remake stays under its own pre-approval
  (below: F7 first, USD 5 a run). Logging in the `claude` CLI stays the
  owner's act.
- std-2c: version 3 (ADR-024, accepted 2026-12-04; points A, B and C as
  recommended, so the slice moves to version 3; std-2c1 built version 3,
  std-2c2 moves the slice). The kept dry run with F7
  (decision 8): the owner pre-approved its remakes on 2026-12-04, through
  the base session, with no amount asked in advance: F7 first, a cap of
  USD 5 set in each run (a run that would need more stops and goes back
  to the owner), the actual spend and the result sent to the base session
  after each run. Logging in the `claude` CLI stays the owner's act; a
  reader not logged in is reported, not worked around. The approval
  covers this remake only, no other model use. Version 3 took what
  ADR-020 left waiting for std-2 (#16, #19, the record parts of #20,
  schema point 3, `i17.positions-refused`, `i17.dtype-null`,
  `i21.no-visitdy`), the layout templates to v0, and the gaps std-2a
  found (ADR-025).
- std-2d: the identifiability matrix on the frozen version 3.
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

## Handed over by base-0

- `standard/schemas/decision-record.schema.json` is version 0 of the
  decision record. std-1 added `catalog-entry.schema.json` and changed no
  version 0 schema. A change to one needs an ADR.
