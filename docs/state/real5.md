# Track real5

Result: work package real-5 of PLAN.md section 13.3, the nine remaining
model-based CSR tables of CDISCPILOT01 (delivery D2): 14-3.02, 14-3.04,
14-3.06, 14-3.07, 14-3.08, 14-3.09, 14-3.12, 14-6.05 and 14-6.06. With the
five of real-5a and real-5b the gate `real-5` holds all 14, and all 30 CSR
tables are built. Worktree `D:/trial_work/specfirst-real5`, branch
`track/real5`, cut from `56a60487`, the final commit of track/real4. Report:
docs/reports/real-5.md.

## Passed

- Nothing at a gate yet. No build has run on this branch.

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
  sentence of 14-6.06 stays out, under `in_no_document`. **A test file of these two
  tables is missing**: see Open.
- The gate `real-5` in gates.py, all 14 tables; not run yet. Its check "table tests"
  names the tests of `csr-real-5c`; those of `csr-real-5d` are to be added.
- The report's section "For N2".
- The first review pass, by a fresh-context agent, of `4a89eab9`: no wrong value, 14
  findings, all settled but F3 (the test file below); docs/reports/real-5.md, "The
  review, first pass". A pair of records now states the conditions of its data subsets
  and is held on every comparison of its table; the gate pins the classified cells by
  proof.
- SME-150 to SME-159 in docs/state/sme-review.md, in a section of our own (the base
  session's leave of 2026-12-21; it sets the counts at the merge).

## Open

- `tests/unit/test_real5_5d.py`, the tests of Tables 14-6.05 and 14-6.06 with their
  planted defects (R5), is not written: the permission check refused the command that
  would have made it on 2026-12-21, and gave no reason. It waits for the owner's word.

## Next

- The test file above, then its line in `gates.REAL5_TESTS`.
- The build on a clean clone of the pushed tip, `scripts/real4_rule4_scan.py`, the push, CI.
- When the base session says that real-4's chains are done: the gate `real-5` and the
  gates whose checks run a changed file, on clean clones. Then the second pass of the
  review, signed in docs/reports/real-5.review.md, the report's commands with their
  output, "ready".
