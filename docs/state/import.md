# Track import

Branch `track/import`, cut from `main` at `f5ccd41f` (2026-12-21). Issue
#69, ADR-052, docs/reports/import-1.md.

## Status

- import-1: a study's own folder becomes a kit (`specfirst kit import`).
  The gate, the review and CI: see the report's table.
- The track does not merge. The base session merges into `main`.
- Merged into the track, as the base session asked on 2026-12-22: `9d300b97`
  (real-4, ops-3), track/base at `76f1ae63` (read-3d) and real-5's tip
  `d4b6d339`. catalog4 merges this track next, and the gates of the three run
  once, on the last tip. The clean-clone gate import-1 and CI passed on
  `3945d580`. Lessons 288 to 291 are ours.
- Merged by the base session on 2026-12-23 with the train (`2733c525`;
  docs/state/base.md): the gates of the three tracks passed on `8010ca27`.
  Issue #69 is closed. Nothing is left to do on this track.

## What is where

- `src/specfirst/importing/`: `tables` (XPT, sas7bdat, Dataset-JSON),
  `text` (anchors, headings, characters), `draft` (the draft design),
  `folder` (the command), `build` (`build KIT --decisions`), and in
  `__init__` the guard and the refusals, which `cli.py`, `harness/`,
  `score/` and `edit/` call.
- Every argument of every command refuses an imported kit until it stands in
  `importing.TAKES`. `tests/unit/test_import_commands.py` reads the commands
  from the parsers, so a new command needs no change there.
- Tests: `tests/unit/test_import_{read,draft,kit}.py` (every plant; the PDF
  ones need poppler, which CI lacks, so the gate runs them with none
  skipped) and `tests/importing/` (marker `evidence`: public files of the
  cache, generated studies to a table). `tests/unit/import_files.py` writes
  every invented file.
- `specfirst.xpt` has new public names: `array_of`, `rows_in`, `NotShown`.
  `read_one`, which `reproduce` uses too, changed in two ways: it counts the
  rows itself (pandas lost a last row of 80 bytes or less that ends in blank
  texts), and it refuses a TIME outside its day.

## For the base session, at the merge (done, 2026-12-23)

- PLAN.md holds the two texts of ADR-052, decision 1 (the row of tier E in
  6.1 with "five tiers"; the paragraph at the end of section 8), which the
  owner approved on 2026-12-21. Nothing else in it changed.
- CLAUDE.md, to add to the commands: `specfirst kit import DIR --out KIT
  [--doc ID=FILE]`: a folder with a study's documents and SDTM as a kit of
  tier E outside every checkout, with a draft design nobody confirmed; a
  reader's task of it needs `--allow-imported`; `specfirst build KIT
  --decisions FILE --into DIR --allow-proposed` builds its table (import-1,
  ADR-052).
- docs/state/sme-review.md: SME-146 to SME-148, as written in the report.
- Which gates to run again: `harness/task.py`, `harness/runs.py`,
  `harness/api.py`, `score/kit.py`, `score/rounds.py` and `edit/rebuild.py`
  changed by a few lines each, so read-2a, read-2b, read-2c, read-1a,
  read-1d and std-3 are the ones that read them. `specfirst.xpt.read_one`
  changed too, and `specfirst reproduce` reads its files through it: real-6
  and phmpt-1 (the base session, 2026-12-22). Of the two kits only
  mrna-1273-p201-d57 has transport files, 9 with 100290 rows: the reader of
  `f5ccd41f` and ours give the same schema and the same values.

## Open, not in this package

Each has a record in standard/BACKLOG.yaml, `i69.*`.

- `kit confirm` (ADR-052, decision 4): needs the review log of issue #35 on
  `main` (catalog4). Until then an arm without a name or a dose stops a
  build, and no command fills it in.
- More outputs than the summary of adverse events: after BACKLOG
  `i45.per-output-events`.
- The pilot's task text (ADR-016) lacks signs: `pdftotext -enc ASCII7`
  drops "not equal", "at least" and alpha from the SAP without a word. The
  import does not. Whether to remake that text is the owner's decision,
  since it changes what past runs read.
- DOCX, and tables rebuilt from a PDF.
