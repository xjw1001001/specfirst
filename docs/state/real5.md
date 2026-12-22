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
  The amendments of ADR-015, ADR-032 and ADR-044 are in; ADR-003's comes with
  `lead.extra`.
- SME-150, 151, 155 and 158 in docs/state/sme-review.md, in a section of our own (the
  base session's leave of 2026-12-21; it sets the counts at the merge).

## Open

- The note of 14-6.04 under 14-6.05 and 14-6.06: the owner's to say. Without an answer
  at step 4 both tables leave it out, under `in_no_document`.

## Next

- Step 4: `lead.extra` (merge main first if catalog4's change of `columns.within` has
  landed), ADLBCW, Table 14-6.05. Step 5: ADLBHYW, a label above its cells, Table 14-6.06.
  Then the gate, the plants, the review and the report.

## Notes

- The mean NPI-X score of the reference ADQSNPIX is not the mean its
  documentation describes (evidence/npix_mean_spike.py). Reporting it is the
  owner's act.
- SME-159 to SME-169 are free. Lessons are numbered when main is merged.
