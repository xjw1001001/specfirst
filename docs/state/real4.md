# Track real4

Result: work package real-4 of PLAN.md section 13.3, the 16 descriptive
CSR tables of CDISCPILOT01 (delivery D1, node N2): each built from specs by
both engines, every printed cell equal to the CSR or with one classified
difference and its proof, every cell traced. Worktree
`D:/trial_work/specfirst-real4`, branch `track/real4`, cut from `main`
`da974f5`. Report: docs/reports/real-4.md.

## Passed

- The gate real-4 and the 39 others of the package end, each on a clean
  clone (2026-12-21 and 2026-12-22): 12 on `53edd58f`, 7 on `56a60487`,
  21 on `9d300b97` (report, "The package end: 40 gates on clean clones").
  On main since 2026-12-22: `f8482cf0` merges `9d300b97`, `b3cb91f2`
  brings the SME points, F7, F10 and the owner's decision on I1.

## Open

- Step 1, the inventory (2026-12-09): written as "Plan: the inventory" in
  docs/reports/real-4.md. In short:
  - None of the 16 tables is an output of the pilot kit. The kit builds
    five outputs of CDISC's ARS example and five D2 tables (14-3.01,
    14-3.03, 14-3.05, 14-3.11, 14-3.13). E24 (14-2.01, 244 cells) and E25
    (14-5.01, 1,175 cells) are spikes, not machine builds.
  - 89 CSR pages: 1, 1, 1, 3, 1, 1, 16, 1, 15, 2, 2, 33, 5, 4, 1, 2 for
    14-1.01 to 14-7.04 in the order of appendix D.
  - Methods: every statistical method is in the registry (count, percent,
    continuous summary, chi-square, ANOVA, exact Fisher for any r x c).
    New: `count.records` (the events of 14-5.01 and 14-5.02; the house
    names it, the registry lacks it), a p-value display entry (a bound
    above 0.99, a flag below 0.15, trailing and leading zeros, rounding
    twice: E25) and a truncation entry (E25). None before the session
    methods (issue #32) has merged.
  - Layout kinds: the total column, the threshold, the sorts by frequency,
    the zero cell and the lower bound of a p-value exist since std-2c (the
    list under "Next" in docs/state/real.md is out of date). New: K1
    statistics as columns, K2 rows per parameter and visit with
    statistics in columns within arms, K3 column sets by analysis set, K4
    levels of the stub, K5 extra cells on chosen rows, K6 `within` with
    groups and a total row, K7 rows only where a category occurs, K8 the
    count inside a spanner, K9 two datasets in one output.
  - The parser needs P1 to P10 beyond refcheck's format 1, above all
    tables over several pages (P1), cells joined by one blank (P2),
    wrapped labels (P4), headers of several lines (P5) and stub columns
    (P6); the five efficacy grids must stay byte for byte.
  - E28: 14-7.04 from SDTM CM (in the kit) through a spec of our own;
    14-6.03 needs a definition from the SAP, a spec of our own, and may
    move to D2 (PLAN.md section 15). PHUSE (`phuse`, `398a6d3`) and
    Atorus (`atorus`, `fc8d658`) are pinned sources: their copies and
    programs are hints, read from the fetch cache through specfirst's own
    fetch and readers, never written there by hand; the CSR is the only
    reference.
  - refcheck's parser (`319dcae`), run in a scratch copy on the 89 pages:
    8 parse complete, 81 fail in the header (no line of counts 26, a count
    inside a spanner 37, a line of sub-labels 16, a typing error 1, stub
    columns 1).
- Step 2, the fan-out: agreed by the base session on 2026-12-09 (report,
  "The base session's answers"). Four parts: real-4a ADSL (14-1.01,
  14-1.02, 14-1.03, 14-2.01, 14-4.01), real-4b class and term (14-5.01,
  14-5.02, 14-7.04), real-4c statistics by visit (14-3.10, 14-7.01 to
  14-7.03), real-4d laboratory (14-6.01 to 14-6.04; a split decided when
  it is about to start). This session owns every shared file and builds
  the shared pieces first; the base session makes the parts' worktrees
  from `track/real4` and starts them: real-4a and real-4b when shared
  piece 2 is pushed (this session tells it), real-4c when its layout
  kinds are in, real-4d last. One fresh-context review per part before it
  merges into `track/real4` (it signs the part's parsed grids against the
  page images, and its exceptions), and one final review of real-4 before
  main.
- Refcheck (ADR-032) is on main as `f4086c6`, merged here as `f9a5189`
  (2026-12-13; with ops' `40d4b1d`, catalog-4, exam). The amendment of
  ADR-044 after refcheck is approved (2026-12-13) and written; item 3 is
  the cell proof `as_printed` for the line of counts, an amendment of
  ADR-032 by real-4, to build with piece 1: tests first, planted cases
  digits that differ, a value mark added, dropped or changed, the same
  numbers in another order, the same texts in a body cell; counted apart
  by proof in the check's line. Item 2 asks for a unit test that the five
  efficacy grids' canonical JSON hashes are unchanged under the new
  parser.
- Shared piece 2 built before piece 1 (report, "Shared piece 2"):
  exceptions a list (gold/exceptions/csr-real-4a.yaml to 4d.yaml, empty),
  specfirst.machine.kitexceptions, refcheck's gates held to `gates.TEXTS`
  (item 5, with planted tests on both sides), the gate `real-4` with
  `REAL4_TABLES` and `REAL4_COUNTS` (pinned at integration). Not done: the
  CLAUDE.md sentence on the kit folder (the permission rules refused the
  edit; for the owner). Pushed as `95aebf5` with the amendments after
  refcheck (full make test: 3704 passed); the base session was told.
- Shared piece 2b, `build.own_project` (report, "Shared piece 2b"):
  kit.yaml names `{project: gold/adam/project.yaml, specs: [...]}`; the
  build runs it after the pinned project, its inputs the kit's SDTM and the
  first project's datasets by file name; build.json `own_datasets`; P2
  "no reference". cdiscpilot01 names none yet: real-4b adds the block with
  its first spec (ADCM-like, 14-7.04), real-4d appends its own to the same
  project and list (a likely merge conflict of two lines: keep both).
  `recompute` runs on the reference ADaM: an analysis of a dataset of our
  own is for the part to settle there.
- Main `65f7022` (exam) merged here as `c53d633` (2026-12-13; report,
  "The merge of main 65f7022"): full `make test` 3726 passed and 14
  errors, all of tests/unit/test_units.py from one copy to /tmp that ran
  out of memory while four clean-clone gates ran beside it; the module
  alone passes (14 passed). Pushed with 2b and the proof `as_printed`. The
  base session does not count it as a pass: the full suite ran again on
  `a049401`, which holds it and piece 1, and passed (3923 passed).
- Methods (issue #32) merged to main as `8ee14f0`; main merged here as
  `1c50d36` (2026-12-09). Shared piece 4 of the report, the three registry
  entries of ADR-044 decision 7, is built (report, "Shared piece 4"):
  `count.records` (Python, R, vectors, the recompute template),
  `display.pvalue` and `display.truncate` (Python, vectors), with the keys
  of the layout that carry their texts and numbers (`above`, `flag`,
  `trailing_zeros`, `rounding_steps` on a part; `truncate` on a level of a
  terms block) and real-4's amendment of ADR-003. No `leading_zero`
  option: a bound's text is written in the layout as printed (approved by
  the base session on 2026-12-11; a dated note under ADR-044 decision 7).
  read-2a's check "arm R" passes on it; read-2b reports the machine hash as
  `not current` (report). Pushed as `cf47e7c` and after.
  `count.records` binds the house's `Mth_EventCount`: the value
  `subjects_and_events` of `tfl.ae.socpt.counts`, which no build could make
  before, now builds (std-2d's matrix, std-3's random edits; report).

- ADR-044, approved by the base session for the owner on 2026-12-09
  (decisions 1 to 7; decisions 3 and 5 listed for the owner's reading):
  the parts and their reviews; references over several pages, with grids
  of format 1 kept byte for byte; how an ambiguous page is read (a closed,
  tested `reading`, never our layout); stub levels in grid schema 0; specs
  of our own under `gold/adam/` (`build.own_project`); exceptions by part
  (`build.exceptions` a list, one entry per thing); `count.records`,
  `display.pvalue`, `display.truncate` after methods. Its consequences for
  later: `count.records` moves the `machine` hash (the base session
  orders the merges with rounds and exam); the kit-folder sentence of
  CLAUDE.md names `gold/adam/` and `gold/exceptions/` (changed in place,
  CLAUDE.md stays under 60 lines). CHANGELOG.md lists ADR-044 from
  2026-12-11, not only at the merge into main: `python -m specfirst.release
  check`, which the base session asks for before every push, fails on a
  decision record the changelog does not list.

## Next

- The layout kinds go into an amendment of real-4 to ADR-003 as each is
  built.
- SME points of real-4 are numbered from SME-100 (the base session,
  2026-12-09: SME-85 to SME-99 are taken or held by other tracks). More
  than ten: ask the base session for a block before committing. Each point
  goes to the base session once its commit is public: the question, where,
  the options, the recommendation, the current state and the numbers.
- Piece 1 begun: tests/unit/test_csr_efficacy_grids.py (the five efficacy
  grids' hashes under the checkout's parser, item 2) and the cell proof
  `as_printed` (ADR-032's amendment; its bullet corrected to read marks
  and punctuation as `accepted` does) are in (report, "Piece 1, first
  steps").
- Piece 1, the wide reader, is in (report, "Piece 1: the wide reader";
  ADR-044's amendment of 2026-12-13 (2), approved by the base session with
  four edits). A reference of one `page` without a `reading` is read by
  refcheck's parse (format 1, byte for byte: the five efficacy pages,
  14-1.01, 14-1.02, 14-4.01); `pages: [first, last]` or a `reading`
  (`reading: {}` on one page) goes to the wide reader (format 2), which
  reads poppler's word boxes (`pdftotext -bbox`) under fixed tolerances
  and reads all 86 pages of the other 13 tables whole; a table over pages
  must number every page. The readings by table are in
  tests/unit/test_csr_wide_pages.py. The five records were re-pinned with
  the grid unchanged. Open in piece 1: `csr.compare` reads a format 2
  grid's columns and lines but not yet its spanners (the layout kinds
  compose a column's label with its spanner's); a wrapped row label is a
  line without cells, as printed. Main `27580f6` (read-3a) is merged as
  `a049401` (lessons.md: piece 1's row renumbered 224); the full `make
  test` on it passes, 3923 passed (report, "The merge of main 27580f6 and
  the full make test"). Main `57442fe` (exam-testonly and catalog-4c) is
  merged as `9629481` (kit.py: `Kit(...)` passes both sides' keys;
  lessons.md: piece 1's row renumbered 226); the full `make test` on it
  passes, 3983 passed (report, "The merge of main 57442fe"). Main
  `57442fe` failed the check "pilot tests" (A5-adapted) of the gates that
  run tests/pilot (read-3a's lines in harness/api.py); its fix `ce837e9`
  came with main `27b8869` (gen-1b and gen-2c), merged as `a9710a4`
  (report, "The merge of main 27b8869"): main's `count.records` taken
  whole (the same meaning as real-4's), real-4's tests of its use in
  tests/unit/test_count_records_house.py, the registry and
  env/engines.json written again, lessons.md: piece 1's row renumbered
  232; lesson 231's check of A5 passes on the merge, and the full `make
  test` on it passes, 4411 passed. The gate real-4 runs no
  tests/pilot. Piece 3, the
  layout kinds, in the order the parts need them: K5 (a groups block's
  `lead` row and `extra_rows`) and the first part of K4 (`csr.compare`
  joins a section heading and its first row on one CSR line) are built
  (report, "Piece 3: K5 and the first part of K4"; ADR-003, the
  amendment of real-4, points 4 and 5); then, for 14-1.03, the first
  part of K6 (a groups block under columns.within: `analyses` by item,
  `total_row`), K8 (`csr.compare` reads the reader's spanners and their
  counts) and the second part of K4 (no key: one defined group per
  site, its condition on both fields; report, "Piece 3: K6, K8 and the
  second part of K4"; points 6 to 8); the full `make test` on
  `91a8562`, which holds both, passes, 4052 passed. For real-4a: 14-1.03's
  population line against three analysis sets is the part's to settle.
  Then the second half of K6 (no key: a part of the same records), K5 for
  14-5.0x (an analysis's own extra cells), K1 (`columns.statistics`,
  `group_rows`) and the third part of K4 (one to four row groupings, a
  cell placed `at` a level, `only`; in the comparison the columns printed
  in the stub, `stacked` and `continued`) are built (report, "Piece 3:
  K6's second half, K5 for 14-5.0x, K1 and K4's third part"; points 9 to
  11), and the full `make test` on `76e0883` passes, 4473 passed: the
  kinds of real-4c are in. Then K3 (14-4.01: `columns.sets`, each set's
  columns showing the twins of the analyses by the set's suffix; the wide
  reader reads the labels under a set's rule or on a header without rules,
  the reading `{"stub": 0}` for 14-4.01, and a heading that ends in a
  colon and a footnote broken at a hyphen too (14-1.01, 14-1.02, 14-2.01);
  the five records re-pinned with their grids unchanged; report, "Piece 3:
  K3, column sets, and three rules of the reader"; point 12). S3: an
  other_build shows parts by display.pvalue (`pvalue`), and statement 7
  rounds a number below the smallest shown once (report, "Piece 3: S3,
  display.pvalue in an other_build proof, and statement 7"). S2: a `rows`
  section, proof other_order, compares the rows in the order of another
  sort of the terms blocks (report, "Piece 3: S2, rows in another order").
  S4: the texts proof `quoted` holds a footnote without a fact that stands
  on a page of a document of the kit, read from the build (report, "Piece
  3: S4, footnotes worded as the documents word them"). Main `cbe417c`
  (spike-csr and #37) is merged as `e352939` without a conflict, and the
  full `make test` on it passes, 4630 passed (report, "The merge of main
  cbe417c"). S5 and S6: quoted also holds when the only marks that differ
  are relation words one footnote lacks, with no number, and reads the
  page folded as typeset; the proof display_flag holds a footnote that is
  ours and a last sentence on the flag of a cell entry's other_build; the
  judge refuses a proof kind it does not know (report, "Piece 3: S5 and
  S6, two more proofs of a footnote"). K2, K7 and K9: a group_rows block
  under columns.within, each item's cell `{analysis, cell, parts}`, a
  `lead` row above the rows of the last grouping, `zero` on a cell with
  its own template, `occurring` (a row only where its count is above 0
  in some column); in the comparison the rule under a section heading
  (`rules`) and a heading row on a line without cells; K9 needs no key
  (report, "Piece 3: K2, K7 and K9, the kinds of the laboratory tables";
  ADR-003, the amendment of real-4, point 13). With them the kinds of
  real-4d are in. Main `eb99e42` (catalog-4c's freeze of version 4) is
  merged as `691c237` and main `3096574` (gen-f8) as `70aa1a5`, each with
  one conflict, docs/lessons.md (this work's row of piece 1 followed
  main's), and the full `make test` on `92682e7`, which holds S5, S6, both
  merges, K2, K7, K9 and real-4a, passes 4756 tests and fails 3, the pins
  of tests/unit/test_kit.py that real-4a's entry changed; with the pins of
  real-4a's entry the file passes (lesson 255; report, "The merges of main
  eb99e42 and 3096574"). real-4a is merged as `92682e7` (its review's pass
  2 "pass"; lessons 248 to 254 now, SME-111 to SME-113), and the check of
  the kit on the merge gives its five grids' lines unchanged (report, "The
  merge of real-4a"); the pins of tests/unit/test_kit.py now hold its
  entry (lesson 255). S7: display_flag also holds a footnote whose flag
  marks nothing on its page, from a cell entry of another output of the
  same decision, when no p-value of the page is due the flag and none is
  printed with it (report, "Piece 3: S7, a footnote whose flag marks
  nothing on its page"; ADR-032, the amendment of 2026-12-15). Main
  `5c7bef6` (gen-f8b) is merged as `230b15e`, with one conflict,
  docs/lessons.md (this work's rows followed main's 234). real-4b is
  merged as `6cbb3d9` (its review's pass 3 signed without conditions;
  lessons 256 to 259 now, SME-114 to SME-116), and the check of the kit on
  the merge gives the lines of all 18 grids unchanged; the full `make
  test` on `6cbb3d9`, which holds S7, both merges and real-4b, passes in
  full, 4825 passed (report, "The merge of main 5c7bef6" and "The merge of
  real-4b and the full make test"). Main `5da260d` (fix-2, read-3b), which
  moved during that run, is merged with one conflict, docs/lessons.md:
  this work's rows follow main's 239 and were then 240 to 252 (report, "The
  merge of main 5da260d"). The counts of the eight tables built so far are
  pinned in `gates.REAL4_COUNTS` (`eb511a5`), and the kit check on the tip
  gives every grid and cell line unchanged; kit.yaml holds empty markers
  for real-4c and real-4d (`5400e6e`). The gate real-4 on a clean clone,
  the final fresh-context review and the merge into main wait until
  real-4c and real-4d are merged here (the base session, 2026-12-16).
  Both started on 2026-12-16 (the base session, for the owner), each in
  its own worktree from `3ba519f`. ADR-044's amendment of 2026-12-16 (E28
  after real-4d) and its PLAN.md edits are `11c5f16`. K10, extra columns
  beside columns.within (S-lab1, for 14-6.02 and 14-6.03): tests
  `88faed2`, code `0ee6007`; the kit check on the tip gives every grid
  and the references unchanged (report, "Piece 3: K10, extra columns
  beside columns.within"; ADR-003, the amendment of real-4, point 14).
  Pushed as `c0da64e`. S-lab2, a cell proof half_in_floating_error for
  one mean of 14-6.01, and the judge's refusal of a proof kind it does
  not know: `32c747b` to `2a29983` (report, "Piece 3: S-lab2, a cell
  proof half_in_floating_error"; ADR-032, the amendment of 2026-12-16 by
  real-4, S-lab2). Pushed as `692854c`. S-lab3, rule R11 near zero for
  summary.continuous, in the build only: tests `378f147`, code `1360e4d`
  (report, "Piece 3: S-lab3, rule R11 near zero for summary.continuous";
  ADR-002, the amendment of 2026-12-16 by real-4). The generator gives no
  counts yet: BACKLOG i32.engine-floor-generator, waits for catalog-4d2.
  Gates on `1360e4d`: gen-2a passes; real-2 fails only on three planted
  cases of tests/defects that predate S-lab3 (D13, D16, D17), to be rerun
  at the package end. Pushed as `a99953d`. The three plants fixed, tests
  only (`c086701`; report, "Piece 3: the planted defects D13, D16 and D17";
  lesson 260): tests/defects passes, 116 passed. real-2 runs again on the
  package's final tip, with the other gates, after the merge of main.
  Pushed as `20bb112`. real-4c merged as `54eeb22` (report, "The merge of
  real-4c"): its lessons are 261 to 267, its SME candidates SME-117 to
  SME-119 and SME-145 (SME-120 in real-4c's report, renumbered because
  gen-2c holds SME-120 on main; base, 2026-12-21); the kit check on the
  merge exits 0 (22 grids, 17 references
  signed off); its four tables' counts are pinned (`759fb35`,
  `b4cdaf1`). Pushed as `8f812ab`. real-4d merged as `ccdf64d` (report,
  "The merge of real-4d"): its lessons are 268 to 273; its end-of-treatment
  reading joins SME-117 beside real-4c's, its other SME candidates are
  SME-121 to SME-129; F7's comment fix in real-4b's three layouts (no lock
  changed: no hash pins our own layouts); the kit check on the merge exits
  0; its four tables' counts are pinned (`1531b65`, `aae1cda`), all 16 now.
  Both parts are merged; pushed as `c4bb552`. E28's cases are recorded
  in the report (section "E28: what the reference ADaM lacks or derives
  otherwise"): all in D1, two specs of our own (ADCM, ADVSEOT).
  tests/defects passes on `c4bb552`: 116 passed (D16 94 pages, D17 21
  records). SME-116's question: no change to the check; BACKLOG
  i43.text-the-csr-lacks waits for an SME's answer (base, 2026-12-20).
  custom:r4c-vs-eot and advseot.yaml now name the meaning the Define-XML
  gives AENTMTFL (text only; every grid's hash unchanged).
  The gate real-4 passes on a clean clone of `c4bb552` as a dry run, 13
  of 13 (5012 unit tests). The final fresh review's first pass: its
  findings fixed tests first, plants `5e90ee24`, fixes `68ce6549` (report,
  "The final review, first pass: the fixes"); the kit re-locked for R1,
  every grid unchanged (references.log.jsonl 57 lines); STRICT
  tests/defects and the unit suite (5101) pass on it. The second pass on
  `ea1996f5` (report, "The final review, second pass"): M and R pass, C
  with C2-1, fixed failing closed (`1d2ad622`, `fa8d2c3a`); the rule-4
  scan of gold's decision records and layouts
  (scripts/real4_rule4_scan.py, evidence): the 13 printed labels the
  comparison holds to the CSR stay (base, 2026-12-20), custom:real4a-sites
  reworded (`1c40b509`). The lead review at `ca4e3875`
  (docs/reports/real-4.review.md, `865755ea`): pass with conditions, I1
  to I5 fixed or ruled (report, "The lead review and its fixes"; base for
  the owner, 2026-12-20): I5 the recomputation keeps the three reporting
  events, 69 analyses, and names real-4's four events, 145 analyses, as
  left out (BACKLOG i29.recompute-real4); I2 the flag tests in invented
  words; I3 and I4 text only; I1 Fn_LB_Pct (Out14-6-02, Out14-6-03) and
  Fn_LB_Shift (Out14-6-04) of csr-real-4d stand in gold as the CSR prints
  them, the one exception to rule 4's line for gold, recorded in BACKLOG
  i43.text-the-csr-lacks; their agreement with the CSR proves nothing
  about the reproduction; the owner has the say before the merge into
  main. The scan reads the whole tree (`--tree`): 230 CSR-only places, 66
  on lines the package added (labels gold prints, their pins, the page
  form, Fn_DEM_1, I1's two), 164 from before it, which change on no track. Next: a
  fresh delta review appended to real-4.review.md; at the package end the
  gate list includes real-3, issue-29, issue-31 and a gate that runs all
  of tests/defects strictly. The delta review (`03cc5057`) passed; its
  notes D1 to D5 are fixed (`07ddf8ae`, `c6f2778b`).
  Main `f5ccd41f` (catalog-4d2) is merged as `28dd692d` (report, "The
  merge of main f5ccd41f"): four conflicts (build.py, test_defects.py,
  BACKLOG.yaml, lessons.md), each keeping both sides; the pilot over
  catalog@4, its records proposed, real-4's 50 among them: D18's pin
  holds the 126 the build lists, by name; every build of the pilot passes
  `--allow-proposed`; this work's lessons are 247 to 276 (276: the
  strict unit suite after a merge); real-4c's SME point on the rows of
  14-3.10 is SME-145 (base, 2026-12-21);
  i32.engine-floor-generator is open. The kit check on the merge: every
  verdict line as before, every grid as before but for the stamp.
  The package end (base, 2026-12-21): every gate on clean clones of one
  tip, catalog-4d2's 38 with real-4 and real-2, two chains; a gate is
  left out only with a reason sent to base first; read-2b's `not
  current` line is reported, not failed; a review fix that changes code
  reruns the gates whose checks run the changed file. Then A5, the final
  fresh review (the merge's hunks and `03cc5057` to the tip, the two
  end-of-treatment readings side by side), "ready".
  Before the push, strictly on `93af9f73`: tests/defects 117 passed (D18
  unchanged at 126); the unit suite 5300 passed and 1 failed. The failure
  was main's guard test of issue #63 against real-4's
  test_count_records_house.py, which still guarded the R engine on
  Rscript alone; it now calls `r_engine.need()` (report, "The strict runs
  before the push"). Pushed as `53edd58f`. The final fresh review at
  `53edd58f` passed with conditions F1 and F2 (report text), met in the
  next commit with the notes it takes (report, "The final review's
  findings"); F6, F7 and F10 go to base. The gates: 40 of 40
  passed on clean clones ("Passed"); this branch is fast-forwarded to
  `9d300b97`, ops-3's commits on `56a60487` (base, 2026-12-22). F6
  stays open (the arm map in the four part tests).
  At a merge of main: env/engines.json is written again (`specfirst
  engines manifest --write`), never merged by hand; lessons added here
  follow main's last; a docs-only merge's light set includes
  tests/unit/test_reviewlist.py.
- The gate real-4 checks at integration, with its output in the report:
  read-2a's "arm R" passes and read-2b's `not current` lines (the machine
  hash) are reported, not failed (the base session, 2026-12-11). The
  reports of std-2d and std-3 are not rewritten: real-4's report carries
  the new numbers. When real-4 lands the base session updates SME-16's
  current state (alternative B, `subjects_and_events`, builds).
- Heavy jobs only under a heavy lock slot, and from 2026-12-11 only
  through the code (the base session): `python -m specfirst.resources hold
  JOB -- CMD`, or `specfirst gate`, `specfirst build` and
  `scripts/clean_clone_gate.sh` by themselves; no `flock` or `taskset` by
  hand on any slot (lesson 127; 155 on main). Until main's `40d4b1d` is
  merged here this checkout's code knows slots 0 and 1 only. No real-4 job
  needs CDISC CORE. `make install` was run here once, under slot 1 (2026-12-09,
  `doctor: ok`).
- From the merge of main at or after `40d4b1d` (ADR-034, second
  amendment; ops, 2026-12-11): slots 2 and 3 are the code's too (slot k on
  processors 4k to 4k+3); take no slot by hand, no `flock` or `taskset`:
  `python -m specfirst.resources hold JOB -- CMD`, or `specfirst gate`,
  `specfirst build`, scripts/clean_clone_gate.sh by themselves. A job of
  that code is stopped with `python -m specfirst.resources cancel JOB
  [--holder]` (this checkout's job of that name only); `specfirst doctor`
  names each slot's holder. That merge brings code (resources.py,
  gates.py): it needs the full `make test`, not the docs-only checks.
- Stop a process only by a pid checked three ways: its `/proc/<pid>/cwd`
  is this checkout or the session's scratch folder, its parent chain leads
  to our own script, and its line in /proc/locks says whether it holds or
  waits. Never a `pkill` or `pgrep -f` pattern, `fuser`, or a command line
  alone.
