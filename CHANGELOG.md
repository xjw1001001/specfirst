# Changelog

Every release of specfirst is recorded here: what was added, the decision
records (ADRs) merged, the versions of the standard frozen, the gates that
passed, and the schema versions that changed.

The form is Keep a Changelog 1.1.0 (https://keepachangelog.com/en/1.1.0/).
Versions follow Semantic Versioning 2.0.0 (https://semver.org/spec/v2.0.0.html):
0.MINOR.PATCH while the project is a prototype, and within 0.x a MINOR step
may change a format. A release is never replaced; a fix is a new release
(docs/decisions/ADR-036.md). `python -m specfirst.release check` holds this
file to git: the decision records of a section are those git added in its
range.

## [Unreleased]

No version has been released yet: this section holds everything since the
first commit.

### Added

- The kit of CDISCPILOT01: ADaM rebuilt from SDTM with public
  specifications, two result engines (Python and R), the grids of the
  safety and efficacy tables that are built so far with their cell-level
  trace, and every difference from a reference classified.
- The whole delivered output compared with the CSR (issues #43 and #39):
  titles, column labels, the population line and footnotes under the
  frozen catalogue of accepted text differences (`accepted@1`), every
  word of a CSR page held to one field of its parsed grid, and a record of
  each reference by hash with append-only sign-offs by role and a class of
  its own for a reference made by a method the registry does not hold.
- The decision catalog, its standard form, the compiler, and the house
  standard `open-default`, in five frozen versions.
- The method registry with numbered semantics and test vectors, the
  model-based methods and the repeated-measures model included; the
  survival methods (the Kaplan-Meier estimate, the log-rank test, the Cox
  model with its ties as an option) and curve data compared as multisets
  per time.
- The study generator for a parallel-group design: SDTM checked with CDISC
  CORE, gold by construction, a twin, probes, and documents in standard and
  natural form. From gen-1b and gen-2c a kit of the scope `m1` carries
  every table family of `catalog@3` (demographics, the summary of adverse
  events, adverse events by organ class and term, vital signs by visit),
  and its twin is held to the probes its decisions list.
- The scorer (reading, build, attribution), the reader harness with its
  isolation checks, run records with the hash of each unit, the input set
  of a run and leak proofs, and a kept dry run. From read-1b and read-1c
  an output's identity (its table family and variant ID), the plan scored
  by recall and precision over variant IDs, and a verdict per part of an
  output (titles, column headers, row labels, cells, footnotes).
- The reader through the public API: answers read back by slot type, a
  cache of answers with a replay that sends nothing, failures recorded and
  never scored, and a cost ledger per round. From read-3a the provenance
  of every run and score line, repeats of fresh runs and their spread
  (`specfirst run repeats`), and ADR-016's cap held for every repeat.
  After its review (K11 to K14), a CLI run whose decisions do not all
  read back, or that used a model with no price, has no score under a
  reason of its own; a run stopped before its record is charged at its
  budget, and the runs of a capped series are made one after another.
  After its third pass (K17 to K22), a CLI run with no result event is
  charged the most it could have cost, a price added later charges a
  run's whole cost, a CLI run whose decisions name a key not asked or a
  key twice has no score, and a run's JSON lines are split at line feeds
  only; the canary scan decodes a JSON file whole as well as line by line,
  and (fourth pass, K23) still finds every hit it found before. After the
  fourth to sixth passes (K28 to K38), a text too deep to decode gives a
  run no score; no reader of a run stops on a text too deep, a number too
  long to convert or a line the keep cannot write (the keep refuses the
  run). A JSON source also gives the canaries of its decoded strings, a
  canary is found as drawn and in its JSON-escaped forms, and a piece is
  no canary when the task gives it with its escapes undone, or gives its
  core, the piece with the JSON quotes and punctuation at its edges taken
  off, when that core holds no quote that no backslash escapes. A piece
  whose core holds one (a key with its value, or parts of two strings),
  a piece cut at a value's opening quote right after a colon, and a
  piece at or inside a string of at most 80 characters (escapes undone)
  that no colon follows are compared raw only, as before read-3a. The
  allow list also holds what a line of out/decisions.jsonl holds of each
  value the catalog offers for a key the task asks (with its unit, as a
  line with sorted keys ends), and of its statement as the catalog
  renders it. So a sentence the task gives is no canary,
  except in the cases named in standard/BACKLOG.yaml (i40.canary-forms),
  each a false alarm that fails closed: for example a text that holds,
  as JSON text, the key of a line of a JSON source and the words the task
  gives after it, as an honest reader's JSON notes may, or a piece that
  starts inside an escape. Tested: on the gate's kit, a line of
  out/decisions.jsonl that json.dumps writes for each alternative of each
  key the task asks, with gold's status and source, its keys with the
  value last, the value first or its keys sorted, gives no hit; on the
  sweep of read-3a (values of 23, 28, 64 and 80 characters, bare or
  quoted in Markdown, YAML or JSON, and two object values in Markdown or
  JSON, at the end of a line, second in a list or alone in a list) a
  leak of a key with its value is found at every offset where main's
  drawing finds it. Known misses: a piece inside a value longer than 80
  characters, or at its opening quote where no colon stands before it
  (after a comma, an `=`, a backslash, a blank or the bar of a table),
  is compared by its core, so such a value whose words the
  task gives is found only through the piece that holds its key or
  starts at its opening quote right after the key's colon.
- Fixes of fix-1 (issues #59, #61, #62, #63): task builds into one tasks
  folder each copy into a folder of their own and put the task in place
  under a lock, and a run holds its task folder to its manifest, its tools
  and out/ right before the reader starts; a run refuses, before it starts,
  a kit that is not the kit its kit.yaml lists or that the canary scan
  cannot read; the catalog checks resolve their temporary folder and both
  sides of a relative reference; the core-lock test skips where there is
  no /proc, and the tests of the R engine skip with the reason where the
  pinned R library does not load (and fail under a gate).
- Review tools: a standalone recomputation script per analysis, the
  calculation-first review page, the check by result,
  `specfirst rebuild --diff`, and the edit loop (`specfirst edit`).
- For the shared machine: floors of free disk and memory for the heavy
  commands, the heavy lock taken by the gate, the build and the
  clean-clone script, and the scan of what a push sends (a pre-push hook
  and a CI job). The heavy lock has four slots, each with its own
  processors, and a run of CDISC CORE holds a lock of its own (the
  amendments of ADR-034). `python -m specfirst.resources cancel JOB`
  stops a job of one's own checkout, and `specfirst doctor` names the
  jobs that wait for a slot by hand. The jobs of the code that wait take
  the slots in the order they came, and doctor lists them in that order
  (the third amendment of ADR-034).
- A gate runs its unit suite in parts at the same time, up to four on the
  processors of its slot (`python -m specfirst.unitparts` by hand): every
  test, each exactly once, or the check fails (the fifth amendment of
  ADR-034).
- For contributors and releases: the contributor guide, issue forms, code
  owners, the security policy, the lesson numbers check, `ci_fetchable`
  for sources, this changelog, and the engine manifest with
  `specfirst engines`.
- The progress page (`specfirst progress`): one row per unit and table
  family with its newest scores, built from committed files and git only,
  readable with scripts off, and its workflow for GitHub Pages. From site-2
  a dashboard: a card per row on a phone, light and dark themes, summary
  tiles, the outputs of the newest rounds by class, filters, and
  progress.json format 2 (ADR-040, amendment of site-2).
- `specfirst kit import DIR --out KIT` (import-1, issue #69, ADR-052): a
  folder with a study's protocol or SAP (PDF or text) and its SDTM (XPT
  version 5, sas7bdat or Dataset-JSON 1.1) becomes a kit of tier E outside
  every checkout: anchored text with the headings of the table of contents,
  one Parquet file per domain, every source by SHA-256, and a draft design
  that nobody confirmed. A reader's task is made of it only with
  `--allow-imported`; what needs gold refuses it. `specfirst build KIT
  --decisions FILE --into DIR` builds its ADaM, results and table.
- Version 4 of the standard as a draft (`catalog@4`, `open-default@4`, not
  frozen; no kit names it): the review state of a decision record,
  provisional house defaults, known ambiguous wording, the subjects of
  ADSL as a decision, design features by definition, and the review list
  (`specfirst status --review`).
- For held-out kits: where each item of the reading notes was learned
  (`standard/provenance/`), the list of dev and test kits read beyond their
  scores (`kits/seen.yaml`), and the exam: seeds encrypted to the owner's
  key (`kits/seeds/`) and a job by hand in a protected environment that
  refuses train, seen and recorded kits, a second sealed exam of a
  freeze and a sealed exam whose code is not that of its freeze tag's
  commit, runs the reader and returns round records, counts only; the
  spread of fresh runs says, for each unit, how many kits of its set are
  seen, and each line of a round record how many of the kits it counted,
  never more (ADR-041, the amendment of 2026-12-12). The job refuses a
  sealed seed while its kits would be written in the test-only stand-in
  of the held-out phrasing family, and any kit whose manifest marks it
  test-only, removing the kits written; only the gate's throwaway seed is
  let through, by a keyword no command line or workflow script reaches
  (ADR-041, the amendment of 2026-12-13).

### Fixed

- A variable the SDTM lacks that SDTMIG v3.4 marks Expected or
  Permissible (AESER, AEREL, AEACN, AESDTH) no longer takes the whole
  adverse event summary away: only the rows that read it go, and a
  footnote names the variable (issue #64, the amendment of ADR-014 of
  fix-2). `specfirst compile --sdtm-columns DIR` reads the columns of an
  SDTM folder, as the scorer does.
- The reading notes of the five other units of an M1 kit, so that
  `specfirst run task --condition notes` and `run arm --arm S` work on an
  M1 kit; the notes of the four units of the slice did not change
  (issue #68).
- The gate exam-1 again plants its bad row in the seen list when the list
  has rows; since the four dev kits were marked seen, the plant had
  changed nothing and the gate failed (lesson 236).
- The reader of arm R may run `bin/ask` and `bin/check` by the absolute
  path of its own task folder too, and by no other path; the file tools of
  a Windows reader are denied the CLI's own scratch folder under %TEMP%;
  TASK.md and the core skill say which commands the run's rules allow; a
  kept run writes the Windows account name `<user>` where it stands as a
  word, and `specfirst run check` names a kept file that holds it (issue
  #70, the amendment of ADR-010 of read-3c).
- `specfirst.xpt` counts the rows of a transport file itself (import-1):
  pandas lost a last row of 80 bytes or less that ends in blank texts, and
  refused a file without rows. A time before midnight or of 24 hours and
  more is refused by name; it read as another time.
- The reader's checks (read-3d; amendments of ADR-010, ADR-034, ADR-037,
  ADR-038, ADR-039 and ADR-041):
  - a run holds its task folder until its reader has ended, and a second
    run of the task in the same tasks folder is refused; a build clears the
    staging folders of builds that were killed; the API reader refuses a kit
    that is not the kit its kit.yaml lists before it sends anything;
  - the canary scan reads each text a second time with the escapes of YAML
    and Python undone, and compares a short quoted text raw only also after
    a quote without a partner;
  - a round reads the keys of a CLI run recorded before `key_problems` from
    its files, and leaves out or refuses what it cannot count; a sealed
    round refuses a kit of a test-only family, and a check of every module
    of the package holds the keyword that lets the gate exam-2 pass one;
  - `specfirst pushcheck` refuses the name of the local account as a word,
    read when the scan runs, and prints `<user>` for it; a finding no longer
    gives the length of a name, a host or an address; the check "person
    inputs" of the gate read-2b names the generator when it is the cause.

### Decision records

- ADR-000: Bootstrap choices of base-0
- ADR-001: The yamaa wheel with our own runner, and the choices of real-1
- ADR-002: Our own R result engine, and the choices of real-2
- ADR-003: Layout spec v0 is our own format, and the choices of real-3a
- ADR-004: Catalog, standard form, compiler and house standard (std-1)
- ADR-005: Adverse event summary first (a slice through real-3, gen and read)
- ADR-006: CDISC CORE in the environment (gen-1a)
- ADR-007: The choices of gen-2a (gold and verification for the adverse event summary)
- ADR-008: The choices of read-1a (the scorer for the adverse event summary)
- ADR-009: The documents of a kit (gen-3a), and how a model reaches them
- ADR-010: The harness of read-2a, and how the reader reaches a model
- ADR-011: Organ class and term stay data-driven; only groupings of the subject population are listed
- ADR-012: Efficacy first (a slice of real-5 on CDISCPILOT01)
- ADR-013: The repository is public
- ADR-014: A decision without a value is pending, and the rest is built
- ADR-015: Model-based methods, our own reporting event and the CSR as the reference of a grid (real-5a)
- ADR-016: The first scores of the slice on dev kits, and the pilot as a reading task
- ADR-017: A kept run of the reader, bound by bytes where the slice reaches and by version where it does not
- ADR-019: P4 on a reference study: one class per decision instead of a failure
- ADR-020: catalog@2 and open-default@2: what goes in, how each version is kept, and what stays on catalog@1
- ADR-021: A generated, standalone recomputation script per analysis (issue #29)
- ADR-022: A calculation-first review view and a study decision sheet (issue #31)
- ADR-023: The probes follow the decisions of a kit (gen-2b)
- ADR-024: Version 3 of the standard (std-2c)
- ADR-025: The check by result on the pilot (std-2a)
- ADR-026: `specfirst rebuild --diff` on compiled builds (std-2b)
- ADR-027: The identifiability matrix of the pilot (std-2d)
- ADR-028: The edit loop (std-3) and how its gate reads "equal" (issue #45)
- ADR-029: Version 4 of the standard: a review state, the subjects of ADSL, known ambiguous wording, design features by definition
- ADR-030: What reads version 4: a build that refuses unreviewed decisions, two scores, one review list, a reader that asks, the stated design of a kit
- ADR-031: Run record version 2: the hash of a unit, the input set of a run, and leak proofs that do not rely on the reader
- ADR-032: The whole delivered output is compared; a reference has a record, sign-offs and a cause for another method (issues #43 and #39, items 1, 2 and 4)
- ADR-033: Which output an output is, the plan as a score, and the parts of an output (read-1b, read-1c)
- ADR-034: Resource gates in code, a scan of what a push sends, a bounded end of the clean-clone script (issues #49 and #54, review finding N1 of clone-cleanup)
- ADR-035: Contributions, their checks, and sources behind terms (issues #58 and #55)
- ADR-036: Releases, the changelog and the engine manifest (issue #56)
- ADR-037: The reader through the public API: answers, cache, failures, ledger (read-2c)
- ADR-038: Fresh runs, their provenance and their spread; the API reader in run.json (read-3a)
- ADR-039: The round record: counts only, written once (read-1d)
- ADR-040: A progress page built from git only, on GitHub Pages (issue #48)
- ADR-041: Where each reading rule was learned, and which held-out kits are seen (exam-1, issue #37)
- ADR-042: Reproduction kits (tier D): pharmaverse's public test data held to the machine (real-6)
- ADR-043: The FOIA releases on phmpt.org as a test source (phmpt-assess)
- ADR-044: The 16 descriptive CSR tables: references over several pages, specs of our own, exceptions by part, three registry entries, and the parts of real-4
- ADR-045: Survival conventions in the method registry (issue #32)
- ADR-046: ADaM scored in three layers, and one end-to-end row per round (read-1e)
- ADR-047: Members of a zip as a pinned source, and the reproduction kit mrna-1273-p201-d57 (phmpt-1)
- ADR-048: Every M1 table family in a generated kit (gen-1b and gen-2c)
- ADR-049: Phrasing families written by a model, the documents of every M1 family, and a stand-in for the family held out for the exam (gen-3b)
- ADR-050: What E26 needs in PLAN.md section 3.1 (spike-csr)
- ADR-051: Version 5 of the standard: the open records of #34, #35, #36, #42 and #60
- ADR-052: A study's own folder becomes a kit: `specfirst kit import` (import-1, issue #69)
- ADR-053: Records of another alternative, and texts no document states (real-5)

### Standard versions frozen

- `catalog@1` and `open-default@1`, 2026-11-17.
- `catalog@2` and `open-default@2`, 2026-11-21.
- `catalog@3` and `open-default@3`, 2026-12-05.
- `catalog@4` and `open-default@4`, 2026-12-14.
- `catalog@5` and `open-default@5`, 2026-12-23.
- `accepted@1`, the catalogue of accepted text differences, 2026-12-07.

### Gates passed

Each on a clean clone, with its report and its signed review under
docs/reports/:

- base: `base-0`
- real: `real-1`, `real-2`, `real-3a`, `real-3`, `real-4`, `real-5a`,
  `real-5b`, `real-5`, `real-6`, `issue-29`, `issue-31`, `issue-43`,
  `issue-39`
- std: `std-1`, `catalog-2a`, `catalog-2b`, `std-2a`, `std-2b`, `std-2c1`,
  `std-2d`, `std-3`, `catalog-4a`, `catalog-4b`, `catalog-4c`,
  `catalog-5a`
- gen: `gen-1a`, `gen-1b`, `gen-2a`, `gen-2b`, `gen-2c`, `gen-3a`, `gen-3b`
- read: `read-1a`, `read-1b`, `read-1c`, `read-1d`, `read-1e`, `read-2a`,
  `read-2b`, `read-2c`, `read-3a`
- exam: `exam-1`, `exam-2`
- import: `import-1`
- ops: `ops-1`
- repo: `repo-1`
- site: `site-1`, `site-2`
- methods: `issue-32`
- phmpt: `phmpt-1`

### Schema versions

- `decision-record`: version 0, version 1 from `catalog@3`, and version 2
  from `catalog@4`.
- `catalog-entry`: version 0, version 1 from `catalog@2`, and version 2
  from `catalog@4`.
- `house-defaults`: version 0, and version 1 from `open-default@4`.
- `ard`, `grid`, `graph`: version 0.
- `round` (the round record, docs/rounds/): version 0.
- Kit manifest (`kit.yaml`): format 0 for a kit of real data, format 1 for
  a generated kit.
- Layout: version 0. Binding of a kept run: format 2.
- Engine manifest (`env/engines.json`): format 1.

[Unreleased]: https://github.com/xjw1001001/specfirst/commits/main
