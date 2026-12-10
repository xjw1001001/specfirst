"""Both engines on a made-up time-to-event event (issue #32, rules I20 to I23).

ADTTE: 18 records in two arms; S18 is not in the safety set and S09 has no
time. Arm A has an event and a censored record at day 5 and at day 12, arm B
at day 5: the ties of the issue.
"""

from __future__ import annotations

import json
import math
import sys

import pytest
import toy_results as toy

from specfirst.machine import ard, ars, kmdata, methods, registry, rengine

pa = pytest.importorskip("pyarrow")

ADTTE = {
    "USUBJID": [f"S{i:02d}" for i in range(1, 19)],
    "SAFFL": ["Y"] * 17 + ["N"],
    "ARM": ["A"] * 9 + ["B"] * 9,
    "AVAL": [3.0, 5.0, 5.0, 8.0, 10.0, 12.0, 12.0, 15.0, None,
             2.0, 4.0, 5.0, 5.0, 7.0, 9.0, 12.0, 14.0, 1.0],
    "CNSR": [0.0, 0.0, 1.0, 0.0, 1.0, 0.0, 1.0, 1.0, 0.0,
             0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 1.0, 0.0],
    "SITE": ["S1", "S2"] * 9,
    "AGE": [61.0, 70.0, 55.0, 66.0, 72.0, 58.0, 64.0, 69.0, 75.0,
            60.0, 63.0, 57.0, 71.0, 68.0, 59.0, 74.0, 62.0, 66.0],
}
KM_NAMES = ("Number of events", "Number of censored records", "Median survival time",
            "Lower confidence limit of the median survival time",
            "Upper confidence limit of the median survival time")
COX_NAMES = ("Log hazard ratio", "Standard error", "Hazard ratio", "Lower confidence limit",
             "Upper confidence limit", "P-value")


def code(**parameters) -> dict:
    return {"programmingCode": {"context": ars.REGISTRY_CONTEXT, "parameters": [
        {"name": name, "value": value} for name, value in parameters.items()]}}


def event_data(km: dict | None = None, logrank: dict | None = None,
               cox: dict | None = None) -> dict:
    def method(method_id: str, registry_id: str, names: tuple[str, ...]) -> dict:
        return {"id": method_id, "name": method_id,
                "description": f"Method registry: {registry_id}",
                "operations": [toy.operation(f"{method_id}_{i}", name, i)
                               for i, name in enumerate(names, start=1)]}

    return {
        "id": "TTE", "name": "Toy time to event", "version": 1,
        "mainListOfContents": {"name": "contents", "contentsList": {"listItems": []}},
        "analysisSets": [{"id": "SAF", "name": "Safety set",
                          **toy.condition("ADTTE", "SAFFL", "EQ", "Y")}],
        "analysisGroupings": [
            {"id": "ARM", "name": "Arm", "groupingDataset": "ADTTE", "groupingVariable": "ARM",
             "dataDriven": False, "groups": [toy.group("Arm_A", "ADTTE", "ARM", "A"),
                                             toy.group("Arm_B", "ADTTE", "ARM", "B")]}],
        "methods": [method("M_KM", "estimate.km_product_limit", KM_NAMES),
                    method("M_LR", "test.logrank", ("P-value",)),
                    method("M_COX", "model.cox_ph", COX_NAMES)],
        "analyses": [
            toy.analysis("A_KM", "M_KM", "ADTTE", "AVAL", [("ARM", True)],
                         analysisSetId="SAF", **code(**(km or {"censor": ["CNSR"]}))),
            toy.analysis("A_LR", "M_LR", "ADTTE", "AVAL", [("ARM", False)],
                         analysisSetId="SAF",
                         **code(**(logrank or {"censor": ["CNSR"], "strata": ["SITE"]}))),
            toy.analysis("A_COX", "M_COX", "ADTTE", "AVAL", [("ARM", True)],
                         analysisSetId="SAF", **code(**(cox or {
                             "censor": ["CNSR"], "reference": ["Arm_A"],
                             "covariates": ["AGE"]}))),
        ],
    }


def tables(adtte: dict | None = None) -> dict[str, ard.Table]:
    return {"ADTTE": ard.table_from_arrow("ADTTE", pa.table(adtte or ADTTE))}


def python_rows(root, data: dict | None = None) -> dict[str, object]:
    event = ars.index(data or event_data())
    assert event.problems == [], event.problems
    known = registry.load(root)
    return {row["id"]: row["raw_value"]
            for row in ard.run(event, known, ars.bind(event, known), tables())}


def r_rows(root, tmp_path, data: dict | None = None) -> dict[str, object]:
    if not rengine.available():
        pytest.skip("Rscript is not installed")
    event = ars.index(data or event_data())
    known = registry.load(root)
    tmp_path.mkdir(parents=True, exist_ok=True)
    path = tmp_path / "event.json"
    path.write_text(json.dumps(event.data), encoding="ascii")
    rows, meta, _ = rengine.run(root, tmp_path / "work", path, registry.json_path(root),
                                ars.bind(event, known), tables(), "USUBJID")
    assert rengine.data_problems(meta, tables()) == []
    return {row["id"]: row["raw_value"] for row in rows}


def kept(arm: str | None = None) -> list[int]:
    return [i for i in range(18) if ADTTE["SAFFL"][i] == "Y"
            and (arm is None or ADTTE["ARM"][i] == arm)]


