# Issue #32 Survival conventions: report

Date: 2026-12-09. Branch: `track/methods`, cut from `main` at `da974f5`.
Issue #32 of `xjw1001001/specfirst`: survival conventions as numbered
options with vectors (Cox ties, Kaplan-Meier rows at a tied time compared
as a set, the confidence interval of the median, the log-rank test and its
stratified form). Decisions: docs/decisions/ADR-045.md, accepted on
2026-12-09 by the base session for the owner, with the licence paragraph
of its decision 1 added.

## Verdict

GATE-VERDICT

## What the issue asks for, and where it stands

| The issue asks | Where it stands |
| --- | --- |
| Cox ties a numbered option, with tied-time vectors | `model.cox_ph`, option `ties` (breslow, efron, discrete), statement 3 writes each likelihood; 16 vectors: one data set with tied event times under all three ties, one without ties under all three |
| Vectors where each pair of ties gives different hazard ratios | the check `survival` of tests/methods: on each data set with tied event times every pair of the three values differs, and without ties they agree; on the pilot's ADTTE (S3) the three hazard ratios of each arm differ |
| KM rows at a tied time compared as a set | `specfirst.machine.kmdata` (statement 4 of `estimate.km_product_limit`); tests/unit/test_kmdata.py |
| A KM comparison that passes on two outputs differing only in order within a tied time | the Python and R implementations list the rows of a tied time in opposite orders; the vectors (17 cases) and the pilot (S2, 3 arms, 19 tied times with an event and a censored record) pass as multisets and fail by place; the same comparison fails on a censored record counted as an event and on a row moved to another time |
| The CI of the median: method and transform | `estimate.km_product_limit`: Brookmeyer and Crowley on the pointwise limits, option `ci_transform` (log_log, log, linear) and `confidence_level` (90, 95, 99); statement 7 writes R's rule for the median and its limits |
| Log-rank against stratified log-rank | `test.logrank`, option `strata` (columns); 12 vectors, stratified and not |
| Each option citing a public source | every statement of the three entries names its source (ADR-045, "Public references") |
| Vectors and oracles | tests/methods/oracle_survival.py, in exact fractions and 60-digit decimals; it shares no code with survival, the engines or numpy |
| Templates in `specfirst.recompute` | R scripts with survfit, survdiff and coxph (`rwrite.py`); tests/unit/test_recompute_survival.py and the pilot (S4) |
| A planted defect for each new checker (R5) | the table "Planted defects" |
| A gate | `specfirst gate issue-32` |

## What a change of the registry does to kept records

Read on 2026-12-08 and 2026-12-09 against `main` at `da974f5` and every
`origin/track/*` branch. Three entries are added; no statement of an
existing entry changes.

| Record | How it is bound to the registry | Effect |
| --- | --- | --- |
| read-2a's kept dry run (ADR-017, ADR-031) | by the entries its slice reaches: count.subjects, display.pattern, display.round.half_even, percent.subjects | none of them changes: not stale. The machine hash changes, so the record is reported `not current`, not failed (ADR-031). |
| read-2c's kept replies (ADR-037) | the key is the SHA-256 of the request; registry.json is not in it | no replay misses (the store holds no reply on any branch). |
| rounds (ADR-039, track rounds) | a run counts when its kit.yaml and its unit, core and machine hashes are the checkout's | no committed round record exists. A run made before this merge is `not current` afterwards (the machine changes); a kit generated again has a new `pins.registry_sha256`, so a run on the old copy is `kit_differs`. |
| exam (ADR-041, track exam) | kits/seen.yaml names kits by seed | none; a sealed round as for rounds. |
| generated kits, reader task folders | `pins.registry_sha256`; registry.json copied | both change, as after every change of the registry. |

