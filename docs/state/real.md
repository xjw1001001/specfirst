# Track real

Result: CDISCPILOT01 end to end: ADaM proof, result engines, grids and
viewer, the 30 CSR tables (PLAN.md section 13.3).

## Passed

- real-1 Kit and ADaM proof. Gate: `specfirst gate real-1 --clean` exited 0
  on a clean clone of commit `6e6a2ce` (2026-11-11). Evidence:
  docs/reports/real-1.md and real-1.gate.log. Review:
  docs/reports/real-1.review.md. Decisions: docs/decisions/ADR-001.md.
- real-2 Result engines. Gate: `scripts/clean_clone_gate.sh real-2` exited
  0 on a clean clone of commit `1e0f164` (2026-11-11). Evidence:
  docs/reports/real-2.md and real-2.gate.log. Review:
  docs/reports/real-2.review.md (PASS, twelve findings that do not block).
  Decisions: docs/decisions/ADR-002.md. The findings F2 to F12 are fixed in
  commit `bd34260` (2026-11-17), and `specfirst gate real-2 --clean` exited
  0 on a clone of it (docs/reports/real-3a.md has the run, and
  real-3a.real-2.gate.log the log).
- real-3a Layout, grid and trace for the adverse event summary (ADR-005,
  decision 1: the unit `tfl-ae-summary`, output `Out14-3-1-1` of CDISC's
  ARS example). Gate: `scripts/clean_clone_gate.sh real-3a` exited 0 on a
  clean clone of commit `9730843`, and again on a clean clone of `26667ed`,
  which is that work with `main` merged into it (`catalog@1` of std-1), 16
  of 16 checks both times (2026-11-17). Evidence: docs/reports/real-3a.md,
  real-3a.clean-clone.gate.log and real-3a.merged.gate.log;
  real-3a.gate.log is an earlier run on a clone of `0938fe4` with the
  installed environment, which built the same bytes. Review:
  docs/reports/real-3a.review.md (PASS, nine findings that do not block;
  they are listed under "Open"). Decisions: docs/decisions/ADR-003.md.
- Fix of issue #27 (2026-11-18): the table by organ class and term counts
  arms x the pairs that occur, not every organ class with every term.
  Gates: `scripts/clean_clone_gate.sh` real-2, real-3a, gen-2a, gen-3a and
  read-1a exited 0 on clean clones of `c7f09a0` (the change `e00bbb7` with
  `main` merged in). Evidence: docs/reports/issue-27.md and
  issue-27.<gate>.gate.log. Review: docs/reports/issue-27.review.md
  (SIGNED, four findings that do not block, nothing for the owner).
  Decisions: docs/decisions/ADR-011.md.
- real-5a ANCOVA and Tables 14-3.01, 14-3.03 and 14-3.05 against the CSR
  (slice `efficacy-first`, ADR-012, approved 2026-11-18). Gate:
  `scripts/clean_clone_gate.sh real-5a` exited 0 on a clean clone of
  commit `4d0b3cf` (the work with `main` `1a94134` merged in), 18 of 18
  checks (2026-11-19). On clean clones of the same commit real-2, real-3a,
  gen-2a, gen-3a, read-1a, std-1 and read-2a (19 of 19) passed too.
  read-2a's kept dry run of arm R was made again at the owner's answer and
  kept in place of the old one (USD 0.58). Evidence:
  docs/reports/real-5a.md, real-5a.clean-clone.gate.log and
  real-5a.read-2a.gate.log. Review: docs/reports/real-5a.review.md (pass 1
  NOT SIGNED, its two blocking findings fixed; passes 2 and 3 SIGNED).
  Decisions: docs/decisions/ADR-015.md and the amendment "of real-5a" at
  the end of ADR-003.md.
- real-5b The mixed model for repeated measures, CMH and Tables 14-3.11 and
  14-3.13 against the CSR (slice `efficacy-first`, ADR-012). Gate:
  `scripts/clean_clone_gate.sh real-5b` exited 0 on a clean clone of commit
  `2d7164c` (the work with `main` `7806105`, ADR-017 carried out, merged
  in), 19 of 19 checks (2026-11-20). On clean clones of the same commit
  read-2a (19 of 19, "arm R, kept dry run" among them), real-5a, real-3a,
  real-2, gen-2a, gen-3a, read-1a and std-1 passed too. The kept dry run of
  arm R was not made again: under ADR-017 it is bound by the four registry
  entries its slice reaches, which real-5b leaves as they were. Evidence:
  docs/reports/real-5b.md, real-5b.clean-clone.gate.log and
  real-5b.read-2a.gate.log. Review:
  docs/reports/real-5b.review.md (passes 1 to 3 NOT SIGNED, their blocking
  findings F1, G1 and H1 fixed; pass 4 SIGNED). Decisions: the amendments
  "of real-5b" at the end of ADR-015.md and ADR-003.md.
- real-5b-answers The owner's answers of 2026-11-20 on real-5a and real-5b
  carried out: five records `stated`, G2 (the last visit of the mixed model
  held on the model records) and K1 (no other columns in an other_build
  proof). Gate: `scripts/clean_clone_gate.sh` exited 0 for real-5b (19 of
  19), read-2a (19 of 19), real-5a, real-3a, real-2, gen-2a, gen-3a,
  read-1a and std-1 on clean clones of commit `4660e8c` (2026-11-21). The
  kept dry run of arm R was not made again. Evidence:
  docs/reports/real-5b-answers.md, real-5b-answers.clean-clone.gate.log and
  real-5b-answers.read-2a.gate.log. Review:
  docs/reports/real-5b-answers.review.md (pass 1 SIGNED, four findings that
  do not block). Decisions: ADR-015, section "The owner's answers
  (2026-11-20)".
- Issue #29 A standalone recomputation script per analysis (2026-11-21):
  `specfirst recompute cdiscpilot01` writes, runs sealed and compares 69
  scripts (42 Python, 27 R), 69 of 69 `reproduced`; the planted break of
  the LS-means weights, and the quartile and CMH plants, are found. Gates:
  `scripts/clean_clone_gate.sh` exited 0 for issue-29 (12 of 12), real-5a,
  real-5b, real-2 and real-3a on clean clones of commit `22c2932` (the
  work on `main` `9dc6b20`), and, with catalog-2b, on clean clones of
  `711c032` (`main` `6cdeded` merged in). Evidence:
  docs/reports/issue-29.md, issue-29.clean-clone.gate.log,
  issue-29.<gate>.gate.log and issue-29.merged.<gate>.gate.log. Review:
  docs/reports/issue-29.review.md (pass 1 and pass 2 no blocking finding;
  final SIGNED of `0ae9b24`, nothing for the owner). Decisions:
  docs/decisions/ADR-021.md.
- Issue #31 A calculation-first review page and a study decision sheet
  (2026-11-22): `specfirst view cdiscpilot01`. A panel opens for each of the
  1502 printed cells, and the sheet has 93 lines. The acceptance holds on
  Out14-1-1, Out14-3-1-1 and Out14-3-2-1, now built as grids. The kit has
  49 records of the two tables over catalog@2 / open-default@2. P4 comes
  from the pilot's matrix of the house vector. Gates:
  `scripts/clean_clone_gate.sh` exited 0 for issue-31 (14 of 14) on a clean
  clone of commit `bfdcadf`, and for issue-31, read-1a, issue-29, real-2,
  real-3a, real-5a and real-5b on clean clones of `78fb49b` (main 0046194,
  catalog-2c, merged in). Evidence: docs/reports/issue-31.md,
  issue-31.clean-clone.gate.log, issue-31.merged.issue-31.gate.log and
  issue-31.<gate>.gate.log. Review: docs/reports/issue-31.review.md (pass 1
  NOT SIGNED, its blocking F1 fixed; passes 2 and 3 SIGNED; final SIGNED
  of `121dbe2`). For the owner:
  17 conflicts and 2 asked records (section "Handed over by issue #31").
  Decisions: docs/decisions/ADR-022.md, and the amendment of issue #31 at
  the end of ADR-003.md.