def test_the_python_engine_gives_the_registry_functions(root):
    found = python_rows(root)
    operations = ("n_events", "n_censored", "median", "median_lower_cl", "median_upper_cl")
    for arm in ("A", "B"):
        rows = kept(arm)
        ours = methods.km_summary([ADTTE["AVAL"][i] for i in rows],
                                  [ADTTE["CNSR"][i] for i in rows])
        for k, name in enumerate(operations, start=1):
            assert found[f"ard:A_KM/M_KM_{k}/Arm_{arm}"] == ours[name], (arm, name)
    rows = kept()
    p = methods.logrank_p([ADTTE["AVAL"][i] for i in rows], [ADTTE["CNSR"][i] for i in rows],
                          [0 if ADTTE["ARM"][i] == "A" else 1 for i in rows], 2,
                          [(ADTTE["SITE"][i],) for i in rows])
    assert found["ard:A_LR/M_LR_1/*"] == p
    # Section 7.3: the Cox model is R only.
    assert not any(key.startswith("ard:A_COX/") for key in found)
    # Arm A: 9 records, S09 without a time; arm B: S18 is not in the safety set.
    assert (found["ard:A_KM/M_KM_1/Arm_A"], found["ard:A_KM/M_KM_2/Arm_A"]) == (4, 4)
    assert (found["ard:A_KM/M_KM_1/Arm_B"], found["ard:A_KM/M_KM_2/Arm_B"]) == (5, 3)


def test_the_censor_column_and_the_compared_grouping_are_checked(root):
    for given, message in (({"censor": []}, "censor names one column"),
                           ({"censor": ["CNSR", "SITE"]}, "censor names one column")):
        with pytest.raises(ard.EngineError, match=message):
            python_rows(root, event_data(km=given))
    with pytest.raises((ard.EngineError, registry.RegistryError, ars.ArsError)):
        python_rows(root, event_data(km={"censor": ["CNSR"], "ci_transform": ["loglog"]}))


def test_the_r_engine_gives_the_python_engine_rows(root, tmp_path):
    """Rule R11 for the Kaplan-Meier estimate and the log-rank test; the Cox model in R."""
    ours, theirs = python_rows(root), r_rows(root, tmp_path)
    shared = {key for key in theirs if not key.startswith("ard:A_COX/")}
    assert shared == set(ours)
    for key in sorted(shared):
        a, b = ours[key], theirs[key]
        assert (a is None) == (b is None), key
        if a is not None:
            assert abs(a - b) <= 1e-9 * max(abs(a), abs(b)), (key, a, b)
    cox = {key: value for key, value in theirs.items() if key.startswith("ard:A_COX/")}
    assert sorted(cox) == [f"ard:A_COX/M_COX_{k}/Arm_B" for k in range(1, 7)]
    hazard_ratio = math.exp(cox["ard:A_COX/M_COX_1/Arm_B"])
    assert abs(cox["ard:A_COX/M_COX_3/Arm_B"] - hazard_ratio) < 1e-12


def test_the_ties_of_the_cox_model_give_different_hazard_ratios(root, tmp_path):
    """Statement 3 of model.cox_ph: the tied event time 5 of both arms."""
    ratios = {}
    for ties in ("breslow", "efron", "discrete"):
        data = event_data(cox={"censor": ["CNSR"], "reference": ["Arm_A"], "ties": [ties]})
        ratios[ties] = r_rows(root, tmp_path / ties, data)["ard:A_COX/M_COX_3/Arm_B"]
    assert len({round(value, 9) for value in ratios.values()}) == 3, ratios
    sys.path.insert(0, str(root / "tests" / "methods"))
    try:
        import oracle_survival
    finally:
        sys.path.pop(0)
    rows = kept()
    for ties, value in ratios.items():
        expected = oracle_survival.cox_fit({
            "input": {"time": [ADTTE["AVAL"][i] for i in rows],
                      "censor": [ADTTE["CNSR"][i] for i in rows],
                      "group": [f"Arm_{ADTTE['ARM'][i]}" for i in rows],
                      "groups": ["Arm_A", "Arm_B"]},
            "options": {"reference": "Arm_A", "ties": ties}})["hazard_ratio"]["Arm_B"]
        assert abs(value - expected) <= 1e-9 * expected, (ties, value, expected)


def test_the_curves_of_the_engines_are_the_same_multiset(root, tmp_path):
    """Statement 4 of estimate.km_product_limit, on the ties of arm A (days 5 and 12)."""
    if not rengine.available():
        pytest.skip("Rscript is not installed")
    rows = kept("A")
    time, censor = [ADTTE["AVAL"][i] for i in rows], [ADTTE["CNSR"][i] for i in rows]
    found = rengine.run_vectors(root, tmp_path, [{"method": "km_curve", "cases": [
        {"name": "arm A", "input": {"time": time, "censor": censor}}]}])[("km_curve", 0)]
    theirs = [{"time": found["time"][k], "mark": "event" if found["event"][k] else "censored",
               "count": found["count"][k], "s": found["s"][k], "n": found["n"][k]}
              for k in sorted(found["time"], key=int)]
    ours = kmdata.rows(methods.km_curve(time, censor))
    assert [(r["time"], r["mark"]) for r in ours] != [(r["time"], r["mark"]) for r in theirs]
    assert kmdata.problems(ours, theirs) == []
