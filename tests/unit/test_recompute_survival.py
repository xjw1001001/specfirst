"""The recomputation scripts of the survival methods (issue #32, ADR-045) on a toy event.

The scripts use survival::survfit, survival::survdiff and survival::coxph;
the engines' Kaplan-Meier estimate and log-rank test are our own code
(specfirst.machine.methods, r/specfirstr/R/methods.R), so a script that
reproduces them checks them from outside. The tests that run R are skipped
when Rscript is missing.
"""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from specfirst.machine import methods
from specfirst.paths import repo_root
from specfirst.recompute import common, rwrite, static
from specfirst.recompute.generate import ITERATIVE
from specfirst.recompute.reading import Event, NotCovered

ROOT = repo_root()
HAVE_R = shutil.which("Rscript") is not None
REGISTRY = json.loads((ROOT / "standard" / "methods" / "registry.json")
                      .read_text(encoding="ascii"))["methods"]

ADTTE = {
    "USUBJID": [f"S{i:02d}" for i in range(1, 19)],
    "SAFFL": ["Y"] * 17 + ["N"],
    "ARM": ["A"] * 9 + ["B"] * 9,
    "AVAL": [3, 5, 5, 8, 10, 12, 12, 15, None, 2, 4, 5, 5, 7, 9, 12, 14, 1],
    "CNSR": [0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0],
    "SITE": ["S1", "S2"] * 9,
    "AGE": [61, 70, 55, 66, 72, 58, 64, 69, 75, 60, 63, 57, 71, 68, 59, 74, 62, 66],
}
TYPES = {"USUBJID": "text", "SAFFL": "text", "ARM": "text", "SITE": "text", "AVAL": "number",
         "CNSR": "number", "AGE": "number"}


def cond(variable, comparator, *values):
    return {"condition": {"dataset": "ADTTE", "variable": variable, "comparator": comparator,
                          "value": list(values)}}


def parameters(**options) -> dict:
    return {"context": "specfirst method registry",
            "parameters": [{"name": k, "value": v} for k, v in options.items()]}


def survival_event(km=None, logrank=None, cox=None, arms=("A", "B")) -> dict:
    arm = [{"id": f"Arm_{a}", "name": a, "order": i, **cond("ARM", "EQ", a)}
           for i, a in enumerate(arms, start=1)]
    names = {"M_KM": ("estimate.km_product_limit", (
        "Number of events", "Number of censored records", "Median survival time",
        "Lower confidence limit of the median survival time",
        "Upper confidence limit of the median survival time")),
        "M_LR": ("test.logrank", ("P-value",)),
        "M_Cox": ("model.cox_ph", ("Log hazard ratio", "Standard error", "Hazard ratio",
                                   "Lower confidence limit", "Upper confidence limit",
                                   "P-value"))}
    common_part = {"dataset": "ADTTE", "variable": "AVAL", "analysisSetId": "Set"}
    return {
        "id": "tte", "analysisSets": [{"id": "Set", "name": "Safety", **cond("SAFFL", "EQ", "Y")}],
        "analysisGroupings": [{"id": "G_Arm", "name": "Arm", "groupingDataset": "ADTTE",
                               "groupingVariable": "ARM", "dataDriven": False, "groups": arm}],
        "methods": [{"id": mid, "description": f"Method registry: {method}",
                     "operations": [{"id": f"{mid}_{i}", "name": name, "order": i}
                                    for i, name in enumerate(ops, start=1)]}
                    for mid, (method, ops) in names.items()],
        "analyses": [
            {"id": "An_KM", "name": "Time to event", **common_part, "methodId": "M_KM",
             "orderedGroupings": [{"order": 1, "groupingId": "G_Arm", "resultsByGroup": True}],
             "programmingCode": parameters(**(km or {"censor": ["CNSR"],
                                                      "ci_transform": ["log"]}))},
            {"id": "An_LR", "name": "Log-rank", **common_part, "methodId": "M_LR",
             "orderedGroupings": [{"order": 1, "groupingId": "G_Arm", "resultsByGroup": False}],
             "programmingCode": parameters(**(logrank or {"censor": ["CNSR"],
                                                           "strata": ["SITE"]}))},
            {"id": "An_Cox", "name": "Hazard ratio", **common_part, "methodId": "M_Cox",
             "orderedGroupings": [{"order": 1, "groupingId": "G_Arm", "resultsByGroup": True}],
             "programmingCode": parameters(**(cox or {
                 "censor": ["CNSR"], "reference": ["Arm_A"], "ties": ["efron"],
                 "covariates": ["AGE"]}))},
        ],
    }


