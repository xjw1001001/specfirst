# std-2b: `specfirst rebuild --diff` on compiled builds (ADR-026)

Work package std-2 (PLAN.md section 13.4), track std, part std-2b of four
(ADR-025, decision 1). PLAN.md section 7.6: "`specfirst rebuild --diff`
recompiles, rebuilds what the graph says is affected, and writes the diff:
every changed cell, before and after, with its trace." The owner's answer
of 2026-12-04 to question 4 of std-2, relayed by the base session: A, it
works on compiled builds, so that std-3's three edits on the pilot work.
The choices within that answer are the executor's, in
docs/decisions/ADR-026.md. PLAN.md, `standard/schemas/`, `catalog@2`,
`open-default@2` and the method registry are not changed; no model was
called.

Commits on track/std, from main `45c48db` (std-2a and its documents
merged): `849ca50` (the part), the fixes of the review's first pass
(`c5cf433`), and the commits of documents after them (this report, its
gate log, the review, docs/state/std.md).

## What changed

- `specfirst rebuild <study> --edit NAME|all [--set ID UNIT VALUE]
  [--decisions FILE] [--diff] [--full] [--out DIR]`
  (`src/specfirst/edit/rebuild.py`). A study is the pilot's own vector on
  its SDTM (`cdiscpilot01`), the test study SEP01 (`sep01`) or the folder
  of a generated kit. A run builds the old vector in full once with the
  scorer's chain (`score.candidate.Machine`), then for each edit:
  - compiles the edited vector; the spec elements that changed are
    `candidate.element_changes` and what it does not name
    (`extra_elements`: a fragment changed outside its columns, lookups and
    row templates; a dataset spec's output columns; another spec file; a
    dataset one compile builds; the main list of contents, per output; the
    reporting event outside its six lists);
  - follows the `derives_from` edges of the old and the new graph from each
    changed element to every ADaM column it reaches, with the shortest path
    (`reach_columns`); a working column, lookup or row template reaches the
    columns whose rule passes through it (`Build.through`);
  - runs again the datasets with a reached column; every other dataset is
    the old build's table, given to the runner;
  - runs again, with the Python engine, the analyses that read a reached
    column, whose ARS element (or its set's, subset's, method's,
    grouping's) changed, or one of whose groupings lists other groups on
    the new data, and every analysis that refers to one of these
    (`affected_analyses`); every other result is the old build's; an
    analysis of the old reporting event that the new one has not is taken
    out (every one when no output is left);
  - builds again the grid of an output whose layout or ARS element changed
    (predicted whole) or whose layout names an affected analysis or named
    one taken out (`layout_analyses`); every other grid, with its cell
    paths, is the old build's;
  - predicts the cells of those grids whose results come from an affected
    analysis or one taken out (`predicted_cells`);
  - writes the diff (`--diff`), build/rebuild/<study>/<edit>.json, canonical
    JSON, not in git: the changed decisions with their old and new values
    and standard-form statements; what was predicted (the cells by ID)
    and what was built again; what changed: ADaM cells per column with the
    path from the changed element, results before and after with the
    names of their groups before and after, printed cells before and after
    with their labels (the old ones too where they differ) and the
    results, analyses and reached columns behind them, the other parts of
    a grid that changed, what waits for a decision and the compile's
    warnings; and what changed without being predicted, which is a
    problem;
  - with `--full`, also builds the edited vector in full and holds the
    rebuild to it (`same`): compiled files, ARS file, layouts, ADaM tables
    by their Arrow IPC bytes in run order, results, groups, grids, outputs
    not produced, cell paths, trace, pending, warnings, a failure without
    the temporary folder of its build (`unpath`). What changed is then
    read from the full build. Without `--full` nothing checks the
    prediction.
- `runner.run_project(..., given=...)` (`src/specfirst/machine/runner.py`):
  a new optional argument, the datasets taken as they are and not run. A
  dataset that reads one gets the given table. Without it every caller
  builds as before; a given dataset the project does not build, or one
  without a column of its plan, is refused.
- The scripted edits (`PILOT_EDITS`, `SEP01_EDITS`): on the pilot, std-3's
  three (`ae.teae.end` to 30 days after the last dose, `demo.age.groups`
  to below 65 and 65 and above, `tfl.columns.total` of the adverse event
  summary to all arms) and four more (`bds.baseline.rule` to the
  scheduled visit BASELINE, `pop.safety.rule` without randomization,
  `tfl.population` to the value the vector has, and `tfl.output.include`
  of the demographics table to not included); on SEP01 the window of 34
  and of 36 days, the Total column, the actual arm taken as planned, the
  rows of the summary cut to "any adverse event", and the summary taken
  out (no output left).
- The gate `std-2b` (`src/specfirst/gates.py`); tests/unit/test_rebuild.py
  (28 tests), tests/rebuild/test_rebuild_planted.py (the planted defects),
  tests/unit/test_gates.py and tests/unit/test_build.py follow. CLAUDE.md
  names the command.

## The result

From the gate's log on the clean clone of `c5cf433` (docs/reports/std-2b.gate.log,
check 5), the command `specfirst rebuild cdiscpilot01 --edit all --full
--diff`:

```
rebuild cdiscpilot01: the old vector (54 decisions) built in full on cdiscpilot01/sdtm in 21.9 seconds
rebuild --diff teae-window on cdiscpilot01/sdtm:
  ae.teae.end (mod-ae-emergence): 'Treatment emergence has no end date.' -> 'Treatment emergence ends 30 days after the treatment end date, that day included.'
  predicted: 2 spec elements; 4 ADaM columns (ADAE.AOCCFL, ADAE.AOCCPFL, ADAE.AOCCSFL, ADAE.TRTEMFL); 11 analyses; outputs Out_AESOCPT, Out_AESUM; 24 cells
  rebuilt: ADaM ADAE (kept: ADSL, ADVS); 11 analyses run again
  changed: ADaM ADAE.AOCCFL 1, ADAE.AOCCPFL 2, ADAE.AOCCSFL 1, ADAE.TRTEMFL 4; 12 results; 2 cells
    Out_AESUM [Any adverse event | Xanomeline High Dose]: '76 ( 90.5)' -> '75 ( 89.3)'
    Out_AESUM [Related adverse event | Xanomeline High Dose]: '70 ( 83.3)' -> '69 ( 82.1)'
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 1.4, full build 21.0
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/cdiscpilot01/teae-window.json
rebuild --diff age-groups on cdiscpilot01/sdtm:
  demo.age.groups (mod-demographics): 'Age groups are below 65, 65 to 80 (80 included), and above 80 years.' -> 'Age groups are below 65 years, and 65 years and above.'
  predicted: 1 spec elements; 1 ADaM columns (ADSL.AGEGR1); 2 analyses; outputs Out_DM; 0 cells
  rebuilt: ADaM ADSL (kept: ADAE, ADVS); 2 analyses run again; groupings listed otherwise: Grp_AGEGR1
  changed: ADaM ADSL.AGEGR1 264; 19 results; 0 cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 1.3, full build 21.3
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/cdiscpilot01/age-groups.json
rebuild --diff total-column on cdiscpilot01/sdtm:
  tfl.columns.total (tfl-ae-summary): 'There is no total column in the adverse event summary table.' -> 'A total column of the adverse event summary table pools all treatment arms.'
  predicted: 13 spec elements; 0 ADaM columns; 9 analyses; outputs Out_AESUM (whole: Out_AESUM); 36 cells
  rebuilt: ADaM none (kept: ADSL, ADAE, ADVS); 9 analyses run again; groupings listed otherwise: Grp_Total_AESUM
  changed: ADaM none; 17 results; 9 cells; output parts {'Out_AESUM': ['columns']}
    Out_AESUM [ | Total]: None -> '(N=254)'
    Out_AESUM [Any adverse event | Total]: None -> '219 ( 86.2)'
    Out_AESUM [Related adverse event | Total]: None -> '185 ( 72.8)'
    Out_AESUM [Serious adverse event | Total]: None -> '3 (  1.2)'
    Out_AESUM [Serious related adverse event | Total]: None -> '2 (  0.8)'
    Out_AESUM [Fatal adverse event | Total]: None -> '3 (  1.2)'
    ... 3 more cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 1.1, full build 21.6
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/cdiscpilot01/total-column.json
rebuild --diff baseline-visit on cdiscpilot01/sdtm:
  bds.baseline.rule (mod-bds-visits): 'Baseline is the last non-missing value on or before the treatment start date.' -> 'Baseline is the last non-missing value at the scheduled visit "BASELINE".'
  predicted: 1 spec elements; 24 ADaM columns (ADVS.ABLFL, ADVS.ADT, ADVS.ADY, ADVS.ANL01FL, ADVS.AVAL, ADVS.AVALU, ADVS.AVISIT, ADVS.AVISITN, ...); 0 analyses; outputs none; 0 cells
  rebuilt: ADaM ADVS (kept: ADSL, ADAE); 0 analyses run again
  changed: ADaM ADVS.ABLFL 259, ADVS.ANL01FL 259, ADVS.AVISIT 259, ADVS.AVISITN 259, ADVS.BASE 382, ADVS.CHG 116; 0 results; 0 cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 20.8, full build 20.1
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/cdiscpilot01/baseline-visit.json
rebuild --diff safety-population on cdiscpilot01/sdtm:
  pop.safety.rule (mod-populations): 'The safety set holds every randomized subject who received at least one dose of study treatment.' -> 'The safety set holds every subject who received at least one dose of study treatment.'
  predicted: 1 spec elements; 4 ADaM columns (ADAE.SAFFL, ADSL.EFFFL, ADSL.SAFFL, ADVS.SAFFL); 26 analyses; outputs Out_AESOCPT, Out_AESUM, Out_DM; 27 cells
  rebuilt: ADaM ADSL, ADAE, ADVS; 26 analyses run again
  changed: ADaM none; 0 results; 0 cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 20.2, full build 19.4
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/cdiscpilot01/safety-population.json
rebuild --diff no-change on cdiscpilot01/sdtm:
  no decision changes
  predicted: 0 spec elements; 0 ADaM columns; 0 analyses; outputs none; 0 cells
  rebuilt: ADaM none (kept: ADSL, ADAE, ADVS); 0 analyses run again
  changed: ADaM none; 0 results; 0 cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 0.9, full build 0.0
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/cdiscpilot01/no-change.json
rebuild --diff demographics-out on cdiscpilot01/sdtm:
  tfl.output.include (tfl-demographics): 'The planned outputs include the demographics table.' -> 'The planned outputs do not include the demographics table.'
  predicted: 25 spec elements; 0 ADaM columns; 13 analyses; outputs Out_DM (whole: Out_DM); 0 cells
  rebuilt: ADaM none (kept: ADSL, ADAE, ADVS); 0 analyses run again, 13 taken out; groupings listed otherwise: Grp_AGEGR1, Grp_ETHNIC, Grp_RACEGR1, Grp_SEX
  changed: ADaM none; 117 results; 0 cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 0.9, full build 20.0
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/cdiscpilot01/demographics-out.json
rebuild: PASS
```

