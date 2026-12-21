# Track real5

Result: work package real-5 of PLAN.md section 13.3, the nine remaining
model-based CSR tables of CDISCPILOT01 (delivery D2): 14-3.02, 14-3.04,
14-3.06, 14-3.07, 14-3.08, 14-3.09, 14-3.12, 14-6.05 and 14-6.06. With the
five of real-5a and real-5b the gate `real-5` holds all 14, and all 30 CSR
tables are built. Worktree `D:/trial_work/specfirst-real5`, branch
`track/real5`, cut from `56a60487`, the final commit of track/real4. Report:
docs/reports/real-5.md.

## Passed

- Nothing yet.

## Open

- Step 1, the inventory and the plan (2026-12-21): written as "Plan: the
  inventory" in docs/reports/real-5.md, sent to the base session. No code
  before its approval. In short: 847 cells, 698 printed; 810 expected equal,
  37 classified `rule_choice`; no new method; ADR-053 and amendments of
  ADR-003, ADR-015 and ADR-032 to write; events `csr-real-5c` and
  `csr-real-5d`.

## Next

- The base session's answer to the five open points of the plan.
- Then the order of work in the plan, step 1: the two parser rules with
  their tests, and the lock of the references.

## Notes

- Measured in scratch only: nothing of the plan's numbers is in the kit or
  checked by an engine yet. No unit test, build or gate has run on this
  branch.
- The reference ADQSNPIX's mean score is not the mean its documentation
  describes (report, "The NPI-X mean"). Reporting it is the owner's act.
- SME-150 to SME-157 are planned, SME-158 to SME-169 free. Lessons are
  numbered when main is merged.
