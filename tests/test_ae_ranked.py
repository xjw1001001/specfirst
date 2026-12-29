"""Invented hierarchical counts and display specifications for the optional adapter."""
from copy import deepcopy
from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run
from specfirst.ae.formatting import format_cell, validate_format

ROOT = Path(__file__).resolve().parents[1]


def example():
    sl = pd.DataFrame(dict(STUDYID="F", USUBJID=list("abcdefgh"), KEEP=[1]*7+[0],
                           ARM=list("LLLRRRRR")))
    rows = []
    # Parent order by number of subjects differs from the order by
    # sum of term counts. Repeat one episode and reuse a term across parents.
    for soc, term, subjects in [
        ("Ant", "Zed", "aabd"), ("Ant", "apple", "abd"),
        ("zinc", "Low", "a"), ("zinc", "Peak", "def"),
        ("Bark", "apple", "abc"), ("Bark", "Later", "h"),
        ("case", "Only", "d"),
    ]:
        rows.extend((s, soc, term) for s in subjects)
    ae = pd.DataFrame(rows, columns=["USUBJID", "PARENT", "TERM"])
    ae = ae.assign(STUDYID="F", AESEQ=range(len(ae)), IN=1)
    spec = {
        "view": {"population": {"column": "KEEP", "op": "eq", "value": 1},
                 "treatment": "ARM", "arms": [{"value": "L", "label": "Left"},
                                               {"value": "R", "label": "Right"}],
                 "window": {"column": "IN", "op": "eq", "value": 1},
                 "aliases": {"AESOC": "PARENT", "AEDECOD": "TERM"}},
        "total": {"rule": "all_arms"},
        "summary": [{"id": "den", "measure": "population", "label": "Included"},
                    {"id": "affected", "native": "ANY"},
                    {"id": "episodes", "measure": "events"}],
        "format": {"percent_sign": True, "header": "plain", "zero": "percent"},
        "captions": {"summary": {"titles": ["Subject counts"], "stub": "Group",
                                 "footnotes": ["Count once."]}},
        "soc_pt": {"show_any": False, "rank_by": {"soc": "Total", "pt": "Total"}},
    }
    return sl, ae, spec


def labels(result):
    return [r["label"] for r in result.grids["soc_pt"]["rows"][1:]]


@pytest.mark.parametrize("version", [4, 5])
def test_total_is_a_distinct_subject_count_at_each_level(version):
    sl, ae, spec = example()
    before = deepcopy(spec)
    report = run(ROOT, sl, ae, spec, version=version)
    assert labels(report) == ["zinc", "Peak", "Low", "Ant", "apple", "Zed",
                              "Bark", "apple", "case", "Only"]
    grid = report.grids["soc_pt"]
    assert [c["label"] for c in grid["columns"]] == ["Left", "Right", "Total"]
    assert [c["text"] for c in grid["rows"][2]["cells"]] == [
        "0 (0.0%)", "3 (75.0%)", "3 (42.9%)"]
    for row in grid["rows"][1:]:
        rank = row["rank_source"]
        assert rank["column"] == grid["columns"][-1]["id"]
        assert rank["ard"][0] in row["cells"][-1]["ard"]
        rec = report.build.ard[rank["ard"][0]]
        assert rank["n"] == rec["raw_value"]
        assert rec["method_id"] == "count.subjects"
    assert [r["rank_source"]["n"] for r in grid["rows"][1:] if not r.get("indent")] == [
        4, 3, 3, 1]
    original = report.build.grids[grid["output_id"]]
    assert len(original["rows"]) == len(grid["rows"]) + 1
    assert original["rows"][2]["label"] == "Ant"
    assert "rank_source" not in original["rows"][2]
    assert spec == before
    assert report.rows == ["den", "affected", "episodes"]
    g = report.grids["summary"]
    assert g["titles"] == ["Subject counts"] and g["stub"] == "Group"
    assert g["footnotes"] == ["Count once."]
    assert g["notices"] == report.build.grids[g["output_id"]]["footnotes"]
    assert [[c["text"] for c in row["cells"]] for row in g["rows"]] == [
        ["N=3", "N=4", "N=7"], ["3", "4", "7"],
        ["3 (100.0%)", "3 (75.0%)", "6 (85.7%)"], ["9", "6", "15"]]
    for c in g["rows"][1]["cells"]:
        rec = report.build.ard[c["ard"][0]]
        assert rec["method_id"] == "count.subjects"
        assert next(a["dataset"] for a in report.build.ars["analyses"]
                    if a["id"] == rec["analysis_id"]) == "ADSL"


def test_raw_ties_and_new_source_per_level():
    sl, ae, spec = example()
    spec["soc_pt"].update(tie_break="raw", rank_by={"soc": "Total", "pt": "Left"})
    report = run(ROOT, sl, ae.sample(frac=1, random_state=5), spec)
    assert labels(report)[:6] == ["zinc", "Low", "Peak", "Ant", "Zed", "apple"]


