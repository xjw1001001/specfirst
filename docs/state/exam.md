# Track exam

Result: issue #37 (exam-1: where reading rules were learned, the seen
kits) and issue #57 (exam-2: seed files encrypted to the owner's key, the
job .github/workflows/exam.yml), ADR-041.

Until 2026-12-09 exam's state was the section "exam" of
docs/state/gen.md, which stays there as written. From then on it is kept
here: gen-rest and gen-docs write gen.md (the base session, 2026-12-09).

## Status

- exam-1 and exam-2 are on main: b3e7a87 merges track/exam at 25b144c
  into main 7d59929 (2026-12-12, the base session's slot for code merges);
  CI of main green (ci, reader, pages). Every checkout runs `make
  install` once for pyrage (the base session warns the sessions).
- The issues stay open on the base session's list for the owner
  (2026-12-12): #37 waits only on the seen add of the dev kits 5, 6, 7
  and 15; #57 on its first real run, since only a GitHub runner's log
  proves its point 3, after the owner's steps 1 to 7 of docs/exam.md.
  The base session closes each when the owner's act is done and checked.
- Before that, track/exam merged main up to 7d59929:
  25bcb8f merges a9f80b1 (catalog-4a, methods #32, ops' four slots,
  read-3a), c1216c9 merges 8f37da8 (docs only), the next merge c3ecbfc
  (read-1b, read-1c, ADR-033: conflicts in CLAUDE.md, docs/lessons.md and
  score/scorer.py's Case, both sides kept). From 25bcb8f on, exam's
  lessons 149 to 154 were 174 to 179, from the merge of main c3ecbfc 180
  to 185, and from that of 7d59929 they are 183 to 188; the section "exam"
  of gen.md and the review passes keep the old numbers as written. Lessons
  189 and 190 are new (186 and 187 before the merge of 7d59929).
- standard/provenance/catalog@4.yaml is written (261c553; held out 20
  after review P4-F1).
- Reviews on 261c553, not signed: pass 4 of exam-1 (P4-F1 the pilot's
  ADSL wording, P4-F2 lesson numbers, P4-F3 `run repeats` without a seen
  count) and pass 10 of exam-2 (P10-F1 the wait of sealed exams is over by
  the merge, P10-F2 lesson numbers). All answered in 57d2cd0. For
  P10-F1 the base session chose, for the owner (2026-12-11), to lift
  `job.SEALED_WAITS` with review N9 in the same change, and asked that the
  scorer be held too: a sealed exam runs main only while every held path
  is that of its freeze tag's commit, the unit hashes a second guard
  (`specfirst.exam.freeze`; ADR-041, the amendment of 2026-12-11, its text
  first committed alone as 7549560 at the base session's ask, then
  approved with one change: the held paths fail closed, every path but
  docs/, kits/, tests/, scripts/, the rest of .github/ and the top folder's
  files other than pyproject.toml; after review P11-F1 the top folder's
  files are held but a named list of texts, since `python -m` imports a
  module there first).
- Reviews on 57d2cd0: pass 5 of exam-1 signed (notes: main moved; three
  sentences corrected); pass 11 of exam-2 not signed (P11-F1 the top
  folder's files, P11-F2 two stale texts), answered in f7d971a.
- Cost for the owner (noted by the base session): after a freeze, tag,
  commit the sealed seed and run the sealed exam before the next merge
  into main that changes a held path.
- For the owner, from the base session: a ruleset that protects tags (a
  moved tag moves the freeze).
- On 9821779 (the answers to pass 11, the merge of main c3ecbfc): fresh
  reviews pass 6 (exam-1) and pass 12 (exam-2) signed, no finding, their
  notes answered in texts (2031844); `make test` 2976 passed, 96
  deselected; ten clean-clone gates pass (exam-2, exam-1, read-3a,
  read-1d, read-1a, read-1b, read-1c, gen-2a, repo-1, read-2a). The probe's
  RoundError of 57d2cd0 does not recur on a clean clone: it was a commit
  made during its record step.
- a4951d0 merges main 6a68fdf (read-3a's amendment, ops-1 K2) without a
  conflict: `make test` 2998 passed, 96 deselected; the clean-clone gates
  read-3a, exam-2 and exam-1 of a4951d0 pass.
- 3fc0610 merges main 7d59929 (read-3a's second amendment): conflicts in
  harness/repeats.py (`collect`: exam-1's kit seed, then main's draws of
  folders with no record) and docs/lessons.md, both sides kept. Review
  pass 13 (exam-2) signed; pass 7 (exam-1) not signed for P7-F1, a lesson
  cited by an old number, fixed in texts; pass 8 (exam-1, on ee5b7da)
  signed. `make test` of 3fc0610: 3024 passed, 96 deselected; the
  clean-clone gates read-3a, exam-2 and exam-1 of 3fc0610 pass, each with
  3024 passed. The base session held code merges into main for exam
  until this merge landed; "ready" went to it with these results.
- b922978 changes the docstring of `job.write_kits` (`repo` is the
  repository of the freeze tag, review P12-N4): `make test` 3024 passed,
  96 deselected; no gate's check is described there (the base session:
  make test is enough); review pass 14 signed, no finding. It is not
  merged alone: it lands with P3-N2 as one code merge, so that the other
  tracks merge main once (the base session, 2026-12-12). track/exam is
  therefore not merged into main until then, not even for docs.
- P3-N2 (read-1e's review), as the base session asked (2026-12-12):
  6b027e5 merges main b9ff762 (read-1e; one conflict, this file: main's
  kit_sets account, then exam's approved P3-N2, main's older P3-N2
  bullet dropped); 55b267c writes ADR-041's amendment of 2026-12-12 (the
  approved text, below) and the description of `seen`; 71f6338 plants
  the refusals (failed on its parent's code); 355c8cf adds
  `roundcheck.seen_problems`; 8696f1a, the final code commit, binds the
  plant to `kits` (review P9-N1 of exam-1). `make test` of 8696f1a: 3116
  passed, 96 deselected; the clean-clone gates read-1d, read-1e and
  exam-2 of 8696f1a pass, and site-1 and site-2 too (their round-file
  check calls `rounds.content_problems`), each with 3116 passed.
  Review pass 9 of exam-1 (fresh, on 355c8cf with an addendum on
  8696f1a): signed, no finding; its notes answered in
  docs/reports/exam-1.md (section "The `seen` of a round line") and in
  ADR-041's Status paragraph (P9-N4).
- Ready on 8696f1a (the base session, 2026-12-12): `make test`, the five
  clean-clone gates and review pass 9 with its addendum; P9-N4's Status
  text approved, P9-N2 and P9-N3 as left. Slot 7 in the order of ready
  reports, after catalog-4b, gen-3b and refcheck. ab1acdb merges main
  151a4ac (phmpt-1) without a conflict; its `make test` and gates were
  stopped at the base session's ask, since each slot before exam's moves
  main again.
- Slot 7 (2026-12-13): e868083 merges main f4086c6 (catalog-4b, gen-3b,
  refcheck) without a conflict; no lock changed. Six gates ran again on
  clean clones of e868083, each named with its reason (the base session
  agreed): exam-2, read-1d, read-1e, exam-1, site-1 and site-2, each
  with 3661 passed, 109 deselected; exam-2's pytest stands in for `make
  test`. No new review pass (no exam src change since pass 9's
  addendum). The account: docs/reports/exam-1.md, section "The merges of
  main `151a4ac` and `f4086c6`".
- On main (2026-12-13, at the base session's go): 65f7022 merges
  track/exam at 0f56e2f into main f4086c6 as one code merge (b922978 with
  P3-N2), its tree 0f56e2f's; pushed without force, track/exam
  fast-forwarded to it. CI of 65f7022 green (ci, reader, pages). Issues
  #37 and #57 stay open for the owner's acts (Status above).
- No slot is taken by hand: `specfirst gate`, `specfirst build`,
  scripts/clean_clone_gate.sh and `python -m specfirst.resources hold JOB
  -- CMD` take a free one of the four themselves (ADR-034, second
  amendment).
- The base session's rule for every track (2026-12-09): a merge of main
  whose new commits touch only docs/ (not docs/rounds/), CHANGELOG.md or
  PLAN.md, with no conflict outside docs/state/ and docs/lessons.md, needs
  no new `make test`. Before the push: `make lint`, `make ascii`, the
  lessons check (renumbered if needed), `python -m specfirst.release
  check` and `pytest tests/unit/test_release.py tests/unit/test_sources.py
  tests/unit/test_progress.py tests/unit/test_gates.py
  tests/unit/test_reviewlist.py -q`, recorded with their output in the
  report. A change of src/, tests/, standard/, env/, r/, kits/, scripts/,
  third_party/ or docs/rounds/ needs the full `make test`.

## Follow-ups

- Done by read-1e (track/rounds; the base session, 2026-12-12): read-1e's
  `rounds.make` requires `conditions.kit_sets` (round@0, ADR-046) for dev
  and sealed rounds, so read-1e's 0f5369f makes `job.record_round` pass
  `kit_sets="seeds"`, plants first (915bed4), with a test through the
  real `make` on a dev and a sealed round and one without `kit_sets`;
  the gate exam-2 passed on a clean clone of 7bae15f, read-1e's
  final code commit. Exam does not change job.py for it.
- read-1e's reviewer note P3-N2: the content check accepted a line whose
  `seen` exceeds its `of`, and the round schema's text still said "Null
  until that is on main". Written after read-1e landed (Status above).
  Its amendment of ADR-041, approved by the base session for the owner on
  2026-12-12 with two edits (the gates; the sentence on round@0), as
  written:
  - Title: "Amendment of 2026-12-12: the `seen` of a round line
    (read-1e's review, P3-N2)".
  - 1. The description of a line's `seen` in
    standard/schemas/round.schema.json, in place of "Null until that is
    on main": "Issue #37 (ADR-041): of the kits of the line, how many
    exam's seen list (kits/seen.yaml) marks for this unit
    (specfirst.gen.splits.seen_count, by seed_sha256); never a hash.
    `seen` is at most `of`, and `of` at most the line's `kits`; the
    content check holds both. `rounds.make` writes it on every line from
    exam-1 on; null stays allowed for a record written before." The
    shape does not change (null or {seen, of}).
  - 2. `rounds.content_problems` refuses a line whose `seen` has `seen`
    above `of`, or `of` above the line's `kits`; each refusal planted
    first (R5).
  - Consequences: one sentence of a schema's description and one check
    of the content check; the gates read-1d, read-1e and exam-2 run again
    on a clean clone. JSON Schema cannot compare two fields, so the check
    holds the bound. "round@0 is unreleased (CHANGELOG: no version
    released) and docs/rounds/ holds no record, so a description edit of
    round@0 breaks no record and no release." That is why it is an edit
    of round@0, not a round@1.
- Handed over (the base session, 2026-12-12): the items below go to the
  sessions of gen-3b (gen-docs: the test-only refusal and the gate's
  `sealed-1` kits, whose way past the refusal it proposes to exam first)
  and gen-rest (the seed's scope), each sent its list with the places in
  exam's code; exam answers their questions. The exam job's check of the
  real held-out family's ciphertext is gen-3c's, with track exam (ADR-049
  decision 4), when that family is written. As agreed with the base
  session for the owner (2026-12-09), when gen-3b (ADR-049) and gen-rest
  (ADR-048) are on main:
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
  - The job check of the gate exam-2 writes the kits of a throwaway sealed
    seed (`sealed-1`, kits 1 to 5, scratch state) and runs a sealed round
    on them; gen-3b's refusal of a test-only manifest must leave those
    kits writable, or the gate needs a kit set gen-3b allows (review
    P11-F2).
- The seen list: the base session marks the dev kits 5, 6, 7 and 15 of
  ADR-016 seen with the owner now that exam-1 is on main (`gen seen
  add`).
- Review pass 4's notes for the base session: P4-N2 (catalog@1 to @3's
  `55886b776397` is close to the pilot CSR's wording; adding the study is
  allowed by rule 3), P4-N3 (catalog track: `d467c9ed428c` of
  tfl.ae.socpt.threshold says 13 of 300, 4.3%; 6 + 3 + 3 is 12, 4.0%),
  P4-N5 ("provenance" names a run's answers and a note's items).
- The PLAN.md text of point G waits for the base session.
- Review pass 9 of exam-2's notes P9-N1 to P9-N3 (docs/exam.md step 3 b
  and the texts of the limit) are open for a later pass. (Pass 9 of
  exam-1, on P3-N2, is another review; its notes are answered.)
- Review pass 9 of exam-1, P9-N2: no example of round.examples.json holds
  a `seen` above 0; adding one would need an ADR text first.