- real-3 Grid, trace, viewer (PLAN.md 13.3; 2026-11-23 to 2026-11-27): the
  five outputs of CDISC's ARS example are grids, the two of the vital signs
  added here (block kind `by_groups`, `columns.within`; ADR-003, amendment
  of real-3, points 10 to 15). The findings F1 to F9 of the review of
  real-3a are the first commit, `70dc552`, with the gate real-3a passing on
  a clone of it (16 of 16); F7 is left open (it needs a new dry run of
  read-2a). Gates: `scripts/clean_clone_gate.sh real-3` exited 0 on a clean
  clone of `b71c200` and again on a clean clone of `f4ebb00`, which is that
  work with the review's findings and `main` (gen-2b) merged in, 19 of 19
  checks: every one of the 3,815 numeric cells of the five grids has a
  complete path to SDTM columns; P1 72 of 72 files; the review page shows
  the five and loads and runs nothing. read-2a, real-3a, issue-31, real-2,
  real-5a, real-5b, issue-29, read-1a, gen-2b and gen-3a exited 0 on clean
  clones of `f4ebb00` (2026-11-27); real-3 and issue-31 again on clean
  clones of `b3c26e4`, the review's H1 and H2 (the same 72 files of P1).
  Evidence: docs/reports/real-3.md, real-3.clean-clone.gate.log,
  real-3.first-commit.gate.log, real-3.merged.<gate>.gate.log and
  real-3.h1.<gate>.gate.log. Review: docs/reports/real-3.review.md
  (pass 1 NOT SIGNED, its blocking F1 fixed; pass 2 SIGNED of `900978e`;
  pass 3 SIGNED of `a2512e6`, its H1 and H2 carried out; pass 4 SIGNED of
  `32abcfe`). Decisions:
  docs/decisions/ADR-003.md, the amendment of real-3; the owner's answer
  on the four medians at a half: A, keep gold's display rule and record the
  four (2026-11-23). Per recommendation,
  pending SME review: SME-26 (the medians) and SME-33 (the 119 minima and
  maxima). Lessons 82 to 87.
  Merged to `main` as `78deab1` (2026-11-27); CI on `main` after the
  merge: run 46009405164 on `78deab1`, success (ASCII 979 files, lint,
  1507 passed, 22 skipped for want of R, 38 deselected).
- Issues #43 and #39 (items 1, 2 and 4; 2026-12-07 to 2026-12-11): the
  titles, column labels, population line and footnotes of each output
  with a CSR reference compared under the catalogue of accepted text
  differences `standard/accepted@1` (frozen), the completeness of each
  parsed reference, a frozen record of each reference with append-only
  sign-offs, and the class `method_not_in_registry` (ADR-032; PLAN.md 4.8
  amended). Gates: `scripts/clean_clone_gate.sh` issue-43, issue-39,
  issue-32, real-5b, real-5a, real-3, real-3a, issue-29 and issue-31
  exited 0 on clean clones of `36c343a` (2026-12-10 and 2026-12-11);
  std-2a, std-2b, std-2d, read-2a, std-2c1 and catalog-2a on clean clones
  of `b911b6d`, the merge of main `377713d` with its test and F38
  (2026-12-11 and 2026-12-12), whose code passed `make test` (3096
  passed), `make lint` and `make ascii`; `specfirst kit lock` was not
  needed after the merge. Main `7d59929` (read-3a) merged as `ee29dc4`,
  lessons renumbered 183 to 197: `make test` (3144 passed), `make lint`
  and `make ascii` on it. Main `2327578` (exam, read-1e, phmpt-1,
  catalog-4b, gen-3b) merged as `4d15138`, lessons renumbered 204 to 219;
  kit.py's `Kit(...)` keeps both sides' arguments. On it issue-43,
  issue-39 and phmpt-1 failed in one unit test, catalog-4b's: ADR-032's
  footnote comparison read the stamp of unconfirmed decisions (ADR-030).
  The fix `71eebd6` compares the footnotes without the stamp (lesson
  220). issue-43, issue-39, std-2a, std-2b, std-2d, read-2a, std-2c1,
  catalog-2a, phmpt-1 and real-6 exited 0 on clean clones of `71eebd6`
  (2026-12-13; unit tests 3660 passed), and so did real-5b, real-5a,
  real-3, real-3a, issue-29 and issue-31, the older gates that build and
  check the pilot kit where this work's code meets main's new `build`
  (issue-32 reads the kit only through `kit.load_kit` and was not run
  again).
  Evidence: docs/reports/issue-43.md and issue-39.md (commands and
  output; the gate logs stay in build/gates/<wp>/clone/). Review:
  docs/reports/issue-43.review.md (passes 1 to 6 NOT SIGNED, their
  findings fixed; pass 7, its addendum and addenda 2 to 4 SIGNED, the
  last three on the merge of `377713d`, on F38 and on the merge of
  `2327578` with the fix `71eebd6`) and
  docs/reports/issue-39.review.md (passes 1 and 2 NOT SIGNED; 3 to 5
  SIGNED). Decisions: docs/decisions/ADR-032.md. Per recommendation,
  pending SME review: SME-57, SME-58, SME-59. Lessons 204 to 220 (219:
  CI on the first push of track/refcheck failed in two cases of a test,
  fixed in the test, `8570bd2`; the addendum to pass 5 of
  issue-39.review.md SIGNED it; 220: the test that failed on the merge of
  `2327578`).

## Open

Answered by the owner on 2026-11-20 (ADR-015, "The owner's answers
(2026-11-20)"; docs/reports/real-5b-answers.md):

- The documents against the CSR: the 45 differences of the five efficacy
  tables stay `rule_choice` (gold follows the documents), the sign of
  "-0.0" and the LS means at Week 24 as they were, the row labels the
  CSR's. Nothing changed.
- The records the documents leave open or contradict:
  `custom:eff-model-terms`, `custom:eff-pairwise` and
  `custom:eff-mmrm-records` (were `conflict`) are `stated`,
  `document_rule`; `custom:eff-mmrm-df` and `custom:eff-cmh` (were
  `asked`, `gold_quirk`) are `stated`, `study_input`. Each keeps its value
  and cites the answer (doc `answers`). No number changed.
- G2 and K1 of the review of real-5b are closed: `custom:eff-mmrm-visit`
  names Week 24 and the check `decisions` holds the last visit of the
  model records against it; an other_build proof refuses an other analysis
  that differs in a column-valued option. Each is planted in D11.

Left by the review of real-5b-answers (does not block): L3, D11's K1 plant
is also seen by the check `decisions`; pass 4's case O2 (an other analysis
with strata RACEN, SEX and QSSEQ, rank scores) is the case only K1 sees,
and could be added as a plant. For the owner, the class of the three former
conflicts: `document_rule`, with `study_input` the alternative (review,
"The owner's choices").

Still open for the owner, from real-5b and real-5a (none blocks):

- `custom:eff-baseline-rows` is `asked` (not in the questions): no source;
  both readings give the same cells here.
- The Toeplitz fallback of SAP 10.1.1 is not implemented (not met on the
  pilot). The gate real-5a counts its own three tables.
- The proposals for `catalog@2` in docs/reports/real-5a.md (an efficacy
  table family, an imputation rule in `mod-bds-visits`, the pooling of
  sites) and docs/reports/real-5b.md, for the std track.
- The kept transcript holds the Claude Code CLI's usage event (the
  subscription's usage, no credential); the old run on `main` had it too.
  The reviewer finds it acceptable (review pass 3, K3); the owner keeps it
  (2026-11-19). The kept run's tie to the registry's bytes is settled by
  ADR-017 (read track): only the entries its slice reaches bind it.

Left open by the review of real-5a (none blocks; the report's section
"What the checks do not cover" has each):

- F3: closed in real-5b (with the records at hand, each decision an entry
  names must bind an analysis of the cell or its method). F4 and G3: the
  check `decisions` holds the records that set an option; nothing holds
  `custom:eff-display-decimals` (decisions.py lists the unheld records).
- F5: closed in real-5b, with a vector each.
- F7: the CSR's population line is parsed and not compared.

For the owner, from real-3a (ADR-003 and docs/reports/real-3a.md say each
in full):

- The layout is our own format, not tfrmt JSON (ADR-003, decision 1). tfrmt
  was read at a pinned commit and not run: it is not among the locked R
  packages. Its rounding was run in base R: it changes 2 results of the
  pilot, and the example agrees with the registry on both.