No kept record fails and no replay misses. The effect that remains is
`not current`: src/specfirst/machine changes, so the machine hash of
ADR-031 changes, and a run recorded before this merge is reported `not
current` afterwards, not failed. Hence the merge order the base session
set: this merges after rounds (#47) has merged and written the rounds it
has pending.

The base session was told of
the numbers taken (the three entries, rules I20 to I23, ADR-045, the gate
`issue-32`) before the work began.

## The entries

| Entry | Kind, engines | Results | Options |
| --- | --- | --- | --- |
| `estimate.km_product_limit` | descriptive; Python and base R | n_events, n_censored, median, median_lower_cl, median_upper_cl | censor, ci_transform, confidence_level |
| `test.logrank` | test; Python and base R | p_value | censor, strata |
| `model.cox_ph` | model; R only (survival::coxph) | estimate, se, hazard_ratio, lower_cl, upper_cl, p_value | censor, factors, covariates, strata, reference, ties, confidence_level |

Rules I20 to I23 of standard/methods/README.md: the time is the analysis
variable, the censor value the column the option `censor` names (0 an
event, CNSR of the ADaM BDS for time-to-event analyses), anything else
censored; a record with a missing time or censor value is left out.

## Licence of survival (rule 5)

survival 3.8-12 is LGPL; specfirst's code is MIT. No code of survival is
copied or translated (ADR-045, decision 1). The first commit of this work
(`80f6b22`) had the median of both engines follow the steps of survival's
own function for it; at the base session's approval of ADR-045 both were
written again from statement 7 alone, which now states the rule from the
documentation of `quantile.survfit` (its help page) in our own words and
says which edge rules come from the results of 3.8-12, not from its
documentation. The new functions give the same value as the old ones on
random curves (falling, rising, with missing values, with parts at 1/2
exactly and within 1e-9 of it):

```
$ python median/eq.py median/old_km_median.py    # scratch, not committed
python: 60000 curves, 0 differ
$ Rscript median/eq.R median/old_km_median.R
R: 20000 curves, 0 differ
```

survival itself is only called: by the recomputation scripts, by the gate
(through them) and by the R engine for the Cox model, which is R only
(ADR-015).

## Planted defects

Each checker first failed on its plant (rule R5); the gate runs them all.

| Checker | Plant | Seen by |
| --- | --- | --- |
| ties apart | the ties fixed at each value (the R engine given another ties) | `model-vectors` (the vectors with each option fixed); S5 on the pilot (A_COX_BRESLOW run as efron: `differs`) |
| the transform and the level of the limits | fixed at log_log, at 95 | `survival` (all KM cases with another value differ); S5 (A_KM run with log: `differs`) |
| the risk set at a tied time | a censored record at an event time left out of the risk set (moved half a unit earlier) | `survival`: 1 KM case (its median is 5, and 2 under the plant; review finding F3) and 7 log-rank cases |
| curve data compared as multisets | a censored record counted as an event; the censored rows moved to another time | `survival`, tests/unit/test_kmdata.py; S2 (day 64 of Placebo) |
| the stratified log-rank test | never stratified | `survival`; S5 (A_LR_SEX run without strata: `differs`) |
| the R engine's Cox fit | coxph.control that warns (lesson 124) | tests/unit/test_survival_engines.py (a hazard ratio for each ties, held to the oracle) |
| the Cox script, statement 8 | the template before the review (F6): coxph's estimate for a group without an event, a stop without the reference | tests/unit/test_recompute_survival.py (every result missing; a group without records missing, the others given) |
| the R engine on a cell without records | the R `km_table` before the review (F1) | `r-vectors` (the case "no records") |

## Choices per recommendation, pending SME review

Sent to the base session on 2026-12-09 for docs/state/sme-review.md:

1. The ties of the Cox model default to breslow (SAS PROC PHREG's
   default); efron (R's default) and discrete are values; PHREG's
   TIES=EXACT is not offered (coxph does not compute it).
2. The limits of the Kaplan-Meier estimate default to the transform
   log_log (SAS PROC LIFETEST's default) and the level 95.
3. The median and its limits by R's rule (quantile.survfit), also where
   the curve stays at 1/2 to the last time, where SAS reports the median
   itself as not estimable (CAMIS, secondary).
4. The Cox model: Wald limits and test, the model-based variance; a fit
   without a finite maximum or with any warning of coxph makes every
   result of the analysis missing.
5. The log-rank test: the hypergeometric variance, the Moore-Penrose
   inverse, degrees of freedom the rank; the stratified test sums over the
   strata.
6. The survival event of the gate: the pilot's ADTTE, PARAMCD TTDE,
   SAFFL = Y, the arms by TRTA, the log-rank test stratified by SEX, the
   Cox model against Placebo. It is our own event and claims no CSR number.

## The review, pass 1

A fresh-context reviewer read `da974f5..eed957e`
(docs/reports/issue-32.review.md) and did not sign: three findings block.
What was done with each, in the commit after `eed957e`:

| Finding | What was done |
| --- | --- |
| F1 (blocking): the R `km_table` stops on a cell without records (`data.frame` with a column of length 0 and one of length 1), so `r-vectors` failed and an arm without records would stop the R engine | the columns are made with the length of the times; `r-vectors` now passes, the case "no records" among them |
| F2 (blocking): the plant "a censored record at an event time not at risk at it" moved a time of 0 to -0.5, and the Python function raised on the negative time | the plant moves only a time of at least 0.5 (`_censored_before`); a time is never negative, so a record at 0 cannot carry the plant |
| F3 (blocking): no Kaplan-Meier vector saw that plant | a vector where it changes the median (5, and 2 under the plant; survfit gives 5); the check `survival` sees it in 1 KM case and 7 log-rank cases |
| F4: the SAS claim named a limit of the median where CAMIS says SAS reports the median itself as not estimable; the claim that SAS and R order the rows of a tied time apart had no source | ADR-045, this report and docs/state/methods.md say what CAMIS says (its page read again on 2026-12-09); the row-order claim is taken out |
| F5: `80f6b22`, whose median followed survival's own function, is on origin/track/methods; a merge commit would make it reachable from main | put to the base session: a squash merge into main keeps it off main; a force push of the track branch is the owner's call |
| F6: the Cox script did not carry out statement 8 (a group without an event, a reference without records) | the template checks the conditions of statement 8 before the fit, a warning of coxph gives no fit (`tryCatch`; the static check allows `tryCatch`, `is.null` and `rep`), and a group without records gets missing results; tests/unit/test_recompute_survival.py |
| F7: a comment of engine.R above the wrong function; no breslow case on the data without ties; the scripts' check of a negative time on other records than the engines' | the comment moved; the case added (the three ties agree there); each script checks the time on the records its method uses: the cell (KM), the records with a group and strata (log-rank), the model records (Cox) |

## The review, pass 2

The reviewer read `eed957e..5ce73dc` (with `1898123`, docs only) and
signed: F1 to F4, F6 and F7 fixed, F5 with the base session, which then
approved a squash merge into main (track/methods itself is neither
rewritten nor deleted). Two findings that do not block, fixed after the
signature:

| Finding | What was done |
| --- | --- |
| P2-1: `specfirst.machine.kmdata`'s docstring still said that SAS and R order the rows of a tied time apart | it says what is so: our own two engines order them apart, on purpose |
| P2-2: the test of F7 put the negative time on a record outside the analysis set, which every template leaves out, so it passed on the old template too (rule R5) | the record is in the analysis set and in no group, and a second case puts the negative time in a cell, where every script must stop; on the template of `eed957e` the test fails (`all(records$AVAL >= 0) is not TRUE`), on the new one it passes |

## Commands and outputs

COMMANDS-AND-OUTPUTS

## Not done here

- The SAS rule for a median where the curve stays at 1/2 to the last time
  (not estimable), and PHREG's
  TIES=EXACT, as option values (ADR-045, "Not decided here").
- A figure or table of time to event in a kit (the pilot's Figure 14-1):
  track real.
- CHANGELOG.md does not list ADR-043 (track phmpt, on `main` since
  2026-12-08), so `python -m specfirst.release check` fails on `main` and
  here; that line is not this track's.
