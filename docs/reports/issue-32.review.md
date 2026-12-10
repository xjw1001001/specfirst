# Issue #32 Survival conventions: independent review, pass 1

Reviewer: an independent agent with a fresh context (rule R7), which wrote
none of the work. Date: 2026-12-09. Reviewed: branch `track/methods`,
`da974f5..eed957e` (commit `80f6b22`, the survival conventions, and its
child `eed957e`, ADR-045 accepted and the median of both engines written
again from statement 7), against `main` at `da974f5`.

Read: CLAUDE.md; issue #32 and its comment (gh issue view 32 --comments);
docs/decisions/ADR-045.md; docs/reports/issue-32.md (a draft: its verdict
and "Commands and outputs" are open, which is not a finding);
docs/state/methods.md; docs/lessons.md (rows 119 to 121);
standard/methods/README.md (rules I20 to I23); the three new entries
`estimate.km_product_limit`, `test.logrank`, `model.cox_ph`; the three
vector files; src/specfirst/machine/{methods,kmdata,ard,ars,registry}.py;
r/specfirstr/R/{methods,models,engine,vectors}.R, run.R, README.md;
src/specfirst/recompute/{rwrite,static,generate}.py; src/specfirst/gates.py
(gate `issue-32`); tests/methods/{oracle,oracle_survival,test_methods}.py
and README.md; tests/survival/test_survival_pilot.py;
tests/unit/{test_kmdata,test_survival_engines,test_recompute_survival}.py;
src/specfirst/harness/api.py (`prompt_files`) and the kept binding.json of
read-2a; env/engines.json. R survival 3.8-12's own `quantile.survfit`,
`doquant`, `findq` and `survfit_confint` were printed from the pinned
installation to check statements 6 and 7; the CAMIS page
https://psiaims.github.io/CAMIS/Comp/r-sas_survival.html was read for the
SAS claims.

Probes, all under WSL as `MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -u root --
bash <script>`, each script starting `cd /mnt/d/trial_work/specfirst-methods
&& . scripts/env.sh` and running `nice -n 10 taskset -c 6`; scripts and
outputs in the reviewer's scratch folder, nothing written to the checkout
but this file, nothing to the fetch cache (read only). No gate, no full
suite.

```
$ python -m pytest -q -p no:cacheprovider tests/unit/test_kmdata.py
6 passed in 2.79s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_survival_engines.py
5 passed in 27.10s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_recompute_survival.py
4 passed in 9.74s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_registry.py
26 passed in 6.36s
```

## Findings

### F1 (blocking): the R engine fails on a Kaplan-Meier cell without records

r/specfirstr/R/methods.R:263, in `km_table`:
`rows <- data.frame(time = times, n = 0, d = 0, c = 0, s = 1, v = 0)`. With
no records (or none with a time and a censor value) `times` has length 0
and `data.frame` refuses a column of length 1 beside one of length 0.
Statement 9 and rule I21 say such a cell gives the counts 0 and the median
and its limits missing; the Python engine does (`km empty: {'n_events': 0,
...}`), the R engine stops. The two vectors "no records" and "records
without a time only" (tests/methods/estimate_km_product_limit.json) take
this path, so the R vector run aborts as a whole:

```
$ Rscript --vanilla r/specfirstr/run.R --vectors km_in.json km_out.json   # the 16 KM cases
Error in data.frame(time = times, n = 0, d = 0, c = 0, s = 1, v = 0) :
  arguments imply differing number of rows: 0, 1
Calls: run_vectors ... vector_result -> m_km_summary -> km_table -> data.frame
exit 1
$ Rscript --vanilla r/specfirstr/run.R --vectors km_rest.json km_rest_out.json   # without the two
R vectors: 14 cases of 1 methods
exit 0
$ Rscript --vanilla r/specfirstr/run.R --vectors curve_in.json curve_out.json   # km_curve, 16 inputs
Error in data.frame(time = times, n = 0, d = 0, c = 0, s = 1, v = 0) : ...
Calls: run_vectors ... vector_result -> km_curve -> km_table -> data.frame
exit 1
```

So the gate's check "method vectors" fails twice: `r-vectors` (all R
vectors in one run) and `survival` (tests/methods/test_methods.py:416 hands
every KM input to `km_curve` in R). In a build, an arm of defined groups
with no record in the analysis set stops the R engine for the whole event.
The report's line "the vectors (16 cases) ... pass as multisets" cannot
hold yet. No test of the engines has an empty cell.

Fix: build the frame with `numeric(length(times))` columns (or return the
empty result before it), and add an empty cell to
tests/unit/test_survival_engines.py (a third arm with no record), so that
both engines are held to rule I21 on an event, not only on vectors.

### F2 (blocking): a plant of the check `survival` raises instead of counting

tests/methods/test_methods.py:458-464 plants "a censored record at an event
time not at risk at it" by moving each such censored record to `t - 0.5`.
The vector "a time of 0" has an event and a censored record at time 0; the
plant gives it the time -0.5, and `methods.km_summary` raises, as statement
1 asks (src/specfirst/machine/methods.py:327). `_seen` does not catch it,
so the check errors. The same construction, run by hand:

```
KM ci_transform always log_log: 3
KM confidence_level always 95: 1
...
  File ".../src/specfirst/machine/methods.py", line 327, in time_records
    raise MethodError(f"{where}: a negative time, {t!r}")
specfirst.machine.methods.MethodError: estimate.km_product_limit: a negative time, -0.5
```

Fix: plant the move only where it stays at or above 0 (or move the record
to the midpoint between the previous distinct time and t, and leave out a
tied time 0).

### F3 (blocking): the Kaplan-Meier vectors do not see the risk-set plant

With the case of F2 left out, no Kaplan-Meier vector changes when the
censored records of a tied time leave its risk set: their results are the
counts, the median and its limits, and none of the medians moves. The
log-rank vectors see the same plant.

```
KM cases where the plant would give a negative time: ['a time of 0']
KM censored at an event time not at risk (other cases): 0
LR censored at an event time not at risk: 7
KM censored at an event time counted as an event: 9
LR never stratified: 3
```