- A count under a column header is a cell of a row with the section
  `@header`, because grid schema version 0 has no place for a result in a
  column (decision 4). A field for it is a schema change, which is the
  owner's.
- The registry has a new entry, `display.pattern`. Three of its statements
  are read off the formatted values of CDISC's example; no public standard
  states them (decision 3).
- The kit layout of section 8 has grown again: `gold/layout/` in the kit
  folder and in the build, `outputs` under a result set in kit.yaml, and the
  mock shell next to the grid in `gold/grid/` (decision 7).
- The comparison of grid text is per result, with the formatted values of
  the example's ARS file. The expected text of a cell is built with the
  layout's own template (decision 5). Since real-3 the mock shell is held
  against the example's table shell where kit.yaml pins one (the AE summary
  and the two vital signs), which holds the order of the parts of a cell
  and the text between them, and the AE summary has the shell's line of the
  row axis as its section (ADR-003, amendment of real-3, point 1).
- The report of real-3a quotes the whole grid of this output as text: its
  titles, row labels, footnotes and the 27 cell texts, which are our
  results and equal the example's formatted values. The review lists this
  for the owner: it is more of one output than an earlier report holds; the
  repository is private and the example's repository is MIT.
- The median of height had a proof of the kind the review of real-2 found
  (F2), although the review said no entry had one. It has a new kind of
  proof now, `between_equal_values`. The class is unchanged.

For the owner, from real-2 (ADR-002 and docs/reports/real-2.md say each in
full); none of these changed in real-3a:

- The R engine is our own and takes its arithmetic from R's `stats`
  package. It does not go through cards and cardx, which section 7.1 names,
  and it is neither of the two ways section 13.3 gives. ADR-002 is reworded
  as the review asked (F8); the choice is the owner's.
- 25 results of CDISC's ARS example need a class, not the 24 of evidence
  E3. 3,711 are reproduced as the plan counts, 3,710 at the precision the
  check asks for (F1). With R's quantile definition 97 results differ, not
  the 49 of E4. PLAN.md is not changed; its numbers (E2 to E4, the gate text
  of real-2, section 14) are the owner's to revise.
- All 25 are classed `reference_error`; the classes are the executor's
  reading. The review finds 24 well supported and the empty Fisher p-value
  the weakest (F9).
- docs/upstream/ars-issue-common-safety-displays.md is the draft of the
  issue for the ARS repository. It is not posted; it needs the owner's
  approval of the exact text (section 2.1, rule 6).
- The additions of ADR-002 (decision 5) to the kit layout of section 8.
- The R library has no Parquet and no YAML reader. The R engine is handed
  JSON instead. Adding a reader changes env/ for every track at once.

Settled:

- Item 3 of ADR-001 (`gold/reference/`, `gold/claims/`, `gold/resolved/`
  and `gold/build.json` in the kit layout of PLAN.md section 8): approved by
  the owner on 2026-11-11. ADR-001 records it.

What the fixes of F2 to F12 left as it was:

- F5, three rows of the review's table that are floating arithmetic at its
  limits (the mean of 1e20, 1 and -1e20; two analyses of variance whose
  groups differ by 1e9 or by one rounding). The engines differ there, and
  rule R11 stops the build; nothing is silent.
- F1, F8 (the choice itself) and F9 (the classes) are the owner's.

What the review of real-3a left open, after real-3 (ADR-003, amendment of
real-3, has each fix):

- F7: `registry.load` joins the words of a statement with one blank, so
  registry.json has "( 9.5)" where statement 3 of `display.pattern` has two
  blanks. Any fix changes the entry's bytes, which bind read-2a's kept dry
  run of arm R (ADR-017): the gate read-2a then fails until the dry run is
  made again, a model call the owner approves. It waits for the next remake
  of the kept dry run; whichever work makes that remake applies the fix
  first. The remake of gen-2b (R-task-087cf121e580, 2026-11-27) was made
  without it, so it still waits. The exact fix: in standard/methods/display.pattern.yaml, statement
  3 (lines 23 and 24), the example
  `9.52 under "( XX.X)" is "(  9.5)".` becomes
  `9.52 under "(XX.X)" is "( 9.5)".` (the padding is still shown, and the
  one blank survives the joining in src/specfirst/machine/registry.py, line
  162); then `specfirst methods --write` regenerates
  standard/methods/registry.json. Nothing else changes: the implementation
  and the vectors pad already. It changes `registry_sha256` in every
  generated kit.yaml and the registry.json of every reader task folder.
- F1, in part: the shells of the demographics and of the table by organ
  class and term are RTF files (`Demog_Table_Shell.rtf`,
  `AE_SOC_PT_Table_Shell.rtf`): not pinned, not read; their grids follow
  them by issue #31's reading only. Titles, footnotes, the header of the row
  labels and indents are held against nothing (a shell writes them with
  placeholders or in its own words); the AE summary keeps the ARS file's
  first title "Table 14.3.1.<x>.<y>" (the shell: "Table 14.3.1.1"). A
  placeholder of a shell fits any text.
- F2 stays as decided: no number without its ARD row; a data-driven column
  grouping with a group an analysis has no record in stops the build, and
  says to list the groups before the engines run (ADR-007).

From real-3 (docs/reports/real-3.md, "For the owner"):

- The four medians of the change of temperature at a half (each one
  record's change of 0.05, held as 0.04999999999999716 in the public ADVS as
  in ours; the example shows " 0.1", gold " 0.0"): the owner's answer A
  (2026-11-23), `formats`, proof `half_in_floating_error`, class
  `rule_choice`; per recommendation, pending SME review
  (docs/state/sme-review.md, SME-26, real-3/vs-medians-at-half).
- The 119 minima and maxima of temperature that the example shows with the
  decimals of the data are classed `reference_error` (`formats`, proof
  `not_its_own_pattern`): the example's own shells show no decimals; per
  recommendation, pending SME review (SME-33, real-3/vs-minmax-decimals).
- The layout of the AE summary has its section "Number of subjects with at
  least one event" and the count's mask `XX` of the shell (no cell text
  changed).

The review could not read the source of tfrmt (no network at the time):
every row of the table "tfrmt, read" in ADR-003 rests on the author's
reading.

Other open points:

- Layout spec v0 has seven kinds of block (`header`, `analyses`,
  `statistics`, `groups`, `terms`, `by_groups`, and the columns per group
  `columns.within`). A total column and threshold rules are not built.
- A difference of display is an entry of `formats` in the exceptions file,
  with the proof `not_its_own_pattern` or `half_in_floating_error`; a cell
  that differs otherwise takes the class of the result it shows, and any
  other difference blocks the gate.
- The method registry and the layout are checked by code, not by schemas in
  standard/schemas/ (section 12 lists one for the registry). Each needs an
  ADR the owner approves.
- P2 for results sees what a reference embeds. The 504 results of ours that
  CDISC's example does not list are covered by the agreement of the two
  engines and by the rows per analysis that test A6 asserts (F6).
- What the pilot data cannot show (tests/defects prints these on every
  run): the safety set and the intent-to-treat set hold the same 254
  subjects; for 3 of the 18 analyses with a data subset, dropping it changes
  nothing the reference lists; no result of the adverse event summary lies
  on a half, so the rounding rule cannot be told apart on that grid. From
  the review of real-2 (F11): no analysis variable of a count is missing; no
  column under NE has a missing value; every chi-square table is larger than
  2 x 2; every Fisher table is 2 x 2, so for "exact beyond 2 x 2" the ten
  vectors are the whole evidence in the gate.
- The 706 `cites` edges imported from Pilot 7's claims are candidates: no
  quote is checked against its document and no one has approved one. The
  rest of real-3 completes the graph to the documents. One edge stands for
  all citations of one span by one column (913 citations, 706 edges).
- The v0 edge schema cannot carry the role of a `reads` edge (variable,
  set, subset, grouping, key) or tell a value dependency from a filter in a
  `derives_from` edge; coverage.json has both. If the viewer needs them per
  edge, it is a schema change (an ADR the owner approves).
- P1 is tested with yamaa's Python host only; its R host is not installed.
- The kit manifest is checked by code, not by a schema in
  standard/schemas/ (ADR-001, item 3). gen-2 writes kits too: agree on the
  format with it before a schema is proposed.
