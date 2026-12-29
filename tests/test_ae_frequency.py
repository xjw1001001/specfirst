"""Invented contingency examples. No reference tables or study inputs."""

from copy import deepcopy

import pandas as pd
import pytest

from specfirst.ae import ViewError, run_frequency


def inputs():
    sl = pd.DataFrame(dict(STUDYID="X", USUBJID=list("abcdef"), OK=[1]*5+[0], T=list("AAABBB")))
    ae = pd.DataFrame(dict(STUDYID="X", USUBJID=list("aabdddf"), AESEQ=[3, 1, 1, 1, 2, 3, 1],
                           DAY=[4, 2, 5, 2, 1, 7, 0], G=list("HLHLHLH")))
    view = {"id": "Out", "population": {"column": "OK", "op": "eq", "value": 1},
            "treatment": "T", "arms": [{"value": s, "label": s} for s in "AB"]}
    levels = [{"label": s, "where": {"column": "G", "op": "eq", "value": s}} for s in "LH"]
    view["blocks"] = [
        {"id": "binary", "mode": "presence", "levels": ["No", "Yes"], "tests": "exact"},
        {"id": "each", "mode": "events", "levels": levels, "tests": "chisq"},
        {"id": "first", "mode": "first", "levels": levels, "order_by": ["DAY"]},
    ]
    return sl, ae, view


def run(sl, ae, spec):
    return run_frequency(sl, {"ADAE": ae}, spec)


def texts(block, metric):
    return [[c["text"] for c in row["cells"]]
            for row in block["rows"] if row["metric"] == metric]


def test_frequency_units_axes_and_trace():
    sl, ae, spec = inputs()
    before = deepcopy(spec)
    report = run(sl, ae, spec)
    assert report == run(sl.iloc[::-1], ae.iloc[::-1], spec)
    assert before == spec == report.spec
    presence, events, first = report.grid["blocks"]
    assert texts(presence, "n") == [["1", "2", "3"], ["1", "1", "2"], ["2", "3", "5"]]
    assert texts(presence, "pct")[0] == ["20.00", "40.00", "60.00"]
    assert texts(presence, "row_pct") == [["33.33", "66.67"], ["50.00", "50.00"]]
    assert texts(presence, "col_pct") == [["50.00", "66.67"], ["50.00", "33.33"]]
    assert texts(events, "n") == [["1", "2", "3"], ["2", "1", "3"], ["3", "3", "6"]]
    assert texts(first, "n") == [["1", "1", "2"], ["0", "1", "1"], ["1", "2", "3"]]
    assert texts(presence, "two_sided_p") == [["1.0000"]]
    assert texts(events, "pearson")[0][0] == "1"
    assert not texts(events, "two_sided_p")
    assert not texts(first, "pearson")
    ids = set()
    for block in report.grid["blocks"]:
        for row in block["rows"]:
            for cell in row["cells"]:
                assert cell["id"] not in ids
                ids.add(cell["id"])
                assert cell["ard"] and all(i in report.ard for i in cell["ard"])
    for k, item in report.ard.items():
        assert item["id"] == k
        assert all(i in report.ard for i in item["inputs"])
    a = presence["rows"][2]["cells"][0]
    assert [report.ard[k]["raw_value"] for k in report.ard[a["ard"][0]]["inputs"]] == [1, 3]


def test_order_where_then_first_then_after():
    sl, ae, spec = inputs()
    spec["blocks"] = [spec["blocks"][-1]]
    first = spec["blocks"][0]
    cond = {"column": "G", "op": "eq", "value": "H"}
    first["where"] = cond
    assert texts(run(sl, ae, spec).grid["blocks"][0], "n")[-1] == ["0", "3", "3"]
    first["after"] = first.pop("where")
    assert texts(run(sl, ae, spec).grid["blocks"][0], "n")[-1] == ["0", "2", "2"]