def types(dataset: str, column: str) -> str:
    return TYPES.get(column, "absent") if dataset == "ADTTE" else "absent"


def script(data: dict, analysis_id: str) -> tuple[str, str]:
    analysis = Event(data, "tte", REGISTRY, {}).analysis(analysis_id)
    return rwrite.RWriter(analysis, "toykit", REGISTRY, common.Decisions(), types, "USUBJID",
                          {"R": "4", "survival": "3.8-12"}).write()


def test_the_templates_name_the_options():
    km, template = script(survival_event(), "An_KM")
    assert template == "estimate.km_product_limit"
    assert 'conf.type = "log"' in km and "conf.int = 95 / 100" in km
    assert "survival 3.8-12 (env/system.lock)" in km
    assert "records$EVENT <- as.numeric(records$CNSR == 0)" in km
    logrank, _ = script(survival_event(), "An_LR")
    assert "survival::strata(SITE)" in logrank
    cox, _ = script(survival_event(), "An_Cox")
    assert 'ties = "efron"' in cox and "TRT + AGE" in cox
    discrete, _ = script(survival_event(cox={"censor": ["CNSR"], "reference": ["Arm_B"],
                                             "ties": ["discrete"]}), "An_Cox")
    assert 'ties = "exact"' in discrete and 'ref = "Arm_B"' in discrete
    linear, _ = script(survival_event(km={"censor": ["CNSR"], "ci_transform": ["linear"],
                                          "confidence_level": ["90"]}), "An_KM")
    assert 'conf.type = "plain"' in linear and "conf.int = 90 / 100" in linear
    assert "model.cox_ph" in ITERATIVE


def test_what_the_templates_do_not_cover():
    with pytest.raises(NotCovered, match="censor names one column"):
        script(survival_event(km={"censor": []}), "An_KM")
    data = survival_event()
    data["analyses"][1]["orderedGroupings"][0]["resultsByGroup"] = True
    with pytest.raises(NotCovered, match="one compared grouping"):
        script(data, "An_LR")
    data = survival_event()
    data["analyses"][0]["orderedGroupings"][0]["resultsByGroup"] = False
    with pytest.raises(NotCovered, match="results by group"):
        script(data, "An_KM")


def run_r(tmp_path: Path, text: str, name: str, adtte: dict | None = None,
          stops: bool = False) -> dict[tuple[str, str], str]:
    adtte = adtte or ADTTE
    folder = tmp_path / f"csv-{name}"
    folder.mkdir(exist_ok=True)
    with open(folder / "adtte.csv", "w", encoding="ascii", newline="") as handle:
        table = csv.writer(handle, lineterminator="\n")
        table.writerow(list(adtte))
        for row in zip(*adtte.values(), strict=True):
            table.writerow(["" if v is None else v for v in row])
    source, out = tmp_path / f"{name}.R", tmp_path / f"{name}.csv"
    source.write_text(text, encoding="ascii")
    tokens = static.r_tokens([source])
    assert static.r_problems(tokens[str(source)], ["adtte"], {95.0, 90.0}) == []
    done = subprocess.run(["Rscript", "--vanilla", str(source), str(folder), str(out)],
                          capture_output=True, text=True)
    if stops:  # the script must stop (a stopifnot), and write no rows
        assert done.returncode != 0 and not out.exists(), done.stderr
        return {}
    assert done.returncode == 0, done.stderr
    with open(out, encoding="ascii") as handle:
        found = list(csv.DictReader(handle))
    return {(row["operation_id"], row.get("group1", "")): row["value"] for row in found}


def close(text: str, value: float | None, tolerance: float) -> bool:
    if value is None:
        return text == ""
    return text != "" and abs(float(text) - value) <= tolerance * max(abs(value), 1e-300)


def kept(arm: str | None = None) -> list[int]:
    return [i for i in range(18) if ADTTE["SAFFL"][i] == "Y"
            and (arm is None or ADTTE["ARM"][i] == arm)]


