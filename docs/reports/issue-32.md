# Issue #32 Survival conventions: report

Date: 2026-12-09. Branch: `track/methods`, cut from `main` at `da974f5`.
Issue #32 of `xjw1001001/specfirst`: survival conventions as numbered
options with vectors (Cox ties, Kaplan-Meier rows at a tied time compared
as a set, the confidence interval of the median, the log-rank test and its
stratified form). Decisions: docs/decisions/ADR-045.md, accepted on
2026-12-09 by the base session for the owner, with the licence paragraph
of its decision 1 added.

## Verdict

- `scripts/clean_clone_gate.sh issue-32` passed, 11 of 11 checks, on a
  clean clone of `e5eaa43` (2026-12-09; heavy slot 1, 06:50 to 07:24 UTC).
  Log: docs/reports/issue-32.e5eaa43.clean-clone.gate.log. The review is
  signed for `046c05a`, after the fourth merge of main, a257938, docs
  only (docs/reports/issue-32.review.md, pass 7; pass 6 signed `954122e`,
  the third merge, pass 5 `9d779d1`, the second, pass 4 `74022ac`, the
  first, and pass 3 `e5eaa43`).
- The vectors: 242 cases for 19 entries; the three new entries agree in
  Python, in R and with the exact oracle, and every vector agrees with R
  survival called directly (the reviewer's probe). Each pair of the three
  ties of the Cox model gives a different hazard ratio on tied event times
  and the same without ties.
- The curve data of the Kaplan-Meier estimate are compared as multisets
  per group and time: the two engines order the rows of a tied time apart
  (10 of 17 vectors; on the pilot's ADTTE all three arms) and agree as
  multisets; a censored record counted as an event, or moved to another
  time, is seen.
- On the pilot's ADTTE the engines agree to 2.6e-14 (rule R11), the
  three ties give three hazard ratios per arm, scripts of R survival
  reproduce all 53 rows, and three planted breaks of the engine are seen.
- Every planted defect of the new checkers is seen (rule R5): the table
  "Planted defects".
- Merge: a squash of track/methods into main (the base session's
  decision, review finding F5). Main 5b02b63 is merged into the branch
  (`74022ac`); nothing of src/ or tests/ conflicted, so by the base
  session's rule the gates real-5b and issue-29 on the merge (their checks
  "unit tests" and "lint" are `make test` and `make lint`) stand for the
  gate on the merged tip. Both passed on a clean worktree: real-5b 19 of
  19 checks on `74022ac` (pilot tests included), issue-29 12 of 12 on
  `0a50e75` (docs only after `74022ac`); 2368 unit tests passed in each.
  Logs: docs/reports/issue-32.74022ac.real-5b.gate.log and
  docs/reports/issue-32.0a50e75.issue-29.gate.log. Main b58f27f (site-2)
  was merged after them (`9d779d1`), again with no conflict in src/ or
  tests/; on it `make test` (2385 passed), `make lint`, `make ascii` and
  the checks of the lessons, the release and the engine manifest pass.
  Main 37d4aeb (real-6) was merged after that (`954122e`), the same
  again: `make test` (2431 passed) and the same checks pass. Main
  a257938, which changed PLAN.md and docs only, was merged as `cb7f079`
  without a conflict; on `8deb487` (pass 7 committed, docs only after
  `046c05a`) `make test` (2431 passed) and the same checks pass.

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
| the R engine's Cox fit | coxph.control that warns (lesson 149) | tests/unit/test_survival_engines.py (a hazard ratio for each ties, held to the oracle) |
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

## Numbers for the SME points

The numbers behind SME-79 to SME-84 (docs/state/sme-review.md), each with
the command that printed it (rule R8). They are on the gate's own event
(SME-84): the pilot's ADTTE as its kit `cdiscpilot01` pins it by SHA-256,
PARAMCD TTDE, SAFFL = Y, the arms by TRTA. The commands printed these
outputs on `e5eaa43`; on the merged tip `74022ac` they print the same
(run again by the reviewer, pass 4). They run in the checkout under WSL
after `. scripts/env.sh`.

### From the clean-clone gate: SME-79, SME-80 at log_log, SME-83, SME-84

The command is the first one under "Commands and outputs". The lines are
lines 239 to 250, 259, 260 and 263 to 268 of
docs/reports/issue-32.e5eaa43.clean-clone.gate.log (its check
"survival"). In S1, M_KM_3 is the median in days and M_KM_4 and M_KM_5 its
lower and upper limit (log_log, 95); M_LR_1 is the p-value of the log-rank
test; each row from the Python and from the R engine. S3 is the hazard
ratio of the R engine under each ties. S4 compares the engines' rows with
the recomputation scripts, which call survival::survfit, survival::survdiff
and survival::coxph themselves.

```
ard:A_KM/M_KM_3/Trt_High: Python 36.0, R 36
ard:A_KM/M_KM_3/Trt_Low: Python 33.0, R 33
ard:A_KM/M_KM_3/Trt_Pbo: Python None, R None
ard:A_KM/M_KM_4/Trt_High: Python 23.0, R 23
ard:A_KM/M_KM_4/Trt_Low: Python 27.0, R 27
ard:A_KM/M_KM_4/Trt_Pbo: Python None, R None
ard:A_KM/M_KM_5/Trt_High: Python 46.0, R 46
ard:A_KM/M_KM_5/Trt_Low: Python 48.0, R 48
ard:A_KM/M_KM_5/Trt_Pbo: Python None, R None
ard:A_LR/M_LR_1/*: Python 8.177716313863596e-14, R 8.177716313863383e-14
ard:A_LR_SEX/M_LR_1/*: Python 1.3570223674055626e-13, R 1.3570223674055356e-13
S1: 17 rows in both engines, largest relative difference 2.6e-14 (allowed 1e-09); 152 events, 102 censored records
S3: Xanomeline Low Dose against placebo, hazard ratio: breslow 4.119087453499084, efron 4.147704103359186, discrete 4.175720755029593
S3: Xanomeline High Dose against placebo, hazard ratio: breslow 4.9833819795566425, efron 5.025970043532146, discrete 5.073624557103616
S4: A_KM: reproduced, 15 rows, largest relative difference 0.0e+00
S4: A_LR: reproduced, 1 rows, largest relative difference 3.2e-14
S4: A_LR_SEX: reproduced, 1 rows, largest relative difference 3.5e-15
S4: A_COX_BRESLOW: reproduced, 12 rows, largest relative difference 4.8e-09
S4: A_COX_EFRON: reproduced, 12 rows, largest relative difference 4.7e-09
S4: A_COX_DISCRETE: reproduced, 12 rows, largest relative difference 4.1e-09
```

- SME-79: the hazard ratio against placebo under breslow, efron and
  discrete: Low Dose 4.1191, 4.1477, 4.1757; High Dose 4.9834, 5.0260,
  5.0736. Against breslow, efron is 0.7 and 0.9 per cent higher, discrete
  1.4 and 1.8 per cent. coxph itself gives the same under each ties, to a
  relative 4.8e-09 or less (S4).
- SME-80 at log_log, 95: Low Dose 33 days (27, 48), High Dose 36 days
  (23, 46); Placebo none, as its curve stays above 1/2. The other
  transforms are below.
- SME-83: the p-value is 8.18e-14 unstratified and 1.36e-13 stratified by
  SEX; survdiff gives the same to a relative 3.2e-14 and 3.5e-15 (S4).
- SME-84: 152 events and 102 censored records in the three arms (S1).

### The median and its limits under each transform: SME-80, SME-81

Our Python engine (`specfirst.machine.methods.km_summary`) and R's
survival::survfit (conf.type "log-log", "log", "plain", with
quantile.survfit) on the same records:

```
$ python - <<'EOF'
import subprocess
import tempfile
from pathlib import Path

import pyarrow.parquet as pq

from specfirst import kit as kits
from specfirst.machine import methods
from specfirst.machine.canonical import sha256_file
from specfirst.paths import cache_dir, repo_root

root = repo_root()
entry = next(f for f in kits.load_kit(root, "cdiscpilot01").files
             if f.origin == "cdiscpilot01/data/adam/adtte.parquet")
path = cache_dir(root) / entry.source / entry.origin
assert sha256_file(path) == entry.sha256
rows = [r for r in pq.read_table(path, columns=["PARAMCD", "SAFFL", "TRTA", "AVAL", "CNSR"])
        .to_pylist() if r["PARAMCD"] == "TTDE" and r["SAFFL"] == "Y"]
arms = ("Placebo", "Xanomeline Low Dose", "Xanomeline High Dose")
for arm in arms:
    time = [r["AVAL"] for r in rows if r["TRTA"] == arm]
    censor = [r["CNSR"] for r in rows if r["TRTA"] == arm]
    for transform in ("log_log", "log", "linear"):
        s = methods.km_summary(time, censor, transform, 95)
        print("ours", arm, transform, s["median"], s["median_lower_cl"], s["median_upper_cl"])
with tempfile.TemporaryDirectory() as folder:
    data = Path(folder) / "ttde.csv"
    data.write_text("".join(f"{r['TRTA']},{r['AVAL']},{r['CNSR']}" + chr(10)
                            for r in rows), encoding="ascii")
    code = (f"d <- read.csv('{data}', header = FALSE, col.names = c('TRTA', 'AVAL', 'CNSR'));"
            "for (arm in c('" + "', '".join(arms) + "')) for (ct in c('log-log', 'log', 'plain')) {"
            " fit <- survival::survfit(survival::Surv(AVAL, 1 - CNSR) ~ 1,"
            " data = d[d$TRTA == arm, ], conf.type = ct);"
            " q <- quantile(fit, 0.5);"
            " writeLines(paste('survfit', arm, ct, q$quantile, q$lower, q$upper)) }")
    print(subprocess.run(["Rscript", "--vanilla", "-e", code], capture_output=True,
                         text=True, check=True).stdout, end="")
EOF
ours Placebo log_log None None None
ours Placebo log None None None
ours Placebo linear None None None
ours Xanomeline Low Dose log_log 33.0 27.0 48.0
ours Xanomeline Low Dose log 33.0 28.0 51.0
ours Xanomeline Low Dose linear 33.0 27.0 48.0
ours Xanomeline High Dose log_log 36.0 23.0 46.0
ours Xanomeline High Dose log 36.0 25.0 47.0
ours Xanomeline High Dose linear 36.0 24.0 46.0
survfit Placebo log-log NA NA NA
survfit Placebo log NA NA NA
survfit Placebo plain NA NA NA
survfit Xanomeline Low Dose log-log 33 27 48
survfit Xanomeline Low Dose log 33 28 51
survfit Xanomeline Low Dose plain 33 27 48
survfit Xanomeline High Dose log-log 36 23 46
survfit Xanomeline High Dose log 36 25 47
survfit Xanomeline High Dose plain 36 24 46
```

The transform changes the limits, not the median: Low Dose 33 days with
(27, 48) under log_log, (28, 51) under log, (27, 48) under linear; High
Dose 36 days with (23, 46), (25, 47) and (24, 46). Ours equal survfit's
in every arm and transform. Placebo has neither a median nor limits under
any transform, in both.

SME-81 changes no number of the pilot: no arm's curve ends at exactly
1/2. The vector "the curve ends at 1/2: the median is halfway to the last
time" of tests/methods/estimate_km_product_limit.json (times 1, 2, 3, 4,
the last two censored) expects 3.0, R's rule; under SAS's rule the median
would be reported not estimable (CAMIS, secondary). Both engines and the
exact oracle give 3.0 (the gate's check "method vectors").

### A group without an event: SME-82

The vector "a group without an event: every result missing" of
tests/methods/model_cox_ph.json (times 1 to 6, events at 1 and 2, both
in group A), given to coxph directly:

```
$ Rscript --vanilla /dev/stdin <<'EOF'
d <- data.frame(time = 1:6, event = c(1, 1, 0, 0, 0, 0), group = c("A", "A", "A", "B", "B", "B"))
fit <- withCallingHandlers(survival::coxph(survival::Surv(time, event) ~ group, data = d),
  warning = function(w) { writeLines(paste("warning:", conditionMessage(w))); invokeRestart("muffleWarning") })
writeLines(paste("coxph groupB: coef", signif(coef(fit), 4), "se", signif(sqrt(diag(vcov(fit))), 4),
                 "hazard ratio", signif(exp(coef(fit)), 4)))
EOF
warning: Ran out of iterations and did not converge
coxph groupB: coef -21.45 se 28760 hazard ratio 4.835e-10
```

and to our R engine:

```
$ python - <<'EOF'
import json
import tempfile
from pathlib import Path
from specfirst.machine import rengine
from specfirst.paths import repo_root
vectors = json.loads(Path("tests/methods/model_cox_ph.json").read_text())
case = next(c for c in vectors["cases"] if c["name"] == "a group without an event: every result missing")
with tempfile.TemporaryDirectory() as folder:
    found = rengine.run_vectors(repo_root(), Path(folder), [{"method": "model.cox_ph", "cases": [case]}])
print(case["name"], json.dumps(found[("model.cox_ph", 0)], sort_keys=True))
EOF
a group without an event: every result missing {"estimate": {"B": null}, "hazard_ratio": {"B": null}, "lower_cl": {"B": null}, "p_value": {"B": null}, "se": {"B": null}, "upper_cl": {"B": null}}
```

coxph warns that it did not converge and returns a coefficient of -21.45
(a hazard ratio of 4.8e-10) with a standard error of 28760. Statement 8
makes every result of such an analysis missing, and the engine gives them
missing. On the pilot no Cox result is missing: 12 rows under each ties
(S4).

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

## The merge of main, and real-5b's pilot check

Before the merge, real-5b's gate ran on the worktree at `e5eaa43` and
failed one check, "pilot tests" (build/gates/real-5b/gate.log, not kept:
the run was on the worktree). Its test A5-adapted counts the lines a file
of ours shares with the Python files of the cached sources (lines of more
than 30 characters that are no import, comment or listed idiom; 2
allowed), and tests/unit/test_recompute_survival.py shared 4: the
repository root from `__file__`, a `write_text` in ASCII, a
`csv.DictReader` and a `csv.writer` line. They were idioms, not copied;
`e9a63b1` words them otherwise and the file shares none. The issue-32
gate has no pilot check, which is why its clean-clone run did not see it
(lesson 154).

Then main 5b02b63 (ops, the amendment of ADR-034) was merged as
`74022ac`: CHANGELOG.md (ADR-043 of main and ADR-045 both kept) and
docs/lessons.md (main's 124 to 126, this track's rows after them as 127
to 131) conflicted; src/specfirst/gates.py and CLAUDE.md merged without
a conflict. The reviewer signed the merge (pass 4) and found one thing,
P4-1: this report said the commits after `e5eaa43` change docs only,
which `e9a63b1` and the merge made untrue; the section "Numbers for the
SME points" now says the commands print the same on `74022ac`, as the
reviewer ran them again.

Then the gates real-5b and issue-29 ran on the merge, each on a clean
worktree (`--clean`), one after the other in heavy slot 1 (the gate takes
its slot itself; line 18 of each log): real-5b on `74022ac`, issue-29 on `0a50e75`, the
commit of review pass 4 (docs only). Both passed; the section "Commands
and outputs" shows them.

Main moved again meanwhile: b58f27f (site-2, the progress page as a
dashboard) was merged into the branch after `13c33db`. Only
docs/lessons.md conflicted: site-2's rows are 127 to 130, so this track's
followed as 131 to 136.
src/specfirst/gates.py (site-2's gate added beside issue-32's) merged
without a conflict; nothing of src/ or tests/ conflicted, so by the base
session's rule `make test` and `make lint` on that merge stand for the
gates; both pass on `9d779d1` (section "Commands and outputs"). The
reviewer signed `9d779d1` (pass 5) and found two things in this report:
P5-1, it said the two gates above ran in heavy slot 0, where line 18 of
each kept log says slot 1 (now slot 1); P5-2, the Verdict and the state
file named pass 4 only (now pass 5 and `9d779d1`).

Then main moved a third time: 37d4aeb (real-6, a reproduction kit on
pharmaverse's public test data) was merged into the branch after
`8e694b0`. Again only docs/lessons.md conflicted: real-6's rows are 131
to 148, so this track's follow as 149 to 154, and the lessons this
report names are numbered so. src/specfirst/gates.py merged without a
conflict; real-6's kit pins its data files, not the method registry, and
nothing of src/ or tests/ conflicted, so `make test` and `make lint` on
that merge stand for the gates; both pass on `954122e` (section
"Commands and outputs"). The reviewer signed `954122e` (pass 6) and
found one thing: P6-1, the Verdict and the state file named pass 5 and
`9d779d1` only (now pass 6 and `954122e`).

Main moved a fourth time, by PLAN.md and docs only: a257938 (the base
session's SME list and PLAN.md section 6) was merged as `cb7f079`
without a conflict. By the base session's rule (if main moved, merge it
again and run `make test` and `make lint` again) they ran again: the
run on `046c05a` was lost when the machine restarted (it wrote no final
line), and the run on `8deb487`, pass 7 committed (docs only after
`046c05a`), passes (section "Commands and outputs"). The reviewer signed
`046c05a` (pass 7) with no finding.

## The squash into main

The base session's conditions (review finding F5): the squash commit's
one parent is origin/main at the time, its tree is the tree of the tip
of track/methods, which holds origin/main, and nothing but docs changes
after the commit the last pass signed. It is built with Windows git,
without switching branches, and checked before the push:

```
$ git merge-base --is-ancestor origin/main <tip>
$ git diff --name-only 046c05a <tip>          # docs/ only
$ git commit-tree <tip>^{tree} -p origin/main -F <message>
$ git diff <tip> <squash>                     # must print nothing
$ specfirst pushcheck commits origin/main..<squash>
```

The squash was built on 2026-12-10 from the tip `b1f9dc8`, with main at
a257938, by a script of these commands (scratch, not committed); its
output:

```
$ git rev-parse HEAD origin/main
b1f9dc81e28aa072e944320d990769fc15390a60
a257938431be58979ab86866bf00f9bc30b7de7f
$ git commit-tree b1f9dc8^{tree} -p a257938 -F squash-msg.txt
8ee14f0db50912cc28ec0022e136059e66cfdcc8
$ git log -1 --format='%H parents %P tree %T' 8ee14f0db50912cc28ec0022e136059e66cfdcc8
8ee14f0db50912cc28ec0022e136059e66cfdcc8 parents a257938431be58979ab86866bf00f9bc30b7de7f tree 1da92c8c59a6a2e2cb5583be48228e3badfdceff
$ git rev-parse b1f9dc8^{tree}
1da92c8c59a6a2e2cb5583be48228e3badfdceff
$ git diff b1f9dc8 8ee14f0
(exit 0, no output)
$ git diff --stat a257938 8ee14f0 | tail -1
 44 files changed, 6356 insertions(+), 67 deletions(-)
$ specfirst pushcheck commits origin/main..8ee14f0db50912cc28ec0022e136059e66cfdcc8
pushcheck: origin/main..8ee14f0db50912cc28ec0022e136059e66cfdcc8: 1 commit, 44 files, 6356 lines scanned; 0 findings
$ git merge-base --is-ancestor 80f6b22 8ee14f0db50912cc28ec0022e136059e66cfdcc8 && echo "80f6b22 IS reachable" || echo "80f6b22 not reachable from 8ee14f0db50912cc28ec0022e136059e66cfdcc8"
80f6b22 not reachable from 8ee14f0db50912cc28ec0022e136059e66cfdcc8
```

The base session checked the same and held every other merge to main;
main was still a257938 at the push:

```
$ git push origin 8ee14f0db50912cc28ec0022e136059e66cfdcc8:refs/heads/main
pushcheck: push to origin: 1 commit, 44 files, 6356 lines scanned; 0 findings
   a257938..8ee14f0  8ee14f0db50912cc28ec0022e136059e66cfdcc8 -> main
```

CI on main after the push: each run watched with
`gh run watch <id> --repo xjw1001001/specfirst --exit-status` (pages,
reader, ci; each exit 0), then:

```
$ gh run list --repo xjw1001001/specfirst --commit 8ee14f0db50912cc28ec0022e136059e66cfdcc8 --json databaseId,workflowName,status,conclusion
[{"conclusion":"success","databaseId":48467345942,"status":"completed","workflowName":"reader"},{"conclusion":"success","databaseId":48467345934,"status":"completed","workflowName":"pages"},{"conclusion":"success","databaseId":48467345932,"status":"completed","workflowName":"ci"}]
$ gh run view 48467345932 --repo xjw1001001/specfirst --json jobs --jq '.jobs[] | .name + ": " + .conclusion'
checks: success
pushcheck: success
$ gh run view 48467345942 --repo xjw1001001/specfirst --json jobs --jq '.jobs[] | .name + ": " + .conclusion'
replay: success
live: skipped
$ gh run view 48467345934 --repo xjw1001001/specfirst --json jobs --jq '.jobs[] | .name + ": " + .conclusion'
build: success
deploy: success
```

This record is one commit of docs on top of `8ee14f0` (no merge, so
80f6b22 stays off main), with the same tree as the commit of
track/methods that holds it.

## Commands and outputs

The gate, on a clean clone (the full log is
docs/reports/issue-32.e5eaa43.clean-clone.gate.log). It ran under `flock`
and `taskset` by hand, as the rules allowed before main 5b02b63; from
then on the script takes its slot itself:

```
$ flock /run/lock/specfirst-heavy.1.lock taskset -c 4-7 env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.1.lock bash scripts/clean_clone_gate.sh issue-32 /mnt/d/trial_work/specfirst/.git e5eaa43
gate issue-32 at commit e5eaa4328af220085cebac0ce9ad283b009a95a3 (clean)
...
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
...
S1: 17 rows in both engines, largest relative difference 2.6e-14 (allowed 1e-09); 152 events, 102 censored records
S2: Placebo: 58 rows; 3 times with an event and a censored record (64, 70, 177); the same by place: False; the same as multisets: True
S2: Xanomeline Low Dose: 63 rows; 7 times with an event and a censored record (5, 24, 28, 35, 39, 41, ...); the same by place: False; the same as multisets: True
S2: Xanomeline High Dose: 59 rows; 9 times with an event and a censored record (1, 14, 15, 18, 22, 29, ...); the same by place: False; the same as multisets: True
S3: Xanomeline Low Dose against placebo, hazard ratio: breslow 4.119087453499084, efron 4.147704103359186, discrete 4.175720755029593
S3: Xanomeline High Dose against placebo, hazard ratio: breslow 4.9833819795566425, efron 5.025970043532146, discrete 5.073624557103616
S4: A_KM: reproduced, 15 rows, largest relative difference 0.0e+00
S4: A_LR: reproduced, 1 rows, largest relative difference 3.2e-14
S4: A_LR_SEX: reproduced, 1 rows, largest relative difference 3.5e-15
S4: A_COX_BRESLOW: reproduced, 12 rows, largest relative difference 4.8e-09
S4: A_COX_EFRON: reproduced, 12 rows, largest relative difference 4.7e-09
S4: A_COX_DISCRETE: reproduced, 12 rows, largest relative difference 4.1e-09
S5: A_KM: planted ('ci_transform', ['log']), differs
S5: A_LR: reproduced
S5: A_LR_SEX: planted ('strata', []), differs
S5: A_COX_BRESLOW: planted ('ties', ['efron']), differs
S5: A_COX_EFRON: reproduced
S5: A_COX_DISCRETE: reproduced
...
PASS  environment          0.8 s
PASS  pins                 0.9 s
PASS  lint                 0.2 s
PASS  registry             0.2 s
PASS  engine manifest      0.0 s
PASS  unit tests        1754.7 s
PASS  method vectors      29.6 s
PASS  survival             7.6 s
PASS  lessons              0.0 s
PASS  cache untouched      0.3 s
PASS  ASCII                0.2 s
clean clone gate issue-32: PASS
```

The model vectors see each value of the ties fixed (from the same log):

```
planted: model.cox_ph always with ties = breslow: 7 cases differ
planted: model.cox_ph always with ties = efron: 5 cases differ
planted: model.cox_ph always with ties = discrete: 8 cases differ
```

The gates on the merge, one after the other, each on a clean worktree
and in heavy slot 1 (the full logs are
docs/reports/issue-32.74022ac.real-5b.gate.log and
docs/reports/issue-32.0a50e75.issue-29.gate.log):

```
$ specfirst gate --clean real-5b
gate real-5b at commit 74022ac4d74dd146034a8180a5fe6bd71971a4c5 (clean)
...
2368 passed, 82 deselected in 5665.29s (1:34:25)
-- PASS unit tests (5667.2 s)
...
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 266 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 6 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
...
PASS  environment          0.8 s
PASS  pins                 0.1 s
PASS  lint                 0.5 s
PASS  registry             0.5 s
PASS  unit tests        5667.2 s
PASS  method vectors      38.8 s
PASS  kit                 20.6 s
PASS  P1 determinism     165.9 s
PASS  P2 reproduction      8.6 s
PASS  trace               17.6 s
PASS  results             19.7 s
PASS  efficacy            21.6 s
PASS  E22 hint            20.7 s
PASS  CMH                  0.0 s
PASS  decisions           12.3 s
PASS  pilot tests        100.5 s
PASS  planted defects    806.1 s
PASS  cache untouched      0.3 s
PASS  ASCII               17.8 s
GATE real-5b: PASS

$ specfirst gate --clean issue-29
gate issue-29 at commit 0a50e757c71e1a6f6eaa0b28064dad6131f1d086 (clean)
...
2368 passed, 82 deselected in 5880.52s (1:38:00)
-- PASS unit tests (5883.3 s)
...
cdiscpilot01: 69 analyses: reproduced 69
...
static check: 69 of 69 scripts pass it (imports, calls, reads, texts and numbers; ADR-021, decision 5)
...
PASS  environment          1.6 s
PASS  pins                 0.6 s
PASS  lint                 0.8 s
PASS  unit tests        5883.3 s
PASS  kit                 25.1 s
PASS  P1 determinism     203.0 s
PASS  recompute           49.1 s
PASS  independence         0.2 s
PASS  export              91.6 s
PASS  planted break      128.6 s
PASS  cache untouched      0.7 s
PASS  ASCII               17.9 s
GATE issue-29: PASS
```

On the second merge of main, `9d779d1`, from a clean tree (`make test`
under the heavy lock, as the base session's rule asks):

```
== HEAD 9d779d18a2f059b01264ff31b4f32e862c2bc677
$ python -m specfirst.lessons --against origin/main
lessons: 136 rows, numbered 1 to 136, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1434 files checked, 0 with non-ASCII bytes
$ python -m specfirst.resources hold gate -- make test
...
2385 passed, 82 deselected in 5446.49s (1:30:46)
```

On the third merge of main, `954122e`, the same commands, from a clean
tree:

```
== HEAD 954122ec655f24232a6ac1224c29a00998de5642
$ python -m specfirst.lessons --against origin/main
lessons: 154 rows, numbered 1 to 154, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1446 files checked, 0 with non-ASCII bytes
$ python -m specfirst.resources hold gate -- make test
...
2431 passed, 96 deselected in 6334.14s (1:45:34)
```

On `8deb487`, pass 7 committed after the fourth merge of main (docs
only), the same commands from a clean tree; the run on `046c05a` before
it was lost at a restart of the machine:

```
== HEAD 8deb487a1d962dba9dc514741748931a699b884f
$ python -m specfirst.lessons --against origin/main
lessons: 154 rows, numbered 1 to 154, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1446 files checked, 0 with non-ASCII bytes
$ python -m specfirst.resources hold gate -- make test
...
2431 passed, 96 deselected in 5027.84s (1:23:47)
```

## Not done here

- The SAS rule for a median where the curve stays at 1/2 to the last time
  (not estimable), and PHREG's
  TIES=EXACT, as option values (ADR-045, "Not decided here").
- A figure or table of time to event in a kit (the pilot's Figure 14-1):
  track real.