def test_order_ties_and_missing_never_use_input_position():
    sl, ae, spec = inputs()
    ae.loc[0, "DAY"] = 2
    with pytest.raises(ViewError, match="tie"):
        run(sl, ae, spec)
    spec["blocks"][-1]["order_by"].append("AESEQ")
    assert texts(run(sl, ae, spec).grid["blocks"][-1], "n")[0] == ["1", "1", "2"]
    ae.loc[0, "DAY"] = None
    with pytest.raises(ViewError, match="order"):
        run(sl, ae, spec)


def test_subject_complement_under_a_filter_and_no_selected_events():
    sl, ae, spec = inputs()
    spec["blocks"] = [spec["blocks"][0]]
    b = spec["blocks"][0]
    b["where"] = {"column": "G", "op": "eq", "value": "L"}
    assert texts(run(sl, ae, spec).grid["blocks"][0], "n")[-1] == ["3", "2", "5"]
    b.pop("tests")
    grid = run(sl, ae.iloc[:0], spec).grid["blocks"][0]
    assert texts(grid, "n")[-1] == ["5", "0", "5"]
    assert texts(grid, "col_pct")[0] == ["60.00", ""]


def test_no_hidden_order_from_mixed_types_or_unordered_categories():
    sl, ae, spec = inputs()
    spec["blocks"][-1]["order_by"].append("AESEQ")
    mixed = ae.DAY.astype(object)
    mixed.iloc[0] = "1"
    for values in [mixed, pd.Categorical(ae.DAY, categories=[7, 5, 4, 2, 1, 0])]:
        with pytest.raises(ViewError, match="order"):
            run(sl, ae.assign(DAY=values), spec)


def test_nonstandard_record_identity_is_explicit_and_strict():
    sl, ae, spec = inputs()
    src = ae.assign(AESEQ=1)
    before = src.copy()
    with pytest.raises(ViewError, match=r"ADAE.AESEQ: duplicate keys"):
        run(sl, src, spec)
    spec["record_key"] = ["DAY", "G"]
    with pytest.raises(ViewError, match="ADAE"):
        run(sl, src, spec)
    spec["source"] = "OBS"
    out = run_frequency(sl, {"OBS": src}, spec)
    assert texts(out.grid["blocks"][1], "n")[-1][-1] == "6"
    assert src.equals(before)
    with pytest.raises(ViewError, match="duplicate keys"):
        run_frequency(sl, {"OBS": pd.concat([src, src.tail(1)])}, spec)
    with pytest.raises(ViewError, match="OBS.DAY"):
        run_frequency(sl, {"OBS": src.drop(columns="DAY")}, spec)
    with pytest.raises(ViewError, match="OBS"):
        run_frequency(sl, {"ADAE": src}, spec)


@pytest.mark.parametrize("problem", ["outside", "overlap", "empty", "unknown", "bad_order",
                                     "alias", "typo", "repeated_id", "duplicate_arm"])
def test_reject_silent_changes(problem):
    sl, ae, spec = inputs()
    binary, each, first = spec["blocks"]
    if problem == "outside":
        ae.loc[0, "G"] = "K"
    elif problem == "overlap":
        each["levels"][0]["where"] = {"column": "G", "op": "present"}
    elif problem == "empty":
        spec["arms"].append({"value": "C", "label": "C"})
    elif problem == "unknown":
        binary["tests"] = "no"
    elif problem == "bad_order":
        first["order_by"] = []
    elif problem == "alias":
        binary["levels"] = ["No", "No"]
    elif problem == "typo":
        spec["where"] = {}
    elif problem == "repeated_id":
        first["id"] = each["id"]
    else:
        spec["arms"][1]["label"] = "A"
    with pytest.raises(ViewError):
        run(sl, ae, spec)


def test_format_locale_and_raw_probability():
    sl, ae, spec = inputs()
    spec["labels"] = {"total": "Sum", "pearson": "Pearson test"}
    spec["format"] = {"pct_digits": 1, "test_digits": 3}
    b = run(sl, ae, spec).grid["blocks"][0]
    assert b["columns"][-1] == "Sum"
    assert texts(b, "row_pct")[0] == ["33.3", "66.7"]
    assert next(r for r in b["rows"] if r["metric"] == "pearson")["label"] == "Pearson test"
    assert texts(b, "pearson") == [["1", "0.139", "0.709"]]
