# Track fix2

Result: issue #64 (a missing Expected or Permissible AE column costs the
rows that read it, not the adverse event summary; `specfirst compile
--sdtm-columns DIR`) and issue #68 (the reading notes of the five other
units of an M1 kit). Branch track/fix2, from `main` at `cbe417c`; the
report is docs/reports/fix-2.md.

## Status

- Work in progress: code, tests and texts written; gates and review to
  come. Not merged; the base session merges.
- Approved by the base session for the owner, 2026-12-14: the amendment of
  ADR-014 of fix-2 (rows, footnote, `--sdtm-columns`; the domain part is
  SME-140, pending SME review); the second amendment of ADR-049 decision
  10 (six catalog phrasings and two reading notes of the frozen catalog@3
  named one by one); the six items to prune of the new units rendered as
  catalog@3 states them (pruning stays with catalog@4, point D).
- The issues stay open: the base session and the owner close them.

## What changed

- src/specfirst/compile/compiler.py: `_without_what_is_gone` takes out the
  analyses and rows that read a column left out, and adds the footnote
  (`absent_footnote`); the output goes as a whole only when its header
  count or every row goes. `sdtm_columns(folder)` reads the columns of an
  SDTM folder.
- src/specfirst/cli.py: `specfirst compile --sdtm-columns DIR`, and the
  compile's warnings printed.
- src/specfirst/harness/knowledge.py: `UNITS` holds the nine units of an
  M1 kit (`SLICE` the four the kept dry run binds); `CATALOG_RUNS` 22 runs;
  `NOTE_RUNS` and `note_runs` (a frozen version only).
- skills/: the notes of mod-demographics, mod-bds-visits,
  tfl-demographics, tfl-ae-soc-pt, tfl-vitals-by-visit, rendered by
  `specfirst run skills --write`; the four of the slice are the same bytes.
- standard/BACKLOG.yaml: i25.sdtm-columns done (the compile);
  i25.gen-sdtm-columns open (the generator).
- Tests: tests/unit/test_ae_column_gaps.py, tests/unit/test_m1_notes.py
  (new), tests/unit/test_sdtm_gaps.py (changed).

## Next

- Gates on a clean clone of the commit of record: read-2a, read-2b,
  exam-1, read-1a, std-2d, tests/pilot A5; std-2b and std-3 if their pilot
  rebuilds reach the changed code.
- The fresh-context review, docs/reports/fix-2.review.md.