- The pilot's protocol is not in the kit.

## Next

- real-4 (D1, node N2), then real-5 (D2, node N2), in order. The slice
  `efficacy-first` (ADR-012) is done with real-5b; what comes next on this
  track is the owner's call.
- What real-4 meets of the grids (measured over all 3,734 formatted values
  of CDISC's example): none is left. 24 differ by a classified result, 120
  by display only with the proof `not_its_own_pattern` (the 119 minima and
  maxima of the vital signs, the Fisher p-value of 1), 4 by floating error
  at a half; the 6 minima and maxima of height follow the SAP's template
  (custom:demog-decimals).
- Layout kinds: the total column, the threshold of a terms block, the sorts
  by frequency, the cell of a count of zero and the lower bound of a
  p-value (`below`) exist since the amendment of std-2c to ADR-003
  (2026-12-05). What the 16 tables of real-4 still need (K1 to K9), and the
  display rules that are not registry entries yet (the rest of the p-value
  formats, the truncation of long terms, E25), are listed in
  docs/reports/real-4.md and docs/state/real4.md (real-4 runs in its own
  worktree on `track/real4`, from 2026-12-09).

## Handed over by issue #43

- The whole delivered output is compared (ADR-032). `specfirst.machine.csr`
  holds the titles, the column labels, the population line and the
  footnotes of a grid against the CSR's under the catalogue of accepted
  text differences, `standard/accepted@1/accepted.yaml` (a version of the
  standard, frozen; kit.yaml names it under `standard.accepted`). Each
  text gets a verdict: `identical`, `accepted` with the entries it needed,
  or `differs` with the fact that differs. The verdict is computed
  (`accepted.verdict(catalogue, kind, delivered, built, arms)`), never
  written by hand. Another arm, dose, N or number, another analysis set or
  method the vocabularies name, and a negation more or less, are never
  accepted. The limit: a word outside the vocabularies is not read (the
  catalogue's header and ADR-032, decision 1, say so); a footnote that
  needs one is a wording of `accepted@2`.
- The facts (after the review, F2 to F5): a number of a footnote or a
  population line by its value, a dotted identifier as written, a number
  joined to a word; a count with its letter (N is not n); an abbreviation
  of a set with a qualifier or another set after it is another set; a
  footnote's arms (dose levels of the vocabulary, arms of the map), doses
  and negations. On a population line a name is read before the set words
  around it, and `same_analysis_set` holds only a term of the vocabulary
  (lesson 211). After the second review pass (F12 to F16, lesson 213): the
  relation and the sign before a number are part of it (a minus sign or a
  dash of a PDF too), in titles as well; a footnote's numbers in the order
  each first stands; a set's name anywhere in a footnote, with a qualifier
  on either side or a word joined to an abbreviation by a hyphen; a
  possessive read without its "'s"; a wording inside a longer one not
  read again, overlapping ones both read; coordinated dose levels; a
  footnote's marker in brackets, asterisks or daggers; its counts with
  their letter; an arm's code in a footnote as its name.
  `case_and_punctuation` applies to column labels too. The proof
  `cells_reproduced` holds only when the method is the one fact that
  differs (`Verdict.facts`). A number said again is read once (the
  limit). The parsed grid's `header` and `source` are compared with
  nothing: a word moved there is caught by nothing (F6). After the third
  review pass (F18 to F22, lesson 214): the marks before a number are read
  across any blank, "+/-" is the plus-minus sign; a footnote's qualifiers
  are a fact of its sets wherever they stand; and what a footnote or a
  population line holds besides the facts read is compared as it stands
  (`accepted.marks_of`: marks that may carry a value, words of a relation
  or a number), so a form a reader misses differs rather than passes
  (reason `mark`). Also: "n't", "cannot", "none", diacritics, lower-case
  and glued abbreviations ("mITT"), markers "(a)" and "Notes:", "N: 86",
  and the wordings Mantel-Haenszel, Mantel-Haenszel chi-square and Welch
  t test (SME-57: 53 methods, 10 negations). Refused although the same:
  a range with a dash against words, "treated as" (the set `treated`).
  "less" with no "than" after it reads as "minus" (the pilot's CSR writes
  "minus" where ours has "less"); a plus written onto a word with no digit
  after it ("CIBIC+") is part of the word. After the fourth review pass
  (F23 to F26, lesson 214): the numbers, the marks and the words stand in
  one sequence in the order of the text ("4 or more" is not "more than
  4"; "less" after "or" is a bound), and the words are the catalogue's
  lists `relation_words` (39) and `number_words` (37), per recommendation,
  pending SME review (SME-57); a negated relation sign keeps its stroke as
  "!", a superscript digit is read after its fold, the digits after a
  decimal comma as written, and "N 86" is a count. Known gap, kept: a
  number said again is read once, so a bound around it where it stands
  again is not read (BACKLOG `i43.read-once`, with a unit test of today's
  verdict). Reading every number where it stands refuses footnote 1 of
  Table 14-3.11 (the CSR says a number twice, ours once); the base
  session's answer of 2026-12-09 was to keep read-once then. The limit
  also names a qualifier that moves, interval brackets, a marker not read
  and "MITT" in capitals. After the fifth review pass (F27 to F31): a
  comma joins groups of three digits only after a first group that does
  not begin with 0 ("0,050" is not 50); a word of a relation after "or" is
  read with it ("4 points or more" is not "4 points more than at
  baseline"), which also reads the gap's example of pass 4, so the gap's
  example is now "Weeks 2 and 4: more than 2 and 4 points" against "2 and
  more than 4 points" (a bound, a sign or a mark around a number said
  again). The limit adds "than", "percent", "1,500" with a decimal comma,
  and the counts "N86" and "N (86)". Reviewer B signed pass 5 of issue
  #39. After the sixth review pass (F32 to F34): a qualifier of a set
  alone is no fact the rule of `footnote_reworded` can hold (it must still
  be the same; lesson 217); "and" before a word of a relation is read
  apart from it (BACKLOG `i43.and-bound`, a unit test of today's verdict),
  and around a number said again a word of the lists is not read either;
  code only, the tree does not move. Reviewer A signed pass 7 of issue #43
  (F32 to F34 closed; F35 and F36, notes on wording and a test). F35 and
  F36 were answered in `e7608a5` (ADR-032, Point 12), and a fresh reviewer
  signed the addendum to pass 7 on it; its F37, not blocking: the old
  wording "a first group that is not 0" stays in a unit test's name, the
  frozen header of `accepted@1` and ADR-032's amendments of pass 5, and
  claims more numbers joined than the code joins (its error falls on
  `differs`). At the merge with main `a257938` the lessons of issues #43
  and #39 were renumbered from 107-120 to 149-162 (the old number plus
  42), with their references; the review files keep the old numbers. At
  the merge with main `4c86b7c` (issue #32's lessons 149 to 154) they
  became 155-168 (plus 6 again); the review files keep the numbers they
  had when written (passes 1 to 7: 107-120; the addendum to pass 7:
  149-162). At the merge with main `a9f80b1` (catalog-4a; main's lessons
  up to 173) they became 174-187 (plus 19), and at the merge with main
  `377713d` (score-parts' lessons 174 to 179) 180-193 (plus 6), and at
  the merge with main `7d59929` (read-3a's lessons 180 to 182) 183-196
  (plus 3), and at the merge with main `2327578` (main's lessons up to
  203) 204-217 (plus 21); lesson 218, written as 194 and then 197, is
  the merge of `377713d`'s own (F38), and lesson 219, written as 198,
  CI's two cases on the first push; lesson 220 is the merge of
  `2327578`'s own. At the merge of `377713d` the dispatch of `specfirst
  kit` took main's `kit cut --outputs` and this work's `kit lock
  --references --reason`: the cut is dispatched first, and `--references`
  and `--reason` are refused outside `kit lock`, `--reason` without
  `--references` too (exit 2; F38,
  `test_kit_cut_with_references_cuts_and_re_pins_nothing`).
  The branch (2026-12-09): `origin/track/real` is at `3088171`, whose
  review text names the Windows user folder in two lines (lesson 216);
  `e8bf4db` is the same commit with `<user>` there. To rewrite the public
  branch is the owner's decision (held, base's answer of 2026-12-09):
  push nothing on top of `3088171`; a push before the owner answers goes
  to a new branch `track/refcheck` after `specfirst pushcheck commits
  origin/main..HEAD` shows 0 findings, base told first, and main merges
  from there.
- A text that differs needs one entry in the section `texts` of
  gold/exceptions.yaml: `part`, `csr_sha256` (the CSR's text by its hash,
  never its words: rule 4), `ours_sha256` (our text by its hash: when our
  text changes the entry is made again), one class, the decision and the
  proof. The
  pilot has one: footnote [1] of Table 14-3.13, `reference_error`, proof
  `cells_reproduced` (SME-58).
- A new entry, unit or wording of the catalogue is `accepted@2`, with a
  BACKLOG record and an ADR. `footnote_reworded` asks for at least one
  fact (a number, an analysis set, a method, a dose, or a dose level or
  arm; a qualifier alone is none); a footnote without one is accepted only
  when it is the reference's.
- `specfirst.machine.csrparse` is the parser (format 1): header, titles,
  population, stub, columns, lines, footnotes, source. Completeness:
  every word of the page stands in exactly one field, and the check fails
  on a word in none or in two. The source line of the page is a field of
  its own and is not compared. A message of the check names only the
  words with a digit and counts the others (rule 4). Any change of
  csrparse.py moves the parser's hash: `specfirst kit lock cdiscpilot01
  --references --reason TEXT`.
- The arm map of `arm_code_vs_name` is an argument (`arms`);
  `build.csr_against` passes none yet. It is read from `design.arms` of
  kit.yaml once catalog-4's part 4c writes that record for the pilot
  (ADR-030): `arms: [{code, name, dose, unit}]` in protocol order, `code`
  as DM.ARMCD and `name` as DM.ARM; the map is {code: name}. The pilot's
  five column headers are identical to the CSR's, so nothing waits on it
  today.
- Three footnotes of gold/events/efficacy-adas.json are reworded
  (Fn_ANCOVA_2, Fn_ANCOVA_3, Fn_MMRM_1; SME-59): they state what the
  CSR's state. What the old wording added stands in the decision records.
- The gate issue-43 (`gates.GATES["issue-43"]`): "catalogue",
  "completeness", "texts" and the planted defects D15 and D16 beside the
  checks of real-5b. `gates.TEXTS` pins, per output, the texts compared,
  those identical, those accepted by entry, those classified and the words
  of the page: a change of the event's titles or footnotes, of a layout's
  column labels or of the parser moves them.
- `machine.csr.compare` compares the grid's footnotes without the stamp
  of unconfirmed decisions (`unconfirmed.without_stamp`, ADR-030
  decision 1; `71eebd6`). Two follow-ups from the review of the merge of
  `2327578` (issue-43.review.md, addendum 4 to pass 7, not blocking):
  F39, `machine.build.display_problems` compares the second engine's
  grid with the stamped built grid (line 582, real-3a); a kit on a
  catalog of record version 2 with an unconfirmed decision would fail
  there, and no kit can be on one yet. F40, no light unit test holds
  main's `mask` and `keys` in `parse_kit`'s `Kit(...)`; only tests/phmpt
  (gate phmpt-1) reads them.

## Handed over by issue #39

- A reference has a record (ADR-032, decision 6): the block `references`
  of kit.yaml holds, per output with a reference, the source pin, the
  parser (module, SHA-256 of csrparse.py, poppler's upstream version) and
  the SHA-256 of the parsed grid (whose format is a field of the grid).
  `specfirst check` parses again and fails when the hash is another,
  naming what moved. The block is written by `specfirst kit lock <kit>
  --references --reason TEXT`, never by hand; each change is one line of
  gold/references.log.jsonl, written before kit.yaml (a stop between the
  two is mended by the lock run again); a record of an output without a
  reference is dropped by the lock, with a line whose `now` is null.
- Any change of src/specfirst/machine/csrparse.py, a comment too, moves the
  parser's hash: run the lock again with the reason. When the grid's hash
  is the same the sign-offs stand; when it is another, every changed record
  needs a new line in gold/signoffs.jsonl.
- gold/signoffs.jsonl is append-only: the check holds every version of the
  file in git history against the file (a clone needs its history: a
  shallow clone fails the check). No earlier line changes, goes or moves;
  a new line may stand anywhere (a merge puts it there). Neither file
  moves: every committed kit.yaml must name it where kit.yaml names it
  now. Roles: `owner`, `clinical-sme`,
  `reviewer`; a role, never a person. The first five are the reviewer's
  (each parsed grid held against an image of its page, made with pdftoppm
  into build/). No person has signed one yet; the check's line says how
  many sign-offs of grids are by a person's role, and how many cells a
  person's role signed off (review of issue #39, pass 3, F17; held by a
  unit test with a cell line, pass 4, F18). No grafts file is read by the
  history check (pass 3, F15).
- The class `method_not_in_registry` and its proof `printed_counts`
  (PLAN.md 4.8): the test is the registry method of the cell's analysis
  (B2), our counts are the printed ones, the test on them is our raw
  result (to 1e-9) and our text, and no test of `csr.TABLE_TESTS` on them,
  nor on any table of two or more of their rows by two or more of their
  columns, is the reference's value at its own decimals; a test that
  cannot be run fails the proof. `judge` takes the event's methods
  (`ars_methods`) for that. What the computation does not try (the CMH
  test with strata or without, a model, a printed row or column the named
  cells leave out, rows or arms pooled, another population or visit; the
  message lists them and gives the hash; pass 3, F14) a person states:
  an entry of the class also needs a line of gold/signoffs.jsonl that
  signs its cell off, by `owner` or `clinical-sme`, with the CSR's text by
  its hash (`references.cell_signoffs`; `judge` takes them as `signed`). Elements of the class are `no_gold`
  for scoring (PLAN.md 4.8): no code reads the classes of CSR cells for
  scoring yet, as for `data_difference`; that is the track score's.
  The proof runs `test.chisq` and `test.fisher.exact` (`csr.TABLE_TESTS`);
  a new value of an option of either fails tests/unit/test_csr_method.py
  until the proof runs it. The pilot has no difference of this class; the
  class is held by unit tests.
- `reference.produced_by` of an output in kit.yaml says which engine made
  the reference where the reference says it (`{engine: SAS, release: not
  stated}` for the five tables).
- Item 3 of issue #39, the engines in a content-addressed cache, is not
  done here (BACKLOG `i39.engine-cache`, waits).
- The gate issue-39 (`gates.GATES["issue-39"]`): "references", "method
  class" and the planted defect D17.

## pvkit

real-6, a reproduction kit (tier D, ADR-042), the session pvkit on
2026-12-08, branch `track/pvkit`. kits/pharmaverse-generic holds the
machine's decisions-to-ADaM step to pharmaverseadam 1.4.0, built by the
admiral 1.5.0 templates from pharmaversesdtm: ADSL, ADAE and ADVS.

- Run: `specfirst reproduce pharmaverse-generic` (report in
  build/reproduce/pharmaverse-generic/); the gate `specfirst gate real-6`;
  report docs/reports/real-6.md, review real-6.review.md.
- Gold: 30 records, each stated one citing the template's lines. Three are
  domain points, per recommendation, pending SME review:
  `ae.start.imputation` (SME-76), `bds.unscheduled.use` (SME-77) and
  `bds.eot.record` with `after` 5 (SME-78), in docs/state/sme-review.md.
- Every difference is explained in gold/exceptions.yaml (240 entries):
  catalog_gap 63, template_rule 159, form 4, not_in_reference 14, input 0;
  37 pins hold our values where a proof leaves them open, and
  tests/reproduce holds what the entries' comments say they are (ADR-042,
  decision 7). There is no proof that a cell is a copy (no `follows`,
  ADR-042 "Why no follows") or another input's value (no `input`, "Why
  no input"); a relabel is one to one over every matched row, a place has
  one relabel, a flag is not a number, and a proof takes only the keys of
  its kind. An entry is a claim of its writer (ADR-042, "What a proof does
  not hold"). After a new version of the data an entry without its pin
  reports the pin it needs (`ours: sha256:...`).
- standard/BACKLOG.yaml: 23 records `pv.<slug>` (no issue, a reason that
  names the file and line): seven for the therapeutic groups no unit of
  catalog@3 reaches, sixteen for the Generic sets' gaps (ADR-042, decision
  10). They are the track std's to take up.
- Open for the owner: the terms of the CDISC pilot sets in
  pharmaversesdtm (fetched, never committed; third_party/SOURCES.md).
- Next, outside this part: a kit per phmpt.org trial in this tier
  (ADR-043, decision 5, point B); the ADaM datasets of the other groups
  when the catalog has units for them; `specfirst.harness.provenance`
  accepting a tier D kit as held out (ADR-042, decision 1, track exam).
- The gate real-6 passed on clean clones of 403896e (the merge of main with
  site-2), and so did the gates the change touches: real-2, repo-1 and
  std-2c1 (report, "The gate"). Review: pass 10 signed d804a73; pass 11
  signed db2abe0, the report filled, with N35 (SME-77's counts are
  mostly the template's rule by name on planned visits) and N36 (wording,
  the output of the runs on 5993a20, the state); pass 12 did not sign the
  answer c2f54b6 (N37: 10 CHG cells lie on unscheduled records but come
  from where CHG is derived; on this data the decision changes no cell);
  pass 13 signed the answer 789a7af with N39 (CHG reads `_ELIG` through
  BASE) and N40 (wording), answered after it with its words
  (real-6.review.md).
- Merged to main as 37d4aeb on 2026-12-09 (parents b58f27f and d8684a4,
  the tree of d8684a4); CI on main at 37d4aeb passed: ci 48342796287,
  reader 48342796284, pages 48342796278. The base session holds SME-76 to
  SME-78 at d8684a4, SME-77 with "none on this data".
- Only the pilot's gates run A5-adapted of tests/pilot, which holds every
  Python file of src/ and tests/ to the cached sources: real-2 is a touched
  gate of every change that adds one (lesson 147;
  `SPECFIRST_STRICT=1 pytest tests/pilot -k A5 -s -q`).
  src/specfirst/reproduce.py shares one line, two are allowed.
- Heavy runs went on the interim slots 2 and 3 by hand (`flock
  /run/lock/specfirst-heavy.<n>.lock taskset -c 8-11|12-15 env
  SPECFIRST_HEAVY_LOCK=...`), the base session's rule while main's
  `resources.SLOTS` is 2.

## Handed over by real-3

- `specfirst.machine.shells` holds a mock shell against an example's table
  shell, a PDF that kit.yaml pins and names as `shell` of an output: the
  header masks, every row with cells (label and masks, in order within a
  run, each cell in its column where the shell's fullest rows have one cell
  per column), sections and rows without cells against a text or a
  placeholder, every row of the shell shown, every heading of the shell in
  its own words shown. The CSR parser of real-4 can take the same approach
  for the CSR's shells.
- Layout spec v0 has `columns.within` (columns per group; the group is the
  spanner, the count under the headers stands in its first column) and the
  block kind `by_groups` (two row groupings with defined groups: the first
  the section, the second a row without cells; analyses side by side with
  `within`, one after the other under their `heading` without it; `skip`
  groups an analysis has no rows for). A part of an analyses block names
  only an analysis its row is computed from; an analysis stands in one block
  of the body; a cell shows only analyses the reference lists for the
  output.
- `graph.check_cells(folder, grids, events)` holds every computes and reads
  edge of a cell's path and coverage.json's reads against the ARS file;
  `build.trace` gives it the events. gen's P3 calls it without events, as
  before.
- `results`: `between_equal_values` and `same_under_every` ask that the n,
  the minimum and the maximum of the cell are reproduced. `formats` has a
  second proof kind, `half_in_floating_error` (class `rule_choice`: our value
  rounded to 12 significant digits first gives the reference's text).
- `render.projection_problems` reads a page back as a table and allows
  only the elements and attributes the renderer writes; `colspan` only on a
  spanner of the header, a section heading and a footnote (each the whole
  table wide). `viewer.check.page_problems` allows only the elements and
  attributes page.py writes (`ELEMENTS`, `ATTRIBUTES`): no style attribute,
  no backslash in the style sheet. A new element or attribute of either
  writer goes into its list (ADR-003, point 16).
- The gate real-3 (`gates.GATES["real-3"]`): the checks of real-3a with
  "trace of the grids", "recompute", "review" and "decisions", and D13 and
  D14. `gates.PILOT_GRIDS` holds the five outputs (an output added there
  changes the gates real-3, real-3a, real-5a and issue-31 together);
  `REAL2_METHOD_TESTS` requires `fisher-limit`.
- The review page with five outputs is about 5.6 MB (3,815 printed numbers
  of the example, 213 of the CSR tables).
- On this machine the shared lock is the slow part: a clean-clone gate takes
  about 15 minutes once it has the lock, and other sessions' gates (gen-1a
  with CORE, clean-clone gates) can hold it for half an hour.

## Handed over by issue #31

- `specfirst view <kit> [--build DIR] [--p4 FILE]` writes the review page of a built kit,
  build/kits/<kit>/viewer/index.html (`specfirst.viewer`: model, page, check, command;
  ADR-022). It reads the build, the kit's decision records, the catalog and house of
  kit.yaml's `standard`, the recomputation of issue #29 and, with `--p4`, a P4 matrix. The
  page has no script; a panel opens by its anchor (`:target`, `:has(:target)`).
- The grids of CDISC's example now include the demographics (Out14-1-1) and the table by
  organ class and term (Out14-3-2-1): the extra cells of a groups block, the block kind
  `terms` and the spanner of an extra column (ADR-003, amendment of issue #31).
  `gates.PILOT_GRIDS` holds the three outputs with their counts; a new output there changes
  the gates real-3a, real-5a and issue-31 together. D7 and D8 plant in the AE summary
  (`SUMMARY_OUTPUT`).
- gold/exceptions.yaml has a section `formats` (a difference of display only, proof
  `not_its_own_pattern`); one entry, the Fisher p-value of 1 shown "1".
- The page references of an ARS file become judged, imported `cites` edges from analyses to
  SAP pages (`graph.add_citations`), or to the SAP as a whole where a reference gives no
  page; a kit names an ARS reference document in a document's `cited_as`.
- A panel shows the records of the analysis and those of every column of its derivation
  chain; the acceptance reads the page back (the SDTM columns, citations, decision blocks
  and sheet rows drawn), and `specfirst view` and the gate count what the review could not
  read.
- kits/cdiscpilot01/gold/decisions/safety.jsonl: 49 records of the demographics and AE
  tables over catalog@2 / open-default@2 (44 of catalog entries, 5 custom). std-2 (PLAN.md
  13.4) takes this file over, extends it to the whole pilot and adds its check by result
  (the compiled fragment leaves the ADaM unchanged); the decisions check of #31 holds the
  records for their form, binds and quotes only, and nothing claims std-2's check (the
  owner's answer of 2026-11-21). The records were written by a reading of the SAP (its
  text and its mock tables, section 13.2, which state what they show, masks included: the
  owner's answer of 2026-11-22), the Define-XML and the build; a record's value is the
  build's, its status says where it comes from (stated, default, conflict, asked). They
  were written by a script outside the repository; a change is a new reading, held again by
  the decisions check and tests/unit/test_safety_records.py.
- The kit format: `build.decisions` is a file or a list; kit.yaml has `standard: {catalog,
  house}`. `kit.decisions` is a tuple of files.
- The decisions check (`specfirst.machine.decisions`) takes catalog IDs when the kit names a
  standard (`catalog_problems`), binds to built ADaM columns and ARS outputs, and checks
  every quote of a document of the kit or of the house standard (`kit_quotes`; doc
  `house` is the house's STANDARD.md). Citations of other sources (the owner's answers, doc
  `answers`) are counted, not checked.
- P4 on the page (after catalog-2c merged): `specfirst view --p4 FILE` reads the matrix of
  `specfirst gen separate cdiscpilot01 --out FILE` (the house vector over catalog@2 /
  open-default@2; about 22 minutes on four processors; report only, no gate runs it). A
  class holds at the value it was found at (the matrix's `value`): a record with another
  value is "not tested", and its panel and sheet line name what the run tried. A class drawn
  names the run's vector (every other decision at the house's value, not the kit's), and
  `no_alternative` is drawn "not tested" (review pass 3, P3-F1 and P3-F2). On the pilot:
  21 records have a decision of the matrix, 14 at its value. A P4 run on the kit's own
  values needs a vector of the kit's records in gen/separate.py (not done; gen's file).

For the owner, from issue #31 (none blocks; docs/reports/issue-31.md has each):

- Seventeen records are `conflict`: a kit document says other than the build (the build
  follows CDISC's example or Pilot 7's specifications):
  - of the modules: the start of treatment (Define-XML: SV visit 3; the build: the first
    exposure), AE start-date imputation (SAP: conservative; Define-XML and the build: day
    01), treatment emergence (the SAP's two more criteria of worsening and recurrence), the
    baseline height and weight (SAP and Define-XML: Visit 1 and Visit 3; the build: the
    first height by visit, the weight flagged VSBLFL);
  - of the demographics: its population (Template 3: intent-to-treat; the build: safety),
    the total column, the rows, the statistics, the two age groups (the SAP: three), the
    decimals of the minimum and maximum (Template 3: one), the percents (Template 3: none;
    the build: one decimal), the p-values (Template 3: three decimals; the build: four);
  - of the AE summary: the table itself (the SAP's list of tables, 13.1.1, has none) and
    its row of AEs leading to discontinuation (SAP 11.4: no formal summary of them);
  - of the table by organ class and term: the events (Template 13: n (%) and total events;
    the build: subjects), the percents (Template 13: none), the p-values (Template 13:
    three decimals).
- Two records are `asked`, class `gold_quirk`: CDISC's example does it and no document of
  the kit says so (exposure-date imputation, the related causalities).
- Every judged edge awaits approval (Q4); recording approvals is the edit loop of PLAN 7.6.

## Handed over by issue #29

- `specfirst recompute <kit> [--build DIR] [--export DIR]` writes, from a
  build of the kit, one standalone script per analysis of its reporting
  events into build/recompute/<kit>/bundle/ (with plan.json, manifest.json,
  the gold ARD rows, adam_csv.py, compare.py, run_all.sh and README.txt; no
  study data), runs each script sealed on copies of the reference ADaM, and
  writes build/recompute/<kit>/run/ (outputs, logs, report.json,
  report.txt, checks.json). ADR-021 has the design.
- A script is written by a template per registry method: Python
  (`specfirst.recompute.pywrite`) for count, percent, continuous summary,
  chi-square and one-way ANOVA; R (`rwrite`) for Fisher, CMH, ANCOVA and
  the mixed model. An analysis whose method or shape no template covers is
  `not covered`, with the reason: a new registry method, a new kind of
  grouping or a new comparator needs a template first. The templates cite
  registry statements by number (`common.statement` finds an option's
  statement by its first words): add statements at the end, as before.
- The generator reads the ARS, kit.yaml, the decision records and
  registry.json as plain data, with its own reading of the rules of
  standard/methods/README.md it needs (B1 to B3, I3 to I5, I8 to I10, I12
  to I19; `specfirst.recompute.reading` and the writers). Of specfirst it
  imports only `specfirst.recompute`, `kit`, `paths` and `machine.canonical`
  (`static.GENERATOR_IMPORTS`; a unit test holds it).
- The static check (`specfirst.recompute.static`) holds the scripts to
  allow-lists (Python imports, builtins and attributes; R calls) and to one
  form of a read (`adam / "<d>.parquet"`, `file.path(adam, "<d>.csv")`): a
  template that needs another function, attribute or form of a read needs
  it added there, and a reason. seal.py's audit hook refuses every import
  of specfirst or yamaa and every open by Python in the checkout and the
  build, so a script writes its output in its own folder and run.py copies
  it out. Neither check is a proof (ADR-021, decision 5, says what they do
  not hold).
- The gate issue-29 holds the pilot at 69 analyses
  (`gates.RECOMPUTE_ANALYSES`): an analysis added to a reporting event of
  the kit changes that number. tests/recompute plants three breaks of the
  engine and the checks' own defects (RC1 to RC6).

## Handed over by real-5b

- The mixed model for repeated measures is R only (`model.mmrm.lsmeans`,
  `.pairwise`; mmrm 0.3.19 with nlminb, emmeans); its vectors come from a
  second optimization, tests/methods/oracle_mmrm.py, held to 1e-6. CMH is
  Python and R (`test.cmh`, rule I12d; `strata` are columns, the first test
  with a columns option).
- A second proof kind, `other_build` (csr.py): another build of the cell,
  held to "that alternative": an other analysis differs from the cell's
  only in its naming and in the options its decisions set
  (`decisions.PARAMETERS`), and never in an option whose values are
  columns (`ars.MODEL_TERMS`; K1, the owner's answer of 2026-11-20); an
  other pattern changes only the mask; an
  other template is a cell template of the layout (parts as {name}) and
  adds no text; every decision an entry names binds an analysis of the
  cell or its method; `decision` may be a list. `display.pattern.signed` is
  a display rule of its own: display.pattern and the other entries the
  read track's slice reaches must not change (ADR-017).
- Layout spec v0 has extra columns, statistics-row `extra` cells and the
  block kind `groups` (amendment of real-5b to ADR-003). The CSR parser
  reads a column without a count, the header of the row labels, a line of
  two labels and "Note:" as a footnote.
- The check `decisions` holds the last visit of the model records against
  `custom:eff-mmrm-visit` (`decisions.LAST_VISIT`; G2, the owner's answer
  of 2026-11-20). It needs the built ADaM data: `build.decision_checks`
  hands it the Python engines, and without them the record is a problem.
- The gate real-5b holds the hint of E22 (`E22 hint`) and the engines' CMH
  p-values (`CMH`); the gate real-5a counts its own three tables
  (`gates.EFFICACY_GRIDS`), real-5b its two (`REAL5B_GRIDS`).

## Handed over by real-5a

- Model-based methods are kind `model`, R only (ADR-015):
  `model.ancova.lsmeans`, `.pairwise`, `.dose_response` in
  standard/methods/, R in r/specfirstr/R/models.R (stats::lm, emmeans,
  car). An analysis names its terms in `programmingCode` (`factors`,
  `covariates`, `reference`; `ars.reads` role `model`); rules I16 to I19 of
  standard/methods/README.md. The gold ARD takes the R engine's rows. Their
  vectors' expected values come from tests/methods/oracle_models.py (exact
  fractions), not from R.
- A CSR table is a reference grid: `specfirst.machine.csr` parses the page
  with poppler's pdftotext into build/csr/<kit>/ on every check, never into
  the cache or git; an output names it as `reference: {csr, page, table}`
  in kit.yaml. A cell that differs needs one entry in the `cells` section
  of gold/exceptions.yaml (proof `other_pattern` exists).
- Layout spec v0 has a block kind `statistics` (a row per statistic,
  `columns` for comparisons); pages show section headings (the amendment
  of ADR-003).
- Decision records of the pilot are in kits/cdiscpilot01/gold/decisions/
  (`build.decisions` in kit.yaml); the gate check `decisions` holds the
  options they set against the reporting event.
- The gates real-2 and real-3a count the ARS example's result set only
  (`gates.PILOT_EXAMPLE`).
- A change of standard/methods/ changes every generated kit.yaml
  (`registry_sha256`) and every reader task folder, and makes read-2a's
  check "arm R, kept dry run" fail until the run is made again (CLAUDE.md,
  Gotchas).

## Handed over by the fix of issue #27

- `specfirst.gen.gold.resolve_groupings` lists the groups of a data-driven
  grouping only when its dataset is ADSL (it subdivides the subject
  population). A data-driven grouping on another dataset (ADAE.AESOC,
  ADAE.AEDECOD) stays data-driven, and the engines give the combinations
  that occur (rules I9, I10), each with every listed arm. This is how
  CDISC's example "Common Safety Displays" models the table, and why
  ADR-011 chose it over nesting in the ARS file or a grouping on the pair:
  the ARS model has neither a nested nor a dependent grouping.
- `tests/unit/test_soc_pt_pairs.py` is the vector of the issue (two sizes,
  invented data): counts, the total column, the organ classes, and the R
  engine on the same event (rule R11).
- For real-4 (review of the fix, F4): the rule is a dataset name. A
  grouping of records whose categories a table shows in full (severity or
  relationship as rows or columns) gets no result for a category without a
  record, so its template gives it defined groups, as CDISC's examples do
  for every grouping but organ class and term; or real-4 widens the rule.
  The vector covers the scorer's build and no analysis of event counts.
- ADR-007's item 1 for the owner (decision 1 or a change of rule I9) is
  still open; whichever stays has to keep the pairs that occur for
  groupings of records.

## Handed over by real-3a

- `specfirst build cdiscpilot01` now also writes, per output the kit lists:
  `gold/grid/<output>.json` (the grid), `gold/grid/<output>.shell.json` (its
  mock shell) and a page for each in `gold/out/`. The graph gets the cells,
  the ARD rows they show and their analyses (`shows`, `computes`, `reads`).
  `specfirst check cdiscpilot01` adds the check of the grids, and its trace
  part walks every cell to SDTM columns.
- A layout is a YAML file of our own, layout spec v0: every key is described
  in the docstring of `specfirst.machine.layout`; ADR-003 has the reasons.
  What the ARS file holds is taken from it (titles, footnotes, labels, group
  names, result patterns) unless the layout says otherwise.
- A cell ID is `cell:<output>/r<n>/c<n>`; the node of an analysis is
  `ars:<analysis ID>`. A count under a column header is a cell of the row
  with the section `@header`.
- `grid.compare_reference` is P2 for grid text. It needs the classes of the
  results (`results.judge_entries`), so a result that differs must be
  classified first.
- `display.pattern` is the registry entry for a result pattern; a new
  display rule is added as real-2 describes for a method.
- A new check of a graph layer needs a test against what executes
  (lesson 16): tests/defects D8 holds `shows` against the grid builder and
  `reads` against the engine. A static walk cannot see an edge that was
  never recorded.
- A reference can only show what it holds (lesson 29): sort a planted
  defect that passes by what the reference could have shown.
- Gates of a commit are run in a clone (lesson 28). On this machine a clone
  on the Linux file system runs the gate of real-3a in about 5 minutes; the
  worktree on the Windows drive takes several times as long.
- The Linux virtual machine is shared by the sessions of all tracks. On
  2026-11-17 it ran out of memory with three test runs at once, and the
  instance was terminated again and again until WSL was restarted. One
  heavy run at a time: `flock /run/lock/specfirst-heavy.lock <command>`
  around a gate, a test suite or a build, and at most four worker
  processes. A session never restarts WSL itself and never stops a process
  there by a name pattern: other sessions run in the same machine.
- That a pinned source lacks a file is a claim to be run (lesson 31): list
  the folder of the pin and record the output.

## For other tracks

- Every track with a delivered reference (issues #43 and #39): a text of an
  output is compared under `standard/accepted@<n>/`; a kit names the
  version under `standard.accepted` and may name only a frozen one. The
  sign-off roles are `owner`, `clinical-sme` (written as ADR-029 writes its
  decision-review role) and `reviewer`.
- catalog-4: `arm_code_vs_name` takes its arm map (code, name) as the
  argument `arms` of `csr.compare`; wiring `design.arms` of kit.yaml into
  `build.csr_against` is one line once part 4c has put the record into the
  pilot's kit.yaml (BACKLOG `i43.arm-map`).
- score: elements behind a `method_not_in_registry` are `no_gold` and are
  counted apart (PLAN.md 4.8); no kit has one yet.
- std-2: ADR-003 has a table "from layout draft 0 to version 0" for the four
  house layout templates. A compiled ARS file has no result pattern, so a
  compiled layout names a pattern for every part; a data-driven treatment
  grouping needs `columns.values` in the order the decision gives, and a
  mock shell cannot be built without it.
- gen-2a, read-1a: `grid.build(event, layout, rows)` gives the grid of one
  output from an indexed reporting event, a layout and the ARD rows by ID;
  `grid.shell` gives the mock shell without rows. The two axes and the cell
  texts of a grid are what section 9.2 scores as structure and values. The
  builder shows an analysis whose only grouping is the column grouping; the
  compiled adverse event summary fits that (one analysis per row, the
  treatment grouping, and `An_AESUM_N` for the header). One limit, found by
  the review of real-3a (F2): with a data-driven treatment grouping, an arm
  without a record of an analysis has no ARD row, and the builder stops
  with `GridError`. Until that is decided, a compiled summary builds only
  when every arm has a record in every row it shows.
- std: the ARS file compiled from the base decision vector of std-1 (44
  analyses) has no problem for `specfirst.machine.ars.index` and binds
  completely: `Mth_Count` and `Mth_ContSumm` by their description
  `Method registry: <id>` (rule B2), `Mth_CatSumm` by the names of its
  operations (rule B3), and `quantile_definition` from `programmingCode`
  with the context `specfirst method registry`. A test's method is bound
  by its description too (rule B2).
  Registry v0 has no `count.records`: `Mth_EventCount` cannot run until an
  entry exists. Data-driven treatment groupings work, for descriptive
  results and for tests. The engines have not been run on the tiny study.
- Every track: a condition value in an ARS file must be text, and a number
  in it is written as in JSON (rule I3); `ars.index` reports any other.
- gen, read: a kit with a reporting event names it under `results` in
  kit.yaml (ADR-002, decision 5), and the outputs to build under its
  `outputs` (ADR-003, decision 7); the engines read the ADaM datasets of the
  build.

## Handed over by real-2

- `specfirst build cdiscpilot01` writes, per reporting event of the kit:
  `gold/ard/<id>.jsonl` (the Python engine: the gold ARD),
  `gold/ard/<id>.r.jsonl` (the R engine) and `gold/ars/<id>.json` (the ARS
  file with our results as raw values). The build needs R.
  `specfirst check cdiscpilot01` adds P2 for results and rule R11.
- An ARD row is identified by `id`:
  `ard:<analysis>/<operation>/<one part per grouping>`.
  standard/methods/README.md has the format, the rules I1 to I15 an analysis
  is run by, and the rules B1 to B3 that bind an ARS operation to the
  registry.
- `specfirst.machine.ars.reads(event, analysis_id, subject_key)` gives what
  an analysis reads, by role (variable, set, subset, grouping, key): the
  `reads` edges of section 4.2. The example reads 23 columns of ADSL, ADAE
  and ADVS (E5).
- A new method: an entry in standard/methods/ with numbered semantics,
  vectors in tests/methods/ (and `oracle.py` if it can be computed
  exactly), a function in `specfirst/machine/methods.py` and one in
  r/specfirstr/R/methods.R, a branch in both engines, then
  `specfirst methods --write`. Add statements of semantics at the end:
  vectors cite them by number. A display rule has a Python function only.
- A new reference with results: its differences go to the kit's
  gold/exceptions.yaml, each with a proof kind that
  `specfirst.machine.results` checks. A proof kind that is missing is added
  there, with a planted defect in tests/unit/test_results.py and, on the
  real entries, in tests/defects (D6).
- A planted defect that passes is not yet a hole: tests/defects D4 sorts
  such cases by what the defect changed (lesson 24). Do the same before
  trusting or blaming a checker.

## Handed over by real-1

- `specfirst build cdiscpilot01` writes the 10 ADaM datasets as canonical
  Parquet into build/kits/cdiscpilot01/gold/data/adam/; the result engines
  read them from there, not from the fetch cache. `specfirst check
  cdiscpilot01` proves they equal the reference.
- `specfirst.machine.canonical` has the writers for JSON, JSONL and
  Parquet; every built file goes through it (P1).
- The graph is in gold/graph/ (nodes.jsonl, edges.jsonl, coverage.json).
  ADaM node IDs are `adam:<DATASET>.<COLUMN>`.
- A new work package adds its gate to `GATES` in src/specfirst/gates.py and
  its cache-dependent tests under tests/ with the marker `evidence`.
- Reading or importing anything from the fetch cache must leave it
  untouched (lesson 13): the gate verifies the cache again at its end.
- Code taken over from a cached source, even retyped, goes into
  third_party/SOURCES.md with its license (lessons 12 and 14); the test
  A5-adapted of tests/pilot looks for what was not recorded, in Python and
  in R files.
- A static check of the graph cannot see a reference the analysis missed.
  tests/pilot A4-unread tests the pilot graph against the engine; a new
  graph layer needs a check of that kind (lesson 16).
