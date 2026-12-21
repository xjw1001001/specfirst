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
- Step 2: `csr-real-5c`, Tables 14-3.02, .04, .06, .08 and .09 equal the CSR or
  have their entries; the cells of 14-3.07 too.
- Step 3, first half: ADNPIMN, evidence/npix_mean_spike.py and Table 14-3.12;
  3 of its 10 differing cells are classified.

## Open

- ADR-053 and the amendments of ADR-003, ADR-015, ADR-032 and ADR-044: the
  texts are with the base session. The proofs `other_records` (7 cells of
  14-3.12) and `in_no_document`, `quoted` for a title (14-3.07) and
  `lead.extra` wait for them.
- `docs/state/sme-review.md` needs the headings SME-150, 151, 155 and 158, from
  the report. Until it has them tests/unit/test_reviewlist.py (2 tests),
  tests/unit/test_pilot_v4.py (1 test) and the check "review list" fail.
- The note of 14-6.04 under 14-6.05 and 14-6.06: the owner's to say.

## Next

- `other_records`, then steps 4 to 7 of the plan.
- Before the next push: a build, for scripts/real4_rule4_scan.py, which reads
  build/csr and build/kits. Its method was run from scratch on every new file.

## Notes

- The mean NPI-X score of the reference ADQSNPIX is not the mean its
  documentation describes (evidence/npix_mean_spike.py). Reporting it is the
  owner's act.
- SME-159 to SME-169 are free. Lessons are numbered when main is merged.
