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
    move to D2 (PLAN.md section 15). PHUSE (`phuse`, `398a6d3`) and
    Atorus (`atorus`, `fc8d658`) are pinned sources: their copies and
    programs are hints, read from the fetch cache through specfirst's own
    fetch and readers, never written there by hand; the CSR is the only
    reference.
  - refcheck's parser (`319dcae`), run in a scratch copy on the 89 pages:
    8 parse complete, 81 fail in the header (no line of counts 26, a count
    inside a spanner 37, a line of sub-labels 16, a typing error 1, stub
    columns 1).
- Step 2, the fan-out: agreed by the base session on 2026-12-09 (report,
  "The base session's answers"). Four parts: real-4a ADSL (14-1.01,
  14-1.02, 14-1.03, 14-2.01, 14-4.01), real-4b class and term (14-5.01,
  14-5.02, 14-7.04), real-4c statistics by visit (14-3.10, 14-7.01 to
  14-7.03), real-4d laboratory (14-6.01 to 14-6.04; a split decided when
  it is about to start). This session owns every shared file and builds
  the shared pieces first; the base session makes the parts' worktrees
  from `track/real4` and starts them: real-4a and real-4b when shared
  piece 2 is pushed (this session tells it), real-4c when its layout
  kinds are in, real-4d last. One fresh-context review per part before it
  merges into `track/real4` (it signs the part's parsed grids against the
  page images, and its exceptions), and one final review of real-4 before
  main.
- Waiting for refcheck (`origin/track/real`, ADR-032) to merge: until then
  `specfirst.machine.csr`, the reference records and
  gold/exceptions.yaml do not change here.
- Waiting for methods (`track/methods`, issue #32) to merge before any
  registry entry.

- ADR-044, approved by the base session for the owner on 2026-12-09
  (decisions 1 to 7; decisions 3 and 5 listed for the owner's reading):
  the parts and their reviews; references over several pages, with grids
  of format 1 kept byte for byte; how an ambiguous page is read (a closed,
  tested `reading`, never our layout); stub levels in grid schema 0; specs
  of our own under `gold/adam/` (`build.own_project`); exceptions by part
  (`build.exceptions` a list, one entry per thing); `count.records`,
  `display.pvalue`, `display.truncate` after methods. Its consequences for
  later: `count.records` moves the `machine` hash (the base session
  orders the merges with rounds and exam); the kit-folder sentence of
  CLAUDE.md names `gold/adam/` and `gold/exceptions/` (changed in place,
  CLAUDE.md stays under 60 lines); CHANGELOG.md lists ADR-044 at the
  merge into main.

## Next

- The layout kinds go into an amendment of real-4 to ADR-003 as each is
  built.
- Once refcheck is on main: merge main, then the shared pieces 1 and 2 of
  the report (the parser, the kit scaffolding and the gate), and tell the
  base session when piece 2 is pushed; then the layout kinds in the order
  the parts need them; the registry entries after methods.
- Heavy jobs only under a heavy lock slot (rule of the base session after
  ops merged, main `5b02b63`, the amendment of ADR-034). Slots 0 and 1 are
  the code's: `python -m specfirst.resources hold JOB -- CMD`, or
  `specfirst gate`, `specfirst build` and `scripts/clean_clone_gate.sh` by
  themselves, with no `flock` or `taskset` by hand; never queue by hand on
  slot 0 or 1 (lesson 127). Until ops' SLOTS=4 is on main, slots 2 and 3
  stay by hand: `flock /run/lock/specfirst-heavy.2.lock taskset -c 8-11
  env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.2.lock CMD` (slot 3:
  `.3.lock`, `12-15`), never with CDISC CORE, which no real-4 job needs.
  Each job queued by hand gets its own output files. `make install` was
  run here once, under slot 1 (2026-12-09, `doctor: ok`).
- Stop a process only by a pid checked three ways: its `/proc/<pid>/cwd`
  is this checkout or the session's scratch folder, its parent chain leads
  to our own script, and its line in /proc/locks says whether it holds or
  waits. Never a `pkill` or `pgrep -f` pattern, `fuser`, or a command line
  alone.
