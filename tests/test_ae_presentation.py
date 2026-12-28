"""End-to-end checks with invented arms, labels, counts and cutoffs."""
import json
from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run

ROOT = Path(__file__).resolve().parents[1]


def example():
    sl = pd.DataFrame({"STUDYID": "X", "USUBJID": [str(i) for i in range(4000)],
                       "T": ["r"] * 2000 + ["a"] * 2000, "P": 1})
    events = []
    for soc, pt, left, right in [
        ("Z", "Weak", 1, 1), ("Z", "Rare", 2, 13), ("Z", "Round", 18, 19),
        ("A", "beta", 20, 20), ("A", "alpha", 24, 20), ("A", "First", 0, 21),
        ("Y", "Rare", 2, 0),
    ]:
        for start, size in [(0, left), (2000, right)]:
            events.extend((str(start + i), soc, pt) for i in range(size))
    events.append(events[0])
    ae = pd.DataFrame(events, columns=["USUBJID", "AESOC", "AEDECOD"])
    ae = ae.assign(STUDYID="X", AESEQ=range(len(ae)), W=1)
    spec = {
        "view": {"population": {"column": "P", "op": "eq", "value": 1},
                 "window": {"column": "W", "op": "eq", "value": 1}, "treatment": "T",
                 "arms": [{"value": "r", "label": "Ref"}, {"value": "a", "label": "Test"}]},
        "summary": [{"id": "all", "native": "ANY", "section_label": "Full"},
                    {"id": "records", "measure": "events", "label": "Events"}],
        "total": {"rule": "all_arms"}, "percent_floor": 0.1,
        "soc_pt": {"risk_ratio": {"numerator": "Test", "reference": "Ref", "min_count": 10,
                                  "zero_policy": "omit", "label": "Contrast"},
                   "selection": {"min_percent": 1, "precision": "one_decimal",
                                 "ci_excludes_one": True},
                   "pt_by": "Test", "soc_order": ["Z", "Missing", "Y", "A"],
                   "any_label": "Affected", "event_row": "records", "confidence": 0.9},
    }
    return sl, ae, spec


@pytest.mark.parametrize("version", [4, 5])
def test_selection_comparison_and_trace(version):
    sl, ae, spec = example()
    report = run(ROOT, sl, ae, spec, version=version)
    grid = report.grids["soc_pt"]
    assert [c["label"] for c in grid["columns"]] == ["Ref", "Test", "Contrast", "Total"]
    rows = grid["rows"]
    assert [r["label"] for r in rows] == [
        "", "Affected", "Events", "Z", "Round", "Rare", "A", "First", "alpha", "beta"]
    assert report.grids["summary"]["rows"][1]["section_label"] == "Full"
    assert rows[2]["cells"][-1]["text"] == str(len(ae))
    assert rows[3]["cells"][0]["text"].split()[0] == "18"
    assert rows[5]["cells"][0]["interval"]["confidence"] == 0.9
    assert rows[5]["cells"][0]["text"].replace(" ", "") == "2(0.1)"
    assert rows[7]["cells"][0]["text"] == "0"
    assert all(rows[i]["cells"][2]["text"] == "" for i in (0, 1, 2, 3, 6, 7))
    ratio = rows[5]["cells"][2]
    assert ratio["text"].startswith("6.50 (")
    assert ratio["estimate"] == 6.5 and ratio["lower"] > 1
    assert [report.build.ard[k]["raw_value"] for k in ratio["ard"]] == [13, 2000, 2, 2000]
    assert len(grid["decisions"]) == 7
    assert {d["soc"] for d in grid["decisions"] if not d["included"]} == {"Y", "Z"}
    assert len({r["id"] for r in rows}) == len(rows)
    assert all([c["column"] for c in r["cells"]] == ["c1", "c2", "rr", "c3"] for r in rows)
    assert all(len(g["columns"]) == 3 for g in report.build.grids.values())
    assert all("decisions" not in g for g in report.build.grids.values())
    assert "Weak" in {r["label"] for g in report.build.grids.values() for r in g["rows"]}


def test_raw_selection_without_ratio_and_floor_for_both_families():
    sl, ae, spec = example()
    spec["soc_pt"] = {"selection": {"min_percent": 1}}
    spec["summary"] = [{"id": "weak", "where": {"column": "AEDECOD", "op": "eq",
                                                 "value": "Weak"}}]
    report = run(ROOT, sl, ae, spec)
    assert [r["label"] for r in report.grids["soc_pt"]["rows"][2:]] == [
        "A", "alpha", "beta", "First"]
    assert report.grids["summary"]["rows"][1]["cells"][0]["text"] == "1 (<0.1)"
    spec["soc_pt"] = {}
    grid = run(ROOT, sl, ae, spec).grids["soc_pt"]
    weak = next(r for r in grid["rows"] if r["label"] == "Weak")
    assert [c["text"] for c in weak["cells"]] == ["1 (<0.1)", "1 (<0.1)", "2 (<0.1)"]