@pytest.mark.skipif(not HAVE_R, reason="Rscript is not installed")
def test_survfit_and_survdiff_reproduce_our_own_code(tmp_path):
    found = run_r(tmp_path, script(survival_event(), "An_KM")[0], "km")
    operations = ("n_events", "n_censored", "median", "median_lower_cl", "median_upper_cl")
    for arm in ("A", "B"):
        rows = kept(arm)
        ours = methods.km_summary([ADTTE["AVAL"][i] for i in rows],
                                  [ADTTE["CNSR"][i] for i in rows], "log", 95)
        for k, name in enumerate(operations, start=1):
            got = found[(f"M_KM_{k}", f"Arm_{arm}")]
            assert close(got, ours[name], 1e-9), (arm, name, got, ours[name])
    found = run_r(tmp_path, script(survival_event(), "An_LR")[0], "logrank")
    rows = kept()
    ours = methods.logrank_p([ADTTE["AVAL"][i] for i in rows], [ADTTE["CNSR"][i] for i in rows],
                             [0 if ADTTE["ARM"][i] == "A" else 1 for i in rows], 2,
                             [(ADTTE["SITE"][i],) for i in rows])
    assert close(found[("M_LR_1", "*")], ours, 1e-9)


@pytest.mark.skipif(not HAVE_R, reason="Rscript is not installed")
def test_coxph_reproduces_the_oracle(tmp_path):
    sys.path.insert(0, str(ROOT / "tests" / "methods"))
    try:
        import oracle_survival
    finally:
        sys.path.pop(0)
    rows = kept()
    case = {"input": {"time": [ADTTE["AVAL"][i] for i in rows],
                      "censor": [ADTTE["CNSR"][i] for i in rows],
                      "group": [f"Arm_{ADTTE['ARM'][i]}" for i in rows],
                      "groups": ["Arm_A", "Arm_B"],
                      "covariates": {"AGE": [ADTTE["AGE"][i] for i in rows]}},
            "options": {"reference": "Arm_A", "ties": "efron", "covariates": ["AGE"]}}
    expected = oracle_survival.cox_fit(case)
    found = run_r(tmp_path, script(survival_event(), "An_Cox")[0], "cox")
    for k, name in enumerate(("estimate", "se", "hazard_ratio", "lower_cl", "upper_cl",
                              "p_value"), start=1):
        got = found[(f"M_Cox_{k}", "Arm_B")]
        assert close(got, expected[name]["Arm_B"], 1e-6), (name, got, expected[name])


@pytest.mark.skipif(not HAVE_R, reason="Rscript is not installed")
def test_the_cox_script_carries_out_statement_8(tmp_path):
    """model.cox_ph, statement 8 (review finding F6): before, a group without an event gave
    coxph's estimate near -21 where the ARD is missing, and a reference without model
    records stopped the script."""
    without_event = dict(ADTTE, CNSR=[c if arm == "A" else 1
                                      for arm, c in zip(ADTTE["ARM"], ADTTE["CNSR"],
                                                        strict=True)])
    found = run_r(tmp_path, script(survival_event(), "An_Cox")[0], "no_event", without_event)
    assert len(found) == 6 and all(value == "" for value in found.values()), found
    without_reference = dict(ADTTE, ARM=["B"] * 18)
    found = run_r(tmp_path, script(survival_event(), "An_Cox")[0], "no_reference",
                  without_reference)
    assert len(found) == 6 and all(value == "" for value in found.values()), found
    # A group of the grouping without records: its results missing, the others' given.
    found = run_r(tmp_path, script(survival_event(arms=("A", "B", "C")), "An_Cox")[0],
                  "three_groups")
    assert len(found) == 12
    assert all(found[(f"M_Cox_{k}", "Arm_C")] == "" for k in range(1, 7))
    assert all(found[(f"M_Cox_{k}", "Arm_B")] != "" for k in range(1, 7))


@pytest.mark.skipif(not HAVE_R, reason="Rscript is not installed")
def test_a_negative_time_stops_a_script_only_on_the_records_of_its_method(tmp_path):
    """Review findings F7 and P2-2: a script checks the time of the records its method uses,
    as the engines do. A record of the analysis set in no group of the grouping, with a
    negative time, stops no script (before the fix every script stopped on it); a negative
    time in a cell stops every script."""
    outside = dict(ADTTE, ARM=ADTTE["ARM"][:16] + ["Z", "B"],
                   AVAL=ADTTE["AVAL"][:16] + [-1, ADTTE["AVAL"][17]])
    assert outside["SAFFL"][16] == "Y"
    inside = dict(ADTTE, AVAL=[-1] + ADTTE["AVAL"][1:])
    for analysis, name in (("An_KM", "km"), ("An_LR", "logrank"), ("An_Cox", "cox")):
        text = script(survival_event(), analysis)[0]
        assert run_r(tmp_path, text, f"outside_{name}", outside)
        run_r(tmp_path, text, f"inside_{name}", inside, stops=True)
