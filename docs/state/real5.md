# Track real5

Result: work package real-5 of PLAN.md section 13.3, the nine remaining
model-based CSR tables of CDISCPILOT01 (delivery D2): 14-3.02, 14-3.04,
14-3.06, 14-3.07, 14-3.08, 14-3.09, 14-3.12, 14-6.05 and 14-6.06. With the
five of real-5a and real-5b the gate `real-5` holds all 14, and all 30 CSR
tables are built. Worktree `D:/trial_work/specfirst-real5`, branch
`track/real5`, cut from `56a60487`, the final commit of track/real4. Report:
docs/reports/real-5.md.

## Passed

- The gate `real-5` on a clean clone of `b1af0d7a`, 2026-12-22: PASS, 20 of 20 checks.
  All 14 tables: 1334 cells, 1252 equal the CSR, 82 classified, none without a class;
  every cell with a result has a complete trace (docs/reports/real-5.md, "The gate's
  runs"). CI succeeds on the same commit.

## Done, held by unit tests

- The inventory and the plan, approved with changes by the base session for
  the owner on 2026-12-21 (docs/reports/real-5.md).
- Step 1: two parser rules, the references locked again (no grid changed).
- Steps 2 and 3: `csr-real-5c`, seven tables (14-3.02, .04, .06 to .09, .12). Every
  cell equals the CSR or has one entry whose proof holds, every text is identical,
  accepted or proved (tests/unit/test_real5_5c.py). ADNPIMN and
  evidence/npix_mean_spike.py.
- ADR-053, approved on 2026-12-21, with its proofs: `other_records`
  (recordpairs.py, build.py), `in_no_document` (nodocument.py), `quoted` for a title.
  The amendments of ADR-003 (`lead.extra`, a label above its cells), ADR-015, ADR-032
  and ADR-044 are in.
- Steps 4 and 5: `csr-real-5d`, Tables 14-6.05 and 14-6.06, with ADLBHYW and, for one
  proof only, ADLBCW. Both engines on the pinned ADaM: 9 cells differ from the CSR, each
  with an entry whose proof holds. 14-6.05 prints the note of 14-6.04 and 14-6.06 its
  first sentence (the owner's yes of 2026-12-21, through the base session); one
  sentence of 14-6.06 stays out, under `in_no_document`. Their tests and planted
  defects: tests/unit/test_real5_5d.py (written with the owner's leave of 2026-12-21).
- The gate `real-5` in gates.py, all 14 tables. Its first run, on `d4b6d339`, failed in
  one of 20 checks, D9 and D11 of tests/defects, a gap of the two tests; `b1af0d7a`
  mends them (docs/reports/real-5.md, "The gate's runs").
- The report's section "For N2".
- The first review pass, by a fresh-context agent, of `4a89eab9`: no wrong value, 14
  findings, all settled. The second pass, by another one, of `21ea29b0` and `2d2093e0`:
  gold's own value in an explained cell was held by nothing (G1); that and eight smaller
  points are settled. The third look, at `1c01a78a` and `7c2407a6`: ready; two minor
  findings and four notes, settled. docs/reports/real-5.md, "The review". A pair of
  records states its conditions and its record's value and is held on every comparison
  of its table; an entry of `other_records` names gold's text by its hash; the gate pins
  the classified cells by proof.
- SME-150 to SME-159 in docs/state/sme-review.md, in a section of our own (the base
  session's leave of 2026-12-21; it sets the counts at the merge).

## Next

- The branch holds `track/base` at `76f1ae63` (real-4, ops-3 and read-3d; the merge of
  2026-12-22), the first merge of the train real-5, import-1, catalog-5a into main.
- Owner node N2, for real-4 and real-5 together: the base session puts it to the owner.
  Another answer than the recommended one comes back to this track.
- The merge: the train holds `b1af0d7a` and runs the gates of all its packages on its
  last tip. What this track pushed after that commit is text only; the base session
  merges it after the train.
- Follow-up for another package: the proofs `other_build` (14-3.11, 12 cells) and
  `other_pattern` (the confidence limits) do not hold gold's own text;
  docs/reports/real-5.md, "The review, third look". CLAUDE.md does not name the proof
  kinds of ADR-053 yet.
