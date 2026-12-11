# Track exam

Result: issue #37 (exam-1: where reading rules were learned, the seen
kits) and issue #57 (exam-2: seed files encrypted to the owner's key, the
job .github/workflows/exam.yml), ADR-041.

Until 2026-12-09 exam's state was the section "exam" of
docs/state/gen.md, which stays there as written. From then on it is kept
here: gen-rest and gen-docs write gen.md (the base session, 2026-12-09).

## Status

- exam-1 and exam-2 are on track/exam with main merged up to a257938
  (real-6 and after). exam-2's review is signed (passes 6 to 9, the last
  on 1085a7f, no finding).
- Both merges wait for catalog@4 on main. Then: main merged in,
  standard/provenance/catalog@4.yaml written, `make test` and `make lint`
  on the merge, and the clean-clone gates of the final commit (exam-2,
  read-1d, gen-2a, read-2a, read-1a, repo-1, exam-1) before the merge.
  A trial merge of main 4c86b7c (methods, #32) conflicts in
  docs/lessons.md (keep both, renumber exam's lessons after main's last)
  and env/engines.json (generated: `specfirst engines manifest --write`
  after the merge); src/ and tests/ merge without a conflict. Main
  2ef068f (docs only) and 40d4b1d (ops: four slots of the heavy lock)
  change none of that. Once main is merged, no slot is taken by hand:
  `specfirst gate`, `specfirst build`, scripts/clean_clone_gate.sh and
  `python -m specfirst.resources hold JOB -- CMD` take a free one of the
  four themselves (ADR-034, second amendment).
- The base session's rule for every track (2026-12-09): a merge of main
  whose new commits touch only docs/ (not docs/rounds/), CHANGELOG.md or
  PLAN.md, with no conflict outside docs/state/ and docs/lessons.md, needs
  no new `make test`. Before the push: `make lint`, `make ascii`, the
  lessons check (renumbered if needed), `python -m specfirst.release
  check` and `pytest tests/unit/test_release.py tests/unit/test_sources.py
  tests/unit/test_progress.py tests/unit/test_gates.py -q`, recorded with
  their output in the report. A change of src/, tests/, standard/, env/,
  r/, kits/, scripts/, third_party/ or docs/rounds/ needs the full `make
  test`.
- After the merge every checkout runs `make install` once (pyrage).

## Follow-ups

- When read-1e's `conditions.kit_sets` (round@0, ADR-046) is on main:
  `job.record_round` passes `kit_sets="seeds"` to `rounds.make`, with a
  test on a dev and a sealed round.
- When gen-3b (ADR-049) and gen-rest (ADR-048) are on main, in the same
  follow-up (agreed with the base session for the owner, 2026-12-09):
  - `exam kits` refuses a sealed set whose manifest says
    `documents.test_only`, before the paid round (a second guard to
    ADR-046 decision 10).
  - Each seed names its kit scope: `exam encrypt --scope` with `m1` or
    `ae-summary-first`, no default, in its entry of kits/seeds/seeds.yaml.
    `exam check` refuses an entry without one, `exam kits` passes it to
    `kits.generate`, and a sealed seed names the scope of the dev rounds
    of its freeze. `m1` for the first sealed seed is provisional; it is
    settled when that seed is made.
  - An amendment of ADR-041; its text goes to the base session first.
  - No test or gate of exam writes a real sealed kit (the job check runs a
    dev seed), so gen-3b breaks none of them.
- ADR-037 decision 13 (read track) lifts `job.SEALED_WAITS`.
- The PLAN.md text of point G waits for the base session.
- Review pass 9's notes P9-N1 to P9-N3 (docs/exam.md step 3 b and the
  texts of the limit) are open for a later pass.