What the seven edits of the pilot show:

- std-3's three edits work on the pilot. The window of 30 days after the
  last dose (`ae.teae.end`) runs ADAE again and keeps ADSL and ADVS; four
  events are no longer treatment-emergent, two cells of the adverse event
  summary change, each with the results and the columns behind it in the
  diff. The age groups run ADSL again and list the grouping `Grp_AGEGR1`
  anew; 264 subjects' AGEGR1 and 19 results change, and no printed cell,
  because the demographics table is not built under layout draft 0 (below).
  The Total column touches no ADaM: the layout and the ARS elements of the
  adverse event summary change (13 elements), the output is predicted
  whole, and its nine new cells are printed.
- Each rebuild is the full build of the edited vector, byte for byte,
  and every change it shows was predicted.
- The rebuild takes 0.9 to 1.4 seconds where the full build takes 20.0
  to 21.6, when ADVS (most of the build's time) is not reached. An edit
  that reaches ADVS takes about as long as a full build: the baseline
  visit (ADVS alone, 20.8 seconds against 20.1) and the safety
  population (all three datasets, 20.2 against 19.4). The rebuild's
  seconds include the compile of the edited vector; the full build takes
  that compile from the machine's cache, so its seconds do not. The full build of `no-change` takes 0.0 seconds
  because the scorer's machine keeps the build of a vector it has built:
  it is the old build, and the rebuild is held to it.
- The safety population is predicted across the three datasets (4
  columns, 26 analyses, 27 cells) and changes nothing on the pilot's data:
  every subject who took a dose was randomized. The prediction is wider
  than the change, and the diff shows both.
- The baseline visit predicts 24 columns of ADVS and changes 6 (ABLFL,
  ANL01FL, AVISIT, AVISITN, BASE, CHG): the baseline rule reads the
  records' order and filter, which the graph records as context
  dependencies of every column of the dataset. No analysis of the pilot's
  vector reads ADVS, so no result changes.
- The demographics table taken out (`tfl.output.include` of
  `tfl-demographics` to not included) runs no dataset; its 13 analyses
  are taken out and their 117 results go, all predicted; no printed cell
  changes, because the table was not produced under layout draft 0. The
  line "groupings listed otherwise" names the four groupings that went
  with the table (`Grp_AGEGR1`, `Grp_ETHNIC`, `Grp_RACEGR1`, `Grp_SEX`):
  listed by the old build, not by the new one.

The same check on SEP01 (`specfirst rebuild sep01 --edit all --full
--diff`), from the same log:

```
rebuild sep01: the old vector (34 decisions) built in full on sep01/reference in 0.6 seconds
rebuild --diff window-34 on sep01/reference:
  ae.teae.end (mod-ae-emergence): 'Treatment emergence ends 35 days after the treatment end date, that day included.' -> 'Treatment emergence ends 34 days after the treatment end date, that day included.'
  predicted: 1 spec elements; 4 ADaM columns (ADAE.AOCCFL, ADAE.AOCCPFL, ADAE.AOCCSFL, ADAE.TRTEMFL); 6 analyses; outputs Out_AESUM; 18 cells
  rebuilt: ADaM ADAE (kept: ADSL, ADVS); 6 analyses run again
  changed: ADaM ADAE.AOCCFL 1, ADAE.AOCCPFL 1, ADAE.AOCCSFL 1, ADAE.TRTEMFL 1; 2 results; 1 cells
    Out_AESUM [Any adverse event | Placebo]: '2 ( 66.7)' -> '1 ( 33.3)'
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 1.1, full build 0.6
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/sep01/window-34.json
rebuild --diff window-36 on sep01/reference:
  ae.teae.end (mod-ae-emergence): 'Treatment emergence ends 35 days after the treatment end date, that day included.' -> 'Treatment emergence ends 36 days after the treatment end date, that day included.'
  predicted: 1 spec elements; 4 ADaM columns (ADAE.AOCCFL, ADAE.AOCCPFL, ADAE.AOCCSFL, ADAE.TRTEMFL); 6 analyses; outputs Out_AESUM; 18 cells
  rebuilt: ADaM ADAE (kept: ADSL, ADVS); 6 analyses run again
  changed: ADaM none; 0 results; 0 cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 1.0, full build 0.6
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/sep01/window-36.json
rebuild --diff total-column on sep01/reference:
  tfl.columns.total (tfl-ae-summary): 'There is no total column in the adverse event summary table.' -> 'A total column of the adverse event summary table pools all treatment arms.'
  predicted: 11 spec elements; 0 ADaM columns; 7 analyses; outputs Out_AESUM (whole: Out_AESUM); 28 cells
  rebuilt: ADaM none (kept: ADSL, ADAE, ADVS); 7 analyses run again; groupings listed otherwise: Grp_Total_AESUM
  changed: ADaM none; 13 results; 7 cells; output parts {'Out_AESUM': ['columns']}
    Out_AESUM [ | Total]: None -> '(N=9)'
    Out_AESUM [Any adverse event | Total]: None -> '6 ( 66.7)'
    Out_AESUM [Related adverse event | Total]: None -> '2 ( 22.2)'
    Out_AESUM [Serious adverse event | Total]: None -> '2 ( 22.2)'
    Out_AESUM [Serious related adverse event | Total]: None -> '1 ( 11.1)'
    Out_AESUM [Fatal adverse event | Total]: None -> '1 ( 11.1)'
    ... 1 more cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 0.9, full build 0.6
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/sep01/total-column.json
rebuild --diff actual-arm on sep01/reference:
  trt.actual.source (mod-treatment): 'Actual treatment is the actual arm of the subject (DM.ACTARM).' -> 'Actual treatment is the same as planned treatment.'
  predicted: 1 spec elements; 3 ADaM columns (ADAE.TRTA, ADSL.TRT01A, ADVS.TRTA); 7 analyses; outputs Out_AESUM; 21 cells
  rebuilt: ADaM ADSL, ADAE, ADVS; 7 analyses run again
  changed: ADaM ADSL.TRT01A 1, ADVS.TRTA 2; 11 results; 11 cells
    Out_AESUM [ | Low Dose]: '(N=3)' -> '(N=4)'
    Out_AESUM [ | High Dose]: '(N=3)' -> '(N=2)'
    Out_AESUM [Any adverse event | Low Dose]: '2 ( 66.7)' -> '2 ( 50.0)'
    Out_AESUM [Any adverse event | High Dose]: '2 ( 66.7)' -> '2 (100.0)'
    Out_AESUM [Related adverse event | Low Dose]: '1 ( 33.3)' -> '1 ( 25.0)'
    Out_AESUM [Related adverse event | High Dose]: '1 ( 33.3)' -> '1 ( 50.0)'
    ... 5 more cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 1.0, full build 0.6
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/sep01/actual-arm.json
rebuild --diff rows-any on sep01/reference:
  tfl.ae.summary.rows (tfl-ae-summary): 'The rows of the adverse event summary table are any event, related events, serious events, serious related events, fatal events, and events leading to discontinuation of study treatment.' -> 'The rows of the adverse event summary table are, in this order, ANY.'
  predicted: 12 spec elements; 0 ADaM columns; 5 analyses; outputs Out_AESUM (whole: Out_AESUM); 21 cells
  rebuilt: ADaM none (kept: ADSL, ADAE, ADVS); 0 analyses run again, 5 taken out
  changed: ADaM none; 30 results; 15 cells; output parts {'Out_AESUM': ['rows']}
    Out_AESUM [Related adverse event | Placebo]: '0 (  0.0)' -> None
    Out_AESUM [Related adverse event | Low Dose]: '1 ( 33.3)' -> None
    Out_AESUM [Related adverse event | High Dose]: '1 ( 33.3)' -> None
    Out_AESUM [Serious adverse event | Placebo]: '0 (  0.0)' -> None
    Out_AESUM [Serious adverse event | Low Dose]: '1 ( 33.3)' -> None
    Out_AESUM [Serious adverse event | High Dose]: '1 ( 33.3)' -> None
    ... 9 more cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 1.0, full build 0.6
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/sep01/rows-any.json
rebuild --diff summary-out on sep01/reference:
  tfl.output.include (tfl-ae-summary): 'The planned outputs include the adverse event summary table.' -> 'The planned outputs do not include the adverse event summary table.'
  predicted: 23 spec elements; 0 ADaM columns; 7 analyses; outputs Out_AESUM (whole: Out_AESUM); 21 cells
  rebuilt: ADaM none (kept: ADSL, ADAE, ADVS); 0 analyses run again, 7 taken out
  changed: ADaM none; 39 results; 21 cells; output parts {'Out_AESUM': ['titles', 'columns', 'rows', 'footnotes']}
    Out_AESUM [ | Placebo]: '(N=3)' -> None
    Out_AESUM [ | Low Dose]: '(N=3)' -> None
    Out_AESUM [ | High Dose]: '(N=3)' -> None
    Out_AESUM [Any adverse event | Placebo]: '2 ( 66.7)' -> None
    Out_AESUM [Any adverse event | Low Dose]: '2 ( 66.7)' -> None
    Out_AESUM [Any adverse event | High Dose]: '2 ( 66.7)' -> None
    ... 15 more cells
  the full build of the edited vector: the same, byte for byte
  seconds: rebuild 1.0, full build 0.6
  diff: /tmp/specfirst-clean-tpUhWq/specfirst/build/rebuild/sep01/summary-out.json
rebuild: PASS
```

On SEP01 a rebuild takes longer than the full build: its data are a few
rows, the rebuild compiles the edited vector (the full build then takes
that compile from the machine's cache) and lists the old build's
groupings once. The window of 36 days is predicted (ADAE, 18 cells) and
changes nothing; the window of 34 days changes one cell; the actual arm
taken as planned changes TRT01A of one subject in ADSL and TRTA of two
ADVS records, and 11 cells of the summary (the column headers go from 3
and 3 subjects to 4 and 2); ADAE.TRTA is predicted and does not change.
The rows cut to "any adverse event" take 5 analyses out (30 results, 15
cells go; the row "any adverse event" stays); the summary taken out
leaves no reporting event: all 7 analyses, 39 results and 21 cells go,
and every part of the grid.

## P1 of the diff

Check 6 of the gate builds each study again with a new machine, rebuilds
every scripted edit and compares the canonical JSON with the file check 5
wrote: "the same bytes" for all thirteen (seven of the pilot, six of
SEP01). A diff holds no time: the seconds are printed, never written.
Each line of check 6 also gives the diff's SHA-256 (review F6). On the
clean clone of `c5cf433` the thirteen equal the SHA-256 of the same
diffs written in the worktree by another process (another hash seed,
another folder): 13 of 13. For example `teae-window`, `a1ae1d0b...`,
and `summary-out`, `89702495...`, in both.

## The planted defects

Rule R5, tests/rebuild/test_rebuild_planted.py on SEP01 (check 7 of the
gate, `SPECFIRST_STRICT=1 pytest tests/rebuild -s -q`, 9 passed). Each
plant changes one set the graph predicts (`rebuild.Plants`); the check
names each:

| Case | Planted | Found |
| --- | --- | --- |
| C1-edits | none: every edit of SEP01 | the same as the full build, nothing unpredicted; the window of 34 days runs ADAE alone and changes cells; the window of 36 days is predicted (ADAE, 18 cells) and changes nothing; the Total column runs no dataset and is predicted whole; the rows cut to "any adverse event" take 5 analyses out, and their results are what changes; the summary taken out leaves no event and takes every analysis out, every cell going |
| C2-own-value | the window set to the value the vector has | no decision changes; nothing predicted, nothing run again, nothing taken out; no problem |
| C3-kit | none: a generated kit's folder (seed unit-score, kit 7), `ae.teae.end`, `tfl.columns.total` and `demo.age.groups` changed at once by `--set` | "rebuild: PASS"; three decisions in the diff, the same as the full build, nothing unpredicted |
| R1-skip | the window of 34 days, ADAE not run again | "the rebuild and the full build: ard: 2 differ", "grids: 1 differ, for example Out_AESUM", "ADaM ADAE: the tables differ in adam:ADAE.AOCCFL, adam:ADAE.AOCCPFL, adam:ADAE.AOCCSFL, adam:ADAE.TRTEMFL" |
| R2-edge | the actual arm taken as planned, every derives_from edge whose source is an ADSL column dropped | "not predicted: columns adam:ADVS.TRTA", "ADaM ADVS: the tables differ in adam:ADVS.TRTA" (only ADSL is run again) |
| R3-stale | the window of 34 days, the analyses of any adverse event not run again | "not predicted: cells cell:Out_AESUM/r2/c1", "not predicted: results ard:An_AESUM_ANY/Mth_CatSumm_n/Grp_TRT01A_3" and its percent, "ard: 2 differ", "grids: 1 differ" |
| R4-cell | the window of 34 days, no cell predicted | "not predicted: cells cell:Out_AESUM/r2/c1"; the rebuild is the full build |
| R5-element | the window of 34 days, the changed spec elements dropped | nothing predicted or run again; "not predicted: columns adam:ADAE.TRTEMFL" (and AOCCFL, AOCCPFL, AOCCSFL), "not predicted: results", "not predicted: cells", "ADaM ADAE: the tables differ", "ard: 2 differ", "grids: 1 differ" |
| R6-output | the window of 34 days, no output built again | the old grid kept: "not predicted: cells cell:Out_AESUM/r2/c1", "grids: 1 differ, for example Out_AESUM" |

The unit tests (tests/unit/test_rebuild.py, 28) hold the parts on small
cases: what `extra_elements` names (a fragment's other parts, a dataset
spec's columns, another spec file, the main list of contents per output,
the reporting event), `reach_columns` (a path through a working column,
every column, the shortest path), `affected_analyses` (by a read column,
an ARS element, a listed grouping, a reference), `layout_analyses`, the
changes of columns, results (with the names of their groups) and cells
(with their old labels), `same`, `unpath`, `problems`, `predicted_cells`
(an analysis taken out included), `Study.edited`, and the command's
failures without a traceback. tests/unit/test_build.py runs the toy kit
with a given ADSL and refuses a given dataset the project does not build
or one without a column of its plan. tests/unit/test_gates.py checks that
the gate has its checks, that the check "rebuild" fails when one study
fails, and that P1 fails on a diff that differs from the one written or
was not written.

## What it does not do

- Under layout draft 0 the chain builds the grids of `count_percent` rows
  only (`specfirst.gen.display`): on the pilot the adverse event summary,
  `Out_AESUM`. The demographics table and the table by organ class and
  term are not produced (the same in the old, the rebuilt and the full
  build), so the age groups change ADSL and 19 results and no printed
  cell. std-2c moves the house templates to layout v0 (ADR-024, decision
  4); the rebuild already reads the main list of contents for it.
- The prediction is static: it comes from the specifications and the ARS
  file, not from the data, apart from the groups a data-driven grouping
  lists. It may be wider than the change (the safety population: 4
  columns, 26 analyses and 27 cells predicted, nothing changed, because on
  the pilot's data every subject who took a dose was randomized; the
  baseline visit: 24 ADVS columns predicted, 6 changed, because filters,
  keys and ordering are context dependencies of every column of a dataset
  in the graph). A wider prediction costs time, not correctness: what is
  predicted is built again.
- The old build lives in memory for one run; nothing is kept between runs
  (ADR-026, decision 2). A store of builds is std-3's, with the decision
  log, the Changes view and the `edit-decision` skill.
- A build with its ADaM given (stage T) skips the ADaM step; no edit of the
  gate runs one.
- The real kit's build from Pilot 7's specifications is not rebuilt (the
  answer B to question 4, not taken).

## The gate

`scripts/clean_clone_gate.sh std-2b` on `c5cf433`: a fresh clone with a
fresh install and fetch, under the heavy lock. Log:
docs/reports/std-2b.gate.log.

```
PASS  environment          0.4 s
PASS  pins                 1.2 s
PASS  lint                 0.1 s
PASS  unit tests         608.1 s
PASS  rebuild            204.9 s
PASS  P1 of the diff     201.1 s
PASS  planted defects     36.1 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE std-2b: PASS
```

Unit tests: 1620 passed, 55 deselected (the tests marked `evidence`).

Clean clones. Each run of `scripts/clean_clone_gate.sh`, one after
another under the heavy lock; the logs are in build/gates/<wp>/clone/
(not in git; std-2b's is docs/reports/std-2b.gate.log):

| Gate | Commit | Checks | Unit tests | Result |
| --- | --- | --- | --- | --- |
| std-2b | `c5cf433` | 9 | 1620 passed | PASS |
| real-3 | `c5cf433` | 19 | 1620 passed | PASS |

real-3 builds the five kits of CDISC's ARS example with
`runner.run_project`, the function that gained the optional `given`; its
P1, P2, results, grids, recompute, review and planted defects pass. The
other callers of the runner (the scorer, the generator's gold, the check
by result) pass `given` nowhere and are covered by the unit tests. The
commits after `c5cf433` change documents only.

## The review's first pass

docs/reports/std-2b.review.md, pass 1 on `849ca50`: not signed, one
blocking finding. The clean clone of `849ca50` was stopped (its own
gate's TERM; the clone was deleted). What changed for each, in
`c5cf433`:

| Finding | Fix |
| --- | --- |
| F1 (blocking): an edit that takes analyses out, or leaves no reporting event, fails the check although the rebuild is right | an analysis of the old event that the new one has not is taken out and predicted (`Prediction.removed`), with its results and cells; no event left takes out every old analysis and output; an output whose layout named one is built again. New scripted edits: `demographics-out` on the pilot (13 analyses taken out), `rows-any` and `summary-out` on SEP01 (5 and all 7; no event left) |
| F2: without `--full` a miss of the prediction is silent | stated in ADR-026 ("What it does not do"), the module's text and CLAUDE.md: `--full` is the only check of the prediction |
| F3: std-3's gate asks predicted cells to equal the observed diff; the diff wrote only their count | the diff lists the predicted cells by ID; ADR-026 leaves the reading of "equal" to std-3 (the prediction is wider by design) |
| F4: results and cells matched by positional IDs | a changed result names its groups before and after; a changed cell gives its old labels where they differ |
| F5: a failing edited vector fails the check for the wrong reason (edges and through set before yamaa ran) | set once the ADaM is built, as the full build sets them; failures compared and written without the build's temporary folder (`unpath`) |
| F6: P1 in the gate's own process cannot see a hash-seed dependence | P1 logs the SHA-256 of each diff; the clean clone's are compared with the worktree's (below) |
| F7: plants and controls missing; the kit-folder study never run; a malformed kit ends in a traceback | plants R5-element and R6-output; control C3-kit (a generated kit, three decisions at once); `KitError` and a failing edit end in FAIL lines (unit test). No plant for a grouping listed otherwise: why in ADR-026, decision 8 |
| F8: report text (what the rebuild compiles; R2 wording; the worktree's block) | below and in the sections above |
| F9: notes | pending and warnings changes are shown in the diff; a given table must have its plan's columns (`RunnerError`; unit test on the toy kit); CLAUDE.md names `--out`; the fragment branch of `extra_elements` is kept and said not to occur today (ADR-026) |

On F8: the rebuild compiles the edited vector; the old vector's compile
and graph come from the old build (the scorer's machine keeps every
compile), and the full build takes the edited vector's compile from the
same cache, so the full build's seconds leave the compile out and the
rebuild's include it.

## The review's second pass

docs/reports/std-2b.review.md, pass 2 on `c5cf433`: signed on the
condition that the clean-clone gate std-2b passes on `c5cf433` and that
the SHA-256 of each diff in its P1 lines equals that of the same diff
in the worktree. Both hold (above): the condition is met.

G1 (the times include the compile of the edited vector in the rebuild,
not in the full build) and G2 (seven edits of the pilot, the
demographics table taken out, what "groupings listed otherwise" names)
are fixed in this report. Left open, none of them blocking and none
occurring on the scripted edits; they wait for std-3, which runs the
loop on edits outside the scripted ones:

- G3: the branch that builds again an output whose old layout named an
  analysis taken out, while the output itself stays and its layout does
  not change, is reached by no edit, plant or unit test (each removal
  takes the output whole or takes it out).
- G4: `_groups_of` stops at the first group number without a grouping;
  an analysis whose first grouping is compared and whose second is
  listed by ID would get no group names on its count rows. Neither study
  has one.
- G5 (the rest of F5): the rebuild builds the graph before it runs
  yamaa, the full build after; a vector on which both fail would give two
  error texts, and `same()` would fail it under `--full` for a reason
  that is not the prediction. No such vector is known.
- G6 (a note): the runner's given check refuses a missing column, not an
  extra one or another order; that can only follow a missed prediction,
  which `--full` sees in the table bytes.