So rule R5 is not met for the convention the issue names first for the
Kaplan-Meier estimate (statement 2, "a record censored at t is at risk at
t"): the check `survival` asks `seen > 0` for this plant and would fail once
F2 is fixed, and the vector named "events and censored records at the same
times: the censored records at risk" does not separate the two rules. The
report ("Planted defects", row "the risk set at a tied time", "Seen by
`survival`"; "Each checker first failed on its plant") and ADR-045 decision
6 claim more than the vectors show. The curve data (kmdata, n(t) and S(t))
do separate it, but they are not this plant.

Fix: add a vector whose median moves, for example time
[1, 2, 2, 2, 2, 2, 5, 6], censor [0, 0, 0, 1, 1, 1, 0, 0]: median 5 under
statement 2, 2 when the three censored records leave the risk set at 2. R
survival agrees with 5:

```
at risk (statement 2): {'n_events': 5, 'n_censored': 3, 'median': 5.0, 'median_lower_cl': 1.0, 'median_upper_cl': None}
planted, censored before the events at 2: {..., 'median': 2.0, 'median_lower_cl': 1.0, 'median_upper_cl': None}
survival::survfit + quantile (log-log): quantile 5, lower 1, upper NA
```

### F4 (not blocking): a SAS claim the cited source does not make

ADR-045, Context (lines 33-35): "SAS reports the upper limit as not
estimable where the curve stays at 1/2 to the last time, as the CAMIS
comparison describes"; decision 3 and the report's choice 3: "also where
SAS reports a limit as not estimable"; ADR "Not decided here", the report's
"Not done here" and docs/state/methods.md: "The SAS rule for a median limit
that is not estimable". The CAMIS page says the opposite quantity: in its
example S(t) is 1/2 from day 87 to the censored last time 118; R gives the
median (87 + 118) / 2 = 102.5, while SAS, which looks for the first time
with an estimate below 0.5, reports the median itself as not evaluable
(NE). The page says nothing of the limits there. Also, "A listing or the
data of a figure may still put the censored row before or after the event
row; SAS and R differ" (ADR Context; the kmdata docstring) has no cited
source; the issue only says reference outputs may list either order.

Fix: say that SAS reports the median as not estimable there (the vector
"the curve ends at 1/2: the median is halfway to the last time" is the
case: 3 by statement 7, NE in SAS), and frame the SME point (SME-79 to
SME-84) on the median; write "programs may differ" for the row order, or
cite a source.

### F5 (not blocking): the translated median is in the pushed history

The tree at `eed957e` holds no code of survival: no `findq`, `doquant`,
`survfit_confint`, `coxph.fit` or `approx(` call (but pytest.approx)
anywhere in the checkout, and the new
`km_median` (src/specfirst/machine/methods.py:384,
r/specfirstr/R/methods.R:329) is written in terms of C, from statement 7.
It follows statement 7 (the point (0, 1); the first point of each value,
missing values one value; a and b the times of the largest values at most
1/2 + 2^-26 and 1/2 - 2^-26; the last-point rule with T) and gives
survival's own answers, rising and missing values included:

```
R km_median against survival's findq: 19928 curves, 0 differ
Python km_median against survival's findq: 19928 curves, 0 differ
```

(random curves on 0..12 with values in {1, 0.9, 0.75, 0.6, 0.5, 0.5 +/- 1e-9,
0.4, 0.25, 0.1, 0, NaN}, a third of them falling.) But `80f6b22`, whose
`km_median` followed `findq` step by step (the report says so), is on
`origin/track/methods` (`git branch -r --contains 80f6b22`), and a merge
commit into `main`, as this repository merges tracks, makes it reachable
from `main` too. ADR-045 decision 1 ("No code of survival is copied or
translated into specfirst") holds for the tree, not for the history.

Fix: merge this work package into `main` as one squashed commit (the tree of
`eed957e` on `da974f5`), or rewrite the branch (a force push: the owner's
act), and say which in the report's "Licence of survival".

### F6 (not blocking): the Cox script does not carry out statement 8

src/specfirst/recompute/rwrite.py:649 (`cox`) fits `survival::coxph` and writes
its coefficients whatever the data. Where statement 8 makes every result
missing (the engine returns NA: probe "cox group without event" and "cox
factor level without event" give NA for every operation), the script writes
numbers, so a correct ARD is reported `differs`; without the reference's
records `relevel` stops the script. On a group without an event:

```
warning: Ran out of iterations and did not converge
coef -21.44992 se 28762.08
```

The ANCOVA templates have the same kind of gap (a `stopifnot` for a factor
of one level), so this follows the house's practice, and a false `differs`
is seen, not hidden. Fix: write NA rows in the script when the reference has
no model records, fewer than 2 groups or no event remain, a group has no
event, or coxph warns; or state the gap in the report.

### F7 (not blocking): minor gaps

- r/specfirstr/R/engine.R:261-266: the comment of `strata_tables` ("The
  tables of a stratified test ...") now stands above `time_to_event`;
  `strata_tables` lost it. Move it back.
- The data set without tied event times in tests/methods/model_cox_ph.json
  is given under efron and discrete only. Statement 3 says the three are
  equal there; a breslow case on the same records would let the check
  `survival` show all three together, as it shows them apart.
- The scope of "a negative time is an error" differs: the engines check the
  records of a cell (Kaplan-Meier) or the model records (Cox), the scripts
  every record of the analysis set (`stopifnot(all(records$AVAL >= 0))`),
  so a negative time outside every group fails only the script. Statement 1
  speaks of "the records" of the cell; either is defensible, but say which.

## Answers to the questions of the brief

1. Acceptance of #32. Pairs of ties: on the tied data set of
   model_cox_ph.json the hazard ratios are 0.8318 (breslow), 0.8369
   (efron), 0.7902 (discrete), each confirmed by `survival::coxph` called
   directly (largest relative difference 1.9e-15); on the pilot's ADTTE the
   three ties give 4.983/5.026/5.074 (High Dose) and 4.119/4.148/4.176 (Low
   Dose). KM comparison by multiset: tests/unit/test_kmdata.py (6 passed)
   passes on swapped and reversed rows and fails on a censored record
   counted as an event and on a row moved to another time;
   test_survival_engines.py's curve test holds the R and Python rows apart
   by place and equal as multisets. Options of the CI of the median: the
   transform (log_log, log, linear) and the level (90, 95, 99), every value
   in a vector; the method is Brookmeyer-Crowley, fixed, not an option.
   Stratified log-rank: option `strata`, three stratified vectors. Each
   statement cites a public source; the SAS ones are secondary (F4). Held
   back by F1 to F3.
2. Statements. Kaplan-Meier and Greenwood (statements 2, 3, 5) and the three
   transforms (statement 6) are right and agree with `survfit_confint` of
   3.8-12 (its log-log limits at S = 1 are p, not missing; this changes no
   median, since findq drops them as duplicates of (0, 1)). Statement 7
   matches `findq` (printed above; F5's 19928 curves). Every KM vector
   agrees with `survfit` + `quantile` called directly; every log-rank
   vector with `survdiff` (largest relative difference 4.1e-16); every Cox
   vector with `coxph` (6.2e-13 at the engine's tight control, 1.6e-9 at
   coxph's default). The three Cox
   likelihoods of statement 3 are those of Breslow, Efron and the discrete
   (conditional logistic) model, and coxph's "exact" is PHREG's
   TIES=DISCRETE, as CAMIS also says. SAS: F4.
3. The oracle imports only itertools, decimal, fractions, `oracle` and
   `oracle_models` (stdlib only); no numpy, no engine, no survival. It
   agrees with every expected value of the three files (worst relative
   difference 0). By hand: case 1 of the KM vectors, log-log, lower limit
   at t = 1: S 0.9, V 1/90, g -2.2504, h 1.9609, L 0.473 <= 1/2, so the
   lower median is 1; upper limit at t = 7 is 0.5865, at t = 8 0.4748, so
   8; both as the file says.
4. Engines. Missing time or censor value left out, censor values 2 and 0.5
   censor, negative and infinite times and text are errors in both engines
   (probe); a group without events in the log-rank test is counted; the Cox
   model gives missing results for a group without an event and for a
   factor level without an event (monotone likelihood through coxph's
   warning); a coefficient near 0 (-3.1e-06) is not taken for one. Empty
   cells: F1.
5. Plants. Seen: ci_transform fixed (3 cases), level fixed (1), censored
   counted as an event (9), never stratified (3), the log-rank risk set
   (7); kmdata's plants (unit tests). Not seen: F2, F3. The plants are
   defects real input or a real implementation can carry (an option
   ignored, CNSR misread, censoring put before the events).
6. Templates. The KM, log-rank and Cox scripts call survfit/quantile,
   survdiff and coxph with the options of the ARS, independently of the
   engines; the log-rank degrees of freedom are print.survdiff's. The
   static allow-list adds only calls the templates write (`Surv`,
   `survfit`, `survdiff`, `coxph`, `strata`, `quantile`, `pchisq`,
   `qnorm`, `coef`, `vcov`, `relevel`; `expand.grid`, `sum`, `sqrt`,
   `diag`, `exp`, `as.matrix`). `survival::strata()` qualified works in
   both formulas (same chisq and coefficient as `strata()`). The 1e-6
   tolerance: coxph's default control against the tight one differs by at
   most 1.4e-10 on the pilot and 1.6e-9 on the vectors, so 1e-6 is safe.
   Statement 8 in the Cox script: F6.
7. Existing methods: unchanged. `ars.MODEL_TERMS` gains `censor`, read only
   when an analysis names that parameter; `registry.COLUMN_OPTIONS`
   narrows a test's column options to strata and censor (test.cmh has only
   strata; test_registry.py 26 passed); ard.py and engine.R add branches
   only; vectors.R reads `y` after the Cox branch, as before for the other
   models.
8. Kept records: right. read-2a's binding names count.subjects,
   display.pattern, display.round.half_even, percent.subjects, whose files
   the diff does not touch; read-2c's request holds the notes, documents,
   catalog and entries, not registry.json (`api.prompt_files`); the machine
   hash changes, so earlier runs are `not current`; env/engines.json
   supersedes main's registry (00378d07...) by the new one. The pilot facts
   of the ADR hold: 254 records, 152 events, 70 event times, 40 tied, 28
   times with an event and a censored record (19 within arms), day 28
   both.
9. No key, e-mail address, Windows user path or non-ASCII byte in the added
   lines (`LC_ALL=C grep` count 0; no CR). Claims beyond the code: F3 (the
   KM plant), F1 (the 16 cases pass), F4 (SAS).

## Verdict

not signed: F1, F2 and F3 are blocking. A second pass needs the R engine's
empty cell, a risk-set plant that runs and is seen, and the vectors run in
R; F4 to F7 can be fixed in the same pass or recorded.

## Pass 2

Reviewer: the same independent agent, 2026-12-09. Reviewed: `8447137`
(the fixes of pass 1, child of `eed957e`) and `5ce73dc` (main `6b83949`,
rounds #47, merged into track/methods), that is `eed957e..5ce73dc`; of the
merge, only its changes to this work package's files (docs/lessons.md, one
lesson number in docs/reports/issue-32.md) and that the two gates sit side
by side. The pass-1 text above is as committed in `8447137` (`cmp` with
`git show 8447137:docs/reports/issue-32.review.md`: equal). Read again:
the diff `eed957e..8447137`, the report's new section "The review, pass
1", ADR-045, docs/state/methods.md. The gates issue-32, real-5b and
issue-29 are queued; no gate log was in build/gates/ when this pass ended.

Commands (WSL, niced on core 6, as in pass 1):

```
$ SPECFIRST_STRICT=1 python -m pytest -q -s -p no:cacheprovider tests/methods -k "r-vectors or survival"
--- r-vectors
R implementations: 179 cases of 15 methods, 0 differences
--- survival
model.cox_ph: 1 data sets with tied event times under all three ties, 1 without ties under two or more
curve data: 17 cases, the rows of a tied time in another order in R in 10
planted in the curve data: a censored record counted as an event: 12 times differ
planted in the curve data: the censored rows moved to another time: 16 times differ
planted: estimate.km_product_limit, ci_transform always log_log: 3 cases differ
planted: estimate.km_product_limit, confidence_level always 95: 1 cases differ
planted: estimate.km_product_limit, a censored record at an event time not at risk at it: 1 cases differ
planted: estimate.km_product_limit, a censored record at an event time counted as an event: 10 cases differ
planted: test.logrank, never stratified: 3 cases differ
planted: test.logrank, a censored record at an event time not at risk at it: 7 cases differ
2 passed, 6 deselected in 10.15s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_recompute_survival.py
6 passed in 18.51s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_survival_engines.py
5 passed in 18.57s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_kmdata.py
6 passed in 2.30s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_layout.py
57 passed in 20.86s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gates.py
28 passed in 5.29s
$ python -m specfirst.lessons
lessons: 128 rows, numbered 1 to 128
```

Probes of the reviewer: R survival called directly (survfit + quantile,
survdiff, coxph) on every vector of the three files: 17 KM and 12 log-rank
cases the same, every Cox case that has a fit within 6.2e-13 at the engine's control;
the oracle against the three files (17, 12, 16 cases): worst relative
difference 0.

### Re-check of the findings of pass 1

- F1 (blocking): fixed. `km_table` builds its columns with the length of
  the times (r/specfirstr/R/methods.R:263-264). `r-vectors` passes with the
  cases "no records" and "records without a time only" in the run (above).
  Both engines on the toy event of test_survival_engines.py with a third
  arm that has no record (reviewer's probe): Arm_C gives n_events 0,
  n_censored 0 and the median and its limits missing in Python and in R,
  the Cox rows of Arm_C missing; "same row IDs: True values equal: True".
  No engine test with an empty arm was added (pass 1 proposed one);
  `r-vectors` holds `km_table`, so this is not a finding.
- F2 (blocking): fixed. `_censored_before` (tests/methods/test_methods.py:360)
  moves only a time of at least 0.5; the check `survival` runs to its end.
- F3 (blocking): fixed. The vector "censored records at an event time are
  at risk there: they decide the median" (time [1, 2, 2, 2, 2, 2, 5, 6],
  censor [0, 0, 0, 1, 1, 1, 0, 0]) expects median 5, limits 1 and missing;
  survfit gives `5 1 NA`, the oracle agrees, and the plant is seen in 1 KM
  case and 7 log-rank cases (above). The report's table of plants says so.
- F4: fixed in ADR-045 (Context, decision 3, "Not decided here", the CAMIS
  reference with its URL), the report and docs/state/methods.md: SAS reports
  the median itself as not estimable where the curve stays at 1/2 to the
  last time. One remnant: P2-1 below.
- F5: not fixed in the branch, and not the track's to fix: the report puts
  it to the base session (a squash merge into main; a force push is the
  owner's). `80f6b22` stays in the history of track/methods, as `5ce73dc`
  shows. Still not blocking; the merge into main decides it.
- F6: fixed. The Cox template (src/specfirst/recompute/rwrite.py, `cox`)
  fits only when the reference has model records, at least 2 groups have
  them and every such group has an event; a warning of coxph gives no fit
  (`tryCatch`), a coefficient not estimable makes all missing, and a group
  of the grouping without model records gets missing rows. The static
  allow-list adds `tryCatch`, `is.null`, `rep`, all three written by the
  template. `test_the_cox_script_carries_out_statement_8` fails on the
  template of `eed957e` (its fit gave about -21 for a group without an
  event, pass 1; `relevel` stopped without the reference) and passes now.
  What remains by design: the script fits with coxph's default control
  (20 iterations, eps 1e-9), the engine with 50 and 1e-12, so on edge data
  one side may warn and the other not; that shows as `differs`, never as
  a false `reproduced`.
- F7: fixed. The comment of `strata_tables` is back above it
  (r/specfirstr/R/engine.R:299-303). The data without ties now has a
  breslow case (equal to efron and discrete; `survival` passes). The scripts
  check a negative time on the records their method uses: in the cell
  (KM), on the records with a group and strata values (log-rank), on the
  model records (Cox). Reviewer's probe, templates of `eed957e` and
  `8447137` on the toy ADTTE:

  ```
  the unit test's data (S18, SAFFL N, AVAL -1): An_KM: eed957e runs, 8447137 runs
  the unit test's data (S18, SAFFL N, AVAL -1): An_LR: eed957e runs, 8447137 runs
  the unit test's data (S18, SAFFL N, AVAL -1): An_Cox: eed957e runs, 8447137 runs
  in the set, in no group (S18 SAFFL Y, ARM C, AVAL -1): An_KM: eed957e stops, 8447137 runs
  in the set, in no group (S18 SAFFL Y, ARM C, AVAL -1): An_LR: eed957e stops, 8447137 runs
  in the set, in no group (S18 SAFFL Y, ARM C, AVAL -1): An_Cox: eed957e stops, 8447137 runs
  in a cell (S01, arm A, AVAL -1): An_KM: eed957e stops, 8447137 stops
  in a cell (S01, arm A, AVAL -1): An_LR: eed957e stops, 8447137 stops
  in a cell (S01, arm A, AVAL -1): An_Cox: eed957e stops, 8447137 stops
  ```

  The change is right; its test is not: P2-2 below.

### New findings

#### P2-1 (not blocking): the kmdata docstring keeps the unsourced claim

src/specfirst/machine/kmdata.py:7-8: "a reference may list either row
first (SAS PROC LIFETEST and R survival::survfit differ)". The report's
answer to F4 says "the row-order claim is taken out"; it is out of ADR-045,
not out of this docstring. Fix: drop the parenthesis, or say "two programs
may differ", as ADR-045 now does.

#### P2-2 (not blocking): the test of F7's scope never failed on the old template

tests/unit/test_recompute_survival.py:231-238,
`test_a_negative_time_outside_the_cells_does_not_stop_a_script`, gives the
negative time to S18, whose SAFFL is N. `RWriter.records()` drops it with
the analysis set, so the template of `eed957e` runs on that data too (first
three lines of the probe above): the test passes with and without the
change (rule R5). It also does not assert that a negative time inside a
cell still stops a script. Fix: give the negative time to a record in the
analysis set and in no group (SAFFL Y, ARM C: the old template stops, the
new runs), and add a record of a cell with a negative time, for which every
script must exit non-zero.

### The merge `5ce73dc`

docs/lessons.md: the four rows of issue-32 are renumbered 124 to 127 after
main's 119 to 123, their text unchanged; row 128 is new (a process lesson
of this track; no path that names a user). The report's one reference
moves from lesson 119 to 124; `git grep` finds no other reference to the
old numbers in this work package's files. `python -m specfirst.lessons`:
128 rows, numbered 1 to 128. `gates.GATES` holds both `issue-32` (its 11
checks unchanged) and `read-1d`; test_gates.py and test_layout.py
(CLAUDE.md under 60 lines) pass; no conflict marker in docs, src, r,
tests, standard or CLAUDE.md. The added lines of `eed957e..8447137` and of
`8447137..5ce73dc` hold no non-ASCII byte and no CR; those of `8447137`
no key, e-mail address or Windows user path.

A later commit, `1898123` (docs/lessons.md, the remedy of row 128 restated;
one line, ASCII), came after `5ce73dc` during this pass: read, no
finding; nothing else of it was checked.

## Verdict, pass 2

signed: no blocking finding remains at `5ce73dc`. F1, F2, F3, F4, F6 and
F7 are fixed; F5 waits for the base session's merge into main (a squash
keeps `80f6b22` off main); P2-1 and P2-2 are not blocking and can be fixed
with the gate's report. The gates issue-32, real-5b and issue-29 were still
queued: this signature covers the review, not their runs.

## Pass 3

Reviewer: the same independent agent, 2026-12-09. Reviewed: `e5eaa43`
(child of `1898123`), `git diff 1898123..e5eaa43`: the kmdata docstring,
tests/unit/test_recompute_survival.py, the report's new section "The
review, pass 2", and this file as committed (`cmp` with the worktree:
equal; its pass 1 and pass 2 text unchanged).

```
$ python -m pytest -q -p no:cacheprovider tests/unit/test_recompute_survival.py
6 passed in 12.72s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_kmdata.py
6 passed in 1.89s
$ python -m pytest -q -p no:cacheprovider "tests/unit/test_recompute_survival.py::test_a_negative_time_stops_a_script_only_on_the_records_of_its_method"
1 passed in 6.95s
```

- P2-1: fixed. src/specfirst/machine/kmdata.py:7-8 now says that our own
  two engines order the rows of a tied time apart, on purpose (Python the
  event row first, R the censored row), which is what
  `methods.km_curve` and the R `km_curve` do; no claim about SAS is left.
- P2-2: fixed. The test gives the negative time to S17, which is in the
  analysis set (SAFFL Y, asserted) and in no group (ARM Z), and asserts
  that every script runs; a second case puts the negative time on S01, in
  a cell of arm A, and asserts that every script exits non-zero and writes
  no rows. The template of `eed957e` stops on a record in the set and in
  no group for all three methods (the probe of pass 2: "in the set, in no
  group ... eed957e stops"), so the first case fails there, as the report
  says (`all(records$AVAL >= 0) is not TRUE`); on `e5eaa43` both cases
  pass.
- The report's section "The review, pass 2" states pass 2 rightly (signed;
  F5 with the base session, which chose a squash merge into main).
- The added lines hold no non-ASCII byte and no CR.

No new finding.

## Verdict, pass 3

signed for `e5eaa43`: no finding open in the branch. F5 is the base
session's merge into main (a squash keeps `80f6b22` off main). The gates
had not run when this pass ended; this signature covers the review, not
their runs.

## Pass 4

Commits reviewed: `e5eaa43..74022ac` on track/methods (pushed; HEAD and
origin/track/methods both `74022ac`, the working tree clean before this
section was added). The squash into main carries this tree, so this pass
covers all of it. Same method and rules as before: Windows git reading
only; under WSL single unit test files, niced on one core; no gate run;
the fetch cache read, never written. Probes are in the reviewer's
scratchpad, outside the repository.

### 350f504: the clean-clone gate of e5eaa43 (docs only)

- The kept log docs/reports/issue-32.e5eaa43.clean-clone.gate.log (331
  lines, ASCII, LF) is a clean clone of `e5eaa4328af2...` (its lines 7
  and 16): 11 of 11 checks PASS, unit tests 2345 passed, "GATE issue-32:
  PASS", the clone deleted.
- Every line quoted under "Commands and outputs" is a line of that log,
  but for the command itself (the caller's line, not logged) and the last
  line, which drops the log's tail "(clone: /tmp/...)". The figures of
  the verdict hold against the log: 242 cases = 179 computed again in
  exact arithmetic + 63 written by hand; 19 vector files and "methods: 19
  entries"; "curve data: 17 cases ... in 10"; S1 2.6e-14; S4 15 + 1 + 1 +
  12 + 12 + 12 = 53 rows reproduced; S5 three planted breaks "differs".
- Pass 3 of this file is committed as written (no line of it removed);
  the CHANGELOG line `- methods: issue-32` and docs/state/methods.md
  ("Passed, waiting to merge") say what the log says.

### b39a0f9: the numbers for SME-79 to SME-84 (docs only)

- The 20 lines said to be lines 239 to 250, 259, 260 and 263 to 268 of
  the kept log are those lines, byte for byte (diff of the two).
- The three commands were taken out of the report's text unchanged and
  run at `74022ac` under WSL (the fetch cache read only; the CSV in a
  temporary folder). Each printed exactly the output the report shows:
  the 18 lines of medians and limits (ours and survfit's, under log_log,
  log, linear and log-log, log, plain; Placebo None/NA throughout); coxph
  on the vector "a group without an event": the warning "Ran out of
  iterations and did not converge", coef -21.45, se 28760, hazard ratio
  4.835e-10; our R engine: every result of B null.
- The derived numbers are right: efron against breslow +0.69 and +0.85
  per cent, discrete +1.37 and +1.81 per cent (written 0.7, 0.9, 1.4,
  1.8); p 8.18e-14 and 1.36e-13; 152 events and 102 censored records.
- The two vectors cited are as described: "the curve ends at 1/2"
  (times 1 to 4, the last two censored) expects a median of 3.0, R's rule
  (a + T)/2 = (2 + 4)/2; "a group without an event" is the data the coxph
  command uses (times 1 to 6, events at 1 and 2, both in group A,
  reference A).
- One sentence no longer holds at the tip: see P4-1.

### e9a63b1: the survival recompute test shares no line with the cached sources

- The diff is renaming only: `ROOT = repo_root()` (as tests/unit/
  test_edit.py and test_schemas.py already do) and the local names
  `writer`, `path`, `rows` to `table`, `source`, `found`. No assertion,
  case or input changed.
- A read-only probe repeats the count of real-5b's check A5-adapted
  (tests/pilot/test_pilot.py: lines over 30 characters without white
  space, no comments, imports or `.mkdir(`, against the Python files of
  p7, yamaa, p6 and ars in the cache). The file before the commit shares
  4 lines: `ROOT=Path(__file__).resolve().parents[2]` (p7),
  `path.write_text(text,encoding="ascii")`,
  `rows=list(csv.DictReader(handle))` and
  `writer=csv.writer(handle,lineterminator="\n")` (yamaa tools and
  evaluation solutions): common idioms, not an adaptation, and nothing of
  survival's code. At `74022ac` it shares 0; of all 266 Python files of
  src/ and tests/ not recorded in SOURCES.md none shares more than 2, and
  of the R files under r/ none more than 2 (against the R files of every
  cached source).
- tests/unit/test_recompute_survival.py alone at `74022ac`: 6 passed in
  9.45 s.
- The issue-32 gate does not run tests/pilot, so its pass at `e5eaa43`
  could not see this; real-5b does. Its run on `74022ac` was at check 5
  of 19 when this pass ended (build/gates/real-5b/progress.jsonl).

### 74022ac: the merge of main 5b02b63

- Parents `e9a63b1` and `5b02b63`, merge base `6b83949`. The files both
  sides changed since the base are CHANGELOG.md, CLAUDE.md, docs/lessons.md
  and src/specfirst/gates.py (CLAUDE.md too, not named in the commit's
  note: it merged by itself, main's bullet of the heavy-lock slots and the
  track's survival sentence are in different lines).
- For every file the track changed since the base, the diff main -> tip
  equals the diff base -> track, but for CHANGELOG.md (the same added and
  removed lines, other context: main's ADR-039 and ADR-043 rows kept),
  docs/lessons.md and docs/reports/issue-32.md. For every file main
  changed, the diff track -> tip equals base -> main, but for CHANGELOG.md
  (the same lines) and docs/lessons.md. So nothing of either side is lost
  or changed beyond the two resolved files and the report's one line.
- docs/lessons.md: main's rows 124 to 126 (ops-1 amendment) unchanged;
  the track's five rows follow as 127 to 131 with their text unchanged.
  `python -m specfirst.lessons`: "131 rows, numbered 1 to 131";
  tests/unit/test_lessons.py 20 passed.
- docs/reports/issue-32.md: the table "Planted defects" now cites lesson
  127 (the Cox control), the right row. `git grep` for lessons 120 to 139
  outside docs/lessons.md finds no other reference of the track's; the
  references of ops-1 to 124 to 126 are main's and right. The line of
  pass 2 above ("moves from lesson 119 to 124") is a record of that pass;
  the lesson is 127 now.
- src/specfirst/gates.py: main's OPS_TEST_FILES and OPS_ACCEPTANCE
  additions and the track's gate `issue-32` (11 checks) both present;
  tests/unit/test_gates.py 28 passed. CLAUDE.md is 59 lines;
  tests/unit/test_layout.py 57 passed.
- At `74022ac`: `specfirst engines manifest --check` "env/engines.json is
  the manifest of the checkout"; `specfirst methods` 19 entries;
  `python -m specfirst.asciicheck` 1429 files, 0 with non-ASCII bytes; no
  conflict marker in the tree; the diff `e5eaa43..74022ac` adds no
  non-ASCII byte and no CR.
- Main's code that came in (specfirst.resources, the clean-clone script,
  gen/gate.py, cdisccore.py, tests/conftest.py) touches no method, engine,
  vector or recompute template; the three commands above give the
  report's numbers at the tip.

### Findings, pass 4

- P4-1 (low, docs; does not block). docs/reports/issue-32.md, section
  "Numbers for the SME points", says "The code is that of `e5eaa43`; the
  commits after it change docs only." At the tip `e9a63b1` changes a test
  and `74022ac` brings main's ops code, and the squash carries the
  sentence to main. The numbers themselves hold at `74022ac` (this pass
  ran the commands). Fix: say the numbers were printed on `e5eaa43` and
  the same commands give the same output on the merged tip (or name this
  pass), and, with the gate of the tip, move the verdict lines of the
  report and docs/state/methods.md from "signed at pass 3 for `e5eaa43`"
  to this pass.

Note, no finding: the command quoted under "Commands and outputs" ran
the clean-clone script under `flock` on slot 1 and `taskset` by hand,
which the script of `e5eaa43` allowed (the log: "held by the caller ...
not taken again"). Main's CLAUDE.md now says the script takes a slot
itself, not again under `flock` by hand, and no `taskset` by hand; the
run on the tip should follow it.

## Verdict, pass 4

signed for `74022ac`: no finding that blocks; P4-1 is a sentence of the
report. F5 stays with the base session (a squash into main). The gates
real-5b and issue-29 were running on `74022ac` when this pass ended, and
the clean-clone gate of the tip had not run; this signature covers the
review of the tree, not those runs.

## Pass 5

Commits reviewed: `74022ac..9d779d1` on track/methods: `0a50e75` (pass 4
and the P4-1 fix), `13c33db` (the gates real-5b and issue-29 on the
merge, docs only) and `9d779d1` (the merge of main b58f27f, site-2). HEAD
is `9d779d1`, the working tree was clean before this section was added,
origin/main is `b58f27f`. Same method and rules as before; no gate and no
`make test` run here (the base session runs them on `9d779d1`).

### 0a50e75: pass 4 and the P4-1 fix (docs only)

- Pass 4 is committed as written (the file at `0a50e75` is the file this
  pass appends to; no line removed).
- P4-1 is fixed: the section "Numbers for the SME points" says the
  commands printed their outputs on `e5eaa43` and print the same on
  `74022ac` (run again in pass 4). The Verdict and docs/state/methods.md
  name pass 4 and `74022ac`. The new section "The merge of main, and
  real-5b's pilot check" states pass 4's facts rightly (the 4 idiom lines,
  0 after `e9a63b1`, no pilot check in the issue-32 gate).
- The new lesson row (then 132, now 136) says what happened and names a
  check that catches it.

### 13c33db: the gates on the merge (docs only)

- The two kept logs are ASCII with LF and unchanged by the merge after
  them: docs/reports/issue-32.74022ac.real-5b.gate.log (791 lines, "gate
  real-5b at commit 74022ac4d74d... (clean)", 19 PASS lines of 19, "GATE
  real-5b: PASS") and docs/reports/issue-32.0a50e75.issue-29.gate.log
  (343 lines, "gate issue-29 at commit 0a50e757c71e... (clean)", 12 of 12,
  "GATE issue-29: PASS"). `(clean)` is `specfirst gate --clean`, which
  fails on uncommitted changes (cli.py), so "on a clean worktree" holds.
- Every line quoted for them under "Commands and outputs" (but for the
  `$` command lines) is a line of its log: 2368 passed in each, A5-adapted
  "the most lines a file that is not recorded shares: 2 (allowed: 2)" for
  266 Python and 6 R files (the count of pass 4's probe), "69 analyses:
  reproduced 69", "69 of 69 scripts pass it". The Verdict and the state
  file repeat these numbers rightly. `0a50e75` is docs only after
  `74022ac`, as the report says.
- The slot they ran in is not as the report says: P5-1.
- The note "CHANGELOG.md does not list ADR-043" is gone from the report
  and the state file; main's CHANGELOG lists it, and `python -m
  specfirst.release check` at `9d779d1` exits 0 ("the checkout holds:
  one version (0.0.0), the changelog and its decision records, the engine
  manifest").

### 9d779d1: the merge of main b58f27f

(a) The resolution.

- Parents `13c33db` and `b58f27f` (origin/main), merge base `5b02b63`.
  Both sides changed CHANGELOG.md, docs/lessons.md and
  src/specfirst/gates.py since the base. The diff base -> `13c33db` equals
  the diff `b58f27f` -> tip for every file of the track but
  docs/lessons.md and docs/reports/issue-32.md; the diff base -> `b58f27f`
  equals `13c33db` -> tip for every file of main but docs/lessons.md. So
  CHANGELOG.md and gates.py hold both sides whole, and nothing of either
  side is lost.
- docs/lessons.md: the tip's rows 1 to 130 and every line outside the
  rows are those of `b58f27f` byte for byte, so 127 to 130 are site-2's
  as on origin/main. The tip's rows 131 to 136 are `13c33db`'s 127 to 132
  with only the number changed (compared with the number cut off). Rows 1
  to 126 of `13c33db` and of `b58f27f` were equal before. `python -m
  specfirst.lessons`: "136 rows, numbered 1 to 136"; test_lessons.py 20
  passed.
- `git diff --stat b58f27f 9d779d1`: 44 files, all the track's work
  (ADR-045, the report, its review and three kept logs, the state file,
  the R engine, the registry entries and registry.json, specfirst.machine
  ard, ars, kmdata, methods and registry, the recompute templates, the
  vectors and oracle, tests/survival, five unit test files, env/
  engines.json). Of the four files main also changed since `da974f5`:
  CHANGELOG.md removes one line, replaced by the same line extended with
  the survival methods, and adds the ADR-045 and `methods: issue-32`
  lines; CLAUDE.md changes one line, main's line with the survival
  sentence added and nothing else; docs/lessons.md only adds rows 131 to
  136; gates.py only adds. env/engines.json supersedes main's registry
  entry (`00378d07862e`, by `6e0b3af7c3f4`), one entry, as lesson 133
  asks; `specfirst engines manifest --check` passes.
- gates.py: `issue-32` still 11 checks (environment to ASCII, as in
  pass 4) and `site-2` beside it; test_gates.py 28 passed.
  tests/unit/test_progress.py (site-2's) 70 passed on the merged tree.
- No conflict marker in the tree; the diff `74022ac..9d779d1` adds no
  non-ASCII byte and no CR.

(b) The gate logs' claims: see 13c33db above; all hold but the slot.

(c) References after the renumbering.

- The report cites lesson 131 for the Cox control (row 131 is that row)
  and lesson 136 for the pilot check (row 136 is that row). `git grep`
  for lessons 124 to 139 outside docs/lessons.md finds no other
  reference of the track's: the references to 124 to 130 are ops-1's and
  site-2's own. docs/state/methods.md and ADR-045 cite no lesson by
  number.
- The paragraph on the merge `74022ac` ("this track's rows after them as
  127 to 131") and this file's pass 4 (lesson 127) describe that merge;
  the new paragraph says the rows are 131 to 136 now. Not stale.
- Stale or not yet written: the Verdict and the state file still name
  pass 4 and `74022ac` and do not mention the merge of b58f27f, and the
  new paragraph sends the reader to `make test` and `make lint` on that
  merge in "Commands and outputs", which does not hold them yet: P5-2.

### Findings, pass 5

- P5-1 (low, docs; does not block). docs/reports/issue-32.md says twice
  that the two gates ran "in heavy slot 0": in the paragraph after the
  merge of `74022ac` ("one after the other in heavy slot 0 (the gate
  takes its slot itself)") and in the lead-in of their block under
  "Commands and outputs". Each log's check "environment" (lines 17 and
  18) says otherwise: "heavy lock slot 1 ... (processors 4-7): held by the
  caller", that is, by the gate's own process or an ancestor
  (`resources._state`, `holding_ancestor`), while slot 0 was held by
  another job ("pid 1049152: gate" during real-5b, "pid 1055744:
  score-merge-test" during issue-29). Both held slot 1, so "one after the
  other" holds. Fix: "in heavy slot 1" in both places (or drop the slot).
- P5-2 (low, docs; does not block; due with the outputs the base session
  is adding). At `9d779d1` the Verdict ("The review is signed for
  `74022ac` ... pass 4") and docs/state/methods.md ("signed at pass 4 for
  `74022ac`, the merge of main 5b02b63"; the gates "on it") name the
  first merge only, and "Commands and outputs" does not yet hold the
  `make test` and `make lint` on the merge of b58f27f that the new
  paragraph refers to. Fix: when those outputs are added, name the merge
  of b58f27f (`9d779d1`) and pass 5 in the Verdict and the state file.

## Verdict, pass 5

signed for `9d779d1`: the merge is right, and the two findings are
sentences of the report and the state file. F5 stays with the base
session (a squash into main). `make test`, `make lint` and the other
checks the base session runs on `9d779d1` had not ended when this pass
ended; this signature covers the review of the tree, not those runs.

## Pass 6

Commits reviewed: `9d779d1..954122e` on track/methods: `8e694b0` (pass 5,
its two fixes and the checks on `9d779d1`, docs only) and `954122e` (the
merge of main 37d4aeb, real-6). HEAD is `954122e`, the working tree was
clean before this section was added, origin/main is `37d4aeb`. Same
method and rules as before; no gate and no `make test` run here (the base
session runs them on `954122e`). No path of a user folder is written in
this pass.

### 8e694b0: pass 5 and its fixes (docs only)

- Pass 5 is committed as written (the file at `8e694b0` is the file this
  pass appends to; no line removed).
- P5-1 is fixed: both places say heavy slot 1, citing line 18 of each
  kept log. P5-2 is fixed: the Verdict and docs/state/methods.md name
  pass 5 and `9d779d1`.
- The checks quoted on `9d779d1` agree with what pass 5 ran on the same
  tree (lessons 136 rows, numbered 1 to 136; the release check and the
  manifest check with the same lines). `make lint`, `make ascii` and
  `make test` (2385 passed) were run by the base session and are not
  kept as logs; this pass did not repeat them.

### 954122e: the merge of main 37d4aeb

(a) The resolution.

- Parents `8e694b0` and `37d4aeb` (origin/main), merge base `b58f27f`.
  Both sides changed CHANGELOG.md, docs/lessons.md and
  src/specfirst/gates.py since the base. The diff base -> `8e694b0`
  equals `37d4aeb` -> tip for every file of the track but CHANGELOG.md,
  docs/lessons.md and docs/reports/issue-32.md; the diff base -> `37d4aeb`
  equals `8e694b0` -> tip for every file of main but CHANGELOG.md and
  docs/lessons.md. CHANGELOG.md differs in context only: the added and
  removed lines are the same both ways (main's one line, ADR-042; the
  track's survival lines, ADR-045 and `methods: issue-32`).
- docs/lessons.md: the tip's header and rows 1 to 148, and every line
  outside the rows, are those of `37d4aeb` byte for byte (131 to 148 are
  real-6's 18 rows). The tip's rows 149 to 154 are `8e694b0`'s 131 to 136
  with only the number changed. Rows 1 to 130 of `8e694b0` and `37d4aeb`
  were equal before. `python -m specfirst.lessons`: "154 rows, numbered 1
  to 154"; test_lessons.py 20 passed.
- `git diff --stat 37d4aeb 954122e`: the same 44 files as `b58f27f` ->
  `9d779d1` in pass 5, all the track's work, and for every one of them
  but CHANGELOG.md (context), docs/lessons.md, the report, its review
  and the state file the diff is the same as in pass 5. Against main,
  CHANGELOG.md, CLAUDE.md, docs/lessons.md, gates.py, env/engines.json
  and registry.json change as in pass 5: gates.py and docs/lessons.md
  only add; CLAUDE.md changes main's one line by the survival sentence;
  env/engines.json supersedes main's registry entry once.
- gates.py holds both gates whole: `real-6` with 10 checks (environment,
  pins, lint, unit tests, kit, reproduce, P1 determinism, planted
  defects, cache untouched, ASCII), `issue-32` with its 11 and `site-2`
  with its 11; test_gates.py 28 passed.
- No conflict marker in the tree; the diff `9d779d1..954122e` adds no
  non-ASCII byte and no CR; CLAUDE.md is 59 lines.

(b) What real-6 brings, against the track's three entries.

- The kit kits/pharmaverse-generic pins `engines: {yamaa: "0.7.0"}` and
  three sources by commit, and its files by SHA-256; it has no
  `registry_sha256`, and nothing of real-6 reads standard/methods/,
  registry.json or env/engines.json, or counts the entries (searched in
  its diff of src/, tests/, kits/, r/, standard/BACKLOG.yaml and
  ADR-042).
- `specfirst reproduce` builds ADSL, ADAE and ADVS through
  `score.candidate.Machine`, which loads the registry (`registries.load`)
  but reaches the methods only through the tables of an ARS event; the
  kit has no table, and the track's changes to the machine are additive
  (machine/ard.py: `time_to_event`, `logrank` and two new branches by
  method ID; ars.py: `censor` added to MODEL_TERMS; registry.py: a column
  option of a test or descriptive entry must be `strata` or `censor`,
  which no entry on main breaks: `specfirst methods` "19 entries",
  test_registry.py 26 passed). Its report pins digests of our built rows,
  not of code.
- real-6 adds admiral, pharmaverseadam and pharmaversesdtm to the fetch
  cache, and real-5b's A5-adapted compares our R files with the R files
  of every cached source. The probe of pass 4, run again at `954122e`
  with those sources in the cache (16 sources with `.git`): the track's
  R files (engine.R, methods.R, models.R, vectors.R) share 0 lines with
  any of them; no R file of ours that is not recorded shares more than 2;
  of 270 Python files none more than 2; tests/unit/test_recompute_survival.py
  0.
- `specfirst engines manifest --check` and `python -m specfirst.release
  check` pass at `954122e`.

(c) Stale text.

- The report cites lesson 149 for the Cox control and 154 for the pilot
  check: those rows. No other reference to a lesson of the track by
  number in the report, the state file, ADR-045, CLAUDE.md, src/, r/,
  tests/ or standard/. The second-merge paragraph now says the rows
  "followed as 131 to 136", true at `9d779d1`; the new paragraph gives
  149 to 154. This file's passes 4 and 5 cite the numbers of their time.
- Not yet written: P6-1.

### Findings, pass 6

- P6-1 (low, docs; does not block; due with the outputs the base session
  is adding, as P5-2 was). At `954122e` the Verdict ("signed for
  `9d779d1`, the second merge ... pass 5") and docs/state/methods.md
  ("signed at pass 5 for `9d779d1`"; `make test` and `make lint` "on the
  second merge") do not name the third merge, and the new paragraph sends
  the reader to `make test` and `make lint` on it in "Commands and
  outputs", which holds those of `9d779d1` only. Fix: when the outputs of
  `954122e` are added, name `954122e` and pass 6 in the Verdict and the
  state file.

## Verdict, pass 6

signed for `954122e`: the merge is right, real-6 depends on nothing the
track's entries change, and P6-1 is text still to be written with the
outputs. F5 stays with the base session (a squash into main). `make
test` and the light checks the base session runs on `954122e` had not
ended when this pass ended; this signature covers the review of the
tree, not those runs.

## Pass 7

Commits reviewed: `954122e..046c05a` on track/methods: `cb7f079` (the
merge of main a257938, docs only) and `046c05a` (pass 6, the P6-1 fix,
the checks on `954122e` and a paragraph on the fourth merge; docs only).
HEAD is `046c05a`, the working tree was clean before this section was
added, origin/main is `a257938`. Same method and rules as before; no gate
and no `make test` run here (the base session runs them on `046c05a`).
No path of a user folder is written in this pass.

### cb7f079: the merge of main a257938

- Parents `954122e` and `a257938`, merge base `37d4aeb`. Main's change
  since the base is PLAN.md (section 6's heading, "four tiers"),
  docs/reports/sme-review.review.md, docs/state/base.md,
  docs/state/real.md and docs/state/sme-review.md: 5 files, all modified,
  none added.
- `git diff 954122e cb7f079` is byte for byte `git diff 37d4aeb a257938`,
  so the merge brings exactly main's docs change; and `git diff a257938
  cb7f079` equals `git diff 37d4aeb 954122e` but for the `index` lines
  (the same 44 files), so the track is kept whole. The two sides share no
  file.
- Main's text agrees with the track's: SME-79 to SME-84 in
  docs/state/sme-review.md are still the six survival points (Cox ties,
  the limits of the median, the curve at 1/2, results not given, the
  log-rank variance and strata, the gate's own event), as the report
  cites them. No text of the track counts the tiers of PLAN.md section 6.

### 046c05a: pass 6, P6-1 and the checks on 954122e (docs only)

- Pass 6 is committed as written (the file at `046c05a` is the file this
  pass appends to; no line removed).
- P6-1 is fixed: the Verdict and docs/state/methods.md name pass 6 and
  `954122e`, and the block of `954122e`'s outputs is now under "Commands
  and outputs", so the third-merge paragraph's pointer holds.
- The block's `== HEAD 954122ec655f24232a6ac1224c29a00998de5642` is the
  full hash of `954122e`. Of its outputs, rerun here at `046c05a`, whose
  only changes since `954122e` are 8 modified docs files (none added; no
  lesson, changelog, decision record, manifest or code): `python -m
  specfirst.lessons --against origin/main` "154 rows, numbered 1 to 154,
  and none of the new ones is on origin/main"; `python -m specfirst.release
  check` and `specfirst engines manifest --check` the same lines as
  quoted; `python -m specfirst.asciicheck` "1446 files checked, 0 with
  non-ASCII bytes", the count quoted for `make ascii`. `make lint` and
  `make test` ("2431 passed, 96 deselected") are the base session's run,
  not kept; they are not repeated here. The counts are consistent with
  real-6's tests: 2385 to 2431 passed (+46; real-6 adds 43 test functions
  to tests/unit, one of them parametrized) and 82 to 96 deselected (+14,
  the 14 names of REPRODUCE_TESTS in tests/reproduce, marked evidence).
- The Verdict's new lines and the paragraph on the fourth merge say what
  is so: a257938 changed PLAN.md and docs only and merged without a
  conflict; `make test` and `make lint` run again on the commit after it
  (written as still to come, not as passed). The state file says the
  same.
- No stale text: the lesson references are 149 (the Cox control) and
  154 (the pilot check), those rows; the passes and commits named in the
  Verdict and the state file are right up to pass 6. What is still to be
  written is the outcome of `make test` and `make lint` on `046c05a` and
  this pass's signature, which the base session adds with them.
- The diff `954122e..046c05a` adds no non-ASCII byte, no CR, no conflict
  marker and no path of a user folder.

No finding.

## Verdict, pass 7

signed for `046c05a`: the merge brings main's docs change exactly and
keeps the track whole, the quoted checks hold where they can be rerun,
and nothing in the report or the state file is stale. F5 stays with the
base session (a squash into main). `make test` and `make lint` on
`046c05a` had not ended when this pass ended; this signature covers the
review of the tree, not those runs.
