# Track methods

Result: the method registry grows by issue: entries with numbered
statements, vectors computed again another way, templates of the
recomputation scripts, and a gate per issue (PLAN.md section 7.3).

## Passed

- issue-32 (2026-12-09): survival conventions (docs/decisions/ADR-045.md,
  accepted by the base session for the owner on 2026-12-09). It merged
  after rounds (#47) had merged and written its pending rounds (the
  machine hash changes: runs recorded before are `not current`). The registry gains
  `estimate.km_product_limit` (Python and base R), `test.logrank` (Python
  and base R, stratified by the option `strata`) and `model.cox_ph` (R
  only, survival::coxph, its ties an option: breslow, efron, discrete);
  rules I20 to I23 of standard/methods/README.md; the curve data of a
  Kaplan-Meier estimate compared as multisets per group and time
  (`specfirst.machine.kmdata`); the exact oracle
  tests/methods/oracle_survival.py; R templates of the recomputation
  scripts (survfit, survdiff, coxph); the gate `issue-32` with
  tests/survival, a reporting event of our own on the pilot's ADTTE.
  Gate: `scripts/clean_clone_gate.sh issue-32` passed, 11 of 11, on a
  clean clone of `e5eaa43` (docs/reports/issue-32.e5eaa43.clean-clone.gate.log).
  Review: docs/reports/issue-32.review.md, signed at pass 7 for `046c05a`,
  after the fourth merge of main, a257938, docs only (pass 6 signed
  `954122e`, the third, 37d4aeb; pass 5 `9d779d1`, the second, b58f27f;
  pass 4 `74022ac`, the first, 5b02b63; pass 3 `e5eaa43`).
  Merged to main as `8ee14f0` (2026-12-10), a squash of track/methods at
  `b1f9dc8` (the base session's decision, review finding F5): one parent,
  main a257938; its tree that of `b1f9dc8`; `git diff b1f9dc8 8ee14f0`
  empty; `80f6b22` not reachable from main. CI on main after the merge,
  all on `8ee14f0`: ci run 48467345932 success (jobs checks and
  pushcheck), reader run 48467345942 success (job replay; live skipped),
  pages run 48467345934 success (jobs build and deploy) (report, section
  "The squash into main"). Issue #32 is the base session's to close.
  Nothing of src/ or tests/ conflicted in the merge of main, so the
  gates real-5b and issue-29 on it stand for `make test` and `make lint`;
  both passed on a clean worktree (real-5b 19 of 19 on `74022ac`,
  issue-29 12 of 12 on `0a50e75`; their logs are kept in docs/reports).
  On the second merge, `9d779d1`, `make test` (2385 passed) and
  `make lint` pass; on the third, `954122e`, `make test` (2431 passed)
  and `make lint` pass. Main a257938 (PLAN.md and docs only) is merged
  as `cb7f079`; on `8deb487` after it `make test` (2431 passed) and
  `make lint` pass.
  Report: docs/reports/issue-32.md. The impact on the kept records
  (read-2a's dry run, read-2c's replies, the rounds, the exam) is in the
  report's first section: none fails, none misses.

## Choices per recommendation, pending SME review

Listed in ADR-045, decision 3, and in the report; the base session numbers
them in docs/state/sme-review.md.

## Open

- The SAS rule for a median where the curve stays at 1/2 to the last time
  (not estimable), and PHREG's
  TIES=EXACT, are not option values (ADR-045, "Not decided here").
- No kit builds a time-to-event output yet; the pilot's Figure 14-1 (the
  Kaplan-Meier curves of the first dermatologic event) is the track real's,
  when it builds figures.

## How to run

```bash
. scripts/env.sh
SPECFIRST_STRICT=1 python -m pytest tests/methods -s -q      # the vectors, with R
SPECFIRST_STRICT=1 python -m pytest tests/survival -s -q     # the pilot's ADTTE (fetch cache)
specfirst gate issue-32                                      # takes the heavy lock
```