def test_retained_any_with_selection_and_contrast():
    sl, ae, spec = example()
    opts = spec["soc_pt"]
    opts.update(show_any=True, any_label="Any", selection={"min_percent": 50},
                risk_ratio={"numerator": "Right", "reference": "Left"}, event_row="episodes")
    report = run(ROOT, sl, ae, spec)
    assert labels(report) == ["Any", "episodes", "zinc", "Peak", "Ant", "apple", "Zed",
                              "Bark", "apple"]
    grid = report.grids["soc_pt"]
    assert grid["columns"][-2]["role"] == "risk_ratio"
    assert grid["rows"][3]["rank_source"]["n"] == 4
    assert len(grid["decisions"]) == 6
    assert "%" not in grid["rows"][5]["cells"][-2]["text"]
    opts.update(show_any=False)
    del opts["any_label"]
    report = run(ROOT, sl, ae, spec)
    assert labels(report)[0] == "episodes"


def test_population_only_with_no_events_no_total_and_empty_arm():
    sl, ae, spec = example()
    spec.pop("total")
    spec["summary"] = [spec["summary"][0]]
    spec["view"]["arms"].append({"value": "U", "label": "Empty"})
    spec["soc_pt"] = {"rank_by": {"pt": "Right"}, "show_any": False}
    report = run(ROOT, sl, ae.iloc[:0], spec)
    assert labels(report) == []
    assert [c["text"] for c in report.grids["summary"]["rows"][1]["cells"]] == ["3", "4", "0"]


def test_floor_and_sign_do_not_modify_record_or_population_rows():
    sl, ae, spec = example()
    spec["percent_floor"] = 50
    g = run(ROOT, sl, ae, spec).grids
    assert g["soc_pt"]["rows"][2]["cells"][-1]["text"] == "3 (<50%)"
    assert g["summary"]["rows"][1]["cells"][-1]["text"] == "7"
    assert format_cell(0, 3, {"percent_sign": True}) == "0"
    assert format_cell(1, 8, {"digits": 0, "percent_sign": True}, 4) == "1 (13%) 4"
    assert format_cell(0, 0, {"zero": "percent", "percent_sign": True}) == "0"


@pytest.mark.parametrize("invalid", [
    {"rank_by": "Total"}, {"rank_by": {}}, {"rank_by": {"pt": "Other"}},
    {"rank_by": {"parent": "Total"}}, {"rank_by": {"soc": []}},
    {"show_any": 0}, {"any_label": "Overall"}, {"pt_by": "Left"},
    {"soc_order": ["Ant"]}, {"tie_break": "unknown"},
])
def test_ambiguous_or_invalid_hierarchy_options(invalid):
    sl, ae, spec = example()
    spec["soc_pt"].update(invalid)
    with pytest.raises(ViewError):
        run(ROOT, sl, ae.iloc[:0], spec)


@pytest.mark.parametrize("invalid", [
    {"header": ""}, {"header": 1}, {"percent_sign": "yes"}, {"percent_sign": 1}])
def test_invalid_number_format(invalid):
    with pytest.raises(ViewError):
        validate_format(invalid)


@pytest.mark.parametrize("mutation", [
    lambda s: s["summary"][0].update(where={"column": "IN", "op": "present"}),
    lambda s: s["summary"][0].update(native="ANY"),
    lambda s: s.update(captions={"absent": {}}),
    lambda s: s.update(captions={"soc_pt": {"titles": "Title"}}),
    lambda s: s.update(captions={"summary": {"footnotes": [""]}}),
    lambda s: s.update(captions={"summary": {"stub": ""}}),
])
def test_invalid_population_or_caption(mutation):
    sl, ae, spec = example()
    mutation(spec)
    with pytest.raises(ViewError):
        run(ROOT, sl, ae, spec)


def test_duplicate_population_is_rejected_even_when_separated():
    sl, ae, spec = example()
    spec["summary"].append({"id": "again", "measure": "population"})
    with pytest.raises(ViewError, match="population row"):
        run(ROOT, sl, ae, spec)


def test_blocked_coding_does_not_mask_a_misspelled_rank_label():
    sl, ae, spec = example()
    spec["soc_pt"]["rank_by"]["soc"] = "Typo"
    with pytest.raises(ViewError, match="visible"):
        run(ROOT, sl, ae.drop(columns="PARENT"), spec)


def test_active_total_uses_its_own_members_and_case_insensitive_soc_ties():
    sl, ae, spec = example()
    spec["total"] = {"rule": "active_arms", "control": "Right"}
    ae["PARENT"] = ae["PARENT"].replace({"case": "AX", "Ant": "ant"})
    report = run(ROOT, sl, ae, spec)
    grid = report.grids["soc_pt"]
    assert [(r["label"], r["rank_source"]["n"]) for r in grid["rows"][1:]
            if not r.get("indent")] == [("Bark", 3), ("ant", 2), ("zinc", 1), ("AX", 0)]
    assert report.grids["summary"]["rows"][1]["cells"][-1]["text"] == "3"
    spec["total"] = {"rule": "all_arms"}
    assert labels(run(ROOT, sl, ae, spec))[3:7] == ["ant", "apple", "Zed", "Bark"]


def test_generated_and_declared_rank_labels_must_be_distinct():
    sl, ae, spec = example()
    spec["view"]["arms"][0]["label"] = "Total"
    with pytest.raises(ViewError, match="visible"):
        run(ROOT, sl, ae, spec)