def test_limits_reversed_contrast_and_no_total():
    sl, ae, spec = example()
    del spec["total"]
    spec["soc_pt"] = {"risk_ratio": {"numerator": "Ref", "reference": "Test",
                                     "zero_policy": "limits", "confidence": 0.9}}
    grid = run(ROOT, sl, ae, spec).grids["soc_pt"]
    json.dumps(grid, allow_nan=False)
    rows = grid["rows"]
    assert next(r for r in rows if r["label"] == "First")["cells"][-1]["estimate"] == 0
    assert any("Inf" in r["cells"][-1]["text"] for r in rows)
    assert len(rows) == 12


@pytest.mark.parametrize("option", [
    {"risk_ratio": {}}, {"risk_ratio": {"numerator": "Test", "reference": "Test"}},
    {"risk_ratio": {"numerator": "Total", "reference": "Ref"}},
    {"risk_ratio": {"numerator": "Test", "reference": "Ref", "min_count": True}},
    {"risk_ratio": {"numerator": "Test", "reference": "Ref", "confidence": 1}},
    {"risk_ratio": {"numerator": "Test", "reference": "Ref", "zero_policy": "add_one"}},
    {"soc_order": ["A"]}, {"soc_order": ["Z", "Z"]}, {"pt_by": "Bogus"},
    {"selection": {"ci_excludes_one": True}}, {"selection": {"min_percent": -1}},
    {"selection": {"precision": "raw"}}, {"event_row": "all"}, {"any_label": ""},
])
def test_invalid_options(option):
    sl, ae, spec = example()
    spec["soc_pt"] = option
    with pytest.raises(ViewError):
        run(ROOT, sl, ae, spec)


def test_unfiltered_parent_without_coded_terms_and_section_with_blocked_first_row():
    sl, ae, spec = example()
    ae.loc[ae["AESOC"] == "Z", "AEDECOD"] = None
    spec["soc_pt"] = {"pt_by": "Test"}
    spec["summary"] = [{"id": "first", "section_label": "All"},
                       {"id": "start", "section_label": "Subset",
                        "where": {"column": "ABSENT", "op": "eq", "value": 1}},
                       {"id": "next"}]
    report = run(ROOT, sl, ae, spec)
    assert list(report.blocked) == ["start"]
    assert report.grids["summary"]["rows"][2]["section_label"] == "Subset"
    parent = next(r for r in report.grids["soc_pt"]["rows"] if r["label"] == "Z")
    assert parent["cells"][0]["text"].split()[0] == "18"


def test_cutoffs_are_exact_even_in_a_low_precision_context():
    from decimal import localcontext

    from specfirst.ae.presentation import _passes

    with localcontext() as ctx:
        ctx.prec = 2
        rule = {"min_percent": 1, "precision": "one_decimal"}
        assert not _passes(949, 100000, rule)
        assert _passes(950, 100000, rule)
        assert not _passes(999, 100000, {"min_percent": 1})


def test_only_compared_arms_trigger_count_but_all_arms_trigger_incidence():
    sl, ae, spec = example()
    sl.loc[sl.index >= 2010, "T"] = "x"
    spec["view"]["arms"].append({"value": "x", "label": "Extra"})
    spec["soc_pt"]["selection"] = {"min_percent": 0.5}
    spec["soc_pt"]["risk_ratio"]["min_count"] = 11
    report = run(ROOT, sl, ae, spec)
    grid = report.grids["soc_pt"]
    row = next(r for r in grid["rows"] if r["label"] == "First")
    assert row["cells"][3]["suppressed"] == "below_count"
    decision = next(d for d in grid["decisions"] if d["pt"] == "First")
    assert decision["passing_arms"] == ["Test", "Extra"]
    assert [c["label"] for c in grid["columns"]][-2:] == ["Contrast", "Total"]


@pytest.mark.parametrize("label", ["Total", "Ref"])
def test_conflicting_display_labels(label):
    sl, ae, spec = example()
    spec["soc_pt"]["risk_ratio"]["label"] = label
    with pytest.raises(ViewError, match="label"):
        run(ROOT, sl, ae, spec)


@pytest.mark.parametrize("floor", [True, 0, 101, float("nan"), "0.1"])
def test_invalid_floor(floor):
    sl, ae, spec = example()
    spec["percent_floor"] = floor
    with pytest.raises(ViewError):
        run(ROOT, sl, ae, spec)
