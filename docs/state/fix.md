# Track fix

Result: small fixes the base session hands out as work packages, each on
branch `track/fix` from main, one report each (docs/reports/fix-<n>.md).

## fix-1 (issues #59, #61, #62, #63), 2026-12-14

- Branch `track/fix` from main `cbe417c`; the fix is b8dd96e, the answers
  to the review's pass 1 c1e09c4, main 3096574 merged as ee403cc and
  main 5c7bef6 as d2098b9, main 67fdb33 (fix-2) as d94c8e1 (no conflict
  every time; on d94c8e1 the whole unit suite, 4349 passed), main 5da260d
  (read-3b) as 7b893ca (no file in common). Report
  docs/reports/fix-1.md, review
  docs/reports/fix-1.review.md.
- What changed, in one line each:
  - #59: `tasks.build` copies into a folder of its own (`mkdtemp` in the
    tasks folder) and puts the task in place under `build_lock`
    (`<tasks>/.build-lock`); a folder of the same ID that is the same task
    stays. `runs.task_held` holds the task folder to its manifest, the
    run's tools and out/ right before the reader starts.
  - #61: `runs.kit_problems` (kit.yaml hashes, then `runs.kit_reads`)
    refuses a run before anything is written; `kit_canaries` reads through
    `kit_reads`. read-3a's plant on `kit_canaries` is unchanged.
  - #62: compile/gate.py resolves its work folder;
    `compiler.relative_reference` resolves both sides.
  - #63: the core-lock test skips without /proc/self/fdinfo;
    tests/r_engine.py (test-only) skips the R-engine tests with the reason
    where the pinned library does not load, and fails them under
    SPECFIRST_STRICT=1. Production `rengine.available()` is unchanged.
- Gates (the base session's list, 2026-12-14): read-2a, read-2b, read-3a,
  read-2c, exam-2, read-1d, read-1e, catalog-4c on clean clones, and A5
  of tests/pilot. read-2a, read-2b, read-3a and exam-2 pass on c1e09c4;
  catalog-4c, read-2c, read-1d and read-1e pass on ee403cc (catalog@4 was
  frozen on main before they started); A5 passes on c1e09c4, ee403cc and
  d94c8e1. The review is signed (R7).
  Results: the report's section "Gates".

## Open (for the base session)

- `api.run` (read-2c, exam-2) has the gap of #61 too: it reads the kit
  for the canary scan only after the model answered. `runs.kit_problems`
  is ready for it.
- Two runs of the same task at once in one tasks folder still share one
  task folder: a later build replaces the folder of a run whose reader
  has started, or, built between the first run's build and its tools,
  keeps it, and both readers can then work in it (report, "Choices";
  review F2). A tasks folder per run, or a copy per run, would end it; it
  changes where a run's task lies. Until then: one run of a task at a
  time in one tasks folder.
- A killed build leaves its `.building-*` folder in the tasks folder;
  nothing removes it (review F3). It only widens the reader's deny list.
- The issues stay open: the base session and the owner close them.
