# Track fix2

Result: issue #64 (a missing Expected or Permissible AE column costs the
rows that read it, not the adverse event summary; `specfirst compile
--sdtm-columns DIR`) and issue #68 (the reading notes of the five other
units of an M1 kit); at the base session's word also exam-1's seen-list
plant. Branch track/fix2, from `main` at `cbe417c`, main `eb99e42`,
`3096574` and `5c7bef6` merged in; the report is docs/reports/fix-2.md,
the review docs/reports/fix-2.review.md.

## Status

- Commit of record `0386295`. Run on `9255205` for the code of #64 and
  #68: make test, read-2a and read-2b (pass), read-1a and std-2d (pass);
  exam-1 on `0386295` (pass); CI and the review (signed, pass 3)
  in the report. `make test` on 42f8b26 failed one test of the pending
  path; `4e05ecf` fixed it (lesson 235). exam-1 failed on main from
  c6bd75b on (its seen-list plant changed nothing); `0386295` fixes the
  plant (lesson 236).
- Approved by the base session for the owner, 2026-12-14: the amendment of
  ADR-014 of fix-2 (rows, footnote, `--sdtm-columns`; the domain part is
  SME-140, pending SME review); the second amendment of ADR-049 decision
  10 (six catalog phrasings and two reading notes of the frozen catalog@3
  named one by one); the six items to prune of the new units rendered as
  catalog@3 states them (catalog@4, frozen, keeps them; a later version
  prunes them, point D). After the review, ADR-014's amendment was made
  more precise (a variable SDTMIG does not list, the label of a block, the
  binds on that SDTM, what a compile with the columns keeps); the base
  session was told.
- The issues stay open: the base session and the owner close them.

## What changed

- src/specfirst/compile/compiler.py: `_without_what_is_gone` takes out the
  analyses and rows that read a column left out, and adds the footnote
  (`absent_footnote`, rows named by `_rows_taken_out`); the output goes as
  a whole only when its header count or every row goes.
  `sdtm_columns(folder)` reads the columns of an SDTM folder.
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
- src/specfirst/exam/gate1.py: `plant_seen_row`, used by the check "seen
  list" (load, add, write back; NOT PLANTED when the file is unchanged);
  tests/unit/test_exam1_seen_plant.py (new).

## Next

- For the base session: merge track/fix2 (merge note in the report).
- Open: i25.gen-sdtm-columns (the generator passes no SDTM columns);
  pruning the six items with held-out evidence alone (a version after
  catalog@4, point D).
