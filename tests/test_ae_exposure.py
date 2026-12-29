"""Exposure-adjusted event rates on invented subject and event records."""

import json
from fractions import Fraction
from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run

ROOT = Path(__file__).resolve().parents[1]


def example():
    sl = pd.DataFrame({"STUDYID": "X", "USUBJID": list("abcde"), "DOSED": [1, 1, 1, 1, 0],
                       "ARM": [6, 6, 1, 4, 6], "DAYS": [15, 15, 10, 360, None]})
    ae = pd.DataFrame({"STUDYID": "X", "USUBJID": list("aaacde"), "AESEQ": range(6),
                       "INWIN": [1, 1, 0, 1, 1, 1], "FLAG": [1, 1, 1, 1, 0, 1]})
    spec = {
        "view": {"population": {"column": "DOSED", "op": "eq", "value": 1},
                 "window": {"column": "INWIN", "op": "eq", "value": 1}, "treatment": "ARM",
                 "arms": [{"value": 6, "label": "A"}, {"value": 4, "label": "Ref"},
                          {"value": 1, "label": "B"}]},
        "summary": [{"id": "all", "measure": "events"},
                    {"id": "selected", "measure": "events", "section_label": "Selected",
                     "where": {"column": "FLAG", "op": "eq", "value": 1}},
                    {"id": "any"}],
        "total": {"rule": "active_arms", "control": "Ref"},
        "exposure": {"column": "DAYS", "events": "selected"},
    }
    return sl, ae, spec


def texts(row):
    return [cell["text"] for cell in row["cells"]]


@pytest.mark.parametrize("version", [4, 5])
def test_adjusted_rates_and_trace(version):
    sl, ae, spec = example()
    result = run(ROOT, sl, ae, spec, version=version)
    grid = result.grids["summary"]
    json.dumps(grid, allow_nan=False)
    header, all_events, years, selected, rates, subjects = grid["rows"]
    assert texts(all_events) == ["2", "1", "1", "3"]
    assert texts(selected) == ["2", "0", "1", "3"]
    # Include b without events, count a twice only in the numerator, exclude e.
    assert texts(years) == ["0.1", "1.0", "0.0", "0.1"]
    assert texts(rates) == ["2435.0", "0.0", "3652.5", "2739.4"]
    assert years["section_label"] == "Selected" and "section_label" not in selected
    assert years["label"] == "Person-years" and rates["label"] == "Events per 100 person-years"
    assert grid["schema"] == "specfirst/ae-view@1"
    assert len(grid["derived"]) == 8
    for i, cell in enumerate(rates["cells"]):
        time = years["cells"][i]
        assert time["ard"] == header["cells"][i]["ard"]
        assert cell["ard"] == selected["cells"][i]["ard"] + time["ard"]
        assert set(cell["ard"]) <= result.build.ard.keys()
        duration, rate = (grid["derived"][c["derived"]] for c in (time, cell))
        days = [30, 360, 10, 40][i]
        assert Fraction(duration["days"]) == days
        assert Fraction(duration["raw_value"]) == days / Fraction("365.25")
        assert rate["exposure"] == time["derived"]
        assert rate["ard"] == cell["ard"]
        assert Fraction(rate["raw_value"]) == int(texts(selected)[i]) * 36525 / Fraction(days)
    base = run(ROOT, sl, ae, {k: v for k, v in spec.items() if k != "exposure"}, version=version)
    assert result.build.ard == base.build.ard and result.build.grids == base.build.grids
    assert subjects == base.grids["summary"]["rows"][-1]


@pytest.mark.parametrize(("policy", "missing"), [("blank", ""), ("dash", "-")])
def test_exact_ties_zero_exposure_empty_arm_and_all_total(policy, missing):
    sl, ae, spec = example()
    sl["DAYS"] = [0.125, 0.125, 0, 2, -1]
    spec["total"] = {"rule": "all_arms"}
    spec["view"]["arms"].append({"value": 2, "label": "Empty"})
    spec["exposure"].update(per=1, days_per_year=2, digits=2, zero_policy=policy,
                            rate_label="Rate", exposure_label="Time")
    grid = run(ROOT, sl, ae, spec).grids["summary"]
    years, _, rates = grid["rows"][2:5]
    assert years["label"] == "Time" and rates["label"] == "Rate"
    assert texts(years) == ["0.13", "1.00", "0.00", "0.00", "1.13"]
    assert texts(rates) == ["16.00", "0.00", missing, missing, "2.67"]
    for i in (2, 3):
        record = grid["derived"][rates["cells"][i]["derived"]]
        assert record["raw_value"] is None and record["suppressed"] == "zero_exposure"


def test_thousands_and_no_total():
    sl, ae, spec = example()
    del spec["total"]
    spec["format"] = {"thousands": True}
    sl["DAYS"] = [15, 15, 10, 730500, None]
    grid = run(ROOT, sl, ae, spec).grids["summary"]
    assert texts(grid["rows"][2]) == ["0.1", "2,000.0", "0.0"]
    assert texts(grid["rows"][4]) == ["2,435.0", "0.0", "3,652.5"]


def test_blocked_count_is_not_a_zero():
    sl, ae, spec = example()
    result = run(ROOT, sl, ae.drop(columns="FLAG"), spec)
    assert "FLAG" in result.blocked["selected"]
    assert "derived" not in result.grids["summary"]
    assert len(result.grids["summary"]["rows"]) == 3


def test_blocked_earlier_row_and_exact_rate_tie():
    sl, ae, spec = example()
    spec["summary"][0]["where"] = {"column": "ABSENT", "op": "present"}
    sl.loc[sl["ARM"] == 1, "DAYS"] = 20
    result = run(ROOT, sl, ae, spec)
    assert "all" in result.blocked
    # Exactly 36525/20 = 1826.25 per 100 person-years, rounded half up.
    assert texts(result.grids["summary"]["rows"][3])[2] == "1826.3"


def test_empty_window_does_not_erase_person_time():
    sl, ae, spec = example()
    result = run(ROOT, sl, ae.assign(INWIN=0), spec)
    rows = result.grids["summary"]["rows"]
    assert texts(rows[2]) == ["0.1", "1.0", "0.0", "0.1"]
    assert texts(rows[4]) == ["0.0"] * 4


@pytest.mark.parametrize("bad", [None, True, -1, "5", float("nan"), float("inf"), pd.NA])
def test_bad_duration_even_without_events(bad):
    sl, ae, spec = example()
    sl["DAYS"] = pd.Series([15, bad, 10, 360, 0], dtype=object)
    with pytest.raises(ViewError, match="ADSL.DAYS"):
        run(ROOT, sl, ae, spec)


@pytest.mark.parametrize("override", [
    {"column": "ABSENT"}, {"column": ""}, {"events": "any"}, {"events": "bad"},
    {"digits": True}, {"digits": -1}, {"digits": 4}, {"per": 0}, {"days_per_year": -1},
    {"days_per_year": float("inf")}, {"per": True}, {"per": "100"}, {"extra": 1},
    {"rate_label": ""}, {"exposure_label": 0}, {"zero_policy": "zero"},
])
def test_invalid_options(override):
    sl, ae, spec = example()
    spec["exposure"].update(override)
    with pytest.raises(ViewError, match="exposure"):
        run(ROOT, sl, ae, spec)
