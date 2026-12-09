# Track real4

Result: work package real-4 of PLAN.md section 13.3, the 16 descriptive
CSR tables of CDISCPILOT01 (delivery D1, node N2): each built from specs by
both engines, every printed cell equal to the CSR or with one classified
difference and its proof, every cell traced. Worktree
`D:/trial_work/specfirst-real4`, branch `track/real4`, cut from `main`
`da974f5`. Report: docs/reports/real-4.md.

## Passed

- Nothing yet.

## Open

- Step 1, the inventory (2026-12-09): written as "Plan: the inventory" in
  docs/reports/real-4.md. In short:
  - None of the 16 tables is an output of the pilot kit. The kit builds
    five outputs of CDISC's ARS example and five D2 tables (14-3.01,
    14-3.03, 14-3.05, 14-3.11, 14-3.13). E24 (14-2.01, 244 cells) and E25
    (14-5.01, 1,175 cells) are spikes, not machine builds.
  - 89 CSR pages: 1, 1, 1, 3, 1, 1, 16, 1, 15, 2, 2, 33, 5, 4, 1, 2 for
    14-1.01 to 14-7.04 in the order of appendix D.
  - Methods: every statistical method is in the registry (count, percent,
    continuous summary, chi-square, ANOVA, exact Fisher for any r x c).
    New: `count.records` (the events of 14-5.01 and 14-5.02; the house
    names it, the registry lacks it), a p-value display entry (a bound
    above 0.99, a flag below 0.15, trailing and leading zeros, rounding
    twice: E25) and a truncation entry (E25). None before the session
    methods (issue #32) has merged.
  - Layout kinds: the total column, the threshold, the sorts by frequency,
    the zero cell and the lower bound of a p-value exist since std-2c (the
    list under "Next" in docs/state/real.md is out of date). New: K1
    statistics as columns, K2 rows per parameter and visit with
    statistics in columns within arms, K3 column sets by analysis set, K4
    levels of the stub, K5 extra cells on chosen rows, K6 `within` with
    groups and a total row, K7 rows only where a category occurs, K8 the
    count inside a spanner, K9 two datasets in one output.
  - The parser needs P1 to P10 beyond refcheck's format 1, above all
    tables over several pages (P1), cells joined by one blank (P2),
    wrapped labels (P4), headers of several lines (P5) and stub columns
    (P6); the five efficacy grids must stay byte for byte.
  - E28: 14-7.04 from SDTM CM (in the kit) through a spec of our own;
    14-6.03 needs a definition from the SAP, a spec of our own, and may
    move to D2 (PLAN.md section 15).
- Step 2, the fan-out: proposed to the base session on 2026-12-09
  ("Plan: the fan-out"): four parts (real-4a ADSL, real-4b class and term,
  real-4c statistics by visit, real-4d laboratory), the shared pieces
  first by this session, four questions. Waiting for its answer.
- Waiting for refcheck (`origin/track/real`, ADR-032) to merge: until then
  `specfirst.machine.csr`, the reference records and
  gold/exceptions.yaml do not change here.
- Waiting for methods (`track/methods`, issue #32) to merge before any
  registry entry.

## Next

- On the base session's answer: draft ADR-044 (references over several
  pages, levels of the stub, specs of our own in the kit, exceptions by
  part, the registry entries, the parts) and the amendment of real-4 to
  ADR-003 (the layout kinds); send the texts to the base session.
- Once refcheck is on main: merge main, then the shared pieces 1 and 2 of
  the report (the parser, the kit scaffolding and the gate), so the parts
  can start; then the layout kinds in the order the parts need them; the
  registry entries after methods.
- Heavy jobs only under a heavy lock slot (the base session's slots 0 to
  2; slot 0 alone for CDISC CORE). `make install` was run here once, under
  slot 1 (2026-12-09, `doctor: ok`).
